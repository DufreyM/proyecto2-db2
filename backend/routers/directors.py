from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from db import get_session

router = APIRouter(prefix="/directors", tags=["Directors"])

class DirectorCreate(BaseModel):
    name: str
    nationality: Optional[str] = None
    experienceYears: Optional[int] = None
    awards: Optional[List[str]] = []
    isActive: Optional[bool] = True

class DirectorUpdate(BaseModel):
    nationality: Optional[str] = None
    experienceYears: Optional[int] = None
    awards: Optional[List[str]] = None
    isActive: Optional[bool] = None

@router.post("")
def create_director(d: DirectorCreate):
    session = get_session()
    session.run("""
    MERGE (d:Director {name: $name})
    SET d.nationality = $nat,
        d.experienceYears = $exp,
        d.awards = $awards,
        d.isActive = $isActive
    """, {"name": d.name, "nat": d.nationality, "exp": d.experienceYears,
          "awards": d.awards, "isActive": d.isActive})
    session.close()
    return {"message": "Director created"}

@router.get("/{name}")
def get_director(name: str):
    session = get_session()
    result = session.run("MATCH (d:Director {name: $name}) RETURN d", {"name": name})
    record = result.single()
    session.close()
    if not record:
        raise HTTPException(status_code=404, detail="Director not found")
    return dict(record["d"])

@router.get("")
def get_directors(
    nationality: Optional[str] = None,
    isActive: Optional[bool] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20
):
    session = get_session()
    filters = []; params = {"skip": skip, "limit": limit}
    if nationality:
        filters.append("d.nationality = $nat"); params["nat"] = nationality
    if isActive is not None:
        filters.append("d.isActive = $isActive"); params["isActive"] = isActive
    if search:
        filters.append("toLower(d.name) CONTAINS toLower($search)"); params["search"] = search
    where = ("WHERE " + " AND ".join(filters)) if filters else ""
    result = session.run(f"MATCH (d:Director) {where} RETURN d SKIP $skip LIMIT $limit", params)
    data = [dict(r["d"]) for r in result]
    total = session.run(f"MATCH (d:Director) {where} RETURN count(d) AS total", params).single()["total"]
    session.close()
    return {"data": data, "total": total}

@router.get("/stats/top")
def top_directors():
    session = get_session()
    result = session.run("""
    MATCH (d:Director)-[:DIRECTED]->(c:Content)
    RETURN d.name AS director, d.nationality AS nationality,
           count(c) AS titles, sum(size(d.awards)) AS totalAwards
    ORDER BY titles DESC
    LIMIT 20
    """)
    data = [r.data() for r in result]
    session.close()
    return data

@router.put("/{name}")
def update_director(name: str, d: DirectorUpdate):
    session = get_session()
    sets = []; params = {"name": name}
    if d.nationality is not None:
        sets.append("d.nationality = $nat"); params["nat"] = d.nationality
    if d.experienceYears is not None:
        sets.append("d.experienceYears = $exp"); params["exp"] = d.experienceYears
    if d.awards is not None:
        sets.append("d.awards = $awards"); params["awards"] = d.awards
    if d.isActive is not None:
        sets.append("d.isActive = $isActive"); params["isActive"] = d.isActive
    if not sets:
        raise HTTPException(status_code=400, detail="No fields to update")
    session.run(f"MATCH (d:Director {{name: $name}}) SET {', '.join(sets)}", params)
    session.close()
    return {"message": "Director updated"}

@router.put("/bulk/deactivate")
def deactivate_directors_by_nationality(nationality: str):
    session = get_session()
    result = session.run("""
    MATCH (d:Director {nationality: $nat})
    SET d.isActive = false
    RETURN count(d) AS updated
    """, {"nat": nationality})
    count = result.single()["updated"]
    session.close()
    return {"message": f"{count} directors deactivated"}

@router.patch("/{name}/properties")
def add_property_to_director(name: str, key: str, value: str):
    session = get_session()
    session.run(f"MATCH (d:Director {{name: $name}}) SET d.`{key}` = $value",
                {"name": name, "value": value})
    session.close()
    return {"message": "Property added"}

@router.patch("/bulk/properties")
def add_property_to_directors(nationality: str, key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH (d:Director {{nationality: $nat}}) SET d.`{key}` = $value RETURN count(d) AS cnt",
        {"nat": nationality, "value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} directors"}

@router.delete("/{name}/properties/{key}")
def remove_property_from_director(name: str, key: str):
    session = get_session()
    session.run(f"MATCH (d:Director {{name: $name}}) REMOVE d.`{key}`", {"name": name})
    session.close()
    return {"message": "Property removed"}

@router.delete("/bulk/properties/{key}")
def remove_property_from_directors(key: str, nationality: str):
    session = get_session()
    result = session.run(
        f"MATCH (d:Director {{nationality: $nat}}) REMOVE d.`{key}` RETURN count(d) AS cnt",
        {"nat": nationality}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} directors"}

@router.delete("/{name}")
def delete_director(name: str):
    session = get_session()
    session.run("MATCH (d:Director {name: $name}) DETACH DELETE d", {"name": name})
    session.close()
    return {"message": "Director deleted"}

@router.delete("/bulk/inactive")
def delete_inactive_directors():
    session = get_session()
    session.run("MATCH (d:Director {isActive: false}) DETACH DELETE d")
    session.close()
    return {"message": "Inactive directors deleted"}
