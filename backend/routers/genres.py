from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from db import get_session

router = APIRouter(prefix="/genres", tags=["Genres"])

class GenreCreate(BaseModel):
    name: str
    description: Optional[str] = None
    popularityScore: Optional[float] = 5.0
    isActive: Optional[bool] = True

class GenreUpdate(BaseModel):
    description: Optional[str] = None
    popularityScore: Optional[float] = None
    isActive: Optional[bool] = None

@router.post("")
def create_genre(g: GenreCreate):
    session = get_session()
    session.run("""
    MERGE (g:Genre {name: $name})
    SET g.description = $desc,
        g.popularityScore = $score,
        g.isActive = $isActive,
        g.createdAt = date()
    """, {"name": g.name, "desc": g.description, "score": g.popularityScore,
          "isActive": g.isActive})
    session.close()
    return {"message": "Genre created"}

@router.get("/{name}")
def get_genre(name: str):
    session = get_session()
    result = session.run("MATCH (g:Genre {name: $name}) RETURN g", {"name": name})
    record = result.single()
    session.close()
    if not record:
        raise HTTPException(status_code=404, detail="Genre not found")
    return dict(record["g"])

@router.get("")
def get_genres(
    isActive: Optional[bool] = None,
    minScore: Optional[float] = None,
    skip: int = 0,
    limit: int = 50
):
    session = get_session()
    filters = []; params = {"skip": skip, "limit": limit}
    if isActive is not None:
        filters.append("g.isActive = $isActive"); params["isActive"] = isActive
    if minScore is not None:
        filters.append("g.popularityScore >= $minScore"); params["minScore"] = minScore
    where = ("WHERE " + " AND ".join(filters)) if filters else ""
    result = session.run(
        f"MATCH (g:Genre) {where} RETURN g ORDER BY g.popularityScore DESC SKIP $skip LIMIT $limit",
        params
    )
    data = [dict(r["g"]) for r in result]
    total = session.run(f"MATCH (g:Genre) {where} RETURN count(g) AS total", params).single()["total"]
    session.close()
    return {"data": data, "total": total}

@router.get("/stats/top")
def top_genres():
    session = get_session()
    result = session.run("""
    MATCH (u:User)-[:WATCHED]->(:Content)-[:BELONGS_TO]->(g:Genre)
    RETURN g.name AS genre, g.popularityScore AS score, count(*) AS views
    ORDER BY views DESC
    LIMIT 15
    """)
    data = [r.data() for r in result]
    session.close()
    return data

@router.put("/{name}")
def update_genre(name: str, g: GenreUpdate):
    session = get_session()
    sets = []; params = {"name": name}
    if g.description is not None:
        sets.append("g.description = $desc"); params["desc"] = g.description
    if g.popularityScore is not None:
        sets.append("g.popularityScore = $score"); params["score"] = g.popularityScore
    if g.isActive is not None:
        sets.append("g.isActive = $isActive"); params["isActive"] = g.isActive
    if not sets:
        raise HTTPException(status_code=400, detail="No fields to update")
    session.run(f"MATCH (g:Genre {{name: $name}}) SET {', '.join(sets)}", params)
    session.close()
    return {"message": "Genre updated"}

@router.put("/bulk/boost-score")
def boost_genre_scores(minViews: int, boost: float):
    session = get_session()
    result = session.run("""
    MATCH (u:User)-[:WATCHED]->(:Content)-[:BELONGS_TO]->(g:Genre)
    WITH g, count(*) AS views
    WHERE views >= $minViews
    SET g.popularityScore = g.popularityScore + $boost
    RETURN count(g) AS updated
    """, {"minViews": minViews, "boost": boost})
    count = result.single()["updated"]
    session.close()
    return {"message": f"{count} genres boosted"}

@router.patch("/{name}/properties")
def add_property_to_genre(name: str, key: str, value: str):
    session = get_session()
    session.run(f"MATCH (g:Genre {{name: $name}}) SET g.`{key}` = $value",
                {"name": name, "value": value})
    session.close()
    return {"message": "Property added"}

@router.patch("/bulk/properties")
def add_property_to_genres(key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH (g:Genre) SET g.`{key}` = $value RETURN count(g) AS cnt",
        {"value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} genres"}

@router.delete("/{name}/properties/{key}")
def remove_property_from_genre(name: str, key: str):
    session = get_session()
    session.run(f"MATCH (g:Genre {{name: $name}}) REMOVE g.`{key}`", {"name": name})
    session.close()
    return {"message": "Property removed"}

@router.delete("/bulk/properties/{key}")
def remove_property_from_genres(key: str):
    session = get_session()
    result = session.run(f"MATCH (g:Genre) REMOVE g.`{key}` RETURN count(g) AS cnt")
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} genres"}

@router.delete("/{name}")
def delete_genre(name: str):
    session = get_session()
    session.run("MATCH (g:Genre {name: $name}) DETACH DELETE g", {"name": name})
    session.close()
    return {"message": "Genre deleted"}

@router.delete("/bulk/inactive")
def delete_inactive_genres():
    session = get_session()
    session.run("MATCH (g:Genre {isActive: false}) DETACH DELETE g")
    session.close()
    return {"message": "Inactive genres deleted"}
