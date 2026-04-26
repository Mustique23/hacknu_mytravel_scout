from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from backend.app.database import client
from shared.database import COLLECTIONS, DATABASE_NAME

router = APIRouter()


@router.get("/")
async def root():
    return {"status": "ok"}


@router.get("/organizations")
async def get_organizations(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    city: Optional[str] = None,
    accommodation_type: Optional[str] = None
):
    db = client[DATABASE_NAME]
    collection = db[COLLECTIONS["organizations"]]

    query = {}
    if city:
        query["city"] = {"$regex": city, "$options": "i"}
    if accommodation_type:
        query["accommodation_type"] = accommodation_type

    # Сортировка: сначала с фото, потом по рейтингу
    pipeline = [
        {"$match": query},
        {
            "$addFields": {
                "has_photos": {
                    "$cond": [
                        {"$and": [
                            {"$isArray": "$photos"},
                            {"$gt": [{"$size": "$photos"}, 0]}
                        ]},
                        1,
                        0
                    ]
                },
                "rating": {"$ifNull": ["$reviews.rating", 0]}
            }
        },
        {"$sort": {"has_photos": -1, "rating": -1}},
        {"$skip": skip},
        {"$limit": limit}
    ]

    organizations = []
    async for doc in collection.aggregate(pipeline):
        doc["_id"] = str(doc["_id"])
        organizations.append(doc)

    total = await collection.count_documents(query)

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": organizations
    }


@router.get("/organizations/{organization_id}")
async def get_organization(organization_id: str):
    db = client[DATABASE_NAME]
    collection = db[COLLECTIONS["organizations"]]

    org = await collection.find_one({"organization_id": organization_id})

    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    org["_id"] = str(org["_id"])
    return org


@router.get("/raw-data")
async def get_raw_data(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100)
):
    db = client[DATABASE_NAME]
    collection = db[COLLECTIONS["raw_data"]]

    cursor = collection.find().skip(skip).limit(limit)
    raw_data = []

    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        raw_data.append(doc)

    total = await collection.count_documents({})

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": raw_data
    }


@router.get("/stats")
async def get_stats():
    db = client[DATABASE_NAME]

    raw_count = await db[COLLECTIONS["raw_data"]].count_documents({})
    org_count = await db[COLLECTIONS["organizations"]].count_documents({})

    pipeline = [
        {"$group": {"_id": "$source", "count": {"$sum": 1}}}
    ]
    sources = []
    async for doc in db[COLLECTIONS["raw_data"]].aggregate(pipeline):
        sources.append({"source": doc["_id"], "count": doc["count"]})

    return {
        "raw_data_count": raw_count,
        "organizations_count": org_count,
        "sources": sources
    }
