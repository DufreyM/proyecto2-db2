"""
6 Consultas Cypher sobre el modelo de datos DBLikes.

Asignación:
  Leonardo Dufrey Mejía (23648) → Consultas 1 y 2
  María José Girón Isidro (23559) → Consultas 3 y 4
  Ambos → Consultas 5 y 6
"""
from fastapi import APIRouter
from db import get_session

router = APIRouter(prefix="/queries", tags=["Cypher Queries"])

@router.get("/1")
def query1():
    """
    [Leonardo - Q1] Top actores por número de apariciones en cada género.
    ¿Qué actores dominan en cada categoría de contenido?
    """
    session = get_session()
    result = session.run("""
    MATCH (a:Actor)-[:ACTED_IN]->(c:Content)-[:BELONGS_TO]->(g:Genre)
    WITH g.name AS genre, a.name AS actor, count(c) AS appearances
    ORDER BY genre, appearances DESC
    WITH genre, collect({actor: actor, appearances: appearances})[0..3] AS top
    RETURN genre, top
    ORDER BY genre
    """)
    data = [r.data() for r in result]
    session.close()
    return {"query": "Top actores por género", "results": data}

@router.get("/2")
def query2():
    """
    [Leonardo - Q2] Directores con mayor cantidad total de premios en sus obras dirigidas.
    Calcula el impacto acumulado de premios por director.
    """
    session = get_session()
    result = session.run("""
    MATCH (d:Director)-[r:DIRECTED]->(c:Content)
    WITH d.name AS director, d.nationality AS nationality,
         count(c) AS titlesDirected,
         sum(r.awardsWon) AS totalAwards,
         sum(size(d.awards)) AS personalAwards
    WHERE titlesDirected > 1
    RETURN director, nationality, titlesDirected, totalAwards, personalAwards,
           (totalAwards + personalAwards) AS combinedImpact
    ORDER BY combinedImpact DESC
    LIMIT 20
    """)
    data = [r.data() for r in result]
    session.close()
    return {"query": "Directores con mayor impacto de premios", "results": data}

@router.get("/3")
def query3():
    """
    [María José - Q3] Contenido trending por país.
    ¿Qué títulos están marcados como trending y en cuántos países están disponibles?
    """
    session = get_session()
    result = session.run("""
    MATCH (c:Content)-[r:AVAILABLE_IN]->(co:Country)
    WHERE r.isTrending = true
    WITH c.title AS title, c.type AS type, c.releaseYear AS year,
         count(co) AS trendingCountries,
         collect(co.name)[0..5] AS sampleCountries,
         avg(r.popularity) AS avgPopularity
    WHERE trendingCountries >= 2
    RETURN title, type, year, trendingCountries, sampleCountries,
           round(avgPopularity * 100) / 100.0 AS avgPopularity
    ORDER BY trendingCountries DESC, avgPopularity DESC
    LIMIT 20
    """)
    data = [r.data() for r in result]
    session.close()
    return {"query": "Contenido trending por país", "results": data}

@router.get("/4")
def query4():
    """
    [María José - Q4] Red de co-actuaciones: pares de actores que más colaboraron juntos.
    Muestra las colaboraciones más frecuentes entre actores.
    """
    session = get_session()
    result = session.run("""
    MATCH (a1:Actor)-[:ACTED_IN]->(c:Content)<-[:ACTED_IN]-(a2:Actor)
    WHERE a1.name < a2.name
    WITH a1.name AS actor1, a2.name AS actor2,
         count(c) AS collaborations,
         collect(c.title)[0..3] AS sharedTitles
    WHERE collaborations >= 2
    RETURN actor1, actor2, collaborations, sharedTitles
    ORDER BY collaborations DESC
    LIMIT 20
    """)
    data = [r.data() for r in result]
    session.close()
    return {"query": "Pares de actores con más colaboraciones", "results": data}

@router.get("/5")
def query5():
    """
    [Ambos - Q5] Camino de usuarios similares: ¿Qué contenido descubriría un usuario
    a través de sus usuarios similares (2 saltos)?
    Simula la propagación de recomendaciones en la red social.
    """
    session = get_session()
    result = session.run("""
    MATCH (u:User)-[:SIMILAR_USER]->(similar:User)-[:WATCHED]->(rec:Content)
    WHERE NOT (u)-[:WATCHED]->(rec)
    WITH u.userId AS userId, u.name AS userName,
         rec.title AS recommendation, rec.type AS type,
         count(similar) AS recommendedByUsers
    WHERE recommendedByUsers >= 2
    RETURN userId, userName, recommendation, type, recommendedByUsers
    ORDER BY userId, recommendedByUsers DESC
    LIMIT 30
    """)
    data = [r.data() for r in result]
    session.close()
    return {"query": "Descubrimiento por usuarios similares (2 saltos)", "results": data}

@router.get("/6")
def query6():
    """
    [Ambos - Q6] Análisis de géneros por franja etaria de usuarios.
    ¿Qué géneros prefieren los usuarios según su edad?
    """
    session = get_session()
    result = session.run("""
    MATCH (u:User)-[:WATCHED]->(c:Content)-[:BELONGS_TO]->(g:Genre)
    WITH
        CASE
            WHEN u.age < 25 THEN 'Joven (< 25)'
            WHEN u.age < 40 THEN 'Adulto joven (25-39)'
            WHEN u.age < 55 THEN 'Adulto (40-54)'
            ELSE 'Senior (55+)'
        END AS ageGroup,
        g.name AS genre,
        count(*) AS views
    WITH ageGroup,
         collect({genre: genre, views: views}) AS genreViews,
         sum(views) AS totalViews
    RETURN ageGroup, totalViews,
           [x IN genreViews WHERE x.views = reduce(m=0, g IN genreViews | CASE WHEN g.views > m THEN g.views ELSE m END) | x.genre][0] AS topGenre
    ORDER BY totalViews DESC
    """)
    data = [r.data() for r in result]
    session.close()
    return {"query": "Géneros preferidos por franja etaria", "results": data}
