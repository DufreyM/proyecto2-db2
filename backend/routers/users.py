from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from db import get_session

router = APIRouter(prefix="/users", tags=["Users"])

class UserCreate(BaseModel):
    userId: int
    name: str
    age: Optional[int] = None
    country: Optional[str] = None
    preferences: Optional[List[str]] = []
    isActive: Optional[bool] = True

class UserUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    country: Optional[str] = None
    preferences: Optional[List[str]] = None
    isActive: Optional[bool] = None

# CREATE - 1 label
@router.post("")
def create_user(user: UserCreate):
    session = get_session()
    session.run("""
    MERGE (u:User {userId: $id})
    SET u.name = $name,
        u.age = $age,
        u.country = $country,
        u.preferences = $prefs,
        u.isActive = $isActive,
        u.createdAt = date()
    """, {"id": user.userId, "name": user.name, "age": user.age,
          "country": user.country, "prefs": user.preferences, "isActive": user.isActive})
    session.close()
    return {"message": "User created", "userId": user.userId}

# CREATE - 2+ labels (User:Premium)
@router.post("/premium")
def create_premium_user(user: UserCreate):
    session = get_session()
    session.run("""
    CREATE (u:User:Premium {
        userId: $id,
        name: $name,
        age: $age,
        country: $country,
        preferences: $prefs,
        isActive: $isActive,
        createdAt: date()
    })
    """, {"id": user.userId, "name": user.name, "age": user.age,
          "country": user.country, "prefs": user.preferences, "isActive": user.isActive})
    session.close()
    return {"message": "Premium user created", "userId": user.userId}

# READ - 1 user
@router.get("/{userId}")
def get_user(userId: int):
    session = get_session()
    result = session.run("MATCH (u:User {userId: $id}) RETURN u", {"id": userId})
    record = result.single()
    session.close()
    if not record:
        raise HTTPException(status_code=404, detail="User not found")
    return dict(record["u"])

# READ - many users with filter
@router.get("")
def get_users(
    country: Optional[str] = None,
    isActive: Optional[bool] = None,
    minAge: Optional[int] = None,
    maxAge: Optional[int] = None,
    skip: int = 0,
    limit: int = 20
):
    session = get_session()
    filters = []
    params = {"skip": skip, "limit": limit}
    if country:
        filters.append("u.country = $country")
        params["country"] = country
    if isActive is not None:
        filters.append("u.isActive = $isActive")
        params["isActive"] = isActive
    if minAge is not None:
        filters.append("u.age >= $minAge")
        params["minAge"] = minAge
    if maxAge is not None:
        filters.append("u.age <= $maxAge")
        params["maxAge"] = maxAge
    where = ("WHERE " + " AND ".join(filters)) if filters else ""
    query = f"MATCH (u:User) {where} RETURN u SKIP $skip LIMIT $limit"
    result = session.run(query, params)
    data = [dict(r["u"]) for r in result]
    session.close()
    return data

# READ - aggregation
@router.get("/stats/summary")
def users_summary():
    session = get_session()
    result = session.run("""
    MATCH (u:User)
    RETURN count(u) AS total,
           avg(u.age) AS avgAge,
           count(CASE WHEN u.isActive THEN 1 END) AS activeCount,
           count(CASE WHEN 'Premium' IN labels(u) THEN 1 END) AS premiumCount
    """)
    record = result.single()
    session.close()
    return record.data()

# UPDATE - 1 user
@router.put("/{userId}")
def update_user(userId: int, user: UserUpdate):
    session = get_session()
    sets = []
    params = {"id": userId}
    if user.name is not None:
        sets.append("u.name = $name"); params["name"] = user.name
    if user.age is not None:
        sets.append("u.age = $age"); params["age"] = user.age
    if user.country is not None:
        sets.append("u.country = $country"); params["country"] = user.country
    if user.preferences is not None:
        sets.append("u.preferences = $prefs"); params["prefs"] = user.preferences
    if user.isActive is not None:
        sets.append("u.isActive = $isActive"); params["isActive"] = user.isActive
    if not sets:
        raise HTTPException(status_code=400, detail="No fields to update")
    session.run(f"MATCH (u:User {{userId: $id}}) SET {', '.join(sets)}", params)
    session.close()
    return {"message": "User updated"}

# UPDATE - multiple users by country
@router.put("/bulk/by-country")
def update_users_by_country(country: str, isActive: bool):
    session = get_session()
    result = session.run("""
    MATCH (u:User {country: $country})
    SET u.isActive = $isActive
    RETURN count(u) AS updated
    """, {"country": country, "isActive": isActive})
    count = result.single()["updated"]
    session.close()
    return {"message": f"{count} users updated"}

# ADD property - 1 user
@router.patch("/{userId}/properties")
def add_property_to_user(userId: int, key: str, value: str):
    session = get_session()
    session.run(f"MATCH (u:User {{userId: $id}}) SET u.`{key}` = $value",
                {"id": userId, "value": value})
    session.close()
    return {"message": "Property added"}

# ADD property - multiple users
@router.patch("/bulk/properties")
def add_property_to_users(country: str, key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH (u:User {{country: $country}}) SET u.`{key}` = $value RETURN count(u) AS cnt",
        {"country": country, "value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} users"}

# REMOVE property - 1 user
@router.delete("/{userId}/properties/{key}")
def remove_property_from_user(userId: int, key: str):
    session = get_session()
    session.run(f"MATCH (u:User {{userId: $id}}) REMOVE u.`{key}`", {"id": userId})
    session.close()
    return {"message": "Property removed"}

# REMOVE property - multiple users
@router.delete("/bulk/properties/{key}")
def remove_property_from_users(key: str, country: str):
    session = get_session()
    result = session.run(
        f"MATCH (u:User {{country: $country}}) REMOVE u.`{key}` RETURN count(u) AS cnt",
        {"country": country}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} users"}

# DELETE - 1 user
@router.delete("/{userId}")
def delete_user(userId: int):
    session = get_session()
    session.run("MATCH (u:User {userId: $id}) DETACH DELETE u", {"id": userId})
    session.close()
    return {"message": "User deleted"}

# DELETE - multiple users (inactive)
@router.delete("/bulk/inactive")
def delete_inactive_users():
    session = get_session()
    result = session.run("""
    MATCH (u:User {isActive: false})
    DETACH DELETE u
    RETURN count(u) AS deleted
    """)
    # count is lost after delete, return message
    session.close()
    return {"message": "Inactive users deleted"}
