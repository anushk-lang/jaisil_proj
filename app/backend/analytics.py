"""
Analytics System for Compatible Accessories Feature
Tracks user interactions, click-through rates, and business metrics
"""

from datetime import datetime, timezone
from typing import Dict, List, Optional
from pydantic import BaseModel
from enum import Enum

# ============================================================================
# EVENT MODELS
# ============================================================================

class AccessoryEventType(str, Enum):
    """Types of accessory-related events"""
    SECTION_VIEW = "section_view"              # User saw accessories section
    ACCESSORY_CLICK = "accessory_click"        # User clicked an accessory card
    CATEGORY_EXPAND = "category_expand"        # User expanded a category
    CATEGORY_COLLAPSE = "category_collapse"    # User collapsed a category
    VIEW_ALL_CLICK = "view_all_click"          # User clicked "View All" button
    ACCESSORY_DETAIL_VIEW = "accessory_detail_view"  # User landed on accessory page from main product

class AccessoryAnalyticsEvent(BaseModel):
    """Event model for accessory analytics"""
    event_type: AccessoryEventType
    timestamp: datetime
    
    # Product context
    product_id: str
    product_name: Optional[str] = None
    product_category: Optional[str] = None
    
    # Accessory context (if applicable)
    accessory_id: Optional[str] = None
    accessory_name: Optional[str] = None
    accessory_type: Optional[str] = None
    compatibility_score: Optional[float] = None
    
    # User context
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    # Metadata
    accessories_shown: Optional[int] = None
    category_name: Optional[str] = None
    position_in_list: Optional[int] = None  # Position of clicked accessory

# ============================================================================
# ANALYTICS COLLECTION FUNCTIONS
# ============================================================================

async def track_accessory_event(db, event: AccessoryAnalyticsEvent):
    """
    Store analytics event in database
    """
    event_doc = {
        **event.dict(),
        "created_at": datetime.now(timezone.utc)
    }
    await db.accessory_analytics.insert_one(event_doc)

async def get_accessory_metrics(
    db,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    product_id: Optional[str] = None
) -> Dict:
    """
    Calculate key metrics for accessory feature
    """
    # Build query
    query = {}
    if start_date or end_date:
        query["timestamp"] = {}
        if start_date:
            query["timestamp"]["$gte"] = start_date
        if end_date:
            query["timestamp"]["$lte"] = end_date
    if product_id:
        query["product_id"] = product_id
    
    # Aggregate metrics
    pipeline = [
        {"$match": query},
        {"$group": {
            "_id": "$event_type",
            "count": {"$sum": 1},
            "unique_sessions": {"$addToSet": "$session_id"},
            "unique_products": {"$addToSet": "$product_id"}
        }}
    ]
    
    results = await db.accessory_analytics.aggregate(pipeline).to_list(None)
    
    # Process results
    metrics = {
        "total_section_views": 0,
        "total_clicks": 0,
        "total_expansions": 0,
        "unique_sessions": set(),
        "unique_products": set(),
        "click_through_rate": 0.0
    }
    
    for result in results:
        event_type = result["_id"]
        count = result["count"]
        
        if event_type == AccessoryEventType.SECTION_VIEW:
            metrics["total_section_views"] = count
        elif event_type == AccessoryEventType.ACCESSORY_CLICK:
            metrics["total_clicks"] = count
        elif event_type == AccessoryEventType.CATEGORY_EXPAND:
            metrics["total_expansions"] = count
        
        metrics["unique_sessions"].update(result["unique_sessions"])
        metrics["unique_products"].update(result["unique_products"])
    
    # Calculate CTR
    if metrics["total_section_views"] > 0:
        metrics["click_through_rate"] = (
            metrics["total_clicks"] / metrics["total_section_views"]
        ) * 100
    
    # Convert sets to counts
    metrics["unique_sessions"] = len(metrics["unique_sessions"])
    metrics["unique_products"] = len(metrics["unique_products"])
    
    return metrics

async def get_top_accessories(
    db,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 10
) -> List[Dict]:
    """
    Get most clicked accessories
    """
    query = {"event_type": AccessoryEventType.ACCESSORY_CLICK}
    if start_date or end_date:
        query["timestamp"] = {}
        if start_date:
            query["timestamp"]["$gte"] = start_date
        if end_date:
            query["timestamp"]["$lte"] = end_date
    
    pipeline = [
        {"$match": query},
        {"$group": {
            "_id": "$accessory_id",
            "accessory_name": {"$first": "$accessory_name"},
            "accessory_type": {"$first": "$accessory_type"},
            "click_count": {"$sum": 1},
            "avg_compatibility_score": {"$avg": "$compatibility_score"}
        }},
        {"$sort": {"click_count": -1}},
        {"$limit": limit}
    ]
    
    results = await db.accessory_analytics.aggregate(pipeline).to_list(None)
    return results

async def get_product_accessory_performance(
    db,
    product_id: str
) -> Dict:
    """
    Get accessory performance for specific product
    """
    # Count views
    views = await db.accessory_analytics.count_documents({
        "product_id": product_id,
        "event_type": AccessoryEventType.SECTION_VIEW
    })
    
    # Count clicks
    clicks = await db.accessory_analytics.count_documents({
        "product_id": product_id,
        "event_type": AccessoryEventType.ACCESSORY_CLICK
    })
    
    # Get clicked accessories breakdown
    pipeline = [
        {
            "$match": {
                "product_id": product_id,
                "event_type": AccessoryEventType.ACCESSORY_CLICK
            }
        },
        {
            "$group": {
                "_id": "$accessory_type",
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"count": -1}}
    ]
    
    accessory_breakdown = await db.accessory_analytics.aggregate(pipeline).to_list(None)
    
    return {
        "product_id": product_id,
        "section_views": views,
        "accessory_clicks": clicks,
        "click_through_rate": (clicks / views * 100) if views > 0 else 0,
        "accessory_type_breakdown": accessory_breakdown
    }

# ============================================================================
# REAL-TIME METRICS AGGREGATION
# ============================================================================

async def get_realtime_dashboard(db) -> Dict:
    """
    Get real-time dashboard metrics for the last 24 hours
    """
    from datetime import timedelta
    
    now = datetime.now(timezone.utc)
    last_24h = now - timedelta(hours=24)
    last_7d = now - timedelta(days=7)
    
    # Get 24h metrics
    metrics_24h = await get_accessory_metrics(db, start_date=last_24h, end_date=now)
    
    # Get 7d metrics for comparison
    metrics_7d = await get_accessory_metrics(db, start_date=last_7d, end_date=now)
    
    # Get top accessories (last 7 days)
    top_accessories = await get_top_accessories(db, start_date=last_7d, limit=10)
    
    # Get hourly breakdown for last 24h
    hourly_pipeline = [
        {"$match": {
            "timestamp": {"$gte": last_24h},
            "event_type": {"$in": [
                AccessoryEventType.SECTION_VIEW,
                AccessoryEventType.ACCESSORY_CLICK
            ]}
        }},
        {"$group": {
            "_id": {
                "hour": {"$hour": "$timestamp"},
                "event_type": "$event_type"
            },
            "count": {"$sum": 1}
        }},
        {"$sort": {"_id.hour": 1}}
    ]
    
    hourly_data = await db.accessory_analytics.aggregate(hourly_pipeline).to_list(None)
    
    return {
        "last_24_hours": metrics_24h,
        "last_7_days": metrics_7d,
        "top_accessories": top_accessories,
        "hourly_breakdown": hourly_data,
        "generated_at": now.isoformat()
    }

# ============================================================================
# BUSINESS METRICS
# ============================================================================

async def calculate_accessory_attach_rate(
    db,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> Dict:
    """
    Calculate accessory attach rate
    (% of product views that result in accessory views/clicks)
    
    Note: This requires order/cart data integration (Phase 2)
    For now, we calculate engagement rate
    """
    query = {}
    if start_date or end_date:
        query["timestamp"] = {}
        if start_date:
            query["timestamp"]["$gte"] = start_date
        if end_date:
            query["timestamp"]["$lte"] = end_date
    
    # Count unique sessions that viewed accessories
    sessions_with_views = await db.accessory_analytics.distinct(
        "session_id",
        {**query, "event_type": AccessoryEventType.SECTION_VIEW}
    )
    
    # Count unique sessions that clicked accessories
    sessions_with_clicks = await db.accessory_analytics.distinct(
        "session_id",
        {**query, "event_type": AccessoryEventType.ACCESSORY_CLICK}
    )
    
    # Engagement rate
    engagement_rate = 0.0
    if len(sessions_with_views) > 0:
        engagement_rate = (len(sessions_with_clicks) / len(sessions_with_views)) * 100
    
    return {
        "total_sessions": len(sessions_with_views),
        "sessions_with_clicks": len(sessions_with_clicks),
        "engagement_rate": round(engagement_rate, 2),
        "note": "Full attach rate requires cart/order integration"
    }
