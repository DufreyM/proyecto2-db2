from db import get_session
import random

def update_watched():
    session = get_session()

    session.run("""
    MATCH (u:User)-[w:WATCHED]->(c:Content)
    SET w.rating = rand() * 5,
        w.liked = rand() > 0.5,
        w.watchedAt = date()
    """)

    session.close()

if __name__ == "__main__":
    update_watched()