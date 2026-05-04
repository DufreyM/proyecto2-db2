from db import get_session

def add_likes():
    session = get_session()

    session.run("""
    MATCH (u:User), (g:Genre)
    WITH u, g ORDER BY rand()
    LIMIT 200
    MERGE (u)-[:LIKES {
        level: toInteger(rand()*5),
        createdAt: date(),
        isFavorite: rand() > 0.7
    }]->(g)
    """)

    session.close()

if __name__ == "__main__":
    add_likes()