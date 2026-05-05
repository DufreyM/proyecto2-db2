from fastapi import APIRouter
from db import get_session

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

@router.get("/collaborative/{userId}")
def collaborative(userId: int):
    """Filtrado colaborativo: usuarios con historial similar."""
    session = get_session()
    result = session.run("""
    MATCH (u:User {userId: $uid})-[:WATCHED]->(m:Content)<-[:WATCHED]-(other:User)
    WITH other, count(*) AS similarity
    ORDER BY similarity DESC LIMIT 10
    MATCH (other)-[:WATCHED]->(rec:Content)
    WHERE NOT (u)-[:WATCHED]->(rec)
    RETURN rec.title AS title, rec.type AS type, rec.releaseYear AS year,
           count(*) AS score
    ORDER BY score DESC LIMIT 15
    """, {"uid": userId})
    data = [r.data() for r in result]
    session.close()
    return data

@router.get("/by-genre/{userId}")
def by_genre(userId: int):
    """Basado en géneros más vistos."""
    session = get_session()
    result = session.run("""
    MATCH (u:User {userId: $uid})-[:WATCHED]->(c:Content)-[:BELONGS_TO]->(g:Genre)
    WITH u, g, count(*) AS freq ORDER BY freq DESC LIMIT 3
    MATCH (g)<-[:BELONGS_TO]-(rec:Content)
    WHERE NOT (u)-[:WATCHED]->(rec)
    RETURN rec.title AS title, rec.type AS type, g.name AS genre
    LIMIT 15
    """, {"uid": userId})
    data = [r.data() for r in result]
    session.close()
    return data

@router.get("/hybrid/{userId}")
def hybrid(userId: int):
    """Híbrido: usuarios similares + géneros preferidos."""
    session = get_session()
    result = session.run("""
    MATCH (u:User {userId: $uid})-[:WATCHED]->(m:Content)<-[:WATCHED]-(other:User)
    WITH u, other, count(*) AS sim ORDER BY sim DESC LIMIT 10
    MATCH (other)-[:WATCHED]->(rec:Content)
    WHERE NOT (u)-[:WATCHED]->(rec)
    MATCH (u)-[:WATCHED]->(:Content)-[:BELONGS_TO]->(g:Genre)
    MATCH (rec)-[:BELONGS_TO]->(g)
    RETURN rec.title AS title, rec.type AS type, count(*) AS score
    ORDER BY score DESC LIMIT 15
    """, {"uid": userId})
    data = [r.data() for r in result]
    session.close()
    return data

@router.get("/similar-content/{showId}")
def similar_content(showId: str):
    """Contenido similar basado en géneros compartidos."""
    session = get_session()
    result = session.run("""
    MATCH (c:Content {showId: $id})-[:BELONGS_TO]->(g:Genre)<-[:BELONGS_TO]-(rec:Content)
    WHERE c <> rec
    RETURN rec.title AS title, rec.type AS type, rec.releaseYear AS year,
           count(g) AS sharedGenres
    ORDER BY sharedGenres DESC LIMIT 15
    """, {"id": showId})
    data = [r.data() for r in result]
    session.close()
    return data

@router.get("/precomputed/{userId}")
def precomputed(userId: int):
    """Recomendaciones pre-calculadas (RECOMMENDED_TO)."""
    session = get_session()
    result = session.run("""
    MATCH (rec:Content)-[r:RECOMMENDED_TO]->(u:User {userId: $uid})
    RETURN rec.title AS title, rec.type AS type, r.score AS score, r.reason AS reason
    ORDER BY r.score DESC LIMIT 15
    """, {"uid": userId})
    data = [r.data() for r in result]
    session.close()
    return data
