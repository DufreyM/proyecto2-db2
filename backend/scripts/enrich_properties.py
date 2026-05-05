"""
Agrega/actualiza propiedades faltantes en nodos ya cargados.
No borra nada, solo SET sobre lo existente.
Cubre todos los tipos requeridos: String, Integer, Float, Boolean, List, Date.
"""
import random
import pandas as pd
from datetime import date, timedelta
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import get_session

NATIONALITIES = [
    "American", "British", "Canadian", "Australian", "Indian",
    "French", "Spanish", "Italian", "German", "Japanese",
    "Brazilian", "Mexican", "South Korean", "Nigerian", "Argentine"
]

AWARD_POOL = [
    "Oscar", "Emmy", "Golden Globe", "BAFTA", "SAG Award",
    "MTV Award", "Critics Choice", "Screen Actors Guild", "Tony Award"
]

GENRE_DESCRIPTIONS = {
    "Dramas": "Emotionally driven stories exploring human relationships and conflicts.",
    "Comedies": "Light-hearted content designed to entertain and amuse audiences.",
    "Action & Adventure": "High-energy content featuring physical feats and excitement.",
    "Documentaries": "Non-fiction films presenting factual information about real events.",
    "Horror Movies": "Content designed to frighten and unsettle audiences.",
    "Thrillers": "Suspenseful content that keeps audiences on the edge of their seats.",
    "Romantic Movies": "Stories centered around love and romantic relationships.",
    "Children & Family Movies": "Wholesome content suitable for family viewing.",
    "Anime Series": "Japanese animated series spanning multiple genres.",
    "International Movies": "Films produced outside of the United States.",
    "Crime TV Shows": "Series exploring criminal investigations and law enforcement.",
    "Stand-Up Comedy": "Live comedy performances by individual comedians.",
    "Reality TV": "Unscripted programming featuring real people in various situations.",
    "Science & Nature TV": "Educational content exploring scientific topics.",
    "TV Dramas": "Long-form dramatic storytelling in series format.",
}

COUNTRY_REGIONS = {
    "United States": ("North America", 331000000),
    "United Kingdom": ("Europe", 67000000),
    "India": ("Asia", 1380000000),
    "Canada": ("North America", 38000000),
    "France": ("Europe", 67000000),
    "Germany": ("Europe", 83000000),
    "Japan": ("Asia", 126000000),
    "South Korea": ("Asia", 52000000),
    "Australia": ("Oceania", 26000000),
    "Brazil": ("South America", 213000000),
    "Mexico": ("North America", 128000000),
    "Spain": ("Europe", 47000000),
    "Italy": ("Europe", 60000000),
    "China": ("Asia", 1440000000),
    "Argentina": ("South America", 45000000),
    "Nigeria": ("Africa", 211000000),
    "Egypt": ("Africa", 102000000),
    "Turkey": ("Europe/Asia", 84000000),
    "South Africa": ("Africa", 60000000),
    "Sweden": ("Europe", 10000000),
}

def random_date(start_year=2010, end_year=2023):
    start = date(start_year, 1, 1)
    end = date(end_year, 12, 31)
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))

def random_awards():
    count = random.randint(0, 3)
    return random.sample(AWARD_POOL, count) if count > 0 else []

def enrich_actors(session):
    print("Enriqueciendo Actor...")
    result = session.run("MATCH (a:Actor) RETURN a.name AS name")
    actors = [r["name"] for r in result]
    for name in actors:
        nat = random.choice(NATIONALITIES)
        birth = random.randint(1940, 1995)
        awards = random_awards()
        is_active = random.random() > 0.2
        session.run("""
        MATCH (a:Actor {name: $name})
        SET a.nationality = $nat,
            a.birthYear = $birth,
            a.awards = $awards,
            a.isActive = $isActive
        """, {"name": name, "nat": nat, "birth": birth,
              "awards": awards, "isActive": is_active})
    print(f"  {len(actors)} actores enriquecidos.")

def enrich_directors(session):
    print("Enriqueciendo Director...")
    result = session.run("MATCH (d:Director) RETURN d.name AS name")
    directors = [r["name"] for r in result]
    for name in directors:
        nat = random.choice(NATIONALITIES)
        exp = random.randint(5, 40)
        awards = random_awards()
        is_active = random.random() > 0.15
        session.run("""
        MATCH (d:Director {name: $name})
        SET d.nationality = $nat,
            d.experienceYears = $exp,
            d.awards = $awards,
            d.isActive = $isActive
        """, {"name": name, "nat": nat, "exp": exp,
              "awards": awards, "isActive": is_active})
    print(f"  {len(directors)} directores enriquecidos.")

def enrich_genres(session):
    print("Enriqueciendo Genre...")
    result = session.run("MATCH (g:Genre) RETURN g.name AS name")
    genres = [r["name"] for r in result]
    for name in genres:
        desc = GENRE_DESCRIPTIONS.get(name, f"Content categorized under {name}.")
        score = round(random.uniform(1.0, 10.0), 2)
        created = random_date(2000, 2015)
        session.run("""
        MATCH (g:Genre {name: $name})
        SET g.description = $desc,
            g.popularityScore = $score,
            g.createdAt = date($created),
            g.isActive = true
        """, {"name": name, "desc": desc, "score": score,
              "created": str(created)})
    print(f"  {len(genres)} géneros enriquecidos.")

def enrich_content(session):
    print("Enriqueciendo Content con rating, duration, dateAdded...")
    df = pd.read_csv(os.path.join(os.path.dirname(__file__), "netflix_titles.csv"))
    for _, row in df.iterrows():
        rating = row["rating"] if pd.notna(row["rating"]) else "NR"
        duration = row["duration"] if pd.notna(row["duration"]) else "Unknown"
        date_added = None
        if pd.notna(row.get("date_added")):
            try:
                parsed = pd.to_datetime(row["date_added"].strip())
                date_added = str(parsed.date())
            except Exception:
                pass
        if date_added:
            session.run("""
            MATCH (c:Content {showId: $id})
            SET c.rating = $rating,
                c.duration = $duration,
                c.dateAdded = date($dateAdded)
            """, {"id": row["show_id"], "rating": rating,
                  "duration": duration, "dateAdded": date_added})
        else:
            session.run("""
            MATCH (c:Content {showId: $id})
            SET c.rating = $rating,
                c.duration = $duration
            """, {"id": row["show_id"], "rating": rating, "duration": duration})
    print(f"  {len(df)} contenidos enriquecidos.")

def enrich_users(session):
    print("Enriqueciendo User...")
    genres_result = session.run("MATCH (g:Genre) RETURN g.name AS name")
    all_genres = [r["name"] for r in genres_result]
    result = session.run("MATCH (u:User) RETURN u.userId AS uid")
    users = [r["uid"] for r in result]
    countries = list(COUNTRY_REGIONS.keys())
    for uid in users:
        age = random.randint(16, 70)
        country = random.choice(countries)
        prefs = random.sample(all_genres, min(3, len(all_genres)))
        is_active = random.random() > 0.1
        created = random_date(2018, 2023)
        session.run("""
        MATCH (u:User {userId: $uid})
        SET u.age = $age,
            u.country = $country,
            u.preferences = $prefs,
            u.isActive = $isActive,
            u.createdAt = date($created)
        """, {"uid": uid, "age": age, "country": country,
              "prefs": prefs, "isActive": is_active, "created": str(created)})
    print(f"  {len(users)} usuarios enriquecidos.")

def enrich_countries(session):
    print("Enriqueciendo Country...")
    result = session.run("MATCH (co:Country) RETURN co.name AS name")
    countries = [r["name"] for r in result]
    for name in countries:
        region, pop = COUNTRY_REGIONS.get(name, ("Other", random.randint(1000000, 100000000)))
        created = random_date(2000, 2015)
        session.run("""
        MATCH (co:Country {name: $name})
        SET co.region = $region,
            co.population = $pop,
            co.isActive = true,
            co.createdAt = date($created)
        """, {"name": name, "region": region, "pop": pop, "created": str(created)})
    print(f"  {len(countries)} países enriquecidos.")

def enrich_acted_in(session):
    print("Enriqueciendo relaciones ACTED_IN...")
    roles = ["Lead", "Supporting", "Cameo", "Voice", "Recurring"]
    session.run("""
    MATCH (a:Actor)-[r:ACTED_IN]->(c:Content)
    WHERE r.role IS NULL
    SET r.role = CASE toInteger(rand()*5)
        WHEN 0 THEN 'Lead'
        WHEN 1 THEN 'Supporting'
        WHEN 2 THEN 'Cameo'
        WHEN 3 THEN 'Voice'
        ELSE 'Recurring'
    END,
    r.importance = toInteger(rand()*10) + 1,
    r.isMainCharacter = rand() > 0.6
    """)
    print("  ACTED_IN enriquecido.")

def enrich_directed(session):
    print("Enriqueciendo relaciones DIRECTED...")
    session.run("""
    MATCH (d:Director)-[r:DIRECTED]->(c:Content)
    WHERE r.year IS NULL
    SET r.year = c.releaseYear,
        r.awardsWon = toInteger(rand()*5),
        r.isDebut = rand() > 0.85
    """)
    print("  DIRECTED enriquecido.")

def enrich_belongs_to(session):
    print("Enriqueciendo relaciones BELONGS_TO...")
    session.run("""
    MATCH (c:Content)-[r:BELONGS_TO]->(g:Genre)
    WHERE r.relevance IS NULL
    SET r.relevance = round(rand() * 10 * 100) / 100.0,
        r.addedAt = date(),
        r.isPrimary = rand() > 0.5
    """)
    print("  BELONGS_TO enriquecido.")

def enrich_available_in(session):
    print("Enriqueciendo relaciones AVAILABLE_IN...")
    session.run("""
    MATCH (c:Content)-[r:AVAILABLE_IN]->(co:Country)
    WHERE r.since IS NULL
    SET r.since = date('2015-01-01') + duration({days: toInteger(rand()*2920)}),
        r.popularity = round(rand() * 10 * 100) / 100.0,
        r.isTrending = rand() > 0.8
    """)
    print("  AVAILABLE_IN enriquecido.")

def main():
    session = get_session()
    enrich_actors(session)
    enrich_directors(session)
    enrich_genres(session)
    enrich_content(session)
    enrich_users(session)
    enrich_countries(session)
    enrich_acted_in(session)
    enrich_directed(session)
    enrich_belongs_to(session)
    enrich_available_in(session)
    session.close()
    print("\nEnriquecimiento completado.")

if __name__ == "__main__":
    main()
