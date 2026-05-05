from db import get_session

def compute_similarity():
    session = get_session()

    session.run("""
    MATCH (u1:User)-[:WATCHED]->(c:Content)<-[:WATCHED]-(u2:User)
    WHERE u1 <> u2
    WITH u1, u2, count(c) AS similarity
    WHERE similarity > 3
    MERGE (u1)-[:SIMILAR_USER {
        similarityScore: similarity,
        basedOn: "WATCHED",
        computedAt: date()
    }]->(u2)
    """)

    session.close()

if __name__ == "__main__":
    compute_similarity()