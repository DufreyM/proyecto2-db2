from db import get_session

def save_recommendations():
    session = get_session()

    session.run("""
    MATCH (u:User)-[:SIMILAR_USER]->(other:User)
    MATCH (other)-[:WATCHED]->(rec:Content)
    WHERE NOT (u)-[:WATCHED]->(rec)
    MERGE (rec)-[:RECOMMENDED_TO {
        score: rand()*10,
        reason: "similar users",
        createdAt: date()
    }]->(u)
    """)

    session.close()

if __name__ == "__main__":
    save_recommendations()