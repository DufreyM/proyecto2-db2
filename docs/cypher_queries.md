# Consultas Cypher — DBLikes

**Proyecto 2 · Base de Datos 2 · UVG Semestre I 2026**
**Caso de uso:** Motor de recomendación (Netflix)

---

## Consulta 1 — Top actores por género
**Autor:** Leonardo Dufrey Mejía Mejía (23648)

**Descripción:** Identifica los 3 actores con más apariciones en cada categoría de contenido. Permite conocer qué actores dominan en cada género.

```cypher
MATCH (a:Actor)-[:ACTED_IN]->(c:Content)-[:BELONGS_TO]->(g:Genre)
WITH g.name AS genre, a.name AS actor, count(c) AS appearances
ORDER BY genre, appearances DESC
WITH genre, collect({actor: actor, appearances: appearances})[0..3] AS top
RETURN genre, top
ORDER BY genre
```

**Nodos involucrados:** Actor, Content, Genre
**Relaciones:** ACTED_IN, BELONGS_TO

---

## Consulta 2 — Directores con mayor impacto de premios
**Autor:** Leonardo Dufrey Mejía Mejía (23648)

**Descripción:** Calcula el impacto acumulado de cada director sumando los premios personales más los premios ganados en sus obras. Filtra directores con más de 1 título. Permite descubrir los directores más premiados del catálogo.

```cypher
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
```

**Nodos involucrados:** Director, Content
**Relaciones:** DIRECTED
**Propiedades usadas:** awardsWon (Integer en relación), awards (List en nodo)

---

## Consulta 3 — Contenido trending por país
**Autor:** María José Girón Isidro (23559)

**Descripción:** Encuentra los títulos marcados como trending (`isTrending = true`) en relaciones AVAILABLE_IN y cuenta en cuántos países están disponibles en esa condición. Incluye la popularidad promedio entre esos países.

```cypher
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
```

**Nodos involucrados:** Content, Country
**Relaciones:** AVAILABLE_IN
**Propiedades usadas:** isTrending (Boolean), popularity (Float), since (Date)

---

## Consulta 4 — Red de co-actuaciones
**Autor:** María José Girón Isidro (23559)

**Descripción:** Detecta los pares de actores que más veces han aparecido juntos en el mismo contenido. Modela la red de colaboraciones cinematográficas y muestra una muestra de los títulos compartidos.

```cypher
MATCH (a1:Actor)-[:ACTED_IN]->(c:Content)<-[:ACTED_IN]-(a2:Actor)
WHERE a1.name < a2.name
WITH a1.name AS actor1, a2.name AS actor2,
     count(c) AS collaborations,
     collect(c.title)[0..3] AS sharedTitles
WHERE collaborations >= 2
RETURN actor1, actor2, collaborations, sharedTitles
ORDER BY collaborations DESC
LIMIT 20
```

**Nodos involucrados:** Actor, Content
**Relaciones:** ACTED_IN (traversal doble)
**Nota:** `a1.name < a2.name` evita pares duplicados (A,B) y (B,A)

---

## Consulta 5 — Descubrimiento por usuarios similares (2 saltos)
**Autores:** Leonardo Dufrey Mejía & María José Girón

**Descripción:** Simula la propagación de descubrimiento en la red social. Un usuario puede descubrir contenido a través de usuarios similares que ya lo vieron. Muestra qué contenido es recomendado por 2 o más usuarios similares (mayor confianza).

```cypher
MATCH (u:User)-[:SIMILAR_USER]->(similar:User)-[:WATCHED]->(rec:Content)
WHERE NOT (u)-[:WATCHED]->(rec)
WITH u.userId AS userId, u.name AS userName,
     rec.title AS recommendation, rec.type AS type,
     count(similar) AS recommendedByUsers
WHERE recommendedByUsers >= 2
RETURN userId, userName, recommendation, type, recommendedByUsers
ORDER BY userId, recommendedByUsers DESC
LIMIT 30
```

**Nodos involucrados:** User, Content
**Relaciones:** SIMILAR_USER, WATCHED
**Patrón:** 2 saltos (User → similar User → Content)

---

## Consulta 6 — Géneros preferidos por franja etaria
**Autores:** Leonardo Dufrey Mejía & María José Girón

**Descripción:** Analiza el consumo de géneros segmentado por edad de los usuarios. Agrupa en 4 franjas (Joven, Adulto joven, Adulto, Senior) y calcula qué géneros son más consumidos en cada grupo.

```cypher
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
RETURN ageGroup, genre, views
ORDER BY ageGroup, views DESC
```

**Nodos involucrados:** User, Content, Genre
**Relaciones:** WATCHED, BELONGS_TO
**Propiedades usadas:** age (Integer en User)

---

## Resumen de asignación

| Consulta | Autor |
|---|---|
| Q1 — Top actores por género | Leonardo Dufrey Mejía (23648) |
| Q2 — Directores con mayor impacto | Leonardo Dufrey Mejía (23648) |
| Q3 — Contenido trending por país | María José Girón Isidro (23559) |
| Q4 — Red de co-actuaciones | María José Girón Isidro (23559) |
| Q5 — Descubrimiento 2 saltos | Leonardo & María José |
| Q6 — Géneros por franja etaria | Leonardo & María José |
