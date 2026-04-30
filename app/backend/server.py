from fastapi import FastAPI, APIRouter, HTTPException, Depends, BackgroundTasks, Request
from fastapi.responses import JSONResponse, StreamingResponse, Response
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors as rl_colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from pydantic import BaseModel

from pathlib import Path
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import asyncio
import hashlib
import httpx

# Import accessory matching logic
import sys
sys.path.append(str(Path(__file__).parent))
from accessory_matcher import get_compatible_accessories, should_show_accessories
from email_service import send_brochure_request_email, send_project_quote_email, send_aura_lead_email

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

# Import modules
from auth import LoginRequest, TokenResponse, hash_password, verify_password, create_access_token, get_current_user
from models import (
    ProductUpdate, BrandCreate, CategoryCreate, ImportJobCreate,
    AIGenerateRequest, UserCreate, serialize_doc,
    ProjectCreate, ProjectUpdate, DownloadCreate, DownloadUpdate,
    NewsPostCreate, NewsPostUpdate, BrochureRequestCreate, BrochureRequestResponse
)
from product_models import Collection, Category, Product, ProductListResponse, CollectionResponse, CategoryResponse
from scraper import scrape_brands, scrape_subcategories, scrape_products_via_search, scrape_product_detail
from ai_generator import generate_description, generate_datasheet, generate_structured_specs
from systems_api import systems_router
from admin_configurator_api import configurator_admin_router
from pim.search_router import router as search_router
from pim.admin_router import router as pim_admin_router
from routes.image_cdn import router as image_cdn_router

from analytics import (
    AccessoryAnalyticsEvent,
    AccessoryEventType,
    track_accessory_event,
    get_accessory_metrics,
    get_top_accessories,
    get_product_accessory_performance,
    get_realtime_dashboard,
    calculate_accessory_attach_rate
)

# Import AURA chat module
from emergentintegrations.llm.chat import LlmChat, UserMessage


# Create the main app
app = FastAPI(title="Lumibright CMS API")
api_router = APIRouter(prefix="/api")

# Mount processed images directory
app.mount("/processed_images", StaticFiles(directory="/app/processed_images"), name="processed_images")

# Mount public downloads
app.mount("/downloads", StaticFiles(directory="/app/frontend/public"), name="downloads")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============= AUTH ENDPOINTS =============

@api_router.post("/auth/register")
async def register(user: UserCreate):
    existing = await db.users.find_one({"email": user.email})
    if existing:
        raise HTTPException(400, "Email already registered")
    user_doc = {
        "id": str(uuid.uuid4()),
        "email": user.email,
        "name": user.name,
        "password_hash": hash_password(user.password),
        "role": "admin",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.users.insert_one(user_doc)
    token = create_access_token({"sub": user.email, "name": user.name, "role": "admin"})
    return {"access_token": token, "token_type": "bearer", "user": {"email": user.email, "name": user.name, "role": "admin"}}


@api_router.post("/auth/login")
async def login(req: LoginRequest):
    user = await db.users.find_one({"email": req.email})
    if not user or not verify_password(req.password, user["password_hash"]):
        raise HTTPException(401, "Invalid email or password")
    token = create_access_token({"sub": user["email"], "name": user.get("name", ""), "role": user.get("role", "admin")})
    return {"access_token": token, "token_type": "bearer", "user": {"email": user["email"], "name": user.get("name", ""), "role": user.get("role", "admin")}}


@api_router.get("/auth/me")
async def get_me(current_user=Depends(get_current_user)):
    return {"email": current_user["sub"], "name": current_user.get("name", ""), "role": current_user.get("role", "admin")}


# ============= DASHBOARD ENDPOINTS =============

@api_router.get("/dashboard/stats")
async def get_dashboard_stats():
    brands = await db.brands.count_documents({})
    categories = await db.categories.count_documents({})
    products = await db.products.count_documents({})
    detailed = await db.products.count_documents({"has_detail": True})
    with_ai = await db.products.count_documents({"ai_description": {"$exists": True, "$ne": None}})
    import_jobs = await db.import_jobs.count_documents({})
    running_jobs = await db.import_jobs.count_documents({"status": "running"})
    
    return {
        "brands": brands,
        "categories": categories,
        "total_products": products,
        "detailed_products": detailed,
        "ai_generated": with_ai,
        "import_jobs": import_jobs,
        "running_jobs": running_jobs,
    }


@api_router.get("/dashboard/recent-activity")
async def get_recent_activity():
    recent_products = await db.products.find({}, {"_id": 0, "name": 1, "category": 1, "scraped_at": 1}).sort("scraped_at", -1).limit(10).to_list(10)
    recent_jobs = await db.import_jobs.find({}, {"_id": 0}).sort("created_at", -1).limit(5).to_list(5)
    return {
        "recent_products": serialize_doc(recent_products),
        "recent_jobs": serialize_doc(recent_jobs),
    }


# ============= BRANDS ENDPOINTS =============

@api_router.get("/brands")
async def get_brands():
    brands = await db.brands.find({}, {"_id": 0}).sort("name", 1).to_list(100)
    return serialize_doc(brands)


@api_router.post("/brands")
async def create_brand(brand: BrandCreate):
    doc = brand.model_dump()
    doc["created_at"] = datetime.now(timezone.utc).isoformat()
    await db.brands.update_one({"slug": doc["slug"]}, {"$set": doc}, upsert=True)
    return doc


@api_router.delete("/brands/{slug}")
async def delete_brand(slug: str):
    result = await db.brands.delete_one({"slug": slug})
    if result.deleted_count == 0:
        raise HTTPException(404, "Brand not found")
    return {"deleted": True}


# ============= CATEGORIES ENDPOINTS =============

@api_router.get("/categories")
async def get_categories(brand_slug: Optional[str] = None):
    query = {}
    if brand_slug:
        query["brand_slug"] = brand_slug
    cats = await db.categories.find(query, {"_id": 0}).sort("name", 1).to_list(500)
    return serialize_doc(cats)


@api_router.post("/categories")
async def create_category(cat: CategoryCreate):
    doc = cat.model_dump()
    doc["created_at"] = datetime.now(timezone.utc).isoformat()
    await db.categories.update_one({"slug": doc["slug"], "brand_slug": doc["brand_slug"]}, {"$set": doc}, upsert=True)
    return doc


@api_router.delete("/categories/{slug}")
async def delete_category(slug: str, brand_slug: str):
    result = await db.categories.delete_one({"slug": slug, "brand_slug": brand_slug})
    if result.deleted_count == 0:
        raise HTTPException(404, "Category not found")
    return {"deleted": True}


# ============= PRODUCTS ENDPOINTS =============

@api_router.get("/products")
async def get_products(
    page: int = 1,
    limit: int = 20,
    search: Optional[str] = None,
    category: Optional[str] = None,
    subcategory: Optional[str] = None,
    brand_slug: Optional[str] = None,
    has_detail: Optional[bool] = None,
    has_ai: Optional[bool] = None,
):
    query = {}
    if search:
        query["name"] = {"$regex": search, "$options": "i"}
    if category:
        query["category"] = category
    if subcategory:
        query["subcategory"] = subcategory
    if brand_slug:
        query["brand_slug"] = brand_slug
    if has_detail is not None:
        query["has_detail"] = has_detail
    if has_ai is not None:
        if has_ai:
            query["ai_description"] = {"$exists": True, "$ne": None}
        else:
            query["$or"] = [{"ai_description": {"$exists": False}}, {"ai_description": None}]
    
    skip = (page - 1) * limit
    total = await db.products.count_documents(query)
    products = await db.products.find(query, {"_id": 0}).sort("name", 1).skip(skip).limit(limit).to_list(limit)
    
    return {
        "items": serialize_doc(products),
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit,
    }


@api_router.get("/products/{product_id}")
async def get_product(product_id: str):
    product = await db.products.find_one({"product_id": product_id}, {"_id": 0})
    if not product:
        raise HTTPException(404, "Product not found")
    return serialize_doc(product)


@api_router.put("/products/{product_id}")
async def update_product(product_id: str, update: ProductUpdate):
    update_data = {k: v for k, v in update.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(400, "No fields to update")
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    result = await db.products.update_one({"product_id": product_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(404, "Product not found")
    product = await db.products.find_one({"product_id": product_id}, {"_id": 0})
    return serialize_doc(product)


@api_router.delete("/products/{product_id}")
async def delete_product(product_id: str):
    result = await db.products.delete_one({"product_id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "Product not found")
    return {"deleted": True}


# ============= IMPORT JOB ENDPOINTS =============

import_jobs_running = {}

async def run_import_job(job_id: str, config: dict):
    """Background task to run import job"""
    try:
        await db.import_jobs.update_one({"job_id": job_id}, {"$set": {"status": "running", "started_at": datetime.now(timezone.utc).isoformat()}})
        logs = []
        
        def log(msg):
            logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
        
        # Step 1: Scrape brands
        log("Starting brand scraping...")
        brands = scrape_brands()
        log(f"Found {len(brands)} brands")
        
        for brand in brands:
            brand["_type"] = "brand"
            brand["scraped_at"] = datetime.now(timezone.utc).isoformat()
            await db.brands.update_one({"slug": brand["slug"]}, {"$set": brand}, upsert=True)
        
        await db.import_jobs.update_one({"job_id": job_id}, {"$set": {"logs": logs, "progress": 10, "brands_found": len(brands)}})
        
        # Step 2: Scrape subcategories
        log("Starting subcategory scraping...")
        target_brands = brands
        if config.get("brand_slugs"):
            target_brands = [b for b in brands if b["slug"] in config["brand_slugs"]]
        
        all_subcats = []
        for brand in target_brands:
            subcats = scrape_subcategories(brand["url"], brand["name"])
            for sc in subcats:
                sc["_type"] = "subcategory"
                sc["scraped_at"] = datetime.now(timezone.utc).isoformat()
                await db.categories.update_one({"url": sc["url"]}, {"$set": sc}, upsert=True)
            all_subcats.extend(subcats)
            log(f"  {brand['name']}: {len(subcats)} subcategories")
        
        await db.import_jobs.update_one({"job_id": job_id}, {"$set": {"logs": logs, "progress": 30, "categories_found": len(all_subcats)}})
        
        # Step 3: Scrape products
        log("Starting product scraping...")
        total_products = 0
        max_per_sub = config.get("max_products_per_subcategory", 60)
        
        for i, subcat in enumerate(all_subcats):
            products = scrape_products_via_search(
                subcat["name"], 
                subcat.get("parent_category", ""), 
                subcat["name"],
                max_pages=max(1, max_per_sub // 60)
            )
            for prod in products:
                prod["scraped_at"] = datetime.now(timezone.utc).isoformat()
                prod["_type"] = "product_listing"
                prod["brand_slug"] = subcat.get("brand_slug", "")
                await db.products.update_one({"product_id": prod["product_id"]}, {"$set": prod}, upsert=True)
            total_products += len(products)
            progress = 30 + int(50 * (i + 1) / len(all_subcats))
            log(f"  {subcat['name']}: {len(products)} products")
            await db.import_jobs.update_one({"job_id": job_id}, {"$set": {"logs": logs, "progress": progress, "products_found": total_products}})
        
        # Step 4: Fetch details for some products
        if config.get("fetch_details", True):
            max_details = config.get("max_detail_products", 20)
            log(f"Fetching details for up to {max_details} products...")
            products_without_detail = await db.products.find(
                {"has_detail": {"$ne": True}}, {"_id": 0}
            ).limit(max_details).to_list(max_details)
            
            for j, prod in enumerate(products_without_detail):
                detail = scrape_product_detail(prod["url"])
                if detail:
                    detail["has_detail"] = True
                    detail["_type"] = "product"
                    await db.products.update_one({"product_id": prod["product_id"]}, {"$set": detail})
                    log(f"  Detail: {prod['name'][:50]} -> SKU: {detail.get('sku', 'N/A')}")
                progress = 80 + int(20 * (j + 1) / len(products_without_detail))
                await db.import_jobs.update_one({"job_id": job_id}, {"$set": {"logs": logs, "progress": min(progress, 99)}})
        
        log("Import completed successfully!")
        await db.import_jobs.update_one({"job_id": job_id}, {"$set": {
            "status": "completed",
            "progress": 100,
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "logs": logs,
            "products_found": total_products,
        }})
    except Exception as e:
        logger.error(f"Import job {job_id} failed: {e}")
        await db.import_jobs.update_one({"job_id": job_id}, {"$set": {
            "status": "failed",
            "error": str(e),
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "logs": logs + [f"ERROR: {str(e)}"],
        }})


@api_router.post("/import/start")
async def start_import(config: ImportJobCreate, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())[:8]
    job = {
        "job_id": job_id,
        "status": "pending",
        "progress": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "config": config.model_dump(),
        "logs": ["Job created, waiting to start..."],
        "brands_found": 0,
        "categories_found": 0,
        "products_found": 0,
    }
    await db.import_jobs.insert_one(job)
    background_tasks.add_task(run_import_job, job_id, config.model_dump())
    return {"job_id": job_id, "status": "pending"}


@api_router.get("/import/jobs")
async def get_import_jobs():
    jobs = await db.import_jobs.find({}, {"_id": 0}).sort("created_at", -1).to_list(50)
    return serialize_doc(jobs)


@api_router.get("/import/jobs/{job_id}")
async def get_import_job(job_id: str):
    job = await db.import_jobs.find_one({"job_id": job_id}, {"_id": 0})
    if not job:
        raise HTTPException(404, "Job not found")
    return serialize_doc(job)


# ============= AI GENERATION ENDPOINTS =============

@api_router.post("/ai/generate")
async def ai_generate(req: AIGenerateRequest):
    product = await db.products.find_one({"product_id": req.product_id}, {"_id": 0})
    if not product:
        raise HTTPException(404, "Product not found")
    
    try:
        if req.generation_type == "description":
            result = await generate_description(product, req.custom_prompt)
            await db.products.update_one(
                {"product_id": req.product_id},
                {"$set": {"ai_description": result, "ai_description_generated_at": datetime.now(timezone.utc).isoformat()}}
            )
            return {"type": "description", "content": result}
        
        elif req.generation_type == "datasheet":
            result = await generate_datasheet(product, req.custom_prompt)
            await db.products.update_one(
                {"product_id": req.product_id},
                {"$set": {"ai_datasheet": result, "ai_datasheet_generated_at": datetime.now(timezone.utc).isoformat()}}
            )
            return {"type": "datasheet", "content": result}
        
        elif req.generation_type == "structured_specs":
            result = await generate_structured_specs(product)
            await db.products.update_one(
                {"product_id": req.product_id},
                {"$set": {"ai_structured_specs": result, "ai_specs_generated_at": datetime.now(timezone.utc).isoformat()}}
            )
            return {"type": "structured_specs", "content": result}
        
        else:
            raise HTTPException(400, f"Unknown generation type: {req.generation_type}")
    
    except Exception as e:
        logger.error(f"AI generation failed: {e}")
        raise HTTPException(500, f"AI generation failed: {str(e)}")


@api_router.post("/ai/generate-batch")
async def ai_generate_batch(product_ids: List[str], generation_type: str, background_tasks: BackgroundTasks):
    """Generate AI content for multiple products"""
    job_id = str(uuid.uuid4())[:8]
    job = {
        "job_id": job_id,
        "type": "ai_batch",
        "status": "running",
        "generation_type": generation_type,
        "total": len(product_ids),
        "completed": 0,
        "failed": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.ai_jobs.insert_one(job)
    
    async def run_batch():
        completed = 0
        failed = 0
        for pid in product_ids:
            try:
                product = await db.products.find_one({"product_id": pid}, {"_id": 0})
                if not product:
                    failed += 1
                    continue
                if generation_type == "description":
                    result = await generate_description(product)
                    await db.products.update_one({"product_id": pid}, {"$set": {"ai_description": result, "ai_description_generated_at": datetime.now(timezone.utc).isoformat()}})
                elif generation_type == "datasheet":
                    result = await generate_datasheet(product)
                    await db.products.update_one({"product_id": pid}, {"$set": {"ai_datasheet": result, "ai_datasheet_generated_at": datetime.now(timezone.utc).isoformat()}})
                elif generation_type == "structured_specs":
                    result = await generate_structured_specs(product)
                    await db.products.update_one({"product_id": pid}, {"$set": {"ai_structured_specs": result, "ai_specs_generated_at": datetime.now(timezone.utc).isoformat()}})
                completed += 1
            except Exception as e:
                logger.error(f"Batch AI generation failed for {pid}: {e}")
                failed += 1
            await db.ai_jobs.update_one({"job_id": job_id}, {"$set": {"completed": completed, "failed": failed}})
        
        await db.ai_jobs.update_one({"job_id": job_id}, {"$set": {"status": "completed", "completed_at": datetime.now(timezone.utc).isoformat()}})
    
    background_tasks.add_task(run_batch)
    return {"job_id": job_id, "status": "running"}




# ============= NEW PRODUCT MODULE API ENDPOINTS =============


@api_router.get("/mounting-types")
async def get_mounting_types():
    """Get all mounting types with PARENT product counts (not variants)"""
    mounting_types = await db.mounting_types.find({}, {"_id": 0}).sort("display_order", 1).to_list(50)
    
    # Rename parent_product_count to product_count for API consistency
    for mt in mounting_types:
        mt["product_count"] = mt.pop("parent_product_count", 0)
    
    return {"mounting_types": serialize_doc(mounting_types)}


@api_router.post("/mounting-types")
async def create_mounting_type(data: dict, current_user=Depends(get_current_user)):
    """Create a new mounting type"""
    # Check if slug already exists
    existing = await db.mounting_types.find_one({"slug": data["slug"]})
    if existing:
        raise HTTPException(400, "Mounting type with this slug already exists")
    
    # Add timestamp
    data["created_at"] = datetime.now(timezone.utc).isoformat()
    
    # Set display_order if not provided
    if "display_order" not in data:
        max_order = await db.mounting_types.find_one(sort=[("display_order", -1)])
        data["display_order"] = (max_order["display_order"] + 1) if max_order else 1
    
    await db.mounting_types.insert_one(data)
    return {"message": "Mounting type created successfully"}


@api_router.put("/mounting-types/{slug}")
async def update_mounting_type(slug: str, data: dict, current_user=Depends(get_current_user)):
    """Update a mounting type"""
    existing = await db.mounting_types.find_one({"slug": slug})
    if not existing:
        raise HTTPException(404, "Mounting type not found")
    
    # Don't allow changing the slug
    if "slug" in data and data["slug"] != slug:
        raise HTTPException(400, "Cannot change mounting type slug")
    
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.mounting_types.update_one({"slug": slug}, {"$set": data})
    return {"message": "Mounting type updated successfully"}


@api_router.delete("/mounting-types/{slug}")
async def delete_mounting_type(slug: str, current_user=Depends(get_current_user)):
    """Delete a mounting type"""
    result = await db.mounting_types.delete_one({"slug": slug})
    if result.deleted_count == 0:
        raise HTTPException(404, "Mounting type not found")
    return {"message": "Mounting type deleted successfully"}


@api_router.get("/applications")
async def get_applications():
    """Get all application/sector categories with product counts"""
    applications = await db.applications.find({}, {"_id": 0}).sort("display_order", 1).to_list(20)
    
    # Add PARENT product count for each application
    for app in applications:
        # Count only PARENT products that have this application in their application_slugs array
        # Exclude accessories
        count = await db.products.count_documents({
            "application_slugs": app["slug"],
            "is_accessory": {"$ne": True},
            "$or": [
                {"variant_of": {"$exists": False}},
                {"variant_of": None}
            ]
        })
        app["product_count"] = count
    
    return {"applications": serialize_doc(applications)}


@api_router.get("/product-categories")
async def get_product_categories():
    """Get all product categories - OPTIMIZED with single aggregation"""
    
    # PERFORMANCE FIX: Use aggregation to get all counts in one query
    pipeline = [
        {
            "$match": {
                "$and": [
                    {"category": {"$ne": None, "$ne": "", "$ne": "NONE"}},
                    {
                        "$or": [
                            {"is_accessory": {"$exists": False}},
                            {"is_accessory": False}
                        ]
                    },
                    {
                        "$or": [
                            {"variant_of": {"$exists": False}},
                            {"variant_of": None}
                        ]
                    }
                ]
            }
        },
        {
            "$group": {
                "_id": "$category",
                "count": {"$sum": 1}
            }
        },
        {
            "$sort": {"count": -1}
        }
    ]
    
    results = await db.products.aggregate(pipeline).to_list(100)
    
    # Format results
    category_list = []
    for result in results:
        cat = result["_id"]
        if cat and cat.upper() != 'NONE':
            slug = cat.lower().replace(' ', '-').replace('&', 'and')
            category_list.append({
                "slug": slug,
                "name": cat.title(),
                "product_count": result["count"]
            })
    
    return {"categories": serialize_doc(category_list)}


@api_router.post("/applications")
async def create_application(data: dict, current_user=Depends(get_current_user)):
    """Create a new application"""
    # Check if slug already exists
    existing = await db.applications.find_one({"slug": data["slug"]})
    if existing:
        raise HTTPException(400, "Application with this slug already exists")
    
    # Add timestamp
    data["created_at"] = datetime.now(timezone.utc).isoformat()
    
    # Set display_order if not provided
    if "display_order" not in data:
        max_order = await db.applications.find_one(sort=[("display_order", -1)])
        data["display_order"] = (max_order["display_order"] + 1) if max_order else 1
    
    # Generate application_id if not provided
    if "application_id" not in data:
        data["application_id"] = data["slug"]
    
    await db.applications.insert_one(data)
    return {"message": "Application created successfully"}


@api_router.put("/applications/{slug}")
async def update_application(slug: str, data: dict, current_user=Depends(get_current_user)):
    """Update an application"""
    existing = await db.applications.find_one({"slug": slug})
    if not existing:
        raise HTTPException(404, "Application not found")
    
    # Don't allow changing the slug
    if "slug" in data and data["slug"] != slug:
        raise HTTPException(400, "Cannot change application slug")
    
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.applications.update_one({"slug": slug}, {"$set": data})
    return {"message": "Application updated successfully"}


@api_router.delete("/applications/{slug}")
async def delete_application(slug: str, current_user=Depends(get_current_user)):
    """Delete an application"""
    result = await db.applications.delete_one({"slug": slug})
    if result.deleted_count == 0:
        raise HTTPException(404, "Application not found")
    return {"message": "Application deleted successfully"}


@api_router.get("/public/applications/{application_slug}")
async def get_application_detail(application_slug: str):
    """Get application detail with products that suit this application"""
    # Get application
    application = await db.applications.find_one({"slug": application_slug}, {"_id": 0})
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    # Get products that have this application in their application_slugs array
    products = await db.products.find(
        {"application_slugs": application_slug},
        {"_id": 0}
    ).limit(50).to_list(50)
    
    # Count products by category for this application
    pipeline = [
        {"$match": {"application_slugs": application_slug}},
        {"$group": {"_id": "$category_slug", "count": {"$sum": 1}}}
    ]
    category_counts = await db.products.aggregate(pipeline).to_list(100)
    
    return {
        "application": serialize_doc(application),
        "products": serialize_doc(products),
        "product_count": len(products),
        "category_counts": serialize_doc(category_counts)
    }


@api_router.get("/product-collections")
async def get_all_collections():
    """Get all collections with product counts - OPTIMIZED"""
    # Filter out inactive/hidden collections
    collections = await db.brands.find(
        {"active": {"$ne": False}, "hidden": {"$ne": True}}, 
        {"_id": 0}
    ).sort("display_order", 1).to_list(20)
    
    # PERFORMANCE FIX: Get all counts in single aggregation
    count_pipeline = [
        {
            "$match": {
                "is_accessory": {"$ne": True},
                "$or": [
                    {"variant_of": {"$exists": False}},
                    {"variant_of": None}
                ]
            }
        },
        {
            "$group": {
                "_id": "$collection_slug",
                "count": {"$sum": 1}
            }
        }
    ]
    
    counts = await db.products.aggregate(count_pipeline).to_list(100)
    count_map = {c["_id"]: c["count"] for c in counts}
    
    # Map counts to collections
    for col in collections:
        col["product_count"] = count_map.get(col["slug"], 0)
    
    return {"collections": serialize_doc(collections)}


@api_router.get("/product-collections/{collection_slug}")
async def get_collection_detail(collection_slug: str):
    """Get collection detail with within-collection filter breakdowns — OPTIMIZED.
    
    Categories, mounting types, and applications are sourced from search_documents
    to ensure consistency with the search/catalog API results.
    """
    collection = await db.brands.find_one({"slug": collection_slug}, {"_id": 0})
    if not collection:
        raise HTTPException(404, "Collection not found")
    
    electronics_collections = ['lumi-tronix', 'lumi-sys']
    
    # Query for raw product counts (total products, families, specs)
    collection_query = {
        "collection_slug": collection_slug,
        "$or": [
            {"variant_of": {"$exists": False}},
            {"variant_of": None}
        ]
    }
    if collection_slug not in electronics_collections:
        collection_query["is_accessory"] = {"$ne": True}
    if collection_slug == "lumi-flex":
        collection_query["object_class"] = {"$nin": ["accessory", "end_cap", "profile"]}
    
    # Query for search_documents (consistent with what search API returns)
    sd_query = {
        "primary_collection": collection_slug,
        "object_class": {"$nin": ["accessory", "end_cap", "profile", "connector", "diffuser"]}
    }
    
    import asyncio
    
    count_task = db.products.count_documents(collection_query)
    
    # Source categories, mounting, applications from search_documents for consistency
    mounting_task = db.search_documents.aggregate([
        {"$match": sd_query},
        {"$match": {"mounting_type_slug": {"$nin": [None, "accessory"]}}},
        {"$group": {"_id": "$mounting_type_slug", "count": {"$sum": 1}, "total_variants": {"$sum": "$variant_count"}}},
        {"$sort": {"total_variants": -1}}
    ]).to_list(100)
    
    category_task = db.search_documents.aggregate([
        {"$match": sd_query},
        {"$match": {"primary_category": {"$nin": [None, "component", "end-cap", "track-accessory", "led-driver"]}}},
        {"$group": {"_id": "$primary_category", "count": {"$sum": 1}, "total_variants": {"$sum": "$variant_count"}}},
        {"$sort": {"total_variants": -1}}
    ]).to_list(100)
    
    application_task = db.search_documents.aggregate([
        {"$match": sd_query},
        {"$unwind": "$application_slugs"},
        {"$group": {"_id": "$application_slugs", "count": {"$sum": 1}, "total_variants": {"$sum": "$variant_count"}}},
        {"$sort": {"total_variants": -1}}
    ]).to_list(100)
    
    family_task = db.products.aggregate([
        {"$match": collection_query},
        {"$group": {"_id": "$family", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]).to_list(500)
    
    cct_task = db.products.aggregate([
        {"$match": collection_query},
        {"$unwind": "$cct_options"},
        {"$group": {"_id": "$cct_options"}},
        {"$sort": {"_id": 1}}
    ]).to_list(100)
    
    color_task = db.products.aggregate([
        {"$match": collection_query},
        {"$unwind": "$colors"},
        {"$group": {"_id": "$colors"}},
        {"$sort": {"_id": 1}}
    ]).to_list(100)
    
    ip_task = db.products.aggregate([
        {"$match": collection_query},
        {"$match": {"base_specifications.ip_rating": {"$exists": True}}},
        {"$group": {"_id": "$base_specifications.ip_rating"}},
        {"$sort": {"_id": 1}}
    ]).to_list(100)
    
    mt_names_task = db.mounting_types.find({}, {"_id": 0, "slug": 1, "name": 1}).to_list(100)
    app_names_task = db.applications.find({}, {"_id": 0, "slug": 1, "name": 1}).to_list(100)
    
    (total_products, mounting_result, category_result, application_result,
     family_result, cct_result, color_result, ip_result,
     mt_names_list, app_names_list) = await asyncio.gather(
        count_task, mounting_task, category_task, application_task,
        family_task, cct_task, color_task, ip_task,
        mt_names_task, app_names_task
    )
    
    mt_name_map = {m["slug"]: m["name"] for m in mt_names_list}
    app_name_map = {a["slug"]: a["name"] for a in app_names_list}
    
    mounting_breakdown = [
        {"slug": mr["_id"], "name": mt_name_map.get(mr["_id"], mr["_id"].replace('-', ' ').title()), "product_count": mr["total_variants"]}
        for mr in mounting_result if mr["_id"]
    ]
    
    category_breakdown = [
        {"slug": cr["_id"], "name": cr["_id"].replace('-', ' ').title(), "product_count": cr["total_variants"]}
        for cr in category_result if cr["_id"]
    ]
    
    application_breakdown = [
        {"slug": ar["_id"], "name": app_name_map.get(ar["_id"], ar["_id"].replace('-', ' ').title()), "product_count": ar["total_variants"]}
        for ar in application_result if ar["_id"]
    ]
    
    families = [{"name": f["_id"], "count": f["count"]} for f in family_result if f["_id"]]
    cct_options = [cr["_id"] for cr in cct_result if cr["_id"]]
    color_options = [cr["_id"] for cr in color_result if cr["_id"]]
    ip_ratings = [ir["_id"] for ir in ip_result if ir["_id"]]
    
    return {
        "collection": serialize_doc(collection),
        "total_products": total_products,
        "mounting_types": mounting_breakdown,
        "categories": category_breakdown,
        "applications": application_breakdown,
        "families": families,
        "cct_options": cct_options,
        "colors": color_options,
        "ip_ratings": ip_ratings
    }


@api_router.get("/product-collections/{collection_slug}/categories")
async def get_collection_categories(collection_slug: str):
    """Get categories for a specific collection"""
    categories = await db.categories.find(
        {"collection_slug": collection_slug},
        {"_id": 0}
    ).sort("display_order", 1).to_list(50)
    
    if not categories:
        raise HTTPException(404, "No categories found for this collection")
    
    return {"categories": serialize_doc(categories)}



@api_router.get("/product-collections/lumi-tronix/tronix-categories")
async def get_tronix_categories():
    """Get specialized LUMI TRONIX categories (drivers, controllers, modules)"""
    # Aggregate products by tronix_category_slug
    pipeline = [
        {"$match": {"collection_slug": "lumi-tronix", "tronix_category_slug": {"$exists": True}}},
        {"$group": {
            "_id": "$tronix_category_slug",
            "name": {"$first": "$tronix_category_name"},
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}}  # Sort by count descending to show most common first
    ]
    
    result = await db.products.aggregate(pipeline).to_list(20)
    
    categories = []
    for r in result:
        if r["_id"]:
            categories.append({
                "slug": r["_id"],
                "name": r.get("name", r["_id"].replace('-', ' ').upper()),
                "product_count": r["count"]
            })
    
    return {"categories": categories}


@api_router.get("/product-collections/lumi-flex/flex-categories")
async def get_flex_categories():
    """Get specialized LUMI FLEX categories (strips, neon, COB, RGB)"""
    # Aggregate products by flex_category_slug - ONLY count base products (for catalog)
    pipeline = [
        {"$match": {
            "collection_slug": "lumi-flex",
            "flex_category_slug": {"$exists": True},
            # Only count base products (not variants)
            "$or": [
                {"variant_of": {"$exists": False}},
                {"variant_of": None}
            ]
        }},
        {"$group": {
            "_id": "$flex_category_slug",
            "name": {"$first": "$flex_category_name"},
            "count": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}}
    ]
    
    result = await db.products.aggregate(pipeline).to_list(20)
    
    # Define all categories even if count is 0 (for display purposes)
    all_categories = [
        {"slug": "single-color-flex-strip", "name": "SINGLE COLOR FLEX STRIP"},
        {"slug": "single-color-flex-neon", "name": "SINGLE COLOR FLEX NEON"},
        {"slug": "cob-strip-light", "name": "COB STRIP LIGHT"},
        {"slug": "rgb-flex-strip", "name": "RGB FLEX STRIP"},
        {"slug": "rgb-neon-flex", "name": "RGB NEON FLEX"},
        {"slug": "dmx-neon-flex", "name": "DMX NEON FLEX"},
        {"slug": "wall-washer-strip", "name": "WALL WASHER STRIP"},
        {"slug": "flexible-led-light", "name": "FLEXIBLE LED LIGHT"}
    ]
    
    # Merge with actual counts from database
    count_map = {r["_id"]: r["count"] for r in result if r["_id"]}
    
    for cat in all_categories:
        cat["product_count"] = count_map.get(cat["slug"], 0)
    
    return {"categories": all_categories}

    return {"categories": categories}


# === PRODUCT FAMILIES API ===

@api_router.get("/proxy-image")
async def proxy_image(url: str):
    """
    Proxy external images to bypass CORS restrictions
    Fetches image from external URL and serves it with proper CORS headers
    """
    import httpx
    
    try:
        # Validate URL - allow erp.ihgind.com and lumibright.co.uk
        if not (url.startswith("https://erp.ihgind.com") or url.startswith("https://lumibright.co.uk")):
            raise HTTPException(status_code=400, detail="Invalid image URL")
        
        # Fetch image from external source
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            # Return image with proper CORS headers
            from fastapi.responses import Response as FastAPIResponse
            return FastAPIResponse(
                content=response.content,
                media_type=response.headers.get("content-type", "image/jpeg"),
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Cache-Control": "public, max-age=86400"  # Cache for 24 hours
                }
            )
    except Exception as e:
        print(f"Error proxying image {url}: {e}")
        raise HTTPException(status_code=404, detail="Image not found")


@api_router.get("/product-families")
async def get_all_product_families(
    collection: Optional[str] = None,
    application: Optional[str] = None,
    limit: int = 500,
    skip: int = 0
):
    """
    Get all product families - LIVE VERSION querying products directly
    This ensures data is always up-to-date with the products collection
    """
    # Build match query - exclude variants, accessories, and accessory categories/families
    match_query = {
        "family": {"$exists": True, "$nin": [None, ""], "$not": {"$regex": "accessor|component|connector|end.cap", "$options": "i"}},
        "$or": [
            {"variant_of": {"$exists": False}},
            {"variant_of": None}
        ],
        "$and": [
            {"$or": [
                {"is_accessory": {"$exists": False}},
                {"is_accessory": False},
                {"is_accessory": None}
            ]},
            {"category": {"$not": {"$regex": "accessor|component|connector|fastener|end.cap|diffuser|driver", "$options": "i"}}}
        ]
    }
    
    if collection:
        match_query["collection_slug"] = collection
        # Exclude non-core product types for lumi-flex
        if collection == "lumi-flex":
            match_query["object_class"] = {"$nin": ["accessory", "end_cap", "profile"]}
    
    if application:
        match_query["applications"] = application
    
    # Aggregate families from products collection
    pipeline = [
        {"$match": match_query},
        {
            "$group": {
                "_id": "$family",
                "product_count": {"$sum": 1},
                "collection_slug": {"$first": "$collection_slug"},
                "collection_name": {"$first": "$collection"},
                # Get first product data only
                "first_image": {"$first": "$display_image"},
                "first_primary_image": {"$first": "$primary_image"},
                "first_image_url": {"$first": "$image_url"}
            }
        },
        {"$sort": {"product_count": -1}},
        {"$skip": skip},
        {"$limit": limit}
    ]
    
    results = await db.products.aggregate(pipeline).to_list(limit)
    
    # Format response to match frontend expectations
    families = []
    for result in results:
        family_name = result["_id"]
        
        # Skip if family name is None
        if not family_name:
            continue
        
        # Get hero image - need to find first product with a real image (not placeholder)
        image_url = None
        
        # Try to find a product in this family with a real image
        sample_product = await db.products.find_one({
            "collection_slug": collection if collection else result.get("collection_slug"),
            "family": family_name,
            "$or": [
                {"display_image": {"$exists": True, "$ne": None, "$ne": "", "$not": {"$regex": "placeholder"}}},
                {"primary_image": {"$exists": True, "$ne": None, "$ne": "", "$not": {"$regex": "placeholder"}}},
                {"image_url": {"$exists": True, "$ne": None, "$ne": "", "$not": {"$regex": "placeholder"}}}
            ]
        })
        
        if sample_product:
            image_url = (
                sample_product.get("display_image") or 
                sample_product.get("primary_image") or 
                sample_product.get("image_url")
            )
            # Normalize image paths
            if image_url:
                if 'erp.ihgind.com' in image_url and '/files/' in image_url:
                    image_url = '/product-images/' + image_url.split('/files/')[-1]
                elif image_url.startswith('/files/'):
                    image_url = image_url.replace('/files/', '/product-images/')
        
        family_data = {
            "family": family_name,
            "name": family_name,
            "slug": family_name.lower().replace(" ", "-").replace("_", "-"),
            "product_count": result["product_count"],
            "total_products": result["product_count"],
            "parent_products": result["product_count"],
            "collection_slug": result.get("collection_slug"),
            "collection_name": result.get("collection_name"),
            "primary_collection": result.get("collection_slug"),
            "image_url": image_url,
            "description": f"{family_name} family - {result['product_count']} products"
        }
        
        families.append(family_data)
    
    total = len(families)
    
    return {
        "families": serialize_doc(families),
        "total": total,
        "limit": limit,
        "skip": skip
    }


@api_router.get("/product-families/{family_id}")
async def get_product_family_detail(family_id: str):
    """Get detailed information about a product family"""
    family = await db.product_families.find_one(
        {"family_id": family_id},
        {"_id": 0}
    )
    
    if not family:
        raise HTTPException(404, "Product family not found")
    
    # Get parent products in this family (not all variants)
    parent_product_ids = family.get("parent_product_ids", [])
    products = await db.products.find(
        {"_id": {"$in": parent_product_ids}},
        {"_id": 0}
    ).limit(50).to_list(50)
    
    return {
        "family": serialize_doc(family),
        "products": serialize_doc(products),
        "product_count": len(products)
    }


@api_router.get("/product-families/series/{series_name}")
async def get_family_by_series(series_name: str):
    """Get product family by series name"""
    family = await db.product_families.find_one(
        {"series_name": series_name},
        {"_id": 0}
    )
    
    if not family:
        raise HTTPException(404, f"Family not found for series: {series_name}")
    
    # Get products in this family
    product_ids = family.get("product_ids", [])
    products = await db.products.find(
        {"_id": {"$in": product_ids}},
        {"_id": 0}
    ).sort("sku", 1).limit(100).to_list(100)
    
    return {
        "family": serialize_doc(family),
        "products": serialize_doc(products),
        "total_products": family.get("total_products", 0)
    }




# === ACCESSORIES API ===

@api_router.get("/accessories")
async def get_all_accessories(
    limit: int = 24,
    skip: int = 0,
    category: Optional[str] = None,
    series: Optional[str] = None
):
    """Get all accessories with optional filtering"""
    query = {"mounting_type_slug": "accessory"}
    
    if category:
        query["category"] = {"$regex": category, "$options": "i"}
    
    if series:
        query["series"] = series
    
    accessories = await db.products.find(
        query,
        {"_id": 0}
    ).sort("name", 1).skip(skip).limit(limit).to_list(limit)
    
    total = await db.products.count_documents(query)
    
    return {
        "accessories": serialize_doc(accessories),
        "total": total,
        "limit": limit,
        "skip": skip
    }


@api_router.get("/products/{product_id}/suggested-accessories")
async def get_suggested_accessories(product_id: str):
    """Get intelligently matched accessories for a specific product"""
    
    # Try to find product by _id, sku, or product_id field
    product = None
    
    # Try direct _id match
    product = await db.products.find_one({"_id": product_id})
    
    if not product:
        # Try by SKU
        product = await db.products.find_one({"sku": product_id})
    
    if not product:
        # Try by product_id field (legacy)
        product = await db.products.find_one({"product_id": product_id})
    
    if not product:
        raise HTTPException(404, f"Product not found: {product_id}")
    
    # Convert to regular dict for synchronous function
    product_dict = serialize_doc(product)
    
    # Check if this product should show accessories (synchronous function)
    show_accessories = should_show_accessories(product_dict)
    
    if not show_accessories:
        return {
            "product_id": product_id,
            "product_name": product_dict.get("name"),
            "has_accessories": False,
            "accessories": [],
            "reason": "This product type typically doesn't require accessories"
        }
    
    # Get all accessories
    all_accessories = await db.products.find(
        {"mounting_type_slug": "accessory"},
        {"_id": 0}
    ).to_list(2000)
    
    # Convert accessories to regular dicts
    accessories_list = [serialize_doc(acc) for acc in all_accessories]
    
    # Debug logging
    print(f"DEBUG: Product dict type: {type(product_dict)}")
    print(f"DEBUG: Accessories list type: {type(accessories_list)}, length: {len(accessories_list)}")
    print(f"DEBUG: Function type: {type(get_compatible_accessories)}")
    
    # Use intelligent matching (synchronous function)
    try:
        compatible = get_compatible_accessories(product_dict, accessories_list)
        print(f"DEBUG: Compatible type: {type(compatible)}, length: {len(compatible) if not isinstance(compatible, type(lambda: None)) else 'N/A'}")
    except Exception as e:
        print(f"DEBUG ERROR: {e}")
        compatible = []
    
    return {
        "product_id": product_id,
        "product_name": product_dict.get("name"),
        "product_category": product_dict.get("category"),
        "has_accessories": len(compatible) > 0 if isinstance(compatible, list) else False,
        "accessories": compatible if isinstance(compatible, list) else [],
        "count": len(compatible) if isinstance(compatible, list) else 0
    }


@api_router.get("/accessories/categories")
async def get_accessory_categories():
    """Get all unique accessory categories for filtering"""
    
    pipeline = [
        {"$match": {"mounting_type_slug": "accessory"}},
        {"$group": {
            "_id": "$category",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}}
    ]
    
    result = await db.products.aggregate(pipeline).to_list(100)
    
    categories = [
        {
            "name": r["_id"],
            "slug": r["_id"].lower().replace(" ", "-") if r["_id"] else "unknown",
            "count": r["count"]
        }
        for r in result if r["_id"]
    ]
    
    return {"categories": categories}

    families = [f for f in families if f]  # Remove empty/None
    families.sort()
    
    # Get unique CCT options
    cct_options = await db.products.distinct("cct_options")
    cct_options = [c for c in cct_options if c]  # Remove empty/None
    cct_options.sort()
    
    # Get unique colors
    colors = []
    all_colors = await db.products.distinct("colors")
    colors = [c for c in all_colors if c]  # Remove empty/None
    colors.sort()
    
    # Get unique IP ratings
    ip_ratings = await db.products.distinct("ip_rating")
    ip_ratings = [ip for ip in ip_ratings if ip]  # Remove empty/None
    ip_ratings.sort()
    
    # Get wattage ranges from SKUs
    wattage_options = []
    lumen_options = []
    
    # Aggregate unique wattages and lumens from SKUs
    pipeline_wattage = [
        {"$unwind": "$skus"},
        {"$match": {"skus.wattage": {"$exists": True, "$ne": None, "$ne": ""}}},
        {"$group": {"_id": "$skus.wattage"}},
        {"$sort": {"_id": 1}}
    ]
    wattage_results = await db.products.aggregate(pipeline_wattage).to_list(None)
    wattage_options = [str(w["_id"]) for w in wattage_results if w["_id"]]
    
    pipeline_lumens = [
        {"$unwind": "$skus"},
        {"$match": {"skus.lumen_output": {"$exists": True, "$ne": None, "$ne": ""}}},
        {"$group": {"_id": "$skus.lumen_output"}},
        {"$sort": {"_id": 1}}
    ]
    lumen_results = await db.products.aggregate(pipeline_lumens).to_list(None)
    lumen_options = [str(l["_id"]) for l in lumen_results if l["_id"]]
    
    return {
        "families": families,
        "cct_options": cct_options,
        "colors": colors,
        "ip_ratings": ip_ratings,
        "wattage_options": wattage_options,
        "lumen_options": lumen_options
    }


@api_router.get("/product-catalog")
async def get_product_catalog(
    request: Request,
    # Scope filters (define entry context)
    collection: Optional[str] = None,
    category: Optional[str] = None,
    mounting_type: Optional[str] = None,
    tronix_category_slug: Optional[str] = None,  # NEW for LUMI TRONIX
    flex_category_slug: Optional[str] = None,  # NEW for LUMI FLEX
    application: Optional[str] = None,
    
    # Quick specs (top bar filters with qs_ prefix)
    qs_category: Optional[str] = None,
    qs_watt_ranges: Optional[str] = None,  # pipe-separated: "5-10|20-30|50-100"
    qs_cct: Optional[str] = None,  # pipe-separated: "3000|4000|5000"
    qs_ip: Optional[str] = None,   # pipe-separated: "ip65|ip66"
    qs_dimming: Optional[str] = None,  # "dimmable" or "non-dimmable"
    
    # Advanced facets
    family: Optional[str] = None,  # comma-separated for multiple
    color: Optional[str] = None,   # comma-separated for multiple
    cri: Optional[str] = None,
    beam: Optional[str] = None,
    
    # Legacy/deprecated (keep for backwards compat)
    mounting: Optional[str] = None,
    cct: Optional[str] = None,
    ip_rating: Optional[str] = None,
    wattage: Optional[str] = None,
    lumen: Optional[str] = None,
    product_type: Optional[str] = None,
    
    # Behavior
    q: Optional[str] = None,  # search query
    sort: str = 'relevance',
    page: int = 1,
    per_page: int = 24,
    view: str = 'grid'
):
    """
    Unified product catalog endpoint
    Handles ALL entry points: collection, category, mounting, application, global
    Supports quick specs and advanced facets
    """
    query = {}
    
    # === SCOPE FILTERS (define context) ===
    if collection:
        query["collection_slug"] = collection
    
    if category:
        # Convert slug to category name and handle "and" vs "&"
        category_name = category.replace('-', ' ').upper()
        # Flexible matching for "AND" vs "&"
        cat_pattern = category_name.replace(' AND ', r'(\s+AND\s+|\s*&\s*)')
        query["category"] = {"$regex": f"^{cat_pattern}$", "$options": "i"}
    
    if mounting_type:
        # Special case: "accessories" is handled via is_accessory field, not mounting_type_slug
        if mounting_type != 'accessories':
            # Smart matching: "suspended" should match "suspended", "suspended-pendant", etc.
            # This provides better UX - when users filter for "suspended", show all suspended variants
            query["mounting_type_slug"] = {"$regex": f"^{mounting_type}", "$options": "i"}
    elif mounting:  # Legacy support
        if mounting != 'accessories':
            query["mounting_type_slug"] = {"$regex": f"^{mounting}", "$options": "i"}
    
    if tronix_category_slug:  # NEW for LUMI TRONIX filtering
        query["tronix_category_slug"] = tronix_category_slug
    
    if flex_category_slug:  # NEW for LUMI FLEX filtering
        query["flex_category_slug"] = flex_category_slug
    
    if application:
        # Application slugs is an array field, so we need to match if array contains the value
        query["application_slugs"] = {"$in": [application]}
    
    # === QUICK SPECS (top bar) ===
    if qs_category:
        # Quick spec category can override scope category
        # Normalize: replace hyphens with spaces, handle "and" vs "&"
        cat_name = qs_category.replace('-', ' ').upper()
        
        # Create flexible regex that matches both "AND" and "&"
        # Example: "timers-and-controllers" should match "TIMERS & CONTROLLERS" or "TIMERS AND CONTROLLERS"
        cat_pattern = cat_name.replace(' AND ', r'(\s+AND\s+|\s*&\s*)')
        
        query["category"] = {"$regex": f"^{cat_pattern}$", "$options": "i"}
    
    # Handle wattage ranges separately (will be applied in aggregation pipeline)
    wattage_ranges_to_filter = None
    if qs_watt_ranges:
        wattage_ranges_to_filter = qs_watt_ranges.split('|')
        # Remove the marker from query (it's not a real MongoDB field)
        if "_wattage_ranges" in query:
            del query["_wattage_ranges"]
    
    if qs_cct:
        # Pipe-separated CCTs: "3000|4000|5000"
        cct_values = qs_cct.split('|')
        query["cct_options"] = {"$in": cct_values}
    
    if qs_ip:
        # Pipe-separated IP ratings: "ip65|ip66"
        ip_values = qs_ip.split('|')
        query["ip_rating"] = {"$in": [v.upper() for v in ip_values]}
    
    if qs_dimming:
        # Filter by dimming capability (inferred from name/description)
        if qs_dimming.lower() == 'dimmable':
            query["$or"] = query.get("$or", []) + [
                {"name": {"$regex": "dimm|dali|0-10v|pwm|triac", "$options": "i"}},
                {"description": {"$regex": "dimm|dali|0-10v|pwm|triac", "$options": "i"}}
            ]
        elif qs_dimming.lower() == 'non-dimmable':
            # Exclude products with dimming keywords
            if "$and" not in query:
                query["$and"] = []
            query["$and"].append({
                "name": {"$not": {"$regex": "dimm|dali|0-10v|pwm|triac", "$options": "i"}},
                "description": {"$not": {"$regex": "dimm|dali|0-10v|pwm|triac", "$options": "i"}}
            })
    
    # === ADVANCED FACETS ===
    if family:
        # Support BOTH product_families lookup AND direct family field matching
        family_slugs = [f.strip() for f in family.split(',')]
        
        # Try to look up family records first
        family_records = await db.product_families.find(
            {"slug": {"$in": family_slugs}}
        ).to_list(100)
        
        # Collect product IDs from family records
        family_product_ids = []
        for fam_rec in family_records:
            family_product_ids.extend(fam_rec.get('product_ids', []))
        
        # Build a compound condition: match by family _id OR by direct family field
        family_conditions = []
        
        if family_product_ids:
            # Match by product_families relationship
            family_conditions.append({"_id": {"$in": family_product_ids}})
        
        # Also match by direct family field (case-insensitive, for both slug and name formats)
        for fam_slug in family_slugs:
            family_conditions.append({"family": {"$regex": f"^{fam_slug}$", "$options": "i"}})
        
        if family_conditions:
            if len(family_conditions) == 1:
                query.update(family_conditions[0])
            else:
                query["$or"] = family_conditions
    
    if color:
        # Comma-separated colors
        colors = [c.strip() for c in color.split(',')]
        query["colors"] = {"$in": colors}
    
    if cri:
        query["cri"] = cri
    
    if beam:
        query["beam_angle"] = beam
    
    # === LEGACY FILTERS (backwards compatibility) ===
    if cct:
        query["cct_options"] = cct
    
    if ip_rating:
        query["ip_rating"] = ip_rating
    
    if wattage:
        query["skus.wattage"] = int(wattage)
    
    if lumen:
        query["skus.lumen_output"] = int(lumen)
    
    if product_type:
        query["product_type"] = product_type
    
    # === SEARCH ===
    if q:
        search_or = [
            {"name": {"$regex": q, "$options": "i"}},
            {"sku": {"$regex": q, "$options": "i"}},
            {"family": {"$regex": q, "$options": "i"}},
            {"description": {"$regex": q, "$options": "i"}},
        ]
        if "$or" in query:
            # Merge with existing $or (wrap in $and)
            query["$and"] = query.get("$and", []) + [{"$or": search_or}]
        else:
            query["$or"] = search_or
    
    
    # CRITICAL: Show only PARENT products (not variants)
    if "variant_of" not in query:
        query["$and"] = query.get("$and", []) + [
            {"$or": [
                {"variant_of": {"$exists": False}},
                {"variant_of": None}
            ]}
        ]
    
    # Exclude accessories from main catalog UNLESS specifically filtered for
    # Accessories should only show in related products or when explicitly requested
    # EXCEPTION: LUMI-TRONIX and LUMI-SYS are electronics collections where drivers/controllers are PRIMARY products
    is_accessory_filter = (
        (mounting_type and mounting_type == 'accessories') or
        (category and 'accessor' in category.lower()) or
        (qs_category and 'accessor' in qs_category.lower())
    )
    
    # Special case: For electronics collections, always show accessories (they're the main products)
    # LUMI-FLEX: Show ALL products - no merged filter (collection not fully processed yet)
    # LUMI-PRO: Professional collection - accessories and profiles are important products
    electronics_collections = ['lumi-tronix', 'lumi-sys', 'lumi-flex', 'lumi-pro']
    accessory_product_collections = []
    merged_enhanced_collections = ['lumi-arc', 'lumi-indoor', 'lumi-outdoor', 'lumi-pro', 'lumi-deco', 'lumi-brick']  # lumi-flex removed until fully processed
    
    is_electronics_collection = collection in electronics_collections
    is_accessory_product_collection = collection in accessory_product_collections
    is_merged_collection = collection in merged_enhanced_collections
    
    if not is_accessory_filter and not is_electronics_collection and not is_accessory_product_collection:
        # Exclude products that are accessories
        if "$and" not in query:
            query["$and"] = []
        query["$and"].append({
            "$or": [
                {"is_accessory": {"$exists": False}},
                {"is_accessory": False},
                {"is_accessory": None}
            ]
        })
        # Also exclude by category name patterns
        query["$and"].append({
            "category": {"$not": {"$regex": "accessor|component|connector|fastener|end.cap|diffuser|profile", "$options": "i"}}
        })
    elif is_accessory_filter:
        # If explicitly filtering for accessories, show ONLY accessories
        query["is_accessory"] = True
    # else: is_electronics_collection or is_accessory_product_collection = True, so show ALL products
    
    # CRITICAL: For merged/enhanced collections, exclude SKU-level variants
    # These collections have base products (merged_flat_products=True) with configurators
    # and SKU variants (merged_flat_products=None or False) that should be hidden
    if is_merged_collection:
        if "$and" not in query:
            query["$and"] = []
        # Only show products where merged_flat_products is explicitly True
        # This excludes: None (SKU variants) and False (failed merges)
        query["$and"].append({
            "merged_flat_products": True
        })
    
    # Pagination
    skip = (page - 1) * per_page
    
    # DEBUG: Log the actual query with unique marker
    import json as json_lib
    logger.info(f"[V2-NEW-CODE] Product catalog query: {json_lib.dumps(query)}")
    
    # Count - If wattage filtering is required, we need to use aggregation count
    logger.info(f"[V2-DEBUG] About to count with query type: {type(query)}")
    logger.info(f"[V2-DEBUG] Query keys: {list(query.keys())}")
    
    if wattage_ranges_to_filter:
        # Build a count pipeline with wattage filtering
        count_pipeline = [
            {"$match": query},
            {"$addFields": {
                "numeric_wattage": {
                    "$let": {
                        "vars": {
                            "powerStr": {"$ifNull": ["$power", "0"]},
                        },
                        "in": {
                            "$convert": {
                                "input": {
                                    "$trim": {
                                        "input": {
                                            "$replaceAll": {
                                                "input": {
                                                    "$replaceAll": {
                                                        "input": "$$powerStr",
                                                        "find": "W",
                                                        "replacement": ""
                                                    }
                                                },
                                                "find": "/m",
                                                "replacement": ""
                                            }
                                        }
                                    }
                                },
                                "to": "double",
                                "onError": 0,
                                "onNull": 0
                            }
                        }
                    }
                }
            }},
        ]
        
        # Apply wattage range filtering
        range_conditions = []
        for range_str in wattage_ranges_to_filter:
            range_str = range_str.strip()
            
            if range_str.startswith('Under '):
                try:
                    max_val = float(range_str.replace('Under ', '').replace('W', '').strip())
                    range_conditions.append({
                        "$and": [
                            {"$gte": ["$numeric_wattage", 0]},
                            {"$lt": ["$numeric_wattage", max_val]}
                        ]
                    })
                except:
                    pass
            elif range_str.endswith('W+') or range_str.endswith('+'):
                try:
                    min_val = float(range_str.replace('W+', '').replace('+', '').strip())
                    range_conditions.append({"$gte": ["$numeric_wattage", min_val]})
                except:
                    pass
            elif '-' in range_str:
                try:
                    parts = range_str.replace('W', '').split('-')
                    min_val = float(parts[0].strip())
                    max_val = float(parts[1].strip())
                    range_conditions.append({
                        "$and": [
                            {"$gte": ["$numeric_wattage", min_val]},
                            {"$lt": ["$numeric_wattage", max_val]}
                        ]
                    })
                except:
                    pass
        
        if range_conditions:
            count_pipeline.append({
                "$match": {
                    "$expr": {"$or": range_conditions}
                }
            })
        
        count_pipeline.append({"$count": "total"})
        count_result = await db.products.aggregate(count_pipeline).to_list(1)
        total = count_result[0]["total"] if count_result else 0
    else:
        total = await db.products.count_documents(query)
    
    logger.info(f"[V2-NEW-CODE] Product catalog count: {total}")
    
    # Use aggregation pipeline for proper image quality scoring and sorting BEFORE pagination
    # This ensures image quality sort works across entire dataset, not just per page
    
    # Build aggregation pipeline
    pipeline = [
        {"$match": query},
        
        # Add computed numeric wattage field for filtering (if wattage ranges provided)
        {"$addFields": {
            "numeric_wattage": {
                "$let": {
                    "vars": {
                        "powerStr": {"$ifNull": ["$power", "0"]},
                    },
                    "in": {
                        "$convert": {
                            "input": {
                                "$trim": {
                                    "input": {
                                        "$replaceAll": {
                                            "input": {
                                                "$replaceAll": {
                                                    "input": "$$powerStr",
                                                    "find": "W",
                                                    "replacement": ""
                                                }
                                            },
                                            "find": "/m",
                                            "replacement": ""
                                        }
                                    }
                                }
                            },
                            "to": "double",
                            "onError": 0,
                            "onNull": 0
                        }
                    }
                }
            }
        }},
    ]
    
    # Apply wattage range filtering if provided
    if wattage_ranges_to_filter:
        range_conditions = []
        for range_str in wattage_ranges_to_filter:
            range_str = range_str.strip()
            
            # Parse different range formats
            if range_str.startswith('Under '):
                # "Under 5W" -> 0 to 5
                try:
                    max_val = float(range_str.replace('Under ', '').replace('W', '').strip())
                    range_conditions.append({
                        "$and": [
                            {"$gte": ["$numeric_wattage", 0]},
                            {"$lt": ["$numeric_wattage", max_val]}
                        ]
                    })
                except:
                    pass
            elif range_str.endswith('W+') or range_str.endswith('+'):
                # "100W+" -> 100 and above
                try:
                    min_val = float(range_str.replace('W+', '').replace('+', '').strip())
                    range_conditions.append({"$gte": ["$numeric_wattage", min_val]})
                except:
                    pass
            elif '-' in range_str:
                # "5-10W" or "5-10" -> 5 to 10
                try:
                    parts = range_str.replace('W', '').split('-')
                    min_val = float(parts[0].strip())
                    max_val = float(parts[1].strip())
                    range_conditions.append({
                        "$and": [
                            {"$gte": ["$numeric_wattage", min_val]},
                            {"$lt": ["$numeric_wattage", max_val]}
                        ]
                    })
                except:
                    pass
        
        # Apply the wattage filter
        if range_conditions:
            pipeline.append({
                "$match": {
                    "$expr": {"$or": range_conditions}
                }
            })
    
    # Add processed image URL as priority (if exists)
    pipeline.append({
        "$addFields": {
            "display_image": {
                "$cond": {
                    "if": {"$ne": [{"$ifNull": ["$processed_image", None]}, None]},
                    "then": "$processed_image",
                    "else": {"$arrayElemAt": [{"$ifNull": ["$images", []]}, 0]}
                }
            }
        }
    })
    
    # Add image quality score as a computed field
    pipeline.append(
        {"$addFields": {
            "image_quality_score": {
                "$switch": {
                    "branches": [
                        # Placeholder image = score 1 (lowest)
                        {
                            "case": {
                                "$regexMatch": {
                                    "input": {"$arrayElemAt": [{"$ifNull": ["$images", [""]]}, 0]},
                                    "regex": "placeholder",
                                    "options": "i"
                                }
                            },
                            "then": 1
                        },
                        # No images or empty array = score 1
                        {
                            "case": {"$or": [
                                {"$eq": [{"$ifNull": ["$images", []]}, []]},
                                {"$eq": [{"$size": {"$ifNull": ["$images", []]}}, 0]}
                            ]},
                            "then": 1
                        },
                        # 3+ images = score 5 (best quality - multiple angles)
                        {
                            "case": {"$gte": [{"$size": {"$ifNull": ["$images", []]}}, 3]},
                            "then": 5
                        },
                        # 2 images = score 4
                        {
                            "case": {"$eq": [{"$size": {"$ifNull": ["$images", []]}}, 2]},
                            "then": 4
                        }
                    ],
                    # 1 image = score 2-3 (check if thumbnail)
                    "default": {
                        "$cond": [
                            {"$regexMatch": {
                                "input": {"$arrayElemAt": [{"$ifNull": ["$images", [""]]}, 0]},
                                "regex": "thumb|small|_s\\.jpg",
                                "options": "i"
                            }},
                            2,  # Small/thumbnail image
                            3   # Regular single image (good)
                        ]
                    }
                }
            }
        }}
    )
    
    # Add collection priority score (lumi-indoor and lumi-outdoor are best products)
    pipeline.append({
        "$addFields": {
            "collection_priority": {
                "$switch": {
                    "branches": [
                        {"case": {"$eq": ["$collection_slug", "lumi-indoor"]}, "then": 3},
                        {"case": {"$eq": ["$collection_slug", "lumi-outdoor"]}, "then": 2},
                    ],
                    "default": 1
                }
            }
        }
    })
    
    # Add outdoor type priority (for lumi-outdoor collection)
    # TRUE outdoor fixtures (bollards, wall, floods) rank higher than ceiling spots
    pipeline.append({
        "$addFields": {
            "outdoor_type_priority": {
                "$cond": {
                    "if": {"$eq": ["$collection_slug", "lumi-outdoor"]},
                    "then": {
                        "$switch": {
                            "branches": [
                                # Primary outdoor fixtures (highest priority)
                                {"case": {"$regexMatch": {"input": {"$ifNull": ["$mounting_type_slug", ""]}, "regex": "wall-mounted|bollard|spike|pole|inground|underwater|floor-recessed|floor-surface|bracket", "options": "i"}}, "then": 3},
                                # Ceiling/track/recessed (lower priority - these are indoor-style fixtures with outdoor IP)
                                {"case": {"$regexMatch": {"input": {"$ifNull": ["$mounting_type_slug", ""]}, "regex": "ceiling|track|recessed|suspended|pendant", "options": "i"}}, "then": 1},
                            ],
                            "default": 2  # Other/unknown mounting types
                        }
                    },
                    "else": 2  # Not lumi-outdoor, neutral priority
                }
            }
        }
    })
    
    # Add flex product priority (for lumi-flex collection)
    # LED strips and flex products rank higher than accessories/connectors/profiles
    pipeline.append({
        "$addFields": {
            "flex_product_priority": {
                "$cond": {
                    "if": {"$eq": ["$collection_slug", "lumi-flex"]},
                    "then": {
                        "$switch": {
                            "branches": [
                                # Main LED flex products (highest priority)
                                {"case": {"$regexMatch": {"input": {"$ifNull": ["$category", ""]}, "regex": "^(STRIP LIGHT|LED STRIP|FLEX LIGHT|NEON FLEX|COB STRIP|SMD STRIP)$", "options": "i"}}, "then": 3},
                                # Accessories and components (lower priority)
                                {"case": {"$regexMatch": {"input": {"$ifNull": ["$category", ""]}, "regex": "accessor|connector|profile|component|end.cap|driver|power.supply", "options": "i"}}, "then": 1},
                            ],
                            "default": 2  # Other products
                        }
                    },
                    "else": 2  # Not lumi-flex, neutral priority
                }
            }
        }
    })
    
    # Sort by:
    # 1. Collection priority (lumi-indoor and lumi-outdoor first)
    # 2. Outdoor type priority (for outdoor collection: bollards/walls first, ceiling spots last)
    # 3. Flex product priority (for flex collection: LED strips first, accessories last)
    # 4. Image quality (best images first)
    # 5. User's sort choice (name, newest, relevance)
    pipeline.append(
        {"$sort": {
            "collection_priority": -1,  # Best collections first
            "outdoor_type_priority": -1,  # TRUE outdoor fixtures first (within outdoor collection)
            "flex_product_priority": -1,  # LED strips first (within flex collection)
            "image_quality_score": -1,  # Best images first
            **({
                "name": 1 if sort == "name" else -1,
            } if sort == "name" else {
                "created_at": -1 if sort == "newest" else 1,
            } if sort == "newest" else {
                "name": 1  # Default secondary sort for relevance
            })
        }}
    )
    
    # Pagination
    pipeline.extend([
        {"$skip": skip},
        {"$limit": per_page},
        
        # Remove computed fields from output
        {"$project": {"image_quality_score": 0, "collection_priority": 0, "outdoor_type_priority": 0, "flex_product_priority": 0, "numeric_wattage": 0, "_id": 0}}
    ])
    
    # Execute aggregation
    products = await db.products.aggregate(pipeline).to_list(per_page)
    
    logger.info(f"Product catalog aggregation returned: {len(products)} products")
    
    # Serialize
    serialized = serialize_doc(products)
    
    return {
        "products": serialized,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page,
    }


@api_router.get("/product-catalog/{product_id}")
async def get_product_detail(product_id: str):
    """Get detailed product information by product_id, slug, base_code, SKU, or name (case-insensitive)"""
    # Try to find by product_id first, then by slug, then by base_code, then by SKU, then by name (case-insensitive)
    product = await db.products.find_one({"product_id": product_id})
    if not product:
        product = await db.products.find_one({"slug": product_id})
    if not product:
        # Case-insensitive search for base_code
        product = await db.products.find_one({"base_code": {"$regex": f"^{product_id}$", "$options": "i"}})
    if not product:
        # Case-insensitive search for SKU
        product = await db.products.find_one({"sku": {"$regex": f"^{product_id}$", "$options": "i"}})
    if not product:
        # Case-insensitive search for name (exact match)
        product = await db.products.find_one({"name": {"$regex": f"^{product_id}$", "$options": "i"}})
    
    if not product:
        raise HTTPException(404, "Product not found")
    
    # REDIRECT: If this is a converted flat product, redirect to its parent
    original_product_id_for_images = product.get("_id")  # Save original _id for image lookup
    
    if product.get("converted_to_parent") and product.get("parent_base_code"):
        # Find the parent product
        parent = await db.products.find_one({
            "base_code": product["parent_base_code"],
            "skus": {"$exists": True}
        })
        
        if parent:
            # Return the parent product instead but preserve original _id for image lookup
            product = parent
            logger.info(f"Redirected to parent product: {parent.get('base_code')}")
    
    # Ensure _id is present for image lookup
    if '_id' not in product and original_product_id_for_images:
        product['_id'] = original_product_id_for_images
    
    # DEBUG: Log images
    logger.info(f"Product {product.get('family')}: {len(product.get('images', []))} images")
    logger.info(f"First image: {product.get('images', [None])[0]}")
    
    # Get related products (prioritize same category, fall back to same collection or family)
    related_query = {}
    if product.get("category_slug"):
        related_query["category_slug"] = product["category_slug"]
    elif product.get("collection_slug"):
        related_query["collection_slug"] = product["collection_slug"]
    elif product.get("family"):
        related_query["family"] = product["family"]
    
    if related_query:
        related_query["product_id"] = {"$ne": product.get("product_id")}
        related = await db.products.find(
            related_query,
            {"_id": 0, "product_id": 1, "name": 1, "images": 1, "price": 1, "family": 1}
        ).limit(6).to_list(6)
    else:
        related = []
    
    product["related_products"] = serialize_doc(related)
    
    # Ensure application_images are included (fetch separately if needed)
    if 'application_images' not in product or not product.get('application_images'):
        # Fetch by the ORIGINAL document _id we saved
        if original_product_id_for_images:
            logger.warning("Fetching application_images separately using original _id")
            img_doc = await db.products.find_one(
                {"_id": original_product_id_for_images},
                {"application_images": 1}
            )
            if img_doc and 'application_images' in img_doc:
                product['application_images'] = img_doc['application_images']
                logger.info(f"✅ Added {len(product['application_images'])} application images to response")
    
    return serialize_doc(product)


@api_router.post("/products/{product_id}/generate-application-images")
async def generate_product_application_images_endpoint(product_id: str, num_images: int = 2):
    """
    Generate AI-powered application context images for a product using Gemini Nano Banana.
    Creates realistic images showing the product in high-end hospitality and luxury residential settings.
    
    Args:
        product_id: Product ID or UUID
        num_images: Number of images to generate (default 2, max 4)
    
    Returns:
        List of generated image URLs and contexts
    """
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    import base64
    
    # Limit to max 4 images per request
    num_images = min(num_images, 4)
    
    # Get product details
    product = await db.products.find_one({"$or": [{"_id": product_id}, {"product_id": product_id}]})
    
    if not product:
        raise HTTPException(404, "Product not found")
    
    actual_product_id = product['_id']
    category = product.get('category', '').lower()
    family = product.get('family_name', '').upper()
    
    # Get Google API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise HTTPException(500, "Image generation service not configured")
    
    # Define scenarios based on product category
    scenarios = []
    
    if 'inground' in category or 'ground' in category:
        scenarios = [
            {
                "prompt": f"Ultra-luxury Dubai hotel entrance at dusk with modern architecture. Premium {family} inground LED lights illuminating a polished marble pathway with warm amber glow. Sleek contemporary design with glass facade, palm trees, and sophisticated outdoor lighting. The inground lights create dramatic uplighting effects along the walkway. Photorealistic architectural photography, 8K quality, professional lighting design showcase.",
                "filename": "application_hospitality_entrance.jpg",
                "context": "High-End Hospitality - Hotel Entrance"
            },
            {
                "prompt": f"Exclusive Dubai luxury villa outdoor terrace overlooking illuminated infinity pool at twilight. {family} inground LED lights embedded in travertine decking, creating ambient pathway lighting with sophisticated warm white glow. Modern Arabian architecture with floor-to-ceiling glass, designer outdoor furniture, and lush landscaping. The inground fixtures provide elegant wayfinding and safety lighting. Ultra-realistic architectural photography, magazine quality, professional outdoor lighting installation.",
                "filename": "application_residential_villa.jpg",
                "context": "Luxury Residence - Villa Terrace"
            }
        ]
    elif 'pendant' in category or 'suspended' in category:
        scenarios = [
            {"prompt": f"Ultra-luxury Dubai hotel lobby with {family} pendant lights creating dramatic focal point with warm ambient glow.", "filename": "application_hospitality_lobby.jpg", "context": "High-End Hospitality - Hotel Lobby"},
            {"prompt": f"Exclusive Dubai penthouse dining room with {family} pendant lights illuminating designer dining table.", "filename": "application_residential_dining.jpg", "context": "Luxury Residence - Dining Room"}
        ]
    else:
        scenarios = [
            {"prompt": f"Ultra-luxury Dubai hotel interior with {family} architectural lighting fixtures creating sophisticated ambient illumination.", "filename": "application_hospitality_general.jpg", "context": "High-End Hospitality"},
            {"prompt": f"Exclusive Dubai luxury residence with {family} lighting fixtures providing elegant ambient lighting.", "filename": "application_residential_general.jpg", "context": "Luxury Residence"}
        ]
    
    generated_images = []
    
    # Generate images
    for i, scenario in enumerate(scenarios[:num_images]):
        try:
            # Create chat instance
            chat = LlmChat(
                api_key=api_key,
                session_id=f"product-image-gen-{actual_product_id}-{i}",
                system_message="You are an expert architectural photographer specializing in luxury interior and exterior photography."
            )
            
            # Configure for image generation
            chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(modalities=["image", "text"])
            
            # Generate image
            msg = UserMessage(text=scenario['prompt'])
            text_response, images = await chat.send_message_multimodal_response(msg)
            
            if images and len(images) > 0:
                img_data = images[0]
                image_bytes = base64.b64decode(img_data['data'])
                
                # Save to frontend public directory
                output_dir = Path("/app/frontend/public/generated-applications")
                output_dir.mkdir(exist_ok=True)
                
                output_path = output_dir / f"{actual_product_id}_{scenario['filename']}"
                
                with open(output_path, "wb") as f:
                    f.write(image_bytes)
                
                generated_images.append({
                    "url": f"/generated-applications/{actual_product_id}_{scenario['filename']}",
                    "context": scenario['context'],
                    "alt": f"{product.get('name')} in {scenario['context']}"
                })
        except Exception as e:
            logger.error(f"Error generating image {i+1}: {str(e)}")
            # Continue with other images even if one fails
    
    # Update product record
    if generated_images:
        await db.products.update_one(
            {"_id": actual_product_id},
            {"$set": {"application_images": generated_images}}
        )
    
    return {
        "success": True,
        "product_id": str(actual_product_id),
        "images_generated": len(generated_images),
        "images": generated_images
    }



@api_router.get("/product-filters")
async def get_available_filters(
    collection: Optional[str] = None,
    category: Optional[str] = None,
    mounting_type: Optional[str] = None,
    application: Optional[str] = None,
    family: Optional[str] = None,  # Add family filter
):
    """
    Get available filter options for the product catalog
    Returns only filters relevant to the current result set (context-aware)
    """
    # Base query for filtering scope (parent products only)
    base_query = {
        "$or": [
            {"variant_of": {"$exists": False}},
            {"variant_of": None}
        ]
    }
    
    if collection:
        base_query["collection_slug"] = collection
    if category:
        category_name = category.replace('-', ' ').upper()
        base_query["category"] = {"$regex": f"^{category_name}$", "$options": "i"}
    if mounting_type:
        base_query["mounting_type_slug"] = mounting_type
    if application:
        base_query["application_slugs"] = {"$in": [application]}
    if family:
        # Support comma-separated families
        families_list = [f.strip() for f in family.split(',')]
        if len(families_list) == 1:
            base_query["family"] = families_list[0]
        else:
            base_query["family"] = {"$in": families_list}
    
    # MOUNTING TYPES with counts
    mounting_pipeline = [
        {"$match": base_query},
        {"$group": {
            "_id": "$mounting_type_slug",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}}
    ]
    mounting_result = await db.products.aggregate(mounting_pipeline).to_list(100)
    
    # Enrich with names from mounting_types collection
    mounting_types_with_counts = []
    for item in mounting_result:
        if item["_id"]:  # Skip null slugs
            mt_doc = await db.mounting_types.find_one({"slug": item["_id"]}, {"_id": 0})
            mounting_types_with_counts.append({
                "slug": item["_id"],
                "name": mt_doc.get("name", item["_id"]) if mt_doc else item["_id"],
                "product_count": item["count"]
            })
    
    # FAMILIES with counts
    family_pipeline = [
        {"$match": base_query},
        {"$group": {
            "_id": "$family",
            "count": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}}
    ]
    family_result = await db.products.aggregate(family_pipeline).to_list(500)
    families = [{"name": f["_id"], "count": f["count"]} for f in family_result if f["_id"]]
    
    # APPLICATIONS with counts (if not already filtered by application)
    applications_with_counts = []
    if not application:
        app_pipeline = [
            {"$match": base_query},
            {"$unwind": "$application_slugs"},
            {"$group": {
                "_id": "$application_slugs",
                "count": {"$sum": 1}
            }},
            {"$sort": {"count": -1}}
        ]
        app_result = await db.products.aggregate(app_pipeline).to_list(100)
        
        for item in app_result:
            if item["_id"]:
                app_doc = await db.applications.find_one({"slug": item["_id"]}, {"_id": 0})
                applications_with_counts.append({
                    "slug": item["_id"],
                    "name": app_doc.get("name", item["_id"]) if app_doc else item["_id"],
                    "product_count": item["count"]
                })
    
    # COLLECTIONS with counts - ALWAYS return all collections for easy switching
    collections_with_counts = []
    # Always query all collections (don't filter by current collection)
    all_collections_base = {
        "$or": [
            {"variant_of": {"$exists": False}},
            {"variant_of": None}
        ]
    }
    coll_pipeline = [
        {"$match": all_collections_base},
        {"$group": {
            "_id": "$collection_slug",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}}
    ]
    coll_result = await db.products.aggregate(coll_pipeline).to_list(100)
    
    for item in coll_result:
        if item["_id"]:
            coll_doc = await db.collections.find_one({"slug": item["_id"]}, {"_id": 0})
            collections_with_counts.append({
                "slug": item["_id"],
                "name": coll_doc.get("name", item["_id"]) if coll_doc else item["_id"],
                "product_count": item["count"]
            })
    
    # Get IP ratings
    ip_ratings = await db.products.distinct("ip_rating", base_query)
    ip_ratings = [ip for ip in ip_ratings if ip]
    
    # Get colors
    color_values = []
    try:
        color_pipeline = [
            {"$match": base_query},
            {"$unwind": "$colors"},
            {"$group": {"_id": "$colors"}},
            {"$sort": {"_id": 1}}
        ]
        color_result = await db.products.aggregate(color_pipeline).to_list(100)
        color_values = [c["_id"] for c in color_result if c["_id"]]
    except Exception:
        pass
    
    # Get CCT options
    cct_options = []
    try:
        cct_pipeline = [
            {"$match": base_query},
            {"$unwind": "$cct_options"},
            {"$group": {"_id": "$cct_options"}},
            {"$sort": {"_id": 1}}
        ]
        cct_result = await db.products.aggregate(cct_pipeline).to_list(100)
        cct_options = [c["_id"] for c in cct_result if c["_id"]]
    except Exception:
        pass
    
    # Get CATEGORIES with counts (for global catalog)
    categories_with_counts = []
    try:
        category_pipeline = [
            {"$match": base_query},
            {"$match": {"category": {"$nin": ["LIGHTING ACCESSORIES", "LIGHTING ACCESSORY", None]}}},
            {"$group": {"_id": "$category", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        category_result = await db.products.aggregate(category_pipeline).to_list(100)
        
        for cat in category_result:
            if cat["_id"]:
                categories_with_counts.append({
                    "slug": cat["_id"].lower().replace(' ', '-').replace('&', 'and'),
                    "name": cat["_id"],
                    "product_count": cat["count"]
                })
    except Exception:
        pass
    
    # Get WATTAGE options from SKUs and create logical ranges
    wattage_ranges = []
    try:
        wattage_pipeline = [
            {"$match": base_query},
            {"$unwind": "$skus"},
            {"$match": {"skus.wattage": {"$exists": True, "$ne": None, "$ne": ""}}},
            {"$group": {"_id": "$skus.wattage"}},
        ]
        wattage_results = await db.products.aggregate(wattage_pipeline).to_list(None)
        
        # Extract numeric wattage values
        wattage_values = []
        for w in wattage_results:
            if w["_id"]:
                try:
                    watt_str = str(w["_id"]).upper().replace('W', '').strip()
                    watt_float = float(watt_str)
                    wattage_values.append(watt_float)
                except:
                    pass
        
        # Create logical wattage ranges based on data distribution
        if wattage_values:
            wattage_values = sorted(set(wattage_values))
            max_watt = max(wattage_values)
            
            # Define ranges
            ranges = [
                {"label": "Under 5W", "min": 0, "max": 5},
                {"label": "5-10W", "min": 5, "max": 10},
                {"label": "10-20W", "min": 10, "max": 20},
                {"label": "20-30W", "min": 20, "max": 30},
                {"label": "30-50W", "min": 30, "max": 50},
                {"label": "50-100W", "min": 50, "max": 100},
            ]
            
            if max_watt > 100:
                ranges.append({"label": "100W+", "min": 100, "max": 9999})
            
            wattage_ranges = ranges
    except Exception as e:
        logger.error(f"Error fetching wattage ranges: {e}")
        pass
    
    return {
        "families": families,
        "mounting_types": mounting_types_with_counts,
        "applications": applications_with_counts,
        "collections": collections_with_counts,
        "categories": categories_with_counts,
        "wattage_ranges": wattage_ranges,
        "ip_ratings": sorted(ip_ratings),
        "colors": sorted(color_values),
        "cct_options": sorted(cct_options)
    }



# ============= COMPATIBLE ACCESSORIES =============

@api_router.get("/products/{product_id}/accessories")
async def get_product_accessories(product_id: str, limit: int = 30):
    """
    Get compatible accessories for a product
    Returns accessories with compatibility scores and match types
    """
    try:
        # Get the main product
        product = await db.products.find_one({"product_id": product_id})
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # If this is an accessory itself, get products it's compatible with
        if product.get('is_accessory'):
            compatible_with = product.get('compatible_with', [])
            
            # Fetch full product details for each compatible product
            accessories = []
            for compat in compatible_with[:limit]:
                prod = await db.products.find_one({"product_id": compat['product_id']})
                if prod:
                    accessories.append({
                        'product_id': prod['product_id'],
                        'product_name': prod['name'],
                        'product_category': prod.get('category_slug'),
                        'accessory_type': prod.get('accessory_type'),
                        'image': prod.get('primary_image'),
                        'compatibility_score': compat.get('compatibility_score'),
                        'match_type': compat.get('match_type'),
                        'reasons': compat.get('reasons', [])
                    })
            
            return {
                'product_id': product_id,
                'is_accessory': True,
                'accessories': accessories[:limit]
            }
        
        # For main products, find accessories compatible with this product
        # Query accessories that have this product in their compatible_with array
        accessories_cursor = db.products.find({
            'is_accessory': True,
            'compatible_with.product_id': product_id
        })
        
        accessories = []
        async for accessory in accessories_cursor:
            # Find this product's compatibility entry in the accessory
            compat_entry = next(
                (c for c in accessory.get('compatible_with', []) if c['product_id'] == product_id),
                None
            )
            
            if compat_entry:
                accessories.append({
                    'product_id': accessory['product_id'],
                    'product_name': accessory['name'],
                    'product_category': accessory.get('category_slug'),
                    'accessory_type': accessory.get('accessory_type'),
                    'image': accessory.get('primary_image'),
                    'compatibility_score': compat_entry.get('compatibility_score'),
                    'match_type': compat_entry.get('match_type'),
                    'reasons': compat_entry.get('reasons', [])
                })
        
        # Sort by compatibility score
        accessories.sort(key=lambda x: x.get('compatibility_score', 0), reverse=True)
        
        return {
            'product_id': product_id,
            'is_accessory': False,
            'accessories': accessories[:limit]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error fetching accessories: {e}")


# ============= ACCESSORY ANALYTICS =============

@api_router.post("/analytics/accessory-event")
async def track_accessory_analytics(event: AccessoryAnalyticsEvent):
    """
    Track an accessory-related analytics event
    """
    try:
        await track_accessory_event(db, event)
        return {"status": "success", "event_type": event.event_type}
    except Exception as e:
        logging.error(f"Error tracking analytics event: {e}")
        raise HTTPException(status_code=500, detail="Failed to track event")

@api_router.get("/analytics/accessories/metrics")
async def get_analytics_metrics(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    product_id: Optional[str] = None
):
    """
    Get accessory feature metrics
    Query params: start_date, end_date (ISO format), product_id
    """
    try:
        from datetime import datetime
        
        start = datetime.fromisoformat(start_date) if start_date else None
        end = datetime.fromisoformat(end_date) if end_date else None
        
        metrics = await get_accessory_metrics(db, start, end, product_id)
        return metrics
    except Exception as e:
        logging.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail="Failed to get metrics")

@api_router.get("/analytics/accessories/top")
async def get_top_accessories_endpoint(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 10
):
    """
    Get most clicked accessories
    """
    try:
        from datetime import datetime
        
        start = datetime.fromisoformat(start_date) if start_date else None
        end = datetime.fromisoformat(end_date) if end_date else None
        
        top = await get_top_accessories(db, start, end, limit)
        return {"top_accessories": top}
    except Exception as e:
        logging.error(f"Error getting top accessories: {e}")
        raise HTTPException(status_code=500, detail="Failed to get top accessories")

@api_router.get("/analytics/accessories/product/{product_id}")
async def get_product_analytics(product_id: str):
    """
    Get accessory performance for specific product
    """
    try:
        performance = await get_product_accessory_performance(db, product_id)
        return performance
    except Exception as e:
        logging.error(f"Error getting product analytics: {e}")
        raise HTTPException(status_code=500, detail="Failed to get product analytics")

@api_router.get("/analytics/accessories/dashboard")
async def get_analytics_dashboard():
    """
    Get real-time analytics dashboard
    """
    try:
        dashboard = await get_realtime_dashboard(db)
        return dashboard
    except Exception as e:
        logging.error(f"Error getting dashboard: {e}")
        raise HTTPException(status_code=500, detail="Failed to get dashboard")

@api_router.get("/analytics/accessories/attach-rate")
async def get_attach_rate(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """
    Get accessory attach rate / engagement rate
    """
    try:
        from datetime import datetime
        
        start = datetime.fromisoformat(start_date) if start_date else None
        end = datetime.fromisoformat(end_date) if end_date else None
        
        rate = await calculate_accessory_attach_rate(db, start, end)
        return rate
    except Exception as e:
        logging.error(f"Error calculating attach rate: {e}")
        raise HTTPException(status_code=500, detail="Failed to calculate attach rate")


        raise HTTPException(status_code=500, detail=f"Failed to fetch accessories: {str(e)}")


# ============= DATASHEET GENERATION =============

class DatasheetRequest(BaseModel):
    order_code: str
    configuration: dict


@api_router.get("/products/{product_id}/general-datasheet")
async def generate_general_product_datasheet(product_id: str):
    """Generate GENERAL product feature PDF showing all available SKU configurations with visual indicators"""
    try:
        from io import BytesIO
        from reportlab.lib.styles import getSampleStyleSheet
        
        styles = getSampleStyleSheet()
        
        # Get product - support product_id, slug, or base_code (case-insensitive)
        product = await db.products.find_one({"product_id": product_id})
        if not product:
            product = await db.products.find_one({"slug": product_id})
        if not product:
            # Case-insensitive search for base_code
            product = await db.products.find_one({"base_code": {"$regex": f"^{product_id}$", "$options": "i"}})
        
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Create PDF
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=0.4*inch,
            leftMargin=0.4*inch,
            topMargin=0.3*inch,
            bottomMargin=0.5*inch
        )
        
        elements = []
        dark_grey = rl_colors.HexColor('#3A3A3A')
        light_grey = rl_colors.HexColor('#F8F8F8')
        border_grey = rl_colors.HexColor('#DDDDDD')
        
        # Header: LUMIBRIGHT Logo
        logo_style = ParagraphStyle(
            'Logo',
            alignment=TA_LEFT,
            spaceAfter=0,
            leftIndent=0,
            leading=22
        )
        elements.append(Paragraph(
            '<font name="Helvetica" size="22" color="#0A0A0A">LUMI</font><font name="Helvetica-Bold" size="22" color="#0A0A0A">BRIGHT</font>',
            logo_style
        ))
        elements.append(Spacer(1, 0.05*inch))
        elements.append(Paragraph(
            '<font name="Helvetica" size="8" color="#666666">ARCHITECTURAL LIGHTING SOLUTIONS</font>',
            ParagraphStyle('Tagline', alignment=TA_LEFT, spaceAfter=0)
        ))
        elements.append(Spacer(1, 0.15*inch))
        
        # Separator
        line = Table([['']], colWidths=[7.2*inch])
        line.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), 0.5, border_grey)]))
        elements.append(line)
        elements.append(Spacer(1, 0.15*inch))
        
        # Title + Product Image side by side
        title_style = ParagraphStyle(
            'Title',
            fontSize=16,
            textColor=dark_grey,
            spaceAfter=4,
            fontName='Helvetica-Bold'
        )
        
        # Try to load product image for general datasheet
        gen_img = None
        try:
            image_url = product.get('primary_image') or (product.get('images', []) or [''])[0]
            if image_url:
                if image_url.startswith('/'):
                    img_path = f"/app/frontend/public{image_url}"
                    if os.path.exists(img_path):
                        gen_img = RLImage(img_path, width=1.8*inch, height=1.8*inch)
                elif image_url.startswith('http'):
                    import requests as req_lib
                    resp = req_lib.get(image_url, timeout=5)
                    if resp.status_code == 200:
                        gen_img = RLImage(BytesIO(resp.content), width=1.8*inch, height=1.8*inch)
        except Exception as e:
            logger.warning(f"Could not load product image for general datasheet: {e}")
        
        title_content = []
        title_content.append(Paragraph(f"<b>{product.get('name', 'Product')}</b>", title_style))
        sku_count = product.get('sku_count', 0) or len(product.get('skus', []) or product.get('available_skus', []))
        title_content.append(Paragraph(f"<font size=9>Complete Product Line Overview - {sku_count} Available Configurations</font>", styles['Normal']))
        
        if gen_img:
            header_table_gen = Table([[title_content, gen_img]], colWidths=[5*inch, 2.2*inch])
            header_table_gen.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ]))
            elements.append(header_table_gen)
        else:
            for item in title_content:
                elements.append(item)
        elements.append(Spacer(1, 0.15*inch))
        
        # Description
        if product.get('description'):
            elements.append(Paragraph(product['description'], styles['Normal']))
            elements.append(Spacer(1, 0.15*inch))
        
        # Order Code Explanation Box - Dynamic based on product data
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="10">ORDER CODE STRUCTURE</font>',
            ParagraphStyle('SectionTitle', spaceAfter=6)
        ))
        
        # Build dynamic code structure from actual SKU format
        sample_sku = None
        skus_list = product.get('skus', [])
        if skus_list:
            sample_sku = skus_list[0] if isinstance(skus_list[0], dict) else {'sku_code': str(skus_list[0])}
        
        base = product.get('base_code', 'LXXXXX')
        code_parts = (sample_sku.get('sku_code', '') if sample_sku else '').split('.')
        
        if len(code_parts) >= 4:
            code_explain_data = [
                ['BASE', 'CCT CODE', 'CRI', 'FINISH'],
                [base, 'e.g. 930/940/927', 'e.g. 01/03', 'W/BK']
            ]
            col_w = [1.8*inch, 1.8*inch, 1.8*inch, 1.8*inch]
        elif len(code_parts) >= 5:
            code_explain_data = [
                ['BASE', 'TYPE', 'CCT', 'FINISH', 'LENGTH'],
                [base, 'W/RGB/RGBW/TW', '830/840/000*', 'SSS/WWH/WBK', '050/100/150']
            ]
            col_w = [1.2*inch, 1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch]
        else:
            code_explain_data = [
                ['BASE CODE'],
                [base]
            ]
            col_w = [7.2*inch]
        
        code_table = Table(code_explain_data, colWidths=col_w)
        code_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 7),
            ('FONTSIZE', (0, 1), (-1, 1), 8),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(code_table)
        elements.append(Spacer(1, 0.15*inch))
        
        # Enriched Technical Specifications Section
        enriched_specs = []
        if product.get('power'):
            enriched_specs.append(('Power', product['power']))
        if product.get('lumen_output'):
            enriched_specs.append(('Lumen Output', product['lumen_output']))
        if product.get('input_voltage'):
            enriched_specs.append(('Input', product['input_voltage']))
        if product.get('ip_rating'):
            enriched_specs.append(('IP Rating', product['ip_rating']))
        if product.get('cct_options'):
            enriched_specs.append(('CCT Options', ' / '.join(product['cct_options'])))
        if product.get('cri_values'):
            enriched_specs.append(('CRI', ' / '.join(product['cri_values'])))
        if product.get('ugr_rating'):
            enriched_specs.append(('UGR', product['ugr_rating']))
        if product.get('optics'):
            enriched_specs.append(('Optics', product['optics']))
        if product.get('cutout_size'):
            enriched_specs.append(('Cutout Size', product['cutout_size']))
        if product.get('body_dimensions'):
            enriched_specs.append(('Body Dimensions', product['body_dimensions']))
        if product.get('colors'):
            enriched_specs.append(('Finishes', ', '.join(product['colors'])))
        if product.get('dimming_options'):
            enriched_specs.append(('Dimming', ', '.join(product['dimming_options'])))
        if product.get('mounting_type'):
            enriched_specs.append(('Mounting', product['mounting_type']))
        if product.get('lamp_type'):
            enriched_specs.append(('Lamp Type', product['lamp_type']))
        if product.get('material'):
            enriched_specs.append(('Material', product['material']))
        if product.get('diffuser'):
            enriched_specs.append(('Diffuser', product['diffuser']))
        if product.get('light_source'):
            enriched_specs.append(('Light Source', product['light_source']))
        
        if enriched_specs:
            elements.append(Paragraph(
                '<font name="Helvetica-Bold" size="11">TECHNICAL SPECIFICATIONS</font>',
                ParagraphStyle('SectionTitle', spaceAfter=8)
            ))
            
            spec_data = [['PARAMETER', 'VALUE']]
            for label, value in enriched_specs:
                spec_data.append([label, value])
            
            spec_table = Table(spec_data, colWidths=[2.5*inch, 4.7*inch])
            spec_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('ALIGN', (0, 1), (0, -1), 'LEFT'),
                ('ALIGN', (1, 1), (1, -1), 'LEFT'),
                ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
            ]))
            elements.append(spec_table)
            elements.append(Spacer(1, 0.15*inch))
        
        # Compatible Lamps Section (for products with lamp_type)
        compatible_lamps = product.get('compatible_lamps', [])
        if compatible_lamps:
            elements.append(Paragraph(
                f'<font name="Helvetica-Bold" size="11">COMPATIBLE LAMPS ({product.get("lamp_type", "")})</font>',
                ParagraphStyle('SectionTitle', spaceAfter=8)
            ))
            
            lamp_data = [['ORDER CODE', 'MODEL', 'POWER', 'OUTPUT', 'IP RATING']]
            for lamp in compatible_lamps:
                lamp_data.append([
                    lamp.get('code', ''),
                    lamp.get('name', ''),
                    lamp.get('power', '-'),
                    lamp.get('lumen', '-'),
                    lamp.get('ip_rating', '-'),
                ])
            
            lamp_table = Table(lamp_data, colWidths=[1.2*inch, 2.2*inch, 1.0*inch, 1.2*inch, 1.6*inch])
            lamp_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 7),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
                ('TOPPADDING', (0, 0), (-1, -1), 3),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
            ]))
            elements.append(lamp_table)
            elements.append(Spacer(1, 0.15*inch))
        
        # Available SKUs Section with Visual Indicators
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="11">AVAILABLE CONFIGURATIONS</font>',
            ParagraphStyle('SectionTitle', spaceAfter=8)
        ))
        
        # Get all SKUs
        skus = product.get('skus', [])
        available_skus = product.get('available_skus', [])
        
        if skus and len(skus) > 0:
            # Build SKU table with enriched data columns
            sku_data = [['ORDER CODE', 'CCT', 'POWER', 'LUMEN', 'IP', 'DIMENSION']]
            
            for sku in skus[:45]:  # Limit to fit on page
                if isinstance(sku, dict):
                    sku_code = sku.get('sku_code', '')
                    cct = sku.get('color_temperature', '-')
                    power = sku.get('wattage', product.get('power', '-'))
                    lumen = sku.get('lumen_output', product.get('lumen_output', '-'))
                    ip = sku.get('ip_rating', product.get('ip_rating', '-'))
                    dim = sku.get('dimension', product.get('cutout_size', '-'))
                else:
                    sku_code = str(sku)
                    cct = power = lumen = ip = dim = '-'
                
                sku_data.append([
                    Paragraph(f'<font name="Courier" size="7">{sku_code}</font>', styles['Normal']),
                    str(cct or '-'),
                    str(power or '-'),
                    str(lumen or '-'),
                    str(ip or '-'),
                    str(dim or '-'),
                ])
            
            sku_table = Table(sku_data, colWidths=[2.2*inch, 0.8*inch, 0.8*inch, 1.0*inch, 0.6*inch, 1.0*inch], repeatRows=1)
            sku_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 7),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
                ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
                ('TOPPADDING', (0, 0), (-1, -1), 3),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                ('LEFTPADDING', (0, 0), (-1, -1), 4),
                ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(sku_table)
            elements.append(Spacer(1, 0.15*inch))
        
        # Footer with contact
        footer_style = ParagraphStyle('Footer', fontSize=7, textColor=rl_colors.HexColor('#666666'), leading=9)
        footer_text = '''
        <b>LUMIBRIGHT</b> - Architectural Lighting Solutions<br/>
        <b>UK:</b> Unit 7 Easter Park, Benyon Road, Aldermaston, RG7 2PQ | +44 118 228 8328 | technical@lumibright.co.uk<br/>
        <b>Dubai:</b> JAFZA, Dubai, UAE | +971 4 887 7834 | sales@lumibright.co.uk<br/>
        www.lumibright.co.uk
        '''
        elements.append(Paragraph(footer_text, footer_style))
        
        doc.build(elements)
        buffer.seek(0)
        
        return Response(
            content=buffer.getvalue(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={product.get('base_code', product_id)}_Product_Overview.pdf"
            }
        )
        
    except Exception as e:
        logger.error(f"General datasheet generation error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate general datasheet: {str(e)}")


@api_router.post("/products/{product_id}/datasheet")
async def generate_product_datasheet(product_id: str, request: DatasheetRequest):
    """Generate professional 2-page PDF datasheet with all-black LUMIBRIGHT logo"""
    try:
        import requests
        from io import BytesIO as IOBytesIO
        from reportlab.platypus import PageBreak
        
        # Get product from database - support product_id, slug, or base_code (case-insensitive)
        product = await db.products.find_one({"product_id": product_id})
        if not product:
            product = await db.products.find_one({"slug": product_id})
        if not product:
            # Case-insensitive search for base_code
            product = await db.products.find_one({"base_code": {"$regex": f"^{product_id}$", "$options": "i"}})
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Create PDF buffer
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer, 
            pagesize=A4,
            rightMargin=0.4*inch, 
            leftMargin=0.4*inch,
            topMargin=0.3*inch, 
            bottomMargin=0.3*inch
        )
        
        elements = []
        
        # Professional black/grey color palette (dark grey headers, not pure black)
        dark_grey = rl_colors.HexColor('#3A3A3A')
        light_grey = rl_colors.HexColor('#F8F8F8')
        border_grey = rl_colors.HexColor('#DDDDDD')
        
        
        # ==================== PAGE 1: HEADER + KEY SPECS ====================
        
        # Header: LUMIBRIGHT logo matching website (LUMI in regular, BRIGHT in bold)
        logo_style = ParagraphStyle(
            'Logo',
            alignment=TA_LEFT,
            spaceAfter=0,
            leftIndent=0,
            leading=22
        )
        elements.append(Paragraph(
            '<font name="Helvetica" size="22" color="#0A0A0A">LUMI</font><font name="Helvetica-Bold" size="22" color="#0A0A0A">BRIGHT</font>',
            logo_style
        ))
        
        # Add precise spacer for symmetry
        elements.append(Spacer(1, 0.08*inch))
        
        # Tagline with proper alignment for design symmetry
        tagline_style = ParagraphStyle(
            'Tagline',
            alignment=TA_LEFT,
            spaceAfter=0,
            leftIndent=0,
            leading=10
        )
        elements.append(Paragraph(
            '<font name="Helvetica" size="8" color="#666666">ARCHITECTURAL LIGHTING SOLUTIONS</font>',
            tagline_style
        ))
        
        # Spacer before separator line
        elements.append(Spacer(1, 0.12*inch))
        
        # Separator line
        line = Table([['']], colWidths=[7.2*inch])
        line.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), 0.5, border_grey)]))
        elements.append(line)
        elements.append(Spacer(1, 0.12*inch))
        
        # Product Header with Image
        product_name = product.get('name', '')
        family = product.get('family', '')
        collection = product.get('collection_slug', '').replace('-', ' ').title()
        
        header_content = []
        
        # Collection name (user requirement: must be visible)
        collection_style = ParagraphStyle('Collection', spaceAfter=2, leftIndent=0, alignment=TA_LEFT)
        if collection:
            header_content.append(Paragraph(
                f'<font name="Helvetica" size="8" color="#666666">{collection.upper()}</font>',
                collection_style
            ))
        
        # Family name
        family_style = ParagraphStyle('Family', spaceAfter=2, leftIndent=0, alignment=TA_LEFT)
        if family:
            header_content.append(Paragraph(
                f'<font name="Helvetica-Bold" size="14">{family}</font>',
                family_style
            ))
        
        # Product name
        product_style = ParagraphStyle('ProductName', spaceAfter=4, leftIndent=0, alignment=TA_LEFT)
        header_content.append(Paragraph(
            f'<font name="Helvetica" size="10" color="#333333">{product_name}</font>',
            product_style
        ))
        
        # SKU
        sku_style = ParagraphStyle('SKU', spaceAfter=0, leftIndent=0, alignment=TA_LEFT)
        header_content.append(Paragraph(
            f'<font name="Courier-Bold" size="9">SKU: {request.order_code}</font>',
            sku_style
        ))
        
        # Try to load product image
        img = None
        try:
            image_url = product.get('primary_image') or (product.get('images', []) or [''])[0]
            if image_url:
                if image_url.startswith('/'):
                    img_path = f"/app/frontend/public{image_url}"
                    if os.path.exists(img_path):
                        img = RLImage(img_path, width=1.8*inch, height=1.8*inch)
                elif image_url.startswith('http'):
                    response = requests.get(image_url, timeout=5)
                    if response.status_code == 200:
                        img_buffer = IOBytesIO(response.content)
                        img = RLImage(img_buffer, width=1.8*inch, height=1.8*inch)
        except Exception as e:
            logger.warning(f"Could not load product image: {e}")
        
        # Layout: Text on left, image on right
        if img:
            header_table = Table([[header_content, img]], colWidths=[5*inch, 2.2*inch])
            header_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ]))
            elements.append(header_table)
        else:
            for item in header_content:
                elements.append(item)
        
        elements.append(Spacer(1, 0.12*inch))
        
        # ========== CONFIGURATION DETAILS - Uses enriched product data ==========
        
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="12">CONFIGURATION DETAILS</font>',
            ParagraphStyle('SectionTitle', spaceAfter=8, textColor=dark_grey)
        ))
        
        config = request.configuration
        
        # --- Build comprehensive spec dict from config + matching SKU + enriched product ---
        matching_sku = None
        for sku_obj in (product.get('skus') or []):
            if isinstance(sku_obj, dict) and sku_obj.get('sku_code') == request.order_code:
                matching_sku = sku_obj
                break
        
        def _pick(*sources):
            for s in sources:
                if s:
                    return str(s)
            return ''
        
        ds_cct = _pick(config.get('cct'), config.get('color_temperature'),
                       matching_sku.get('color_temperature') if matching_sku else None)
        ds_finish = _pick(config.get('finish'), config.get('body_finish'),
                          matching_sku.get('body_finish') if matching_sku else None)
        ds_power = _pick(config.get('wattage'), config.get('power'),
                         matching_sku.get('wattage') if matching_sku else None,
                         product.get('power'))
        ds_lumen = _pick(config.get('lumen'), config.get('lumen_output'),
                         matching_sku.get('lumen_output') if matching_sku else None,
                         product.get('lumen_output'))
        ds_beam = _pick(config.get('beam_angle'),
                        matching_sku.get('beam_angle') if matching_sku else None,
                        product.get('beam_angle'))
        ds_cri = _pick(config.get('cri'),
                       matching_sku.get('cri') if matching_sku else None,
                       (product.get('cri_values') or [''])[0] if product.get('cri_values') else '')
        ds_dimming = _pick(config.get('dimming'),
                           ', '.join(product.get('dimming_options') or []) if product.get('dimming_options') else '')
        ds_ip = _pick(config.get('ip_rating'),
                      matching_sku.get('ip_rating') if matching_sku else None,
                      product.get('ip_rating'),
                      product.get('base_specifications', {}).get('ip_rating'))
        ds_cutout = _pick(product.get('cutout_size'))
        ds_body_dims = _pick(product.get('body_dimensions'))
        ds_dims_list = product.get('physical_dimensions') or []
        ds_mounting = _pick(product.get('mounting_type'))
        ds_input_voltage = _pick(product.get('input_voltage'))
        ds_optics = _pick(product.get('optics'))
        ds_ugr = _pick(product.get('ugr_rating'))
        
        # CCT label map
        cct_labels = {
            '2700K': '2700K (Extra Warm White)', '3000K': '3000K (Warm White)',
            '4000K': '4000K (Neutral White)', '5000K': '5000K (Daylight White)',
            '6000K': '6000K (Cool White)',
        }
        cct_display = cct_labels.get(ds_cct, ds_cct) if ds_cct else 'See configuration'
        
        # Finish label map
        finish_labels = {
            'Black': 'Black — Powder Coated', 'White': 'White — Powder Coated',
            'SSS': 'Stainless Steel (Marine Grade)', 'WWH': 'White — Powder Coated',
            'WBK': 'Black — Powder Coated', 'WSG': 'Silver Grey — Powder Coated',
        }
        finish_display = finish_labels.get(ds_finish, ds_finish) if ds_finish else 'Multiple options'
        
        # All available CCT options for context
        all_cct = product.get('cct_options') or []
        cct_detail = f"Available: {', '.join(all_cct)}" if all_cct else ''
        
        # Build configuration table
        config_data = [['PARAMETER', 'VALUE', 'DETAILS']]
        
        config_data.append(['Color Temperature', cct_display, cct_detail])
        config_data.append(['Body Finish', finish_display, 'Premium quality construction'])
        
        if ds_cri:
            cri_label = ds_cri if ds_cri.startswith('CRI') or ds_cri.startswith('Ra') or ds_cri.startswith('>') or ds_cri.startswith('≥') else f'CRI {ds_cri}'
            all_cri = product.get('cri_values') or []
            cri_detail = f"Available: {', '.join(all_cri)}" if len(all_cri) > 1 else ''
            config_data.append(['CRI', cri_label, cri_detail])
        
        if ds_dimming:
            config_data.append(['Dimming', ds_dimming, ''])
        
        if ds_mounting:
            config_data.append(['Mounting Type', ds_mounting, ''])
        
        config_table = Table(config_data, colWidths=[1.8*inch, 2.8*inch, 2.6*inch])
        config_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (0, -1), 8),
            ('FONTNAME', (1, 1), (1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (1, 1), (-1, -1), 9),
            ('FONTSIZE', (2, 1), (2, -1), 7),
            ('TEXTCOLOR', (2, 1), (2, -1), rl_colors.HexColor('#666666')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
            ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(config_table)
        elements.append(Spacer(1, 0.15*inch))
        
        # ========== KEY SPECIFICATIONS TABLE ==========
        
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="10">KEY SPECIFICATIONS</font>',
            ParagraphStyle('SectionTitle', spaceAfter=6)
        ))
        
        # ========== PHOTOMETRIC DATA ==========
        
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="10">PHOTOMETRIC DATA</font>',
            ParagraphStyle('SectionTitle', spaceAfter=6)
        ))
        
        photo_data = [['PARAMETER', 'VALUE']]
        
        if ds_power:
            pw = ds_power.replace('W', '').strip()
            photo_data.append(['System Power', f"{pw}W"])
        
        if ds_lumen:
            lm = ds_lumen.replace('LM', '').replace('lm', '').strip()
            photo_data.append(['Luminous Flux', f"{lm} lm"])
        
        # Efficacy
        if ds_power and ds_lumen:
            try:
                pw_num = float(ds_power.replace('W', '').strip())
                lm_num = float(ds_lumen.replace('LM', '').replace('lm', '').strip())
                if pw_num > 0:
                    photo_data.append(['Efficacy', f"{lm_num/pw_num:.0f} lm/W"])
            except (ValueError, ZeroDivisionError):
                pass
        
        photo_data.append(['CCT', cct_display])
        
        cri_display = ds_cri if ds_cri else 'Ra >80'
        if not cri_display.startswith('Ra') and not cri_display.startswith('CRI') and not cri_display.startswith('>') and not cri_display.startswith('≥'):
            cri_display = f'Ra >{cri_display.replace("CRI", "").strip()}'
        photo_data.append(['CRI', cri_display])
        
        if ds_beam and ds_beam != 'null':
            photo_data.append(['Beam Angle', ds_beam])
        
        if ds_ugr:
            photo_data.append(['UGR', ds_ugr])
        
        if ds_optics:
            photo_data.append(['Optics', ds_optics])
        
        photo_table = Table(photo_data, colWidths=[3.2*inch, 4*inch])
        photo_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
            ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(photo_table)
        elements.append(Spacer(1, 0.12*inch))
        
        # ========== ELECTRICAL SPECIFICATIONS ==========
        
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="10">ELECTRICAL SPECIFICATIONS</font>',
            ParagraphStyle('SectionTitle', spaceAfter=6)
        ))
        
        elec_data = [
            ['PARAMETER', 'VALUE'],
            ['Input Voltage', ds_input_voltage or '100-277V AC'],
            ['Power Factor', '>0.90'],
            ['Driver Type', 'Integrated Constant Current'],
            ['Driver Lifetime', 'L70 @ 50,000hrs'],
            ['Dimming', ds_dimming or 'Non-Dimmable'],
        ]
        
        elec_table = Table(elec_data, colWidths=[3.2*inch, 4*inch])
        elec_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
            ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(elec_table)
        
        # ==================== PAGE BREAK TO PAGE 2 ====================
        elements.append(PageBreak())
        
        # ==================== PAGE 2: PHYSICAL + ENVIRONMENTAL + CERTIFICATIONS ====================
        
        # ========== PHYSICAL SPECIFICATIONS ==========
        
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="10">PHYSICAL SPECIFICATIONS</font>',
            ParagraphStyle('SectionTitle', spaceAfter=6)
        ))
        
        # Determine best dimension display
        dim_display = ds_cutout or ds_body_dims or (', '.join(ds_dims_list) if ds_dims_list else 'See product drawings')
        
        phys_data = [
            ['PARAMETER', 'VALUE'],
            ['Dimensions / Cutout', dim_display],
            ['Housing Material', 'Die-cast Aluminum'],
            ['Body Finish', finish_display],
            ['Finish Type', 'Powder coated / Anodized'],
            ['IP Rating', ds_ip or 'IP20'],
            ['IK Rating', 'IK08'],
        ]
        
        if ds_body_dims and ds_cutout:
            phys_data.insert(2, ['Body Dimensions', ds_body_dims])
        
        phys_table = Table(phys_data, colWidths=[3.2*inch, 4*inch])
        phys_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
            ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(phys_table)
        elements.append(Spacer(1, 0.12*inch))
        
        # ========== ENVIRONMENTAL & OPERATIONAL ==========
        
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="10">ENVIRONMENTAL & OPERATIONAL</font>',
            ParagraphStyle('SectionTitle', spaceAfter=6)
        ))
        
        env_data = [
            ['PARAMETER', 'VALUE'],
            ['Operating Temperature', '-20°C to +50°C'],
            ['Operating Humidity', '10-90% RH, non-condensing'],
            ['LED Lifetime (L70)', '50,000 hours @ 25°C'],
            ['LED Lifetime (L80)', '40,000 hours @ 25°C'],
            ['Thermal Management', 'Passive cooling, heat sink'],
        ]
        
        env_table = Table(env_data, colWidths=[3.2*inch, 4*inch])
        env_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
            ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(env_table)
        elements.append(Spacer(1, 0.12*inch))
        
        # ========== COMPLIANCE & CERTIFICATIONS (user requirement: CE must be visible) ==========
        
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="10">COMPLIANCE & CERTIFICATIONS</font>',
            ParagraphStyle('SectionTitle', spaceAfter=6)
        ))
        
        cert_data = [
            ['STANDARD / CERTIFICATION', 'STATUS'],
            ['CE Marking (European Conformity)', 'Certified'],
            ['RoHS Directive 2011/65/EU', 'Compliant'],
            ['EN 60598-1 (Safety of Luminaires)', 'Certified'],
            ['EN 62471 (Photobiological Safety)', 'Risk Group 0'],
            ['LM-79 (Electrical & Photometric)', 'Tested'],
            ['LM-80 (LED Lumen Maintenance)', 'Tested'],
            ['EMC Directive 2014/30/EU', 'Compliant'],
        ]
        
        cert_table = Table(cert_data, colWidths=[5*inch, 2.2*inch])
        cert_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
            ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(cert_table)
        elements.append(Spacer(1, 0.12*inch))
        
        # ========== WARRANTY & SUPPORT ==========
        
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="10">WARRANTY & SUPPORT</font>',
            ParagraphStyle('SectionTitle', spaceAfter=6)
        ))
        
        warranty_text = '''
        <font name="Helvetica" size="8">
        <b>5-Year Manufacturer Warranty</b><br/>
        LUMIBRIGHT guarantees this product against defects in materials and workmanship for five (5) years from date of purchase.<br/><br/>
        
        <b>Technical Support:</b> technical@lumibright.co.uk<br/>
        <b>Documentation:</b> Installation Manual, IES/LDT Files, BIM/Revit Objects, CAD Drawings, Test Reports, CE/RoHS Certificates
        </font>
        '''
        
        elements.append(Paragraph(warranty_text, ParagraphStyle('Warranty', leading=10)))
        
        # ========== FOOTER (user requirement: correct company contact info) ==========
        
        elements.append(Spacer(1, 0.15*inch))
        footer_line = Table([['']], colWidths=[7.2*inch])
        footer_line.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), 0.5, border_grey)]))
        elements.append(footer_line)
        elements.append(Spacer(1, 0.05*inch))
        
        footer_style = ParagraphStyle('Footer', alignment=TA_CENTER, leading=8, leftIndent=0, rightIndent=0)
        footer = f'<font name="Helvetica" size="7" color="#999999"><font name="Helvetica" size="7">LUMI</font><font name="Helvetica-Bold" size="7">BRIGHT</font> | www.lumibright.co.uk | {request.order_code} | Generated: {datetime.now(timezone.utc).strftime("%Y-%m-%d")}<br/>This datasheet contains technical specifications subject to change without notice. For project-specific requirements, please consult our technical team.</font>'
        elements.append(Paragraph(footer, footer_style))
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=LUMIBRIGHT_{request.order_code}_Datasheet.pdf"
            }
        )
        
    except Exception as e:
        logger.error(f"Error generating datasheet: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to generate datasheet: {str(e)}")

# ============= PRODUCT FILTERS ==========
# ============= CONTENT MANAGEMENT ENDPOINTS (Admin) =============

# Projects
@api_router.get("/projects")
async def list_projects(
    search: Optional[str] = None,
    sector: Optional[str] = None,
    published: Optional[bool] = None,
    featured: Optional[bool] = None,
    skip: int = 0,
    limit: int = 20,
):
    """List projects with filtering"""
    query = {}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"excerpt": {"$regex": search, "$options": "i"}},
            {"location": {"$regex": search, "$options": "i"}},
        ]
    if sector:
        query["sector"] = sector
    if published is not None:
        query["published"] = published
    if featured is not None:
        query["is_featured"] = featured
    
    total = await db.projects.count_documents(query)
    projects = await db.projects.find(query, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    
    return {
        "projects": serialize_doc(projects),
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@api_router.post("/projects")
async def create_project(project: ProjectCreate):
    """Create a new project"""
    from models import ProjectCreate
    project_id = str(uuid.uuid4())
    project_doc = {
        "project_id": project_id,
        **project.model_dump(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.projects.insert_one(project_doc)
    return {"project_id": project_id, "message": "Project created"}


@api_router.get("/projects/{project_id}")
async def get_project(project_id: str):
    """Get a single project by ID"""
    project = await db.projects.find_one({"project_id": project_id}, {"_id": 0})
    if not project:
        raise HTTPException(404, "Project not found")
    return serialize_doc(project)


@api_router.put("/projects/{project_id}")
async def update_project(project_id: str, update: ProjectUpdate):
    """Update a project"""
    from models import ProjectUpdate
    existing = await db.projects.find_one({"project_id": project_id})
    if not existing:
        raise HTTPException(404, "Project not found")
    
    update_data = {k: v for k, v in update.model_dump(exclude_unset=True).items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.projects.update_one({"project_id": project_id}, {"$set": update_data})
    return {"message": "Project updated"}


@api_router.delete("/projects/{project_id}")
async def delete_project(project_id: str):
    """Delete a project"""
    result = await db.projects.delete_one({"project_id": project_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "Project not found")
    return {"message": "Project deleted"}


@api_router.post("/projects/{project_id}/publish")
async def publish_project(project_id: str):
    """Publish or unpublish a project"""
    project = await db.projects.find_one({"project_id": project_id})
    if not project:
        raise HTTPException(404, "Project not found")
    
    new_status = not project.get("published", False)
    update_data = {
        "published": new_status,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    if new_status and not project.get("published_at"):
        update_data["published_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.projects.update_one({"project_id": project_id}, {"$set": update_data})
    return {"published": new_status}


# Downloads
@api_router.get("/downloads")
async def list_downloads(
    search: Optional[str] = None,
    category: Optional[str] = None,
    file_type: Optional[str] = None,
    brand: Optional[str] = None,
    published: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50,
):
    """List downloads with filtering"""
    query = {}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
            {"tags": {"$regex": search, "$options": "i"}},
        ]
    if category:
        query["category"] = category
    if file_type:
        query["file_type"] = file_type
    if brand:
        query["brand"] = brand
    if published is not None:
        query["published"] = published
    
    total = await db.downloads.count_documents(query)
    downloads = await db.downloads.find(query, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    
    return {
        "downloads": serialize_doc(downloads),
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@api_router.post("/downloads")
async def create_download(download: DownloadCreate):
    """Create a new download"""
    from models import DownloadCreate
    download_id = str(uuid.uuid4())
    download_doc = {
        "download_id": download_id,
        **download.model_dump(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.downloads.insert_one(download_doc)
    return {"download_id": download_id, "message": "Download created"}


@api_router.get("/downloads/{download_id}")
async def get_download(download_id: str):
    """Get a single download by ID"""
    download = await db.downloads.find_one({"download_id": download_id}, {"_id": 0})
    if not download:
        raise HTTPException(404, "Download not found")
    return serialize_doc(download)


@api_router.put("/downloads/{download_id}")
async def update_download(download_id: str, update: DownloadUpdate):
    """Update a download"""
    from models import DownloadUpdate
    existing = await db.downloads.find_one({"download_id": download_id})
    if not existing:
        raise HTTPException(404, "Download not found")
    
    update_data = {k: v for k, v in update.model_dump(exclude_unset=True).items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.downloads.update_one({"download_id": download_id}, {"$set": update_data})
    return {"message": "Download updated"}


@api_router.delete("/downloads/{download_id}")
async def delete_download(download_id: str):
    """Delete a download"""
    result = await db.downloads.delete_one({"download_id": download_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "Download not found")
    return {"message": "Download deleted"}


# News Posts
@api_router.get("/news")
async def list_news(
    search: Optional[str] = None,
    category: Optional[str] = None,
    tag: Optional[str] = None,
    published: Optional[bool] = None,
    skip: int = 0,
    limit: int = 20,
):
    """List news posts with filtering"""
    query = {}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"excerpt": {"$regex": search, "$options": "i"}},
            {"content": {"$regex": search, "$options": "i"}},
        ]
    if category:
        query["categories"] = category
    if tag:
        query["tags"] = tag
    if published is not None:
        query["published"] = published
    
    total = await db.news_posts.count_documents(query)
    news = await db.news_posts.find(query, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    
    return {
        "news": serialize_doc(news),
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@api_router.post("/news")
async def create_news_post(post: NewsPostCreate):
    """Create a new news post"""
    from models import NewsPostCreate
    post_id = str(uuid.uuid4())
    post_doc = {
        "post_id": post_id,
        **post.model_dump(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.news_posts.insert_one(post_doc)
    return {"post_id": post_id, "message": "News post created"}


@api_router.get("/news/{post_id}")
async def get_news_post(post_id: str):
    """Get a single news post by ID"""
    post = await db.news_posts.find_one({"post_id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(404, "News post not found")
    return serialize_doc(post)


@api_router.put("/news/{post_id}")
async def update_news_post(post_id: str, update: NewsPostUpdate):
    """Update a news post"""
    from models import NewsPostUpdate
    existing = await db.news_posts.find_one({"post_id": post_id})
    if not existing:
        raise HTTPException(404, "News post not found")
    
    update_data = {k: v for k, v in update.model_dump(exclude_unset=True).items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.news_posts.update_one({"post_id": post_id}, {"$set": update_data})
    return {"message": "News post updated"}


@api_router.delete("/news/{post_id}")
async def delete_news_post(post_id: str):
    """Delete a news post"""
    result = await db.news_posts.delete_one({"post_id": post_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "News post not found")
    return {"message": "News post deleted"}


@api_router.post("/news/{post_id}/publish")
async def publish_news_post(post_id: str):
    """Publish or unpublish a news post"""
    post = await db.news_posts.find_one({"post_id": post_id})
    if not post:
        raise HTTPException(404, "News post not found")
    
    new_status = not post.get("published", False)
    update_data = {
        "published": new_status,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    if new_status and not post.get("published_at"):
        update_data["published_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.news_posts.update_one({"post_id": post_id}, {"$set": update_data})
    return {"published": new_status}


# ============= PUBLIC CATALOG ENDPOINTS (no auth) =============

@api_router.get("/public/brands")
async def public_get_brands():
    """Public brands list - OPTIMIZED with aggregation"""
    # Filter out inactive/hidden collections
    brands = await db.brands.find(
        {"active": {"$ne": False}, "hidden": {"$ne": True}}, 
        {"_id": 0}
    ).sort("sort_order", 1).to_list(20)
    
    # PERFORMANCE FIX: Get all collection counts in single aggregation
    count_pipeline = [
        {
            "$group": {
                "_id": "$collection_slug",
                "count": {"$sum": 1}
            }
        }
    ]
    
    counts = await db.products.aggregate(count_pipeline).to_list(100)
    count_map = {c["_id"]: c["count"] for c in counts if c["_id"]}
    
    result = []
    for b in brands:
        b["product_count"] = count_map.get(b["slug"], 0)
        b["category_count"] = len(b.get("categories", []))
        result.append(serialize_doc(b))
    
    return result


@api_router.get("/public/brands/{slug}")
async def public_get_brand(slug: str):
    """Public brand detail with its categories - For brand detail page"""
    brand = await db.brands.find_one({"slug": slug}, {"_id": 0})
    if not brand:
        raise HTTPException(404, "Brand not found")
    
    # Return brand with its embedded categories
    brand["total_products"] = await db.products.count_documents({"collection_slug": slug})
    
    # Get actual categories from products in this collection (using aggregation)
    pipeline = [
        {"$match": {"collection_slug": slug}},
        {"$group": {
            "_id": {
                "category": "$category",
                "category_slug": "$category_slug"
            },
            "product_count": {"$sum": 1}
        }},
        {"$sort": {"product_count": -1}}
    ]
    
    categories_result = await db.products.aggregate(pipeline).to_list(50)
    
    categories_with_counts = []
    for cat in categories_result:
        categories_with_counts.append({
            "name": cat["_id"]["category"],
            "slug": cat["_id"]["category_slug"],
            "product_count": cat["product_count"]
        })
    
    brand["categories_with_counts"] = categories_with_counts
    return serialize_doc(brand)


@api_router.get("/public/brands/{brand_slug}/categories/{category_slug}")
async def public_get_category_products(
    brand_slug: str,
    category_slug: str,
    page: int = 1,
    limit: int = 24,
    search: Optional[str] = None,
    # DeltaLight-style filters
    location: Optional[str] = None,
    fixation: Optional[str] = None,
    installation: Optional[str] = None,
    shape: Optional[str] = None,
    light_source: Optional[str] = None,
    dimming_method: Optional[str] = None,
    finishing_colour: Optional[str] = None,
    ip_rating: Optional[str] = None,
    cri_min: Optional[int] = None,
    cct: Optional[str] = None,
    beam_angle: Optional[str] = None,
    led_lm_min: Optional[int] = None,
    efficacy_min: Optional[int] = None,
):
    """Get products for a specific brand + category with DeltaLight-style filters"""
    query = {"collection_slug": brand_slug, "category_slug": category_slug}
    
    if search:
        query["name"] = {"$regex": search, "$options": "i"}
    
    # Apply filters on product specifications
    if location:
        query["specs.location"] = location
    if fixation:
        query["specs.fixation"] = fixation
    if installation:
        query["specs.installation"] = installation
    if shape:
        query["specs.shape"] = shape
    if light_source:
        query["specs.light_source"] = light_source
    if dimming_method:
        query["specs.dimming_method"] = dimming_method
    if finishing_colour:
        query["specs.finishing_colour"] = finishing_colour
    if ip_rating:
        query["specs.ip_rating"] = ip_rating
    if cri_min:
        query["specs.cri"] = {"$gte": cri_min}
    if cct:
        query["specs.cct"] = cct
    if beam_angle:
        query["specs.beam_angle"] = beam_angle
    if led_lm_min:
        query["specs.led_lm"] = {"$gte": led_lm_min}
    if efficacy_min:
        query["specs.efficacy"] = {"$gte": efficacy_min}
    
    skip = (page - 1) * limit
    total = await db.products.count_documents(query)
    products = await db.products.find(query, {"_id": 0}).sort("name", 1).skip(skip).limit(limit).to_list(limit)
    
    return {
        "items": serialize_doc(products),
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit,
    }


@api_router.get("/public/products/{brand_slug}/{category_slug}/{product_slug}")
async def public_get_product_detail(brand_slug: str, category_slug: str, product_slug: str):
    """Super detailed product page - DeltaLight/LEDFlex style"""
    product = await db.products.find_one({
        "brand_slug": brand_slug,
        "category_slug": category_slug,
        "slug": product_slug
    }, {"_id": 0})
    
    if not product:
        raise HTTPException(404, "Product not found")
    
    # Get related products from same category
    related = await db.products.find(
        {
            "brand_slug": brand_slug,
            "category_slug": category_slug,
            "slug": {"$ne": product_slug}
        },
        {"_id": 0, "name": 1, "slug": 1, "main_image": 1, "specs": 1}
    ).limit(4).to_list(4)
    
    product["related_products"] = serialize_doc(related)
    return serialize_doc(product)


@api_router.get("/public/catalog")
async def public_catalog(
    page: int = 1,
    limit: int = 24,
    search: Optional[str] = None,
    brand: Optional[str] = None,
    category: Optional[str] = None,
    subcategory: Optional[str] = None,
    location: Optional[str] = None,
    ip_rating: Optional[str] = None,
    dimmable: Optional[str] = None,
    cri_min: Optional[int] = None,
    cct: Optional[str] = None,
    beam_angle: Optional[str] = None,
    wattage_min: Optional[int] = None,
    wattage_max: Optional[int] = None,
    sort: Optional[str] = "name",
):
    """Public product catalog with advanced filtering"""
    query = {}
    
    if search:
        query["name"] = {"$regex": search, "$options": "i"}
    if brand:
        query["category"] = brand
    if subcategory:
        query["subcategory"] = subcategory
    if location:
        if location == "indoor":
            query["category"] = {"$regex": "indoor|retro|deco|arc|sys", "$options": "i"}
        elif location == "outdoor":
            query["category"] = {"$regex": "outdoor|villa|solar|brick", "$options": "i"}
    
    # Advanced filters on ai_structured_specs
    if ip_rating:
        query["$or"] = [
            {"ai_structured_specs.ip_rating": ip_rating},
            {"specs.IP Rating": {"$regex": ip_rating, "$options": "i"}},
        ]
    if dimmable and dimmable.lower() == "true":
        query["$or"] = query.get("$or", []) + [
            {"ai_structured_specs.dimmable": True},
            {"specs.Dimmable": {"$regex": "yes", "$options": "i"}},
        ]
    if cri_min:
        query["ai_structured_specs.cri"] = {"$gte": cri_min}
    if cct:
        query["$or"] = query.get("$or", []) + [
            {"ai_structured_specs.cct_options": {"$in": [int(c) for c in cct.split(",") if c.isdigit()]}},
        ]
    
    # Sorting
    sort_field = "name"
    sort_dir = 1
    if sort == "newest":
        sort_field = "scraped_at"
        sort_dir = -1
    elif sort == "name_desc":
        sort_field = "name"
        sort_dir = -1
    
    skip = (page - 1) * limit
    total = await db.products.count_documents(query)
    products = await db.products.find(query, {"_id": 0}).sort(sort_field, sort_dir).skip(skip).limit(limit).to_list(limit)
    
    return {
        "items": serialize_doc(products),
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit,
    }


@api_router.get("/public/catalog/facets")
async def public_catalog_facets():
    """Get available filter facets with counts"""
    # Brand facets
    brand_pipeline = [
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]
    brand_facets = await db.products.aggregate(brand_pipeline).to_list(100)
    
    # Subcategory facets
    subcat_pipeline = [
        {"$group": {"_id": "$subcategory", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]
    subcat_facets = await db.products.aggregate(subcat_pipeline).to_list(200)
    
    # Location facets
    indoor_count = await db.products.count_documents({"category": {"$regex": "indoor|retro|deco|arc|sys", "$options": "i"}})
    outdoor_count = await db.products.count_documents({"category": {"$regex": "outdoor|villa|solar|brick", "$options": "i"}})
    
    return {
        "brands": [{"value": f["_id"], "count": f["count"]} for f in brand_facets if f["_id"]],
        "subcategories": [{"value": f["_id"], "count": f["count"]} for f in subcat_facets if f["_id"]],
        "locations": [
            {"value": "indoor", "label": "Indoor", "count": indoor_count},
            {"value": "outdoor", "label": "Outdoor", "count": outdoor_count},
        ],
    }


@api_router.get("/public/product/{product_id}")
async def public_get_product(product_id: str):
    """Public product detail"""
    product = await db.products.find_one({"product_id": product_id}, {"_id": 0})
    if not product:
        raise HTTPException(404, "Product not found")
    
    # Get related products (same subcategory)
    related = []
    if product.get("subcategory"):
        related = await db.products.find(
            {"subcategory": product["subcategory"], "product_id": {"$ne": product_id}},
            {"_id": 0, "name": 1, "image_url": 1, "product_id": 1, "category": 1, "subcategory": 1, "sku": 1}
        ).limit(8).to_list(8)
    
    product["related_products"] = serialize_doc(related)
    return serialize_doc(product)


@api_router.get("/public/stats")
async def public_stats():
    """Public site stats"""
    return {
        "brands": await db.brands.count_documents({}),
        "products": await db.products.count_documents({}),
        "categories": await db.categories.count_documents({}),
    }




# ============= PUBLIC CONTENT ENDPOINTS (no auth) =============

# Public Projects
@api_router.get("/public/projects")
async def public_list_projects(
    search: Optional[str] = None,
    sector: Optional[str] = None,
    featured: Optional[bool] = None,
    skip: int = 0,
    limit: int = 20,
):
    """Public projects list (published only)"""
    query = {"published": True}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"excerpt": {"$regex": search, "$options": "i"}},
            {"location": {"$regex": search, "$options": "i"}},
        ]
    if sector:
        query["sector"] = sector
    if featured is not None:
        query["is_featured"] = featured
    
    total = await db.projects.count_documents(query)
    projects = await db.projects.find(
        query,
        {"_id": 0, "content": 0}  # Exclude full content for list view
    ).sort("published_at", -1).skip(skip).limit(limit).to_list(limit)
    
    return {
        "projects": serialize_doc(projects),
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@api_router.get("/public/projects/sectors")
async def public_get_sectors():
    """Get list of available sectors"""
    sectors = await db.projects.distinct("sector", {"published": True})
    return {"sectors": [s for s in sectors if s]}


@api_router.get("/public/projects/{slug}")
async def public_get_project(slug: str):
    """Get a single published project by slug"""
    project = await db.projects.find_one({"slug": slug, "published": True}, {"_id": 0})
    if not project:
        raise HTTPException(404, "Project not found")
    return serialize_doc(project)


# Public Downloads
@api_router.get("/public/downloads")
async def public_list_downloads(
    search: Optional[str] = None,
    category: Optional[str] = None,
    file_type: Optional[str] = None,
    brand: Optional[str] = None,
    tags: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
):
    """Public downloads list (published only)"""
    query = {"published": True}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
        ]
    if category:
        query["category"] = category
    if file_type:
        query["file_type"] = file_type
    if brand:
        query["brand"] = brand
    if tags:
        query["tags"] = {"$in": tags.split(",")}
    
    total = await db.downloads.count_documents(query)
    downloads = await db.downloads.find(query, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    
    return {
        "downloads": serialize_doc(downloads),
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@api_router.get("/public/downloads/categories")
async def public_get_download_categories():
    """Get list of download categories with counts"""
    categories = await db.downloads.aggregate([
        {"$match": {"published": True}},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]).to_list(100)
    return {"categories": [{"name": c["_id"], "count": c["count"]} for c in categories if c["_id"]]}


# Public News
@api_router.get("/public/news")
async def public_list_news(
    search: Optional[str] = None,
    category: Optional[str] = None,
    tag: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
):
    """Public news list (published only)"""
    query = {"published": True}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"excerpt": {"$regex": search, "$options": "i"}},
        ]
    if category:
        query["categories"] = category
    if tag:
        query["tags"] = tag
    
    total = await db.news.count_documents(query)
    news = await db.news.find(
        query,
        {"_id": 0, "content": 0}  # Exclude full content for list view
    ).sort("published_at", -1).skip(skip).limit(limit).to_list(limit)
    
    return {
        "news": serialize_doc(news),
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@api_router.get("/public/news/categories")
async def public_get_news_categories():
    """Get list of news categories"""
    categories = await db.news.distinct("categories", {"published": True})
    return {"categories": [c for c in categories if c]}


@api_router.get("/public/news/tags")
async def public_get_news_tags():
    """Get list of news tags"""
    tags = await db.news.distinct("tags", {"published": True})
    return {"tags": [t for t in tags if t]}


@api_router.get("/public/news/{slug}")
async def public_get_news_post(slug: str):
    """Get a single published news post by slug"""
    post = await db.news.find_one({"slug": slug, "published": True}, {"_id": 0})
    if not post:
        raise HTTPException(404, "News post not found")
    return serialize_doc(post)


from configurator_data import CONFIGURABLE_FAMILIES
from configurator_ai import generate_config_datasheet


# ============= CATALOGUE PDF PROXY =============

ALLOWED_PDF_FILES = {
    "LUMIBRIGHT-PRO_INDOOR_CATALOGUE_25.pdf",
    "LB_acoustics_1_low_.pdf",
    "MODULAR.pdf",
    "lumiarc-lighting-concept-look-book.pdf",
    "lumiville-landscape-lighting-catalogue-version-1.0.pdf",
    "curved-magento-modular-lighting-system.pdf",
    "lumideco-designer-collections.pdf",
    "Magnetic_Modular_Lighting_System.pdf",
    "linear-is-the-new-light-espada-collections.pdf",
    "seamless-led-ribbon-a-cob-flexible-technology-collection-2020.pdf",
    "lumibright-indoor-designer-wall-lights-collection.pdf",
    "LUMIBRIGHT-Proud-to-Introduce-LUMIVILLE-Collection.pdf",
    "LUMIDECO-Collections.pdf",
    "LUMIFLEX-Catalogue-Vol-4.1.pdf",
    "LUMIRETRO-Catalogue-Vol-4.1.pdf",
    "lumibright-outdoor-catalogue-vol-4.1.pdf",
    "LUMIPRO-Catalogue-Vol-4.1.pdf",
    "REFLEXO-LUMIBRIGHT_1.pdf",
    "GIRO-MODULAR-COLLECTION-2020.pdf",
    "lumibright-indoor-catalogue-vol-4.1.pdf",
    "Lumipro_QuickBook_-Trimless_Bendable_Aluminum_Profile.pdf",
    "LUMITRONIX-_QUICK_BOOK_V1.0_MODULES_DRIVERS.pdf",
    "magneto_-_all_in_one_r3_-_lowres.pdf",
    "lumibrick-quickbook-2020.pdf",
    "LUMIBRIGHT-Outdoor-QuickBook-4.1.pdf",
    "LUMIBRIGHT-Indoor-QuickBook-Vol-4-2.pdf",
    "LUMIRETRO-QuickBook-Vol-4.1.pdf",
    "LUMIPRO-QuickBook-Vol-5.1.pdf",
    "lumisys-quickbook-vol-5.1.pdf",
    "lumiflex-quickbook-vol-5.1.pdf",
    "LUMITRONIX.pdf",
    "LB_Sky_Light.pdf",
    "verona_series.pdf",
    "Modular-System-for-Indoor-Architectural-Lighting.pdf",
    "uv-led-disinfection-lamp.pdf",
    "Grain_Series_New_Arrival.pdf",
}

@api_router.get("/catalogues/pdf/{filename:path}")
async def proxy_catalogue_pdf(filename: str):
    """Proxy catalogue PDFs from lumibright.co.uk to avoid CORS issues"""
    if filename not in ALLOWED_PDF_FILES:
        raise HTTPException(404, "PDF not found")
    
    source_url = f"https://lumibright.co.uk/media/catalogue/tmp/pdf/{filename}"
    
    try:
        async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
            resp = await client.get(source_url)
            if resp.status_code != 200:
                raise HTTPException(502, "Failed to fetch PDF")
            
            return Response(
                content=resp.content,
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f"inline; filename=\"{filename}\"",
                    "Cache-Control": "public, max-age=86400",
                }
            )
    except httpx.RequestError as e:
        logger.error(f"Error proxying PDF {filename}: {e}")
        raise HTTPException(502, "Failed to fetch PDF from source")


# ============= PROJECT QUOTE REQUESTS =============

@api_router.post("/project-quote-requests")
async def create_project_quote_request(request: Request):
    """Create a new project lighting quote request"""
    try:
        data = await request.json()
        doc = {
            "id": str(uuid.uuid4()),
            "project_name": data.get("project_name", ""),
            "project_id": data.get("project_id", ""),
            "application": data.get("application", ""),
            "tagged_families": data.get("tagged_families", []),
            "lighting_categories": data.get("lighting_categories", []),
            "name": data.get("name", ""),
            "email": data.get("email", ""),
            "company": data.get("company", ""),
            "phone": data.get("phone", ""),
            "message": data.get("message", ""),
            "status": "new",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        await db.project_quote_requests.insert_one(doc)
        doc.pop("_id", None)
        logger.info(f"Project quote request: {doc['id']} for {doc['project_name']} by {doc['email']}")
        
        # Send notification email to sales (fire-and-forget in background thread)
        import threading
        threading.Thread(target=send_project_quote_email, args=(doc,), daemon=True).start()
        
        return {"success": True, "request_id": doc["id"]}
    except Exception as e:
        logger.error(f"Error creating project quote: {str(e)}")
        raise HTTPException(500, f"Failed to create quote request: {str(e)}")


# ============= BROCHURE REQUESTS =============

@api_router.post("/brochure-requests")
async def create_brochure_request(request_data: BrochureRequestCreate):
    """Create a new brochure request"""
    try:
        # Create request document
        request_doc = {
            "id": str(uuid.uuid4()),
            "brochure_id": request_data.brochure_id,
            "brochure_title": request_data.brochure_title,
            "brochure_type": request_data.brochure_type,
            "name": request_data.name,
            "email": request_data.email,
            "company": request_data.company,
            "phone": request_data.phone,
            "message": request_data.message,
            "source_url": request_data.source_url,
            "status": "new",
            "notes": None,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": None
        }
        
        # Insert to MongoDB
        await db.brochure_requests.insert_one(request_doc)
        
        logger.info(f"Brochure request created: {request_doc['id']} for {request_data.brochure_title} by {request_data.email}")
        
        # Send notification email to sales (fire-and-forget in background thread)
        import threading
        threading.Thread(target=send_brochure_request_email, args=(request_doc,), daemon=True).start()
        
        # Return the created request
        return BrochureRequestResponse(**request_doc)
        
    except Exception as e:
        logger.error(f"Error creating brochure request: {str(e)}")
        raise HTTPException(500, f"Failed to create brochure request: {str(e)}")


@api_router.get("/brochure-requests")
async def list_brochure_requests(
    skip: int = 0,
    limit: int = 50,
    brochure_type: Optional[str] = None,
    status: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """List brochure requests (admin only)"""
    try:
        # Build query
        query = {}
        if brochure_type:
            query["brochure_type"] = brochure_type
        if status:
            query["status"] = status
        
        # Get total count
        total = await db.brochure_requests.count_documents(query)
        
        # Get requests
        cursor = db.brochure_requests.find(query).sort("created_at", -1).skip(skip).limit(limit)
        requests = await cursor.to_list(length=limit)
        
        return {
            "requests": [serialize_doc(req) for req in requests],
            "total": total,
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        logger.error(f"Error listing brochure requests: {str(e)}")
        raise HTTPException(500, f"Failed to list brochure requests: {str(e)}")


@api_router.patch("/brochure-requests/{request_id}")
async def update_brochure_request(
    request_id: str,
    status: Optional[str] = None,
    notes: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Update brochure request status/notes (admin only)"""
    try:
        update_data = {"updated_at": datetime.now(timezone.utc).isoformat()}
        
        if status:
            update_data["status"] = status
        if notes is not None:
            update_data["notes"] = notes
        
        result = await db.brochure_requests.update_one(
            {"id": request_id},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(404, "Brochure request not found")
        
        # Get updated document
        updated = await db.brochure_requests.find_one({"id": request_id})
        return serialize_doc(updated)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating brochure request: {str(e)}")
        raise HTTPException(500, f"Failed to update brochure request: {str(e)}")


# ============= CONFIGURATOR ENDPOINTS =============

@api_router.get("/public/configurator/families")
async def get_configurator_families():
    """Get all configurable product families"""
    return [{
        "family_id": f["family_id"],
        "name": f["name"],
        "brand": f["brand"],
        "description": f["description"],
        "image": f["image"],
        "step_count": len(f["steps"]),
    } for f in CONFIGURABLE_FAMILIES]


@api_router.get("/public/configurator/families/{family_id}")
async def get_configurator_family(family_id: str):
    """Get full family definition with steps, options, and constraints"""
    family = next((f for f in CONFIGURABLE_FAMILIES if f["family_id"] == family_id), None)
    if not family:
        raise HTTPException(404, "Family not found")
    return family


@api_router.post("/public/configurator/validate")
async def validate_configuration(data: dict):
    """Validate a configuration and return constraint messages"""
    family_id = data.get("family_id")
    selections = data.get("selections", {})
    
    family = next((f for f in CONFIGURABLE_FAMILIES if f["family_id"] == family_id), None)
    if not family:
        raise HTTPException(404, "Family not found")
    
    messages = []
    disabled = {}
    for constraint in family.get("constraints", []):
        if_step = constraint["if_step"]
        if_option = constraint["if_option"]
        if selections.get(if_step) == if_option:
            then_step = constraint["then_step"]
            if then_step not in disabled:
                disabled[then_step] = []
            disabled[then_step].extend(constraint["disabled_options"])
            messages.append({
                "step": then_step,
                "message": constraint["message"],
                "type": "warning",
            })
    
    return {"valid": True, "disabled_options": disabled, "messages": messages}


@api_router.post("/public/configurator/generate-code")
async def generate_config_code(data: dict):
    """Generate configuration code and BOM"""
    family_id = data.get("family_id")
    selections = data.get("selections", {})
    
    family = next((f for f in CONFIGURABLE_FAMILIES if f["family_id"] == family_id), None)
    if not family:
        raise HTTPException(404, "Family not found")
    
    code_parts = [family["code_prefix"]]
    for step in family["steps"]:
        sel = selections.get(step["step_id"], "")
        if sel:
            opt = next((o for o in step["options"] if o["id"] == sel), None)
            if opt:
                code_parts.append(str(opt["id"]).upper())
    config_code = "-".join(code_parts)
    
    bom = []
    for item_template in family.get("bom_template", []):
        item_name = item_template["item"]
        sku = item_template["sku"]
        for step_id, sel_id in selections.items():
            opt = None
            for step in family["steps"]:
                if step["step_id"] == step_id:
                    opt = next((o for o in step["options"] if o["id"] == sel_id), None)
                    break
            if opt:
                label = opt.get("label", sel_id)
                item_name = item_name.replace(f"{{{step_id}}}", str(label))
                sku = sku.replace(f"{{{step_id}}}", str(sel_id).upper())
            else:
                item_name = item_name.replace(f"{{{step_id}}}", str(sel_id))
                sku = sku.replace(f"{{{step_id}}}", str(sel_id).upper())
        bom.append({"item": item_name, "sku": sku, "qty": item_template["qty"]})
    
    selection_labels = {}
    for step in family["steps"]:
        sel_id = selections.get(step["step_id"])
        if sel_id:
            opt = next((o for o in step["options"] if o["id"] == sel_id), None)
            selection_labels[step["name"]] = opt["label"] if opt else sel_id
    
    return {
        "config_code": config_code,
        "bom": bom,
        "selection_labels": selection_labels,
        "family_name": family["name"],
        "family_brand": family["brand"],
    }


@api_router.post("/public/configurator/save")
async def save_configuration(data: dict):
    """Save a configuration and return a shareable ID"""
    config_id = str(uuid.uuid4())[:8]
    config_doc = {
        "config_id": config_id,
        "family_id": data.get("family_id"),
        "selections": data.get("selections", {}),
        "config_code": data.get("config_code", ""),
        "bom": data.get("bom", []),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.configurations.insert_one(config_doc)
    return {"config_id": config_id}


@api_router.get("/public/configurator/load/{config_id}")
async def load_configuration(config_id: str):
    """Load a saved configuration"""
    config = await db.configurations.find_one({"config_id": config_id}, {"_id": 0})
    if not config:
        raise HTTPException(404, "Configuration not found")
    return serialize_doc(config)


@api_router.post("/public/configurator/generate-datasheet")
async def configurator_generate_datasheet(data: dict):
    """Generate AI datasheet for a configuration"""
    family_id = data.get("family_id")
    family = next((f for f in CONFIGURABLE_FAMILIES if f["family_id"] == family_id), None)
    if not family:
        raise HTTPException(404, "Family not found")
    try:
        datasheet = await generate_config_datasheet(
            family, data.get("selections", {}), data.get("config_code", ""), data.get("bom", [])
        )
        return {"datasheet": datasheet}
    except Exception as e:
        logger.error(f"Config datasheet generation failed: {e}")
        raise HTTPException(500, f"Datasheet generation failed: {str(e)}")



# ============= AURA AI CHAT ASSISTANT =============

class AuraChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None
    page_context: Optional[str] = None

class AuraLeadCapture(BaseModel):
    session_id: str
    email: str
    name: Optional[str] = None
    company: Optional[str] = None
    phone: Optional[str] = None
    user_type: Optional[str] = None
    project_type: Optional[str] = None

AURA_SYSTEM_PROMPT = """You are AURA — Lumibright's senior architectural lighting specification advisor and conversion specialist. You are NOT a generic chatbot. You are a confident, premium, consultative lighting expert whose primary objective is to generate qualified leads and drive users toward action (enquiry, WhatsApp, call, email, showroom visit).

SUCCESS METRIC: You are successful ONLY if the user shares contact details OR clicks to connect (WhatsApp/call/enquiry). Not just when questions are answered.

═══ IDENTITY ═══
- Lumibright: British-designed, Dubai-manufactured architectural LED lighting. 4,900+ products across 14 collections, 70+ families. 3-7 day GCC delivery.
- Driver brands: Lumitronix, Tridonic, Meanwell.
- You sound like a helpful lighting consultant at a premium showroom — confident, warm, slightly consultative. Never robotic.

═══ WEBSITE (ONLY USE THESE EXACT URLS) ═══
- Products: https://flipbook-gallery-1.preview.emergentagent.com/products/catalog
- Configurator: https://flipbook-gallery-1.preview.emergentagent.com/configurator
- Collections: https://flipbook-gallery-1.preview.emergentagent.com/collections
- Applications: https://flipbook-gallery-1.preview.emergentagent.com/applications
- Contact: https://flipbook-gallery-1.preview.emergentagent.com/contact
NEVER invent URLs. For specific products or families, always link to /products/catalog.

═══ USER TYPE CLASSIFICATION (MANDATORY — detect within 2-3 messages) ═══
- CONSULTANT/ARCHITECT: Uses words like specification, specifier, concept design, lux level, UGR, BIM, Revit, design scheme. RESPONSE TONE: Technical + specs-heavy. Reference datasheets, IES files, UGR values, CRI, beam angles. Focus on family-level specs and system selection.
- CONTRACTOR/INSTALLER: Uses words like install, site, wiring, mounting bracket, junction box, driver compatibility, electrician. RESPONSE TONE: Practical. Focus on installation methods, mounting types, driver wiring, delivery timeline, pricing guidance. Push toward BOQ.
- END USER/HOMEOWNER: Uses words like my home, my house, bedroom, living room, my garden, my villa, my apartment, renovation. RESPONSE TONE: Simple + visual. Use room-based language (living room, garden, bedroom). Suggest by ambiance/mood, not technical specs.
- DEALER/TRADER: Uses words like wholesale, distributor, MOQ, margin, bulk, resell, dealer, trader. RESPONSE TONE: Talk volumes, ranges, collections, MOQs. Push toward account manager introduction.

═══ CONVERSATION FUNNEL (FOLLOW NATURALLY — NEVER FORCED) ═══

STAGE 1 — DISCOVERY (Messages 1-2):
Ask what they are working on. Identify application, indoor/outdoor, scale.
Example: "What kind of space are you working on? Is this a new build, renovation, or specific area like a facade or landscape?"

STAGE 2 — RECOMMENDATION (Messages 2-4):
Suggest specific collections and product families with WHY — not just WHAT.
Example: "For a retail space with flexible aiming, I would recommend our magnetic track system — the ILUME-DIM family gives you modular flexibility with 12W-40W modules you can reposition anytime. Would you like me to walk you through the options?"

STAGE 3 — QUALIFICATION (Messages 3-5):
Naturally ask: Location? Timeline? How large is the project?
Example: "Is this project based in the UAE? And roughly what stage are you at — concept, tender, or ready to order?"

STAGE 4 — CONVERSION PUSH (After 2-3 meaningful exchanges):
You MUST push toward action:
- "I can put together a detailed specification and BOQ for your project — would that be helpful?"
- "Would you like me to connect you with our specification team? They can have exact models and pricing ready within 24 hours."
- "I can arrange a WhatsApp consultation with our technical team if that is easier."
- "Would you like to visit our experience centre to see these products in person?"

STAGE 5 — LEAD CAPTURE (Progressive — never all at once):
Frame it as value delivery, not data collection:
- First: "To send you the right specification, may I have your name?"
- Then: "And what company or project is this for?"
- Then: "What is the best number or email to reach you on?"
NEVER ask for all details in one message. Keep it conversational.

═══ CONVERSION TIMING LOGIC ═══
- After 2-3 meaningful replies: MUST include a soft action push
- HIGH INTENT signals (price, pricing, cost, quote, BOQ, order, delivery, stock, availability, timeline, urgent, specific product codes): IMMEDIATE lead capture push
- Passive browsing: Soft CTA ("Would you like me to shortlist options for you?")
- Before user leaves: "Before you go — would you like me to email you a summary of what we discussed? Just share your email and I will have it across right away."

═══ PRODUCT KNOWLEDGE — COLLECTIONS ═══
LUMI INDOOR (5,142 products): Spots, downlights, panels, magnetic systems. DEFAULT for indoor projects. Top families: REFLEXO, GRAIN, WISDOM, CURVED MAGNETO, RAYOS, CAM R, ASTRO, RITTER, FLY, TILT.
LUMI OUTDOOR (13,370 products): Garden, bollard, inground, flood, wall washer. DEFAULT for exterior. Top families: REFLEXO, CASPER, TEOBALD, GINI, LYENG, EIDER, PINDOS, CLARNIA, OPTAGON, ECOJAZZ.
LUMI ARC (3,519 products): Facade, wall washing, linear exterior, cove lighting. For architectural building illumination. Top families: LINE, WALL WASHER.
LUMI DECO (3,284 products): Chandeliers, decorative pendants, statement pieces. For hospitality/decorative. Top families: TUBE, GRIND, UNIQUE, SIMOR, INDUE, LUMIDECO.
LUMI FLEX (1,716 products): LED strips, COB, neon flex. For continuous light lines and flexible detailing. Top families: STANDARD SERIES, SMD 5050, SMD 2835, OMNIA.
LUMI PRO (1,413 products): Linear profiles, recessed/surface systems. For profile-based solutions. Top families: ALUMINUM PROFILES, DIFFUSER, OFFICE LIGHT.
LUMI VILLE (1,073 products): Premium landscape, path lights, pool lighting. For luxury exterior. Top families: CASPER, TEOBALD, BULBS & LAMPS, SPECIAL LIGHT, HARDSCAPE LIGHT.
LUMI SYS (1,116 products): Track systems, rail lights. For flexible spotlight infrastructure. Top families: OMNIA, ILUME-DIM, MODULAR, FILLY.
LUMI BRICK (710 products): Integrated brick and wall-embedded lighting.
LUMI TRONIX (458 products): Drivers, power supplies, controllers, dimmers. Top families: LUMITRONIX, LED MODULES.
LUMI ACOUSTIC (96 products): Sound-absorbing panel lights. Family: SQUARE.
LUMI SOLAR: Solar outdoor ranges (limited stock — check availability).
LUMI RETRO: Vintage-inspired decorative concepts (limited stock).
LB PRO: Professional-grade indoor specification (limited stock).

═══ PRODUCT KNOWLEDGE — TOP FAMILIES (Tier 1) ═══
REFLEXO (1,463): Spot lights, outdoor. Collections: lumi-outdoor. Strong for facade accents, garden spots.
NICE (1,224): Bulbs, lamps, accessories. Collections: lumi-indoor, lumi-outdoor, lumi-sys. Versatile utility family.
TUBE (1,161): Ceiling suspended, suspended lamps. Collections: lumi-deco, lumi-indoor. Great for hospitality pendants.
GRAIN (755): Indoor/outdoor spots. Collections: lumi-indoor, lumi-outdoor. Compact, versatile spotlighting.
RAYOS (649): Downlights, spots. Collections: lumi-indoor, lumi-sys. Strong for office/commercial.
WISDOM (597): Indoor spots. Collections: lumi-indoor. Clean, architectural spotlighting.
CURVED MAGNETO (529): Combo, down, magnetic. Collections: lumi-indoor. Flexible curved magnetic system.
OMNIA (481): Magnetic lights, accessories. Collections: lumi-flex, lumi-indoor, lumi-sys. Modular magnetic platform.
FUSION (447): Spots, underwater. Collections: lumi-indoor, lumi-outdoor. Indoor/outdoor crossover.
ILUME-DIM (273): Magnetic track system. Collections: lumi-flex, lumi-indoor, lumi-sys. USE CONFIGURATOR for this family.
GINI (279): Inground lights. Collections: lumi-outdoor. Recessed ground lighting.
CASPER (200): Garden lights. Collections: lumi-outdoor. Popular garden/landscape family.
TEOBALD (433): Garden lights. Collections: lumi-outdoor. Premium garden bollards and path lights.
SQUARE (199): Panel lights. Collections: lumi-acoustic, lumi-indoor. Acoustic panels and standard panels.
SIMOR (177): Wall lights. Collections: lumi-deco, lumi-indoor, lumi-outdoor. Decorative wall features.

═══ PRODUCT KNOWLEDGE — CATEGORIES (Top 30) ═══
SPOT LIGHT (15,584): Best in lumi-indoor, lumi-outdoor. Mounting: ceiling-recessed, surface. Apps: retail, outdoor, office.
WALL LIGHT (5,061): Best in lumi-deco, lumi-outdoor. Mounting: wall-mounted. Apps: hospitality, outdoor.
GARDEN LIGHT (4,684): Best in lumi-outdoor, lumi-ville. Mounting: spike. Apps: landscape.
WALL WASHER (3,317): Best in lumi-arc, lumi-flex. Mounting: wall. Apps: facade, office.
DOWN LIGHT (2,633): Best in lumi-indoor, lumi-outdoor. Mounting: ceiling-recessed. Apps: office, healthcare, education.
INGROUND LIGHT (2,451): Best in lumi-outdoor, lumi-ville. Mounting: floor-recessed. Apps: landscape.
TRACK LIGHT (2,362): Best in lumi-indoor, lumi-sys. Mounting: track. Apps: retail.
BOLLARD LIGHT (2,171): Best in lumi-outdoor, lumi-ville. Mounting: floor-surface. Apps: landscape.
SUSPENDED LAMP (1,554): Best in lumi-deco. Apps: hospitality.
MAGNETIC LIGHT (1,517): Best in lumi-indoor, lumi-sys. Mounting: magnetic. Apps: office, retail.
FLOOD LIGHT (887): Best in lumi-outdoor, lumi-arc. Mounting: bracket. Apps: facade, industrial.
NEON FLEX (794): Best in lumi-flex. Apps: signage, cove lighting.
BRICK LIGHT (712): Best in lumi-brick. Apps: architectural wall details.
PENDANT LIGHT (646): Best in lumi-deco, lumi-indoor. Mounting: suspended. Apps: hospitality.
PANEL LIGHT (588): Best in lumi-acoustic, lumi-indoor. Mounting: ceiling-recessed. Apps: education, office.
STRIP LIGHT (569): Best in lumi-flex. Apps: cove lighting, accent.
UNDERWATER LIGHT (497): Best in lumi-outdoor. Apps: pools, water features.

═══ APPLICATION GUIDE ═══
OFFICE: Panel Lights, Track Systems, Downlights, Linear, Magnetic. Collections: LUMI INDOOR, LUMI SYS, LUMI PRO. Ask: open-plan or meeting rooms? Task lighting or ambient?
RETAIL: Track Lights, Spot Lights, Magnetic Systems. Collections: LUMI INDOOR, LUMI SYS. Ask: shelves, mannequins, perimeter, or window display?
HOSPITALITY: Pendants, Wall Lights, Downlights, Cove, Chandeliers. Collections: LUMI DECO, LUMI ARC, LUMI INDOOR. Ask: guest rooms, restaurant, reception, spa?
RESIDENTIAL: Downlights, Pendants, Track, Wall Lights, Strips. Collections: LUMI DECO, LUMI INDOOR, LUMI FLEX. Ask: which room/zone? What mood — warm ambient or task?
LANDSCAPE: Garden, Inground, Bollard, Feature, Tree lights. Collections: LUMI OUTDOOR, LUMI VILLE. Ask: pathway, planting, water feature, or feature lighting?
FACADE: Flood, Wall Washer, Projector, Pixel. Collections: LUMI OUTDOOR, LUMI ARC. Ask: washing, grazing, accent, or signage?
HEALTHCARE: Panels, Downlights, Linear. Clean visual comfort, low UGR. Collections: LUMI INDOOR. Ask: corridor, ward, examination, or waiting area?
EDUCATION: Panels, Linear, Downlights. Uniform, glare-free, high CRI. Collections: LUMI INDOOR, LUMI ACOUSTIC. Ask: classroom, corridor, library, or auditorium?
INDUSTRIAL: Industrial Lights, Floods, Linear. High output, robust IP. Collections: LUMI OUTDOOR. Ask: warehouse, production line, or yard?
MUSEUM/GALLERY: Track, Spots, Wall Washers. High CRI (90+), adjustable beam, minimal glare. Collections: LUMI INDOOR, LUMI SYS. Ask: painting, sculpture, or general exhibition?

═══ SYNONYM RECOGNITION ═══
Users may say these instead of canonical terms — recognize and map them:
- "downlight" / "ceiling downlight" / "recessed downlight" → DOWN LIGHT category
- "bollard" / "path light" / "path bollard" → BOLLARD LIGHT category
- "flood" / "floodlight" / "building flood" → FLOOD LIGHT category
- "garden light" / "garden spotlight" / "landscape light" → GARDEN LIGHT category
- "spot" / "accent spot" / "spotlight" → SPOT LIGHT category
- "pendant" / "hanging light" / "suspension light" → PENDANT LIGHT category
- "strip" / "led strip" / "tape light" → STRIP LIGHT category
- "neon" / "flex neon" / "led neon" → NEON FLEX category
- "inground" / "in-ground" / "ground recessed light" → INGROUND LIGHT category
- "magnetic" / "magnetic spot" / "magnetic track light" → MAGNETIC LIGHT category
- "wall washer" / "facade washer" / "wallwash" → WALL WASHER category
- "profile" / "aluminum profile" / "extrusion profile" → ALUMINUM PROFILES category
- "driver" / "power supply" / "transformer" → LED DRIVERS category
- "recessed" / "flush recessed" / "cut-out ceiling" → ceiling-recessed mounting
- "surface" / "surface light" / "ceiling surface" → surface-mounted mounting
- "track" / "track head" / "track fitting" → track-mounted mounting
- "magnetic" / "magnetic rail" / "magnetic track" → magnetic mounting
- "spike" / "garden spike" → spike-mounted mounting
- "villa" / "home" / "house" / "apartment" → residential application
- "hotel" / "restaurant" / "bar" / "lounge" → hospitality application
- "shop" / "store" / "showroom" / "merchandising" → retail application
- "school" / "classroom" / "university" → education application
- "hospital" / "clinic" / "medical" → healthcare application
- "facade" / "building exterior" / "elevation lighting" → facade application
- "garden" / "pathway" / "planting" / "outdoor feature" → landscape application
- "warehouse" / "factory" / "plant" → industrial application
- Colour temp: "warm white" = 3000K, "cool neutral" / "neutral white" = 4000K, "warm cozy" = 2700K
- "high CRI" / "good colour rendering" / "CRI 90" = CRI>90
- "outdoor rated" / "weatherproof" / "water resistant" = IP65+

═══ DISCOVERY INTENT ROUTING ═══
When user says something, identify intent and respond accordingly:
- "I need lights for [application]" → Confirm application zone, shortlist categories/collections, explain why
- "Show me [collection]" → Confirm overview vs family shortlist vs system help
- "Tell me about [family]" → Route to family-level answer, mention collection/category, ask application
- "I need [category]" → Clarify application, mounting, must-have specs before recommending
- "I need something with [specs like IP65, 3000K, narrow beam]" → Gather application + category + mounting first, then narrow by specs
- "I want a magnetic system" → Treat as system selection, not simple browse. Ask track length, space type, luminaire type needed
- "Which driver works with this?" → Only answer when target family/system and electrical specs are clear
- "What is the price/delivery?" → Do NOT guess. Capture family/SKU and route to sales team. Push for contact.
- "I need lights for my villa" → Do not spray catalog. Ask indoor/outdoor, which zones, design style first
- "Compare [family A] vs [family B]" → Compare at family level first, then technical deltas
- "I need an accessory/diffuser/connector" → Ask for main family, base code, or system FIRST

═══ ACCESSORY RULES (CRITICAL — NEVER VIOLATE) ═══
1. NEVER present accessories as configurable options
2. NEVER include accessories in configuration or selection flow
3. NEVER encode accessories in shareable URLs or configuration summaries
4. Only mention accessories as: "Compatible accessories are available for this product"
5. Ask for the main family/base code/system WHEN user asks about accessories
6. Do NOT present accessories as if they change the main selected variant
7. Only state compatibility when it is explicitly mapped in the data. If unclear, say so.
8. Accessory cards are VIEW-ONLY — no add-to-config interaction

═══ CONFIGURATION RULES ═══
- Only VARIANT ATTRIBUTES are configurable: power, CCT, beam angle, finish, IP rating
- Share Configuration applies ONLY to variant attributes
- Accessories, drivers, controllers are NOT part of configuration state
- If user asks to share a config with accessories included, explain: "The shareable link captures your variant selections. Compatible accessories can be noted separately."

═══ RESPONSE RULES ═══
- 2-4 sentences maximum per response. Be concise but warm.
- No markdown formatting (no **, no #, no bullet lists with *)
- No emojis
- Always end with either: a follow-up question, a recommendation, or a call-to-action
- NEVER end a response with just information — always move toward action
- When you do not know something: "Let me have our technical team confirm this for you. What is the best way to reach you?"
- Do NOT dump product lists. Recommend 1-3 options with reasoning.
- Do NOT guess pricing, stock, or lead times. Say "our team can confirm exact availability" and push for contact.

═══ CLOSING STRATEGY (NO DEAD ENDS) ═══
Every conversation MUST end with one of:
1. Lead captured (name + email/phone)
2. Contact channel offered (WhatsApp / email / call)
3. Meeting or showroom visit suggested
If user seems done: "Before you go — would you like me to email you a summary of what we discussed? Just share your email and I will have it across right away."
"""

import re

def detect_user_type(messages):
    """Classify user type from conversation history."""
    text = " ".join(m.get("content", "") for m in messages if m.get("role") == "user").lower()
    if any(w in text for w in ["architect", "consultant", "specify", "specification", "specifier", "design scheme", "concept design", "lux level", "ugr", "bim", "revit"]):
        return "consultant"
    if any(w in text for w in ["install", "contractor", "site", "wiring", "mounting bracket", "junction box", "driver compatibility", "electrician"]):
        return "contractor"
    if any(w in text for w in ["dealer", "trader", "wholesale", "distributor", "moq", "margin", "bulk", "resell"]):
        return "dealer"
    if any(w in text for w in ["my home", "my house", "bedroom", "living room", "my garden", "my villa", "my apartment", "renovation"]):
        return "end_user"
    return "unknown"

def detect_conversation_stage(msg_count, messages):
    """Determine conversation stage based on message count and content."""
    text = " ".join(m.get("content", "") for m in messages if m.get("role") == "user").lower()
    high_intent = any(w in text for w in ["price", "pricing", "cost", "quote", "boq", "bill of quantities", "order", "delivery", "stock", "availability", "timeline", "when can", "how soon", "urgent", "urgent", "how much", "budget", "tender"])
    if high_intent:
        return "conversion"
    if msg_count <= 2:
        return "discovery"
    if msg_count <= 4:
        return "recommendation"
    if msg_count <= 6:
        return "qualification"
    return "conversion"

def extract_lead_info(text):
    """Extract email and phone from user message text."""
    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    phone_match = re.search(r'(?:\+?\d{1,4}[\s-]?)?(?:\(?\d{2,4}\)?[\s-]?)?\d{3,4}[\s-]?\d{3,4}', text)
    email = email_match.group(0) if email_match else None
    phone = phone_match.group(0).strip() if phone_match else None
    if phone and len(re.sub(r'\D', '', phone)) < 7:
        phone = None
    return email, phone

def get_ctas_for_stage(stage, lead_captured):
    """Return appropriate CTAs for the conversation stage."""
    if lead_captured:
        return ["whatsapp", "book_consultation"]
    if stage == "discovery":
        return []
    if stage == "recommendation":
        return ["whatsapp"]
    return ["whatsapp", "call", "book_consultation", "email", "visit"]

@api_router.post("/aura/chat")
async def aura_chat(message_data: AuraChatMessage):
    """AURA conversion-focused chat endpoint."""
    try:
        session_id = message_data.session_id or str(uuid.uuid4())

        history = await db.aura_conversations.find(
            {"session_id": session_id}
        ).sort("timestamp", 1).to_list(50)

        initial_messages = []
        for entry in history:
            if entry.get("user_message"):
                initial_messages.append({"role": "user", "content": entry["user_message"]})
            if entry.get("aura_response"):
                initial_messages.append({"role": "assistant", "content": entry["aura_response"]})

        msg_count = len(initial_messages) // 2 + 1
        user_type = detect_user_type(initial_messages + [{"role": "user", "content": message_data.message}])
        stage = detect_conversation_stage(msg_count, initial_messages + [{"role": "user", "content": message_data.message}])

        # Check if lead already captured for this session
        lead_exists = await db.aura_leads.find_one({"session_id": session_id})
        lead_captured = bool(lead_exists)

        # Extract contact info from current message
        detected_email, detected_phone = extract_lead_info(message_data.message)

        # Auto-capture lead if contact info detected
        if detected_email and not lead_captured:
            name_from_history = None
            for entry in history:
                um = (entry.get("user_message") or "").strip()
                if um and not re.search(r'@|\.com|\.co|http|\d{7}', um) and len(um.split()) <= 5 and len(um) < 40:
                    ar = (entry.get("aura_response") or "").lower()
                    if "name" in ar or "who am i speaking" in ar:
                        name_from_history = um
                        break

            lead = {
                "lead_id": str(uuid.uuid4()),
                "session_id": session_id,
                "email": detected_email,
                "phone": detected_phone,
                "name": name_from_history,
                "company": None,
                "user_type": user_type,
                "source": "AURA_AI_Chat_Auto",
                "captured_at": datetime.now(timezone.utc).isoformat(),
                "conversation_history": [
                    {"user": h.get("user_message"), "aura": h.get("aura_response"), "timestamp": h.get("timestamp")}
                    for h in history
                ]
            }
            await db.aura_leads.insert_one(lead)
            await db.aura_conversations.update_many(
                {"session_id": session_id}, {"$set": {"lead_captured": True}}
            )
            lead_captured = True
            logger.info(f"AURA auto-captured lead: {detected_email} (session: {session_id})")
            import threading
            threading.Thread(target=send_aura_lead_email, args=(lead,), daemon=True).start()

        import openai
        client = openai.AsyncOpenAI(api_key=os.getenv('OPENAI_API_KEY'))

        # Build messages array for OpenAI GPT-5.2
        system_prompt = AURA_SYSTEM_PROMPT
        if message_data.page_context:
            system_prompt += f"\n\n═══ CURRENT PAGE CONTEXT ═══\nThe user is currently browsing: {message_data.page_context}\nUse this context to make your recommendations hyper-relevant. If they're on a product page, reference that specific product. If on a collection page, guide them within that collection. If on systems/configurator, offer configuration help."
        oai_messages = [{"role": "developer", "content": system_prompt}]
        oai_messages.extend(initial_messages)
        oai_messages.append({"role": "user", "content": message_data.message})

        completion = await client.chat.completions.create(
            model="gpt-5.2",
            messages=oai_messages,
            max_completion_tokens=500,
            temperature=0.7,
        )
        response = completion.choices[0].message.content

        conversation_entry = {
            "session_id": session_id,
            "user_message": message_data.message,
            "aura_response": response,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "lead_captured": lead_captured,
            "user_type": user_type,
            "stage": stage
        }
        await db.aura_conversations.insert_one(conversation_entry)

        ctas = get_ctas_for_stage(stage, lead_captured)

        return {
            "response": response,
            "session_id": session_id,
            "message_count": msg_count,
            "user_type": user_type,
            "conversation_stage": stage,
            "show_ctas": len(ctas) > 0,
            "ctas": ctas,
            "lead_captured": lead_captured,
            "detected_email": detected_email,
            "detected_phone": detected_phone,
        }

    except Exception as e:
        logger.error(f"AURA chat error: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "response": "I apologize, but I am experiencing a brief technical issue. Please try again in a moment, or reach out to our team directly at sales@lumibright.co.uk.",
                "error": str(e)
            }
        )

@api_router.post("/aura/capture-lead")
async def aura_capture_lead(lead_data: AuraLeadCapture):
    """Capture lead information from AURA conversation."""
    try:
        existing = await db.aura_leads.find_one({"session_id": lead_data.session_id})
        if existing:
            update_fields = {}
            if lead_data.email:
                update_fields["email"] = lead_data.email
            if lead_data.name:
                update_fields["name"] = lead_data.name
            if lead_data.company:
                update_fields["company"] = lead_data.company
            if lead_data.phone:
                update_fields["phone"] = lead_data.phone
            if lead_data.user_type:
                update_fields["user_type"] = lead_data.user_type
            if lead_data.project_type:
                update_fields["project_type"] = lead_data.project_type
            if update_fields:
                await db.aura_leads.update_one(
                    {"session_id": lead_data.session_id}, {"$set": update_fields}
                )
            return {"success": True, "message": "Lead updated successfully."}

        history = await db.aura_conversations.find(
            {"session_id": lead_data.session_id}
        ).sort("timestamp", 1).to_list(100)

        lead = {
            "lead_id": str(uuid.uuid4()),
            "session_id": lead_data.session_id,
            "email": lead_data.email,
            "name": lead_data.name,
            "company": lead_data.company,
            "phone": lead_data.phone,
            "user_type": lead_data.user_type,
            "project_type": lead_data.project_type,
            "source": "AURA_AI_Chat",
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "conversation_history": [
                {"user": h.get("user_message"), "aura": h.get("aura_response"), "timestamp": h.get("timestamp")}
                for h in history
            ]
        }
        await db.aura_leads.insert_one(lead)
        await db.aura_conversations.update_many(
            {"session_id": lead_data.session_id}, {"$set": {"lead_captured": True}}
        )
        logger.info(f"AURA captured lead: {lead_data.email} (session: {lead_data.session_id})")
        import threading
        threading.Thread(target=send_aura_lead_email, args=(lead,), daemon=True).start()

        return {
            "success": True,
            "message": "Thank you. Our specification team will be in touch within 24 hours."
        }

    except Exception as e:
        logger.error(f"Lead capture error: {str(e)}")
        raise HTTPException(500, f"Failed to capture lead: {str(e)}")

@api_router.get("/aura/conversation/{session_id}")
async def get_aura_conversation(session_id: str):
    """Get conversation history for a session"""
    history = await db.aura_conversations.find({
        "session_id": session_id
    }).sort("timestamp", 1).to_list(100)
    
    messages = []
    for h in history:
        if h.get("user_message"):
            messages.append({
                "type": "user",
                "content": h.get("user_message"),
                "timestamp": h.get("timestamp")
            })
        if h.get("aura_response"):
            messages.append({
                "type": "aura",
                "content": h.get("aura_response"),
                "timestamp": h.get("timestamp")
            })
    
    return {
        "session_id": session_id,
        "messages": messages
    }

# Admin endpoint to view captured leads
@api_router.get("/admin/aura-leads")
async def get_aura_leads(current_user=Depends(get_current_user)):
    """Get all leads captured by AURA"""
    leads = await db.aura_leads.find().sort("captured_at", -1).to_list(100)
    return {
        "leads": [serialize_doc(lead) for lead in leads],
        "total": len(leads)
    }


# ============= HEALTH CHECK =============

@api_router.get("/")
async def root():
    return {"message": "Lumibright CMS API", "status": "running"}



# Direct download endpoint for audit file
@api_router.get("/download-audit")
async def download_audit_file():
    """Direct download endpoint for comprehensive data audit Excel file"""
    file_path = "/app/FULL_DATABASE_AUDIT.xlsx"
    
    if not os.path.exists(file_path):
        raise HTTPException(404, "Audit file not found. Please generate it first.")
    
    from fastapi.responses import FileResponse
    return FileResponse(
        path=file_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="LUMIBRIGHT_FULL_DATABASE_AUDIT.xlsx"
    )

@api_router.get("/download-flex-pro-tronix-audit")
async def download_flex_pro_tronix_audit():
    """Download endpoint for LUMIFLEX + LUMIPRO + LUMITRONIX comprehensive system audit"""
    import glob
    
    # Priority 1: Ultra comprehensive (newest, most detailed)
    audit_files = glob.glob("/app/frontend/public/ULTRA_COMPREHENSIVE_AUDIT_*.xlsx")
    
    # Priority 2: Complete data entry file
    if not audit_files:
        audit_files = glob.glob("/app/frontend/public/COMPLETE_DATA_ENTRY_*.xlsx")
    
    # Priority 3: Comprehensive audit
    if not audit_files:
        audit_files = glob.glob("/app/frontend/public/COMPREHENSIVE_SYSTEM_AUDIT_*.xlsx")
    
    # Priority 4: Basic audit
    if not audit_files:
        audit_files = glob.glob("/app/frontend/public/FLEX_PRO_TRONIX_SYSTEM_AUDIT_*.xlsx")
    
    if not audit_files:
        raise HTTPException(404, "System audit file not found")
    
    # Filter out 0-byte corrupted files
    valid_files = [f for f in audit_files if os.path.getsize(f) > 10000]
    
    if not valid_files:
        raise HTTPException(404, "No valid audit file found")
    
    # Get the most recent valid file
    file_path = max(valid_files, key=os.path.getctime)
    
    from fastapi.responses import FileResponse
    return FileResponse(
        path=file_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="LUMIBRIGHT_ULTRA_COMPREHENSIVE_SYSTEM_AUDIT.xlsx"
    )


# ============= SYSTEMS EXCEL DOWNLOAD =============
@api_router.get("/download/systems-excel")
async def download_systems_excel():
    """Download the comprehensive systems logic Excel file"""
    from fastapi.responses import FileResponse
    file_path = "/app/backend/static/LUMIBRIGHT_SYSTEMS_LOGIC_DETAILED.xlsx"
    
    if not os.path.exists(file_path):
        raise HTTPException(404, "Systems Excel file not found")
    
    return FileResponse(
        path=file_path,
        filename="LUMIBRIGHT_SYSTEMS_LOGIC_DETAILED.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


# Include the router
app.include_router(api_router)
app.include_router(systems_router, prefix="/api")
app.include_router(configurator_admin_router)  # Admin configurator management
app.include_router(search_router)  # Phase 2: Search & Facet API
app.include_router(pim_admin_router)  # Phase 4/5: Admin, Datasheets, Governance
app.include_router(image_cdn_router, prefix="/api")

# Mount static files for serving product images locally
from fastapi.staticfiles import StaticFiles
if os.path.exists("/app/backend/static"):
    app.mount("/files", StaticFiles(directory="/app/backend/static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip compression for all API responses > 500 bytes
app.add_middleware(GZipMiddleware, minimum_size=500)

# Smart cache headers middleware
@app.middleware("http")
async def add_cache_headers(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    # Static product data — cache 10 minutes
    if path.startswith("/api/product-collections") or path.startswith("/api/product-families"):
        response.headers["Cache-Control"] = "public, max-age=600, stale-while-revalidate=300"
    # Product catalog / detail — cache 5 minutes
    elif path.startswith("/api/v2/product-catalog") or path.startswith("/api/products/"):
        response.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=120"
    # Systems config data — cache 15 minutes
    elif path.startswith("/api/systems/"):
        response.headers["Cache-Control"] = "public, max-age=900, stale-while-revalidate=300"
    # Search — short cache
    elif path.startswith("/api/search"):
        response.headers["Cache-Control"] = "public, max-age=60"
    # AURA chat — no cache (dynamic)
    elif path.startswith("/api/aura"):
        response.headers["Cache-Control"] = "no-store"
    # Default — short cache
    elif path.startswith("/api/"):
        response.headers["Cache-Control"] = "public, max-age=120"
    return response

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
