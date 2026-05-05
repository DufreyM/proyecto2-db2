"""
Algoritmos de Data Science implementados en Python (extra).
1. Jaccard similarity entre usuarios (filtrado colaborativo)
2. Content-based similarity por vector de géneros (cosine)
"""
from fastapi import APIRouter
from db import get_session
from collections import defaultdict
import math

router = APIRouter(prefix="/data-science", tags=["Data Science"])

def jaccard(set1: set, set2: set) -> float:
    if not set1 and not set2:
        return 0.0
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    return intersection / union if union > 0 else 0.0

def cosine(vec1: dict, vec2: dict) -> float:
    keys = set(vec1) | set(vec2)
    dot = sum(vec1.get(k, 0) * vec2.get(k, 0) for k in keys)
    mag1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
    mag2 = math.sqrt(sum(v ** 2 for v in vec2.values()))
    return dot / (mag1 * mag2) if mag1 and mag2 else 0.0

@router.post("/user-similarity")
def compute_user_similarity(top_k: int = 100):
    """
    Jaccard similarity entre usuarios basada en historial de WATCHED.
    Guarda las top_k relaciones SIMILAR_USER en Neo4j.
    """
    session = get_session()
    result = session.run("""
    MATCH (u:User)-[:WATCHED]->(c:Content)
    RETURN u.userId AS user, collect(c.showId) AS content
    """)
    user_data = {r["user"]: set(r["content"]) for r in result}

    similarities = []
    users = list(user_data.keys())
    for i in range(len(users)):
        for j in range(i + 1, len(users)):
            u1, u2 = users[i], users[j]
            sim = jaccard(user_data[u1], user_data[u2])
            if sim > 0:
                similarities.append((u1, u2, sim))

    similarities.sort(key=lambda x: x[2], reverse=True)
    top = similarities[:top_k]

    for u1, u2, sim in top:
        session.run("""
        MATCH (a:User {userId: $u1}), (b:User {userId: $u2})
        MERGE (a)-[r:SIMILAR_USER]->(b)
        SET r.similarityScore = $sim,
            r.basedOn = 'jaccard-python',
            r.computedAt = date()
        """, {"u1": u1, "u2": u2, "sim": round(sim, 4)})

    session.close()
    return {
        "message": "User similarity computed",
        "pairsEvaluated": len(similarities),
        "pairsSaved": len(top),
        "topSimilarity": round(top[0][2], 4) if top else 0
    }

@router.post("/content-similarity")
def compute_content_similarity(min_shared_genres: int = 2, top_k: int = 500):
    """
    Cosine similarity entre contenidos basada en géneros compartidos.
    Guarda las top_k relaciones SIMILAR_TO en Neo4j.
    """
    session = get_session()
    result = session.run("""
    MATCH (c:Content)-[:BELONGS_TO]->(g:Genre)
    RETURN c.showId AS showId, collect(g.name) AS genres
    """)
    content_genres = {r["showId"]: r["genres"] for r in result}

    all_genres = list({g for genres in content_genres.values() for g in genres})
    genre_idx = {g: i for i, g in enumerate(all_genres)}

    vectors = {}
    for sid, genres in content_genres.items():
        vec = defaultdict(float)
        for g in genres:
            vec[genre_idx[g]] += 1.0
        vectors[sid] = dict(vec)

    similarities = []
    items = list(vectors.items())
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            s1, v1 = items[i]
            s2, v2 = items[j]
            shared = len(set(content_genres[s1]) & set(content_genres[s2]))
            if shared >= min_shared_genres:
                sim = cosine(v1, v2)
                if sim > 0:
                    similarities.append((s1, s2, sim, shared))

    similarities.sort(key=lambda x: x[2], reverse=True)
    top = similarities[:top_k]

    for s1, s2, sim, shared in top:
        session.run("""
        MATCH (c1:Content {showId: $s1}), (c2:Content {showId: $s2})
        MERGE (c1)-[r:SIMILAR_TO]->(c2)
        SET r.similarityScore = $sim,
            r.basedOn = 'cosine-genre-python',
            r.createdAt = date()
        """, {"s1": s1, "s2": s2, "sim": round(sim, 4)})

    session.close()
    return {
        "message": "Content similarity computed",
        "pairsEvaluated": len(similarities),
        "pairsSaved": len(top),
        "topSimilarity": round(top[0][2], 4) if top else 0
    }

@router.post("/save-recommendations")
def save_recommendations():
    """Genera relaciones RECOMMENDED_TO basadas en SIMILAR_USER."""
    session = get_session()
    result = session.run("""
    MATCH (u:User)-[:SIMILAR_USER]->(other:User)
    MATCH (other)-[:WATCHED]->(rec:Content)
    WHERE NOT (u)-[:WATCHED]->(rec)
    MERGE (rec)-[r:RECOMMENDED_TO]->(u)
    ON CREATE SET r.score = rand() * 10,
                  r.reason = 'similar users',
                  r.createdAt = date()
    RETURN count(r) AS created
    """)
    count = result.single()["created"]
    session.close()
    return {"message": "Recommendations saved", "relationsCreated": count}

@router.get("/stats")
def ds_stats():
    """Estadísticas de los algoritmos ejecutados."""
    session = get_session()
    result = session.run("""
    MATCH ()-[r:SIMILAR_USER]->()
    WITH count(r) AS userSim, avg(r.similarityScore) AS avgUserSim
    MATCH ()-[s:SIMILAR_TO]->()
    WITH userSim, avgUserSim, count(s) AS contentSim, avg(s.similarityScore) AS avgContentSim
    MATCH ()-[rec:RECOMMENDED_TO]->()
    RETURN userSim, round(avgUserSim*100)/100.0 AS avgUserSim,
           contentSim, round(avgContentSim*100)/100.0 AS avgContentSim,
           count(rec) AS recommendations
    """)
    record = result.single()
    session.close()
    return record.data() if record else {}
