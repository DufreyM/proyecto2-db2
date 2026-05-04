import pandas as pd
from db import get_session

df = pd.read_csv("netflix_titles.csv")

def load_data():
    session = get_session()

    for _, row in df.iterrows():
        session.run("""
        MERGE (c:Content {showId: $id})
        SET c.title = $title,
            c.type = $type,
            c.releaseYear = $year,
            c.country = $country
        """, {
            "id": row["show_id"],
            "title": row["title"],
            "type": row["type"],
            "year": row["release_year"],
            "country": row["country"]
        })

        # ACTORES
        if pd.notna(row["cast"]):
            actors = row["cast"].split(", ")
            for actor in actors:
                session.run("""
                MERGE (a:Actor {name: $name})
                WITH a
                MATCH (c:Content {showId: $id})
                MERGE (a)-[:ACTED_IN]->(c)
                """, {"name": actor, "id": row["show_id"]})

        # DIRECTOR
        if pd.notna(row["director"]):
            directors = row["director"].split(", ")
            for director in directors:
                session.run("""
                MERGE (d:Director {name: $name})
                WITH d
                MATCH (c:Content {showId: $id})
                MERGE (d)-[:DIRECTED]->(c)
                """, {"name": director, "id": row["show_id"]})

        # GÉNEROS
        if pd.notna(row["listed_in"]):
            genres = row["listed_in"].split(", ")
            for genre in genres:
                session.run("""
                MERGE (g:Genre {name: $name})
                WITH g
                MATCH (c:Content {showId: $id})
                MERGE (c)-[:BELONGS_TO]->(g)
                """, {"name": genre, "id": row["show_id"]})

    session.close()

if __name__ == "__main__":
    load_data()