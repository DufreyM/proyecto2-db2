import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
from db import get_session

df = pd.read_csv(os.path.join(os.path.dirname(__file__), '..', 'netflix_titles.csv'))
df = df.where(pd.notna(df), None)

BATCH = 500

def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i+n]

def load_data():
    session = get_session()
    rows = df.to_dict('records')

    print(f"Cargando {len(rows)} títulos...")

    # Content nodes
    for batch in chunks(rows, BATCH):
        session.run("""
        UNWIND $rows AS r
        MERGE (c:Content {showId: r.show_id})
        SET c.title = r.title, c.type = r.type,
            c.releaseYear = r.release_year, c.country = r.country
        """, {"rows": [{k: row[k] for k in ['show_id','title','type','release_year','country']} for row in batch]})
    print("✓ Content cargado")

    # Actors
    actor_rels = []
    for row in rows:
        if row['cast']:
            for a in str(row['cast']).split(', '):
                actor_rels.append({'name': a.strip(), 'id': row['show_id']})
    for batch in chunks(actor_rels, BATCH):
        session.run("""
        UNWIND $rows AS r
        MERGE (a:Actor {name: r.name})
        WITH a, r
        MATCH (c:Content {showId: r.id})
        MERGE (a)-[:ACTED_IN]->(c)
        """, {"rows": batch})
    print("✓ Actores cargados")

    # Directors
    dir_rels = []
    for row in rows:
        if row['director']:
            for d in str(row['director']).split(', '):
                dir_rels.append({'name': d.strip(), 'id': row['show_id']})
    for batch in chunks(dir_rels, BATCH):
        session.run("""
        UNWIND $rows AS r
        MERGE (d:Director {name: r.name})
        WITH d, r
        MATCH (c:Content {showId: r.id})
        MERGE (d)-[:DIRECTED]->(c)
        """, {"rows": batch})
    print("✓ Directores cargados")

    # Genres
    genre_rels = []
    for row in rows:
        if row['listed_in']:
            for g in str(row['listed_in']).split(', '):
                genre_rels.append({'name': g.strip(), 'id': row['show_id']})
    for batch in chunks(genre_rels, BATCH):
        session.run("""
        UNWIND $rows AS r
        MERGE (g:Genre {name: r.name})
        WITH g, r
        MATCH (c:Content {showId: r.id})
        MERGE (c)-[:BELONGS_TO]->(g)
        """, {"rows": batch})
    print("✓ Géneros cargados")

    session.close()
    print("¡Listo! Datos cargados exitosamente.")

if __name__ == "__main__":
    load_data()
