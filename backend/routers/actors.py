from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from db import get_session

router = APIRouter(prefix="/actors", tags=["Actors"])

class ActorCreate(BaseModel):
    name: str
    nationality: Optional[str] = None
    birthYear: Optional[int] = None
    awards: Optional[List[str]] = []
    isActive: Optional[bool] = True

class ActorUpdate(BaseModel):
    nationality: Optional[str] = None
    birthYear: Optional[int] = None
    awards: Optional[List[str]] = None
    isActive: Optional[bool] = None

# CREATE
@router.post("")
def create_actor(a: ActorCreate):
    session = get_session()
    session.run("""
    MERGE (a:Actor {name: $name})
    SET a.nationality = $nat,
        a.birthYear = $birth,
        a.awards = $awards,
        a.isActive = $isActive
    """, {"name": a.name, "nat": a.nationality, "birth": a.birthYear,
          "awards": a.awards, "isActive": a.isActive})
    session.close()
    return {"message": "Actor created"}

# READ - 1
@router.get("/{name}")
def get_actor(name: str):
    session = get_session()
    result = session.run("MATCH (a:Actor {name: $name}) RETURN a", {"name": name})
    record = result.single()
    session.close()
    if not record:
        raise HTTPException(status_code=404, detail="Actor not found")
    return dict(record["a"])

# READ - many with filters
@router.get("")
def get_actors(
    nationality: Optional[str] = None,
    isActive: Optional[bool] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20
):
    session = get_session()
    filters = []; params = {"skip": skip, "limit": limit}
    if nationality:
        filters.append("a.nationality = $nat"); params["nat"] = nationality
    if isActive is not None:
        filters.append("a.isActive = $isActive"); params["isActive"] = isActive
    if search:
        filters.append("toLower(a.name) CONTAINS toLower($search)"); params["search"] = search
    where = ("WHERE " + " AND ".join(filters)) if filters else ""
    result = session.run(f"MATCH (a:Actor) {where} RETURN a SKIP $skip LIMIT $limit", params)
    data = [dict(r["a"]) for r in result]
    total = session.run(f"MATCH (a:Actor) {where} RETURN count(a) AS total", params).single()["total"]
    session.close()
    return {"data": data, "total": total}

# READ - aggregation: top actors by content count
@router.get("/stats/top")
def top_actors():
    session = get_session()
    result = session.run("""
    MATCH (a:Actor)-[:ACTED_IN]->(c:Content)
    RETURN a.name AS actor, a.nationality AS nationality, count(c) AS appearances
    ORDER BY appearances DESC
    LIMIT 20
    """)
    data = [r.data() for r in result]
    session.close()
    return data

# UPDATE - 1
@router.put("/{name}")
def update_actor(name: str, a: ActorUpdate):
    session = get_session()
    sets = []; params = {"name": name}
    if a.nationality is not None:
        sets.append("a.nationality = $nat"); params["nat"] = a.nationality
    if a.birthYear is not None:
        sets.append("a.birthYear = $birth"); params["birth"] = a.birthYear
    if a.awards is not None:
        sets.append("a.awards = $awards"); params["awards"] = a.awards
    if a.isActive is not None:
        sets.append("a.isActive = $isActive"); params["isActive"] = a.isActive
    if not sets:
        raise HTTPException(status_code=400, detail="No fields to update")
    session.run(f"MATCH (a:Actor {{name: $name}}) SET {', '.join(sets)}", params)
    session.close()
    return {"message": "Actor updated"}

# UPDATE - multiple: deactivate all actors from a nationality
@router.put("/bulk/deactivate")
def deactivate_actors_by_nationality(nationality: str):
    session = get_session()
    result = session.run("""
    MATCH (a:Actor {nationality: $nat})
    SET a.isActive = false
    RETURN count(a) AS updated
    """, {"nat": nationality})
    count = result.single()["updated"]
    session.close()
    return {"message": f"{count} actors deactivated"}

# ADD property - 1
@router.patch("/{name}/properties")
def add_property_to_actor(name: str, key: str, value: str):
    session = get_session()
    session.run(f"MATCH (a:Actor {{name: $name}}) SET a.`{key}` = $value",
                {"name": name, "value": value})
    session.close()
    return {"message": "Property added"}

# ADD property - multiple
@router.patch("/bulk/properties")
def add_property_to_actors(nationality: str, key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH (a:Actor {{nationality: $nat}}) SET a.`{key}` = $value RETURN count(a) AS cnt",
        {"nat": nationality, "value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} actors"}

# REMOVE property - 1
@router.delete("/{name}/properties/{key}")
def remove_property_from_actor(name: str, key: str):
    session = get_session()
    session.run(f"MATCH (a:Actor {{name: $name}}) REMOVE a.`{key}`", {"name": name})
    session.close()
    return {"message": "Property removed"}

# REMOVE property - multiple
@router.delete("/bulk/properties/{key}")
def remove_property_from_actors(key: str, nationality: str):
    session = get_session()
    result = session.run(
        f"MATCH (a:Actor {{nationality: $nat}}) REMOVE a.`{key}` RETURN count(a) AS cnt",
        {"nat": nationality}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} actors"}

# DELETE - 1
@router.delete("/{name}")
def delete_actor(name: str):
    session = get_session()
    session.run("MATCH (a:Actor {name: $name}) DETACH DELETE a", {"name": name})
    session.close()
    return {"message": "Actor deleted"}

# DELETE - multiple (inactive)
@router.delete("/bulk/inactive")
def delete_inactive_actors():
    session = get_session()
    session.run("MATCH (a:Actor {isActive: false}) DETACH DELETE a")
    session.close()
    return {"message": "Inactive actors deleted"}
