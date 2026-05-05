from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from db import get_session

router = APIRouter(prefix="/content", tags=["Content"])

class ContentCreate(BaseModel):
    showId: str
    title: str
    type: str  # "Movie" | "TV Show"
    releaseYear: int
    rating: Optional[str] = "NR"
    duration: Optional[str] = None
    country: Optional[str] = None

class ContentUpdate(BaseModel):
    title: Optional[str] = None
    type: Optional[str] = None
    releaseYear: Optional[int] = None
    rating: Optional[str] = None
    duration: Optional[str] = None

# CREATE - 1 label, 5+ properties
@router.post("")
def create_content(c: ContentCreate):
    session = get_session()
    session.run("""
    MERGE (c:Content {showId: $id})
    SET c.title = $title,
        c.type = $type,
        c.releaseYear = $year,
        c.rating = $rating,
        c.duration = $duration,
        c.country = $country,
        c.dateAdded = date()
    """, {"id": c.showId, "title": c.title, "type": c.type, "year": c.releaseYear,
          "rating": c.rating, "duration": c.duration, "country": c.country})
    session.close()
    return {"message": "Content created", "showId": c.showId}

# READ - 1 content
@router.get("/{showId}")
def get_content(showId: str):
    session = get_session()
    result = session.run("MATCH (c:Content {showId: $id}) RETURN c", {"id": showId})
    record = result.single()
    session.close()
    if not record:
        raise HTTPException(status_code=404, detail="Content not found")
    return dict(record["c"])

# READ - many with filters + pagination
@router.get("")
def get_contents(
    type: Optional[str] = None,
    genre: Optional[str] = None,
    minYear: Optional[int] = None,
    maxYear: Optional[int] = None,
    country: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20
):
    session = get_session()
    params = {"skip": skip, "limit": limit}
    filters = []
    match_genre = ""

    if type:
        filters.append("c.type = $type"); params["type"] = type
    if minYear:
        filters.append("c.releaseYear >= $minYear"); params["minYear"] = minYear
    if maxYear:
        filters.append("c.releaseYear <= $maxYear"); params["maxYear"] = maxYear
    if country:
        filters.append("c.country CONTAINS $country"); params["country"] = country
    if search:
        filters.append("toLower(c.title) CONTAINS toLower($search)"); params["search"] = search
    if genre:
        match_genre = "-[:BELONGS_TO]->(g:Genre {name: $genre})"
        params["genre"] = genre

    where = ("WHERE " + " AND ".join(filters)) if filters else ""
    query = f"""
    MATCH (c:Content){match_genre}
    {where}
    RETURN c
    ORDER BY c.releaseYear DESC
    SKIP $skip LIMIT $limit
    """
    result = session.run(query, params)
    data = [dict(r["c"]) for r in result]

    count_query = f"""
    MATCH (c:Content){match_genre}
    {where}
    RETURN count(c) AS total
    """
    total = session.run(count_query, params).single()["total"]
    session.close()
    return {"data": data, "total": total, "skip": skip, "limit": limit}

# READ - aggregations
@router.get("/stats/by-type")
def content_by_type():
    session = get_session()
    result = session.run("""
    MATCH (c:Content)
    RETURN c.type AS type, count(c) AS count
    ORDER BY count DESC
    """)
    data = [r.data() for r in result]
    session.close()
    return data

@router.get("/stats/by-year")
def content_by_year():
    session = get_session()
    result = session.run("""
    MATCH (c:Content)
    RETURN c.releaseYear AS year, count(c) AS count
    ORDER BY year DESC
    LIMIT 20
    """)
    data = [r.data() for r in result]
    session.close()
    return data

@router.get("/stats/top-watched")
def top_watched_content():
    session = get_session()
    result = session.run("""
    MATCH (u:User)-[:WATCHED]->(c:Content)
    RETURN c.title AS title, c.type AS type, count(u) AS views
    ORDER BY views DESC
    LIMIT 20
    """)
    data = [r.data() for r in result]
    session.close()
    return data

# UPDATE - 1 content
@router.put("/{showId}")
def update_content(showId: str, c: ContentUpdate):
    session = get_session()
    sets = []; params = {"id": showId}
    if c.title is not None:
        sets.append("c.title = $title"); params["title"] = c.title
    if c.type is not None:
        sets.append("c.type = $type"); params["type"] = c.type
    if c.releaseYear is not None:
        sets.append("c.releaseYear = $year"); params["year"] = c.releaseYear
    if c.rating is not None:
        sets.append("c.rating = $rating"); params["rating"] = c.rating
    if c.duration is not None:
        sets.append("c.duration = $duration"); params["duration"] = c.duration
    if not sets:
        raise HTTPException(status_code=400, detail="No fields to update")
    session.run(f"MATCH (c:Content {{showId: $id}}) SET {', '.join(sets)}", params)
    session.close()
    return {"message": "Content updated"}

# UPDATE - multiple: mark all content from a year as a type
@router.put("/bulk/by-year")
def update_contents_rating(releaseYear: int, rating: str):
    session = get_session()
    result = session.run("""
    MATCH (c:Content {releaseYear: $year})
    SET c.rating = $rating
    RETURN count(c) AS updated
    """, {"year": releaseYear, "rating": rating})
    count = result.single()["updated"]
    session.close()
    return {"message": f"{count} contents updated"}

# ADD property - 1 content
@router.patch("/{showId}/properties")
def add_property_to_content(showId: str, key: str, value: str):
    session = get_session()
    session.run(f"MATCH (c:Content {{showId: $id}}) SET c.`{key}` = $value",
                {"id": showId, "value": value})
    session.close()
    return {"message": "Property added"}

# ADD property - multiple
@router.patch("/bulk/properties")
def add_property_to_contents(type: str, key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH (c:Content {{type: $type}}) SET c.`{key}` = $value RETURN count(c) AS cnt",
        {"type": type, "value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} contents"}

# REMOVE property - 1 content
@router.delete("/{showId}/properties/{key}")
def remove_property_from_content(showId: str, key: str):
    session = get_session()
    session.run(f"MATCH (c:Content {{showId: $id}}) REMOVE c.`{key}`", {"id": showId})
    session.close()
    return {"message": "Property removed"}

# REMOVE property - multiple
@router.delete("/bulk/properties/{key}")
def remove_property_from_contents(key: str, type: str):
    session = get_session()
    result = session.run(
        f"MATCH (c:Content {{type: $type}}) REMOVE c.`{key}` RETURN count(c) AS cnt",
        {"type": type}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} contents"}

# DELETE - 1 content
@router.delete("/{showId}")
def delete_content(showId: str):
    session = get_session()
    session.run("MATCH (c:Content {showId: $id}) DETACH DELETE c", {"id": showId})
    session.close()
    return {"message": "Content deleted"}

# DELETE - multiple (by release year)
@router.delete("/bulk/by-year")
def delete_content_by_year(releaseYear: int):
    session = get_session()
    session.run("MATCH (c:Content {releaseYear: $year}) DETACH DELETE c", {"year": releaseYear})
    session.close()
    return {"message": f"Content from {releaseYear} deleted"}
