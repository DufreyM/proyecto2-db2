from db import get_session
from collections import defaultdict

# Calcular similitud
def compute_similarity():
    session = get_session()

    result = session.run("""
    MATCH (u:User)-[:WATCHED]->(c:Content)
    RETURN u.userId AS user, c.showId AS content
    """)

    user_data = defaultdict(set)

    for r in result:
        user_data[r["user"]].add(r["content"])

    session.close()

    similarities = []
    users = list(user_data.keys())

    for i in range(len(users)):
        for j in range(i+1, len(users)):
            u1 = users[i]
            u2 = users[j]

            set1 = user_data[u1]
            set2 = user_data[u2]

            intersection = len(set1 & set2)
            union = len(set1 | set2)

            if union > 0:
                sim = intersection / union
                similarities.append((u1, u2, sim))

    return sorted(similarities, key=lambda x: x[2], reverse=True)


# Guardar en Neo4j
def save_similarity():
    similarities = compute_similarity()
    session = get_session()

    for u1, u2, sim in similarities[:100]:
        session.run("""
        MATCH (a:User {userId: $u1}), (b:User {userId: $u2})
        MERGE (a)-[:SIMILAR_USER {
            similarityScore: $sim,
            basedOn: "python",
            computedAt: date()
        }]->(b)
        """, {"u1": u1, "u2": u2, "sim": sim})

    session.close()


# Ejecutar
if __name__ == "__main__":
    save_similarity()