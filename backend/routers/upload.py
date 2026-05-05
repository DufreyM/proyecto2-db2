"""
Carga de datos desde un archivo CSV subido por el usuario.
El CSV debe tener columnas compatibles con el formato de netflix_titles.csv.
"""
import io
import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException
from db import get_session

router = APIRouter(prefix="/upload", tags=["CSV Upload"])

REQUIRED_COLUMNS = {"show_id", "type", "title", "release_year"}

@router.post("/csv")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files accepted")

    contents = await file.read()
    try:
        df = pd.read_csv(io.StringIO(contents.decode("utf-8")))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {e}")

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns: {missing}. Required: {REQUIRED_COLUMNS}"
        )

    session = get_session()
    created_nodes = 0
    created_relations = 0

    for _, row in df.iterrows():
        rating = row.get("rating", "NR") if pd.notna(row.get("rating")) else "NR"
        duration = row.get("duration", None) if pd.notna(row.get("duration")) else None
        country = row.get("country", None) if pd.notna(row.get("country")) else None
        date_added = None
        if pd.notna(row.get("date_added")):
            try:
                date_added = str(pd.to_datetime(str(row["date_added"]).strip()).date())
            except Exception:
                pass

        if date_added:
            session.run("""
            MERGE (c:Content {showId: $id})
            SET c.title = $title, c.type = $type, c.releaseYear = $year,
                c.rating = $rating, c.duration = $duration, c.country = $country,
                c.dateAdded = date($dateAdded)
            """, {"id": str(row["show_id"]), "title": row["title"], "type": row["type"],
                  "year": int(row["release_year"]), "rating": rating,
                  "duration": duration, "country": country, "dateAdded": date_added})
        else:
            session.run("""
            MERGE (c:Content {showId: $id})
            SET c.title = $title, c.type = $type, c.releaseYear = $year,
                c.rating = $rating, c.duration = $duration, c.country = $country
            """, {"id": str(row["show_id"]), "title": row["title"], "type": row["type"],
                  "year": int(row["release_year"]), "rating": rating,
                  "duration": duration, "country": country})
        created_nodes += 1

        if pd.notna(row.get("cast")):
            for actor in str(row["cast"]).split(", "):
                actor = actor.strip()
                if actor:
                    session.run("""
                    MERGE (a:Actor {name: $name})
                    WITH a
                    MATCH (c:Content {showId: $id})
                    MERGE (a)-[r:ACTED_IN]->(c)
                    ON CREATE SET r.role = 'Supporting', r.importance = 5,
                                  r.isMainCharacter = false
                    """, {"name": actor, "id": str(row["show_id"])})
                    created_relations += 1

        if pd.notna(row.get("director")):
            for director in str(row["director"]).split(", "):
                director = director.strip()
                if director:
                    session.run("""
                    MERGE (d:Director {name: $name})
                    WITH d
                    MATCH (c:Content {showId: $id})
                    MERGE (d)-[r:DIRECTED]->(c)
                    ON CREATE SET r.year = $year, r.awardsWon = 0, r.isDebut = false
                    """, {"name": director, "id": str(row["show_id"]),
                          "year": int(row["release_year"])})
                    created_relations += 1

        if pd.notna(row.get("listed_in")):
            for genre in str(row["listed_in"]).split(", "):
                genre = genre.strip()
                if genre:
                    session.run("""
                    MERGE (g:Genre {name: $name})
                    WITH g
                    MATCH (c:Content {showId: $id})
                    MERGE (c)-[r:BELONGS_TO]->(g)
                    ON CREATE SET r.relevance = 5.0, r.addedAt = date(), r.isPrimary = true
                    """, {"name": genre, "id": str(row["show_id"])})
                    created_relations += 1

        if pd.notna(row.get("country")):
            for ctr in str(row["country"]).split(", "):
                ctr = ctr.strip()
                if ctr:
                    session.run("""
                    MERGE (co:Country {name: $name})
                    WITH co
                    MATCH (c:Content {showId: $id})
                    MERGE (c)-[r:AVAILABLE_IN]->(co)
                    ON CREATE SET r.since = date(), r.popularity = 5.0, r.isTrending = false
                    """, {"name": ctr, "id": str(row["show_id"])})
                    created_relations += 1

    session.close()
    return {
        "message": "CSV loaded successfully",
        "rowsProcessed": len(df),
        "nodesCreated": created_nodes,
        "relationsCreated": created_relations
    }
