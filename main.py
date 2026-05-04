from fastapi import FastAPI
from db import get_session
from python_similarity import save_similarity

app = FastAPI()

# -----------------------------
# USERS
# -----------------------------

@app.post("/users")
def create_user(userId: int, name: str):
    session = get_session()
    session.run("""
    MERGE (u:User {userId: $id})
    SET u.name = $name
    """, {"id": userId, "name": name})
    session.close()
    return {"message": "User created"}

@app.post("/create-users")
def create_users():
    session = get_session()

    for i in range(1, 51):
        session.run("""
        MERGE (:User {userId: $id})
        SET name = $name
        """, {"id": i, "name": f"User {i}"})

    session.close()
    return {"message": "Users created"}

@app.put("/user/{id}")
def update_user(id: int, name: str):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $id})
    SET u.name = $name
    """, {"id": id, "name": name})
    session.close()
    return {"message": "User updated"}

@app.delete("/user/{id}")
def delete_user(id: int):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $id})
    DETACH DELETE u
    """, {"id": id})
    session.close()
    return {"message": "User deleted"}

# -----------------------------
# CONTENT
# -----------------------------

@app.get("/content")
def get_content():
    session = get_session()
    result = session.run("MATCH (c:Content) RETURN c LIMIT 20")
    data = [record["c"] for record in result]
    session.close()
    return data

# -----------------------------
# WATCHED RELATION
# -----------------------------

@app.post("/watch")
def watch(userId: int, showId: str):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid}), (c:Content {showId: $sid})
    MERGE (u)-[w:WATCHED]->(c)
    SET w.watchedAt = date()
    """, {"uid": userId, "sid": showId})
    session.close()
    return {"message": "Watched added"}

@app.put("/watch")
def update_watch(userId: int, showId: str, rating: float, liked: bool):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid})-[r:WATCHED]->(c:Content {showId: $sid})
    SET r.rating = $rating,
        r.liked = $liked,
        r.watchedAt = date()
    """, {
        "uid": userId,
        "sid": showId,
        "rating": rating,
        "liked": liked
    })
    session.close()
    return {"message": "WATCHED updated"}

@app.delete("/watch")
def delete_watch(userId: int, showId: str):
    session = get_session()
    session.run("""
    MATCH (u:User {userId: $uid})-[r:WATCHED]->(c:Content {showId: $sid})
    DELETE r
    """, {"uid": userId, "sid": showId})
    session.close()
    return {"message": "WATCHED deleted"}

@app.post("/generate-watch")
def generate_watch():
    session = get_session()

    for user in range(1, 51):
        for _ in range(10):
            session.run("""
            MATCH (u:User {userId: $uid})
            MATCH (c:Content)
            WITH u, c ORDER BY rand() LIMIT 1
            MERGE (u)-[:WATCHED]->(c)
            """, {"uid": user})

    session.close()
    return {"message": "Watch data generated"}

# -----------------------------
# PROPERTY MANAGEMENT
# -----------------------------

@app.patch("/user/add-property")
def add_property(userId: int, key: str, value: str):
    session = get_session()
    session.run(f"""
    MATCH (u:User {{userId: $id}})
    SET u.{key} = $value
    """, {"id": userId, "value": value})
    session.close()
    return {"message": "Property added"}

@app.patch("/user/remove-property")
def remove_property(userId: int, key: str):
    session = get_session()
    session.run(f"""
    MATCH (u:User {{userId: $id}})
    REMOVE u.{key}
    """, {"id": userId})
    session.close()
    return {"message": "Property removed"}

# -----------------------------
# RECOMMENDATIONS
# -----------------------------

@app.get("/recommendations/{userId}")
def get_recommendations(userId: int):
    session = get_session()

    result = session.run("""
    MATCH (u:User {userId: $uid})-[:WATCHED]->(m:Content)<-[:WATCHED]-(other:User)
    WITH other, count(*) AS similarity
    MATCH (other)-[:WATCHED]->(rec:Content)
    WHERE NOT (u)-[:WATCHED]->(rec)
    RETURN rec.title AS title, similarity
    ORDER BY similarity DESC
    LIMIT 10
    """, {"uid": userId})

    data = [record.data() for record in result]
    session.close()
    return data

@app.get("/recommendations/genre/{userId}")
def recommend_by_genre(userId: int):
    session = get_session()

    result = session.run("""
    MATCH (u:User {userId: $uid})-[:WATCHED]->(c:Content)-[:BELONGS_TO]->(g:Genre)
    WITH u, g, count(*) AS freq
    ORDER BY freq DESC
    LIMIT 3

    MATCH (g)<-[:BELONGS_TO]-(rec:Content)
    WHERE NOT (u)-[:WATCHED]->(rec)

    RETURN rec.title AS title, g.name AS genre
    LIMIT 10
    """, {"uid": userId})

    data = [record.data() for record in result]
    session.close()
    return data

@app.get("/recommendations/hybrid/{userId}")
def hybrid_recommendations(userId: int):
    session = get_session()

    result = session.run("""
    MATCH (u:User {userId: $uid})-[:WATCHED]->(m:Content)<-[:WATCHED]-(other:User)
    WITH u, other, count(*) AS sim
    ORDER BY sim DESC
    LIMIT 10

    MATCH (other)-[:WATCHED]->(rec:Content)
    WHERE NOT (u)-[:WATCHED]->(rec)

    MATCH (u)-[:WATCHED]->(:Content)-[:BELONGS_TO]->(g:Genre)
    MATCH (rec)-[:BELONGS_TO]->(g)

    RETURN rec.title AS title, count(*) AS score
    ORDER BY score DESC
    LIMIT 10
    """, {"uid": userId})

    data = [record.data() for record in result]
    session.close()
    return data

# -----------------------------
# AGGREGATIONS
# -----------------------------

@app.get("/top-content")
def top_content():
    session = get_session()
    result = session.run("""
    MATCH (u:User)-[:WATCHED]->(c:Content)
    RETURN c.title AS title, count(*) AS views
    ORDER BY views DESC
    LIMIT 10
    """)
    data = [r.data() for r in result]
    session.close()
    return data

@app.get("/top-genres")
def top_genres():
    session = get_session()
    result = session.run("""
    MATCH (u:User)-[:WATCHED]->(:Content)-[:BELONGS_TO]->(g:Genre)
    RETURN g.name AS genre, count(*) AS views
    ORDER BY views DESC
    LIMIT 10
    """)
    data = [r.data() for r in result]
    session.close()
    return data

# -----------------------------
# MULTI-LABEL
# -----------------------------

@app.post("/premium-user")
def create_premium_user(userId: int, name: str):
    session = get_session()
    session.run("""
    CREATE (u:User:Premium {
        userId: $id,
        name: $name,
        createdAt: date()
    })
    """, {"id": userId, "name": name})
    session.close()
    return {"message": "Premium user created"}

# -----------------------------
# PYTHON DATA SCIENCE
# -----------------------------

@app.post("/python/similarity")
def python_similarity():
    save_similarity()
    return {"message": "Similarity computed in Python"}