from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import users, content, actors, directors, genres, relations, recommendations, queries, upload, data_science

app = FastAPI(
    title="DBLikes API",
    description="Sistema de recomendación de contenido Netflix basado en Neo4j",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(content.router)
app.include_router(actors.router)
app.include_router(directors.router)
app.include_router(genres.router)
app.include_router(relations.router)
app.include_router(recommendations.router)
app.include_router(queries.router)
app.include_router(upload.router)
app.include_router(data_science.router)

@app.get("/")
def root():
    return {"message": "DBLikes API running", "docs": "/docs"}

@app.get("/health")
def health():
    from db import get_session
    try:
        session = get_session()
        result = session.run("MATCH (n) RETURN count(n) AS total")
        total = result.single()["total"]
        session.close()
        return {"status": "ok", "totalNodes": total}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
