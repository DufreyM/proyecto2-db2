from db import get_session

def similar_content():
    session = get_session()

    session.run("""
    MATCH (c1:Content)-[:BELONGS_TO]->(g:Genre)<-[:BELONGS_TO]-(c2:Content)
    WHERE c1 <> c2
    WITH c1, c2, count(g) AS sim
    WHERE sim > 2
    MERGE (c1)-[:SIMILAR_TO {
        similarityScore: sim,
        basedOn: "GENRE",
        createdAt: date()
    }]->(c2)
    """)

    session.close()

if __name__ == "__main__":
    similar_content()