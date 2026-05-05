import pandas as pd
from db import get_session

df = pd.read_csv("netflix_titles.csv")

def add_country():
    session = get_session()

    for _, row in df.iterrows():
        if pd.notna(row["country"]):
            countries = row["country"].split(", ")

            for country in countries:
                session.run("""
                MERGE (co:Country {name: $name})
                WITH co
                MATCH (c:Content {showId: $id})
                MERGE (c)-[:AVAILABLE_IN]->(co)
                """, {
                    "name": country,
                    "id": row["show_id"]
                })

    session.close()

if __name__ == "__main__":
    add_country()