from db import get_session

def add_follows():
    session = get_session()

    session.run("""
    MATCH (u:User), (a:Actor)
    WITH u, a ORDER BY rand()
    LIMIT 200
    MERGE (u)-[:FOLLOWS {
        since: date(),
        interestLevel: toInteger(rand()*10),
        notificationsEnabled: rand() > 0.5
    }]->(a)
    """)

    session.close()

if __name__ == "__main__":
    add_follows()