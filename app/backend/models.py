from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import uuid


def utc_now():
    return datetime.now(timezone.utc)


def serialize_doc(doc):
    """Serialize MongoDB document for JSON response"""
    if doc is None:
        return None
    if isinstance(doc, list):
        return [serialize_doc(d) for d in doc]
    result = {}
    for key, value in doc.items():
        if key == "_id":
            result[key] = str(value)
        elif isinstance(value, datetime):
            result[key] = value.isoformat()
        elif isinstance(value, dict):
            result[key] = serialize_doc(value)
        elif isinstance(value, list):
            result[key] = [serialize_doc(v) if isinstance(v, dict) else (v.isoformat() if isinstance(v, datetime) else v) for v in value]
        else:
            result[key] = value
    return result


# Auth Models
class UserCreate(BaseModel):
    email: str
    password: str
    name: str = "Admin"


# Product Models
class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    short_description: Optional[str] = None
    sku: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    brand_slug: Optional[str] = None
    price: Optional[str] = None
    specs: Optional[Dict[str, Any]] = None
    structured_specs: Optional[Dict[str, Any]] = None
    images: Optional[List[str]] = None
    options: Optional[List[Dict[str, Any]]] = None
    status: Optional[str] = None  # draft, published, archived
    ai_description: Optional[str] = None
    ai_datasheet: Optional[str] = None
    ai_structured_specs: Optional[Dict[str, Any]] = None


class BrandCreate(BaseModel):
    name: str
    slug: str
    description: Optional[str] = ""
    image_url: Optional[str] = ""


class CategoryCreate(BaseModel):
    name: str
    slug: str
    brand_slug: str
    description: Optional[str] = ""
    image_url: Optional[str] = ""


class ImportJobCreate(BaseModel):
    brand_slugs: Optional[List[str]] = None  # None means all
    max_products_per_subcategory: int = 60
    fetch_details: bool = True
    max_detail_products: int = 10


class AIGenerateRequest(BaseModel):
    product_id: str
    generation_type: str  # description, datasheet, structured_specs
    custom_prompt: Optional[str] = None


# Content Models (Phase 5)

class ProductReference(BaseModel):
    """Reference to a product used in projects/news"""
    product_id: str
    sku: str = ""
    name: str = ""


class ProjectCreate(BaseModel):
    title: str
    slug: str
    excerpt: Optional[str] = ""
    content: Optional[str] = ""  # Rich text/Markdown
    featured_image: Optional[str] = ""
    gallery_images: List[str] = []
    # Detailed fields
    location: Optional[str] = ""  # "City, Country"
    architect_designer: Optional[str] = ""
    completion_date: Optional[str] = None  # ISO date string
    sector: Optional[str] = ""  # Retail, Hospitality, Office, Residential, Exterior
    challenge: Optional[str] = ""  # Rich text/MD
    solution: Optional[str] = ""  # Rich text/MD
    products_used: List[ProductReference] = []
    # Meta
    is_featured: bool = False
    published: bool = False
    published_at: Optional[str] = None


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    excerpt: Optional[str] = None
    content: Optional[str] = None
    featured_image: Optional[str] = None
    gallery_images: Optional[List[str]] = None
    location: Optional[str] = None
    architect_designer: Optional[str] = None
    completion_date: Optional[str] = None
    sector: Optional[str] = None
    challenge: Optional[str] = None
    solution: Optional[str] = None
    products_used: Optional[List[ProductReference]] = None
    is_featured: Optional[bool] = None
    published: Optional[bool] = None
    published_at: Optional[str] = None


class DownloadCreate(BaseModel):
    title: str
    slug: str
    description: Optional[str] = ""
    file_url: str  # URL or path to file
    file_type: str  # pdf, dwg, ies, ldt, revit, etc
    file_size: Optional[int] = None  # bytes
    thumbnail_url: Optional[str] = ""
    # Categories: Catalogue, Planning Aids, Certificates, Sustainability, EPD, Other
    category: str = "Other"
    tags: List[str] = []
    # Optional linkage
    brand: Optional[str] = None
    product_family: Optional[str] = None
    product_id: Optional[str] = None
    # Meta
    published: bool = False
    published_at: Optional[str] = None


class DownloadUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    file_url: Optional[str] = None
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    thumbnail_url: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    brand: Optional[str] = None
    product_family: Optional[str] = None
    product_id: Optional[str] = None
    published: Optional[bool] = None
    published_at: Optional[str] = None


class Attachment(BaseModel):
    """Attachment for news posts"""
    title: str
    file_url: str
    file_type: str
    file_size: Optional[int] = None


class NewsPostCreate(BaseModel):
    title: str
    slug: str
    excerpt: Optional[str] = ""
    content: str  # Rich text/Markdown
    featured_image: Optional[str] = ""
    gallery_images: List[str] = []
    categories: List[str] = []
    tags: List[str] = []
    related_products: List[ProductReference] = []
    attachments: List[Attachment] = []
    # Meta
    published: bool = False
    published_at: Optional[str] = None


class NewsPostUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    excerpt: Optional[str] = None
    content: Optional[str] = None
    featured_image: Optional[str] = None
    gallery_images: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    related_products: Optional[List[ProductReference]] = None
    attachments: Optional[List[Attachment]] = None
    published: Optional[bool] = None
    published_at: Optional[str] = None


# Brochure Request Models
class BrochureRequestCreate(BaseModel):
    brochure_id: int = Field(..., description="ID from cataloguesData.js")
    brochure_title: str = Field(..., min_length=1, max_length=500)
    brochure_type: str = Field(..., description="catalogues, quickbooks, or publications")
    
    # User details
    name: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., min_length=1, max_length=200)
    company: Optional[str] = Field(None, max_length=200)
    phone: Optional[str] = Field(None, max_length=50)
    message: Optional[str] = Field(None, max_length=1000)
    
    # Metadata
    source_url: Optional[str] = None


class BrochureRequestResponse(BaseModel):
    id: str
    brochure_id: int
    brochure_title: str
    brochure_type: str
    name: str
    email: str
    company: Optional[str] = None
    phone: Optional[str] = None
    message: Optional[str] = None
    status: str = "new"  # new, contacted, closed
    notes: Optional[str] = None
    created_at: str
    updated_at: Optional[str] = None
