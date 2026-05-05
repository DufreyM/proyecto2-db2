"""
CRUD completo de relaciones: crear, gestionar propiedades (single/bulk), eliminar (single/bulk).
Cubre: WATCHED, ACTED_IN, DIRECTED, BELONGS_TO, LIKES, FOLLOWS, AVAILABLE_IN,
       SIMILAR_TO, SIMILAR_USER, RECOMMENDED_TO
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from db import get_session

router = APIRouter(prefix="/relations", tags=["Relations"])

# ─────────────────────────────────────────
# WATCHED  (User → Content)
# ─────────────────────────────────────────
class WatchedCreate(BaseModel):
    userId: int
    showId: str
    rating: Optional[float] = None
    liked: Optional[bool] = None

@router.post("/watched")
def create_watched(w: WatchedCreate):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid}), (c:Content {showId: $sid})
    MERGE (u)-[r:WATCHED]->(c)
    SET r.watchedAt = date(),
        r.rating = $rating,
        r.liked = $liked
    """, {"uid": w.userId, "sid": w.showId, "rating": w.rating, "liked": w.liked})
    session.close()
    return {"message": "WATCHED created"}

@router.put("/watched/{userId}/{showId}")
def update_watched(userId: int, showId: str, rating: float, liked: bool):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid})-[r:WATCHED]->(c:Content {showId: $sid})
    SET r.rating = $rating, r.liked = $liked, r.watchedAt = date()
    """, {"uid": userId, "sid": showId, "rating": rating, "liked": liked})
    session.close()
    return {"message": "WATCHED updated"}

@router.patch("/watched/{userId}/{showId}/properties")
def add_property_to_watched(userId: int, showId: str, key: str, value: str):
    session = get_session()
    session.run(f"""
    MATCH (u:User {{userId: $uid}})-[r:WATCHED]->(c:Content {{showId: $sid}})
    SET r.`{key}` = $value
    """, {"uid": userId, "sid": showId, "value": value})
    session.close()
    return {"message": "Property added to WATCHED"}

@router.patch("/watched/bulk/properties")
def add_property_to_all_watched(key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH ()-[r:WATCHED]->() SET r.`{key}` = $value RETURN count(r) AS cnt",
        {"value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} WATCHED relations"}

@router.delete("/watched/{userId}/{showId}/properties/{key}")
def remove_property_from_watched(userId: int, showId: str, key: str):
    session = get_session()
    session.run(f"""
    MATCH (u:User {{userId: $uid}})-[r:WATCHED]->(c:Content {{showId: $sid}})
    REMOVE r.`{key}`
    """, {"uid": userId, "sid": showId})
    session.close()
    return {"message": "Property removed from WATCHED"}

@router.delete("/watched/bulk/properties/{key}")
def remove_property_from_all_watched(key: str):
    session = get_session()
    result = session.run(f"MATCH ()-[r:WATCHED]->() REMOVE r.`{key}` RETURN count(r) AS cnt")
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} WATCHED relations"}

@router.delete("/watched/{userId}/{showId}")
def delete_watched(userId: int, showId: str):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid})-[r:WATCHED]->(c:Content {showId: $sid})
    DELETE r
    """, {"uid": userId, "sid": showId})
    session.close()
    return {"message": "WATCHED deleted"}

@router.delete("/watched/bulk/by-user/{userId}")
def delete_all_watched_by_user(userId: int):
    session = get_session()
    result = session.run("""
    MATCH (u:User {userId: $uid})-[r:WATCHED]->()
    DELETE r
    RETURN count(r) AS deleted
    """, {"uid": userId})
    session.close()
    return {"message": "All WATCHED relations deleted for user"}

# ─────────────────────────────────────────
# ACTED_IN  (Actor → Content)
# ─────────────────────────────────────────
class ActedInCreate(BaseModel):
    actorName: str
    showId: str
    role: Optional[str] = "Supporting"
    importance: Optional[int] = 5
    isMainCharacter: Optional[bool] = False

@router.post("/acted-in")
def create_acted_in(r: ActedInCreate):
    session = get_session()
    session.run("""
    MATCH (a:Actor {name: $actor}), (c:Content {showId: $sid})
    MERGE (a)-[rel:ACTED_IN]->(c)
    SET rel.role = $role,
        rel.importance = $importance,
        rel.isMainCharacter = $isMain
    """, {"actor": r.actorName, "sid": r.showId, "role": r.role,
          "importance": r.importance, "isMain": r.isMainCharacter})
    session.close()
    return {"message": "ACTED_IN created"}

@router.put("/acted-in/{actorName}/{showId}")
def update_acted_in(actorName: str, showId: str, role: str, importance: int, isMainCharacter: bool):
    session = get_session()
    session.run("""
    MATCH (a:Actor {name: $actor})-[r:ACTED_IN]->(c:Content {showId: $sid})
    SET r.role = $role, r.importance = $importance, r.isMainCharacter = $isMain
    """, {"actor": actorName, "sid": showId, "role": role,
          "importance": importance, "isMain": isMainCharacter})
    session.close()
    return {"message": "ACTED_IN updated"}

@router.patch("/acted-in/bulk/properties")
def add_property_to_acted_in(key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH ()-[r:ACTED_IN]->() SET r.`{key}` = $value RETURN count(r) AS cnt",
        {"value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} ACTED_IN relations"}

@router.delete("/acted-in/bulk/properties/{key}")
def remove_property_from_acted_in(key: str):
    session = get_session()
    result = session.run(f"MATCH ()-[r:ACTED_IN]->() REMOVE r.`{key}` RETURN count(r) AS cnt")
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} ACTED_IN relations"}

@router.delete("/acted-in/{actorName}/{showId}")
def delete_acted_in(actorName: str, showId: str):
    session = get_session()
    session.run("""
    MATCH (a:Actor {name: $actor})-[r:ACTED_IN]->(c:Content {showId: $sid})
    DELETE r
    """, {"actor": actorName, "sid": showId})
    session.close()
    return {"message": "ACTED_IN deleted"}

@router.delete("/acted-in/bulk/by-actor/{actorName}")
def delete_all_acted_in_by_actor(actorName: str):
    session = get_session()
    session.run("MATCH (a:Actor {name: $actor})-[r:ACTED_IN]->() DELETE r", {"actor": actorName})
    session.close()
    return {"message": "All ACTED_IN relations for actor deleted"}

# ─────────────────────────────────────────
# BELONGS_TO  (Content → Genre)
# ─────────────────────────────────────────
class BelongsToCreate(BaseModel):
    showId: str
    genreName: str
    relevance: Optional[float] = 5.0
    isPrimary: Optional[bool] = True

@router.post("/belongs-to")
def create_belongs_to(b: BelongsToCreate):
    session = get_session()
    session.run("""
    MATCH (c:Content {showId: $sid}), (g:Genre {name: $genre})
    MERGE (c)-[r:BELONGS_TO]->(g)
    SET r.relevance = $relevance,
        r.addedAt = date(),
        r.isPrimary = $isPrimary
    """, {"sid": b.showId, "genre": b.genreName,
          "relevance": b.relevance, "isPrimary": b.isPrimary})
    session.close()
    return {"message": "BELONGS_TO created"}

@router.put("/belongs-to/{showId}/{genreName}")
def update_belongs_to(showId: str, genreName: str, relevance: float, isPrimary: bool):
    session = get_session()
    session.run("""
    MATCH (c:Content {showId: $sid})-[r:BELONGS_TO]->(g:Genre {name: $genre})
    SET r.relevance = $relevance, r.isPrimary = $isPrimary
    """, {"sid": showId, "genre": genreName, "relevance": relevance, "isPrimary": isPrimary})
    session.close()
    return {"message": "BELONGS_TO updated"}

@router.patch("/belongs-to/bulk/properties")
def add_property_to_belongs_to(key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH ()-[r:BELONGS_TO]->() SET r.`{key}` = $value RETURN count(r) AS cnt",
        {"value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} BELONGS_TO relations"}

@router.delete("/belongs-to/bulk/properties/{key}")
def remove_property_from_belongs_to(key: str):
    session = get_session()
    result = session.run(f"MATCH ()-[r:BELONGS_TO]->() REMOVE r.`{key}` RETURN count(r) AS cnt")
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} BELONGS_TO relations"}

@router.delete("/belongs-to/{showId}/{genreName}")
def delete_belongs_to(showId: str, genreName: str):
    session = get_session()
    session.run("""
    MATCH (c:Content {showId: $sid})-[r:BELONGS_TO]->(g:Genre {name: $genre})
    DELETE r
    """, {"sid": showId, "genre": genreName})
    session.close()
    return {"message": "BELONGS_TO deleted"}

@router.delete("/belongs-to/bulk/by-genre/{genreName}")
def delete_belongs_to_by_genre(genreName: str):
    session = get_session()
    session.run("""
    MATCH ()-[r:BELONGS_TO]->(g:Genre {name: $genre})
    DELETE r
    """, {"genre": genreName})
    session.close()
    return {"message": f"All BELONGS_TO relations to {genreName} deleted"}

# ─────────────────────────────────────────
# LIKES  (User → Genre)
# ─────────────────────────────────────────
@router.post("/likes")
def create_likes(userId: int, genreName: str, level: int = 3, isFavorite: bool = False):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid}), (g:Genre {name: $genre})
    MERGE (u)-[r:LIKES]->(g)
    SET r.level = $level, r.createdAt = date(), r.isFavorite = $isFav
    """, {"uid": userId, "genre": genreName, "level": level, "isFav": isFavorite})
    session.close()
    return {"message": "LIKES created"}

@router.put("/likes/{userId}/{genreName}")
def update_likes(userId: int, genreName: str, level: int, isFavorite: bool):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid})-[r:LIKES]->(g:Genre {name: $genre})
    SET r.level = $level, r.isFavorite = $isFav
    """, {"uid": userId, "genre": genreName, "level": level, "isFav": isFavorite})
    session.close()
    return {"message": "LIKES updated"}

@router.patch("/likes/bulk/properties")
def add_property_to_likes(key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH ()-[r:LIKES]->() SET r.`{key}` = $value RETURN count(r) AS cnt",
        {"value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} LIKES relations"}

@router.delete("/likes/bulk/properties/{key}")
def remove_property_from_likes(key: str):
    session = get_session()
    result = session.run(f"MATCH ()-[r:LIKES]->() REMOVE r.`{key}` RETURN count(r) AS cnt")
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} LIKES relations"}

@router.delete("/likes/{userId}/{genreName}")
def delete_likes(userId: int, genreName: str):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid})-[r:LIKES]->(g:Genre {name: $genre})
    DELETE r
    """, {"uid": userId, "genre": genreName})
    session.close()
    return {"message": "LIKES deleted"}

@router.delete("/likes/bulk/by-user/{userId}")
def delete_all_likes_by_user(userId: int):
    session = get_session()
    session.run("MATCH (u:User {userId: $uid})-[r:LIKES]->() DELETE r", {"uid": userId})
    session.close()
    return {"message": "All LIKES for user deleted"}

# ─────────────────────────────────────────
# FOLLOWS  (User → Actor)
# ─────────────────────────────────────────
@router.post("/follows")
def create_follows(userId: int, actorName: str, interestLevel: int = 5, notificationsEnabled: bool = True):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid}), (a:Actor {name: $actor})
    MERGE (u)-[r:FOLLOWS]->(a)
    SET r.since = date(), r.interestLevel = $level, r.notificationsEnabled = $notif
    """, {"uid": userId, "actor": actorName, "level": interestLevel, "notif": notificationsEnabled})
    session.close()
    return {"message": "FOLLOWS created"}

@router.put("/follows/{userId}/{actorName}")
def update_follows(userId: int, actorName: str, interestLevel: int, notificationsEnabled: bool):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid})-[r:FOLLOWS]->(a:Actor {name: $actor})
    SET r.interestLevel = $level, r.notificationsEnabled = $notif
    """, {"uid": userId, "actor": actorName, "level": interestLevel, "notif": notificationsEnabled})
    session.close()
    return {"message": "FOLLOWS updated"}

@router.patch("/follows/bulk/properties")
def add_property_to_follows(key: str, value: str):
    session = get_session()
    result = session.run(
        f"MATCH ()-[r:FOLLOWS]->() SET r.`{key}` = $value RETURN count(r) AS cnt",
        {"value": value}
    )
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property added to {count} FOLLOWS relations"}

@router.delete("/follows/bulk/properties/{key}")
def remove_property_from_follows(key: str):
    session = get_session()
    result = session.run(f"MATCH ()-[r:FOLLOWS]->() REMOVE r.`{key}` RETURN count(r) AS cnt")
    count = result.single()["cnt"]
    session.close()
    return {"message": f"Property removed from {count} FOLLOWS relations"}

@router.delete("/follows/{userId}/{actorName}")
def delete_follows(userId: int, actorName: str):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid})-[r:FOLLOWS]->(a:Actor {name: $actor})
    DELETE r
    """, {"uid": userId, "actor": actorName})
    session.close()
    return {"message": "FOLLOWS deleted"}

@router.delete("/follows/bulk/by-user/{userId}")
def delete_all_follows_by_user(userId: int):
    session = get_session()
    session.run("MATCH (u:User {userId: $uid})-[r:FOLLOWS]->() DELETE r", {"uid": userId})
    session.close()
    return {"message": "All FOLLOWS for user deleted"}
