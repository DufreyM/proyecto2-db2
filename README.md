# DBLikes — Sistema de Recomendación Netflix con Neo4j

**Proyecto 2 · Base de Datos 2 · UVG Semestre I 2026**
**Integrantes:** Leonardo Dufrey Mejía (23648) · María José Girón Isidro (23559) · Dilary Sarahí Cruz López (231010)

---

## Descripción

Motor de recomendación de contenido (películas y series) basado en Neo4j AuraDB. Usa el dataset real de Netflix (~8800 títulos) y modela un grafo con 6 labels y 10 tipos de relaciones para generar recomendaciones personalizadas mediante filtrado colaborativo y por contenido.

## Tecnologías

- **Base de datos:** Neo4j AuraDB
- **Backend:** Python · FastAPI · uvicorn
- **Frontend:** React · Vite · TailwindCSS · react-window · TanStack Query
- **Dataset:** `netflix_titles.csv`

---

## Cómo correr el proyecto

### 1. Variables de entorno

Crea el archivo `backend/.env` con las credenciales de tu instancia Neo4j AuraDB:

```env
NEO4J_URI=neo4j+s://<id>.databases.neo4j.io
NEO4J_USER=<usuario>
NEO4J_PASSWORD=<contraseña>
NEO4J_DATABASE=<nombre-base>
```

> Las credenciales se obtienen al crear la instancia en [console.neo4j.io](https://console.neo4j.io). El archivo `.env` está en `.gitignore` y nunca se sube al repositorio.

### 2. Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

API disponible en `http://localhost:8000`
Documentación interactiva (Swagger) en `http://localhost:8000/docs`

### 3. Cargar datos en Neo4j (una sola vez)

La primera vez debes poblar la base de datos ejecutando los scripts en orden:

```bash
cd backend
python scripts/load_data.py    # carga el CSV de Netflix (~8800 títulos)
python scripts/add_likes.py    # crea usuarios y relaciones LIKES
python scripts/add_follows.py  # crea relaciones FOLLOWS entre usuarios
python scripts/add_country.py  # agrega propiedad country a los nodos
```

> Esto solo se hace una vez. Los datos quedan persistidos en AuraDB.

### 4. Enriquecer datos en Neo4j (una sola vez)

```bash
cd backend
python scripts/enrich_properties.py
```

Agrega las propiedades faltantes (nationality, birthYear, awards, popularityScore, etc.) a todos los nodos ya cargados sin borrar nada.

### 5. Frontend

```bash
cd frontend
npm install
npm run dev
```

App disponible en `http://localhost:5173`

> El frontend hace proxy de `/api/*` a `http://localhost:8000` automáticamente.

---

## Modelo de datos

### Labels (nodos)

| Label | Propiedades principales |
|---|---|
| `Content` | showId, title, type, releaseYear, rating, duration, dateAdded |
| `Actor` | name, nationality, birthYear, awards (List), isActive |
| `Director` | name, nationality, experienceYears, awards (List), isActive |
| `Genre` | name, description, popularityScore (Float), createdAt, isActive |
| `User` | userId, name, age, country, preferences (List), isActive, createdAt |
| `Country` | name, region, population, isActive, createdAt |

Nodo con múltiples labels: `User:Premium`

### Tipos de relaciones (10)

| Relación | Desde → Hacia | Propiedades |
|---|---|---|
| `ACTED_IN` | Actor → Content | role, importance, isMainCharacter |
| `DIRECTED` | Director → Content | year, awardsWon, isDebut |
| `BELONGS_TO` | Content → Genre | relevance, addedAt, isPrimary |
| `WATCHED` | User → Content | rating, watchedAt, liked |
| `LIKES` | User → Genre | level, createdAt, isFavorite |
| `FOLLOWS` | User → Actor | since, interestLevel, notificationsEnabled |
| `SIMILAR_TO` | Content ↔ Content | similarityScore, basedOn, createdAt |
| `SIMILAR_USER` | User ↔ User | similarityScore, basedOn, computedAt |
| `RECOMMENDED_TO` | Content → User | score, reason, createdAt |
| `AVAILABLE_IN` | Content → Country | since, popularity, isTrending |

### Tipos de datos utilizados

- **String:** name, title, type, nationality, reason...
- **Integer:** userId, releaseYear, age, birthYear, importance...
- **Float:** similarityScore, popularityScore, rating, relevance...
- **Boolean:** isActive, liked, isTrending, isMainCharacter...
- **List:** awards, preferences
- **Date:** dateAdded, createdAt, watchedAt, since...

---

## Consultas Cypher

Ver [`docs/cypher_queries.md`](docs/cypher_queries.md) para las 6 consultas con descripción completa.

| # | Título | Autor |
|---|---|---|
| Q1 | Top actores por género | Leonardo |
| Q2 | Directores con mayor impacto de premios | Leonardo |
| Q3 | Contenido trending por país | María José |
| Q4 | Red de co-actuaciones | María José |
| Q5 | Descubrimiento por usuarios similares | Ambos |
| Q6 | Géneros preferidos por franja etaria | Ambos |

---

## Algoritmos de Data Science (extra)

- **Jaccard Similarity** entre usuarios → relaciones `SIMILAR_USER`
- **Cosine Similarity** entre contenidos (vectores de géneros) → relaciones `SIMILAR_TO`

Se ejecutan desde la pestaña "Data Science" del frontend o vía los endpoints `/data-science/*`.

---

## Estructura del proyecto

```
backend/
  main.py              ← FastAPI entry point
  db.py                ← Conexión Neo4j AuraDB
  requirements.txt
  routers/
    users.py           ← CRUD + bulk + propiedades
    content.py         ← CRUD + bulk + propiedades + paginación
    actors.py
    directors.py
    genres.py
    relations.py       ← WATCHED, ACTED_IN, BELONGS_TO, LIKES, FOLLOWS
    recommendations.py ← 5 algoritmos de recomendación
    queries.py         ← 6 consultas Cypher
    upload.py          ← Carga de CSV
    data_science.py    ← Jaccard + Cosine en Python
  scripts/
    enrich_properties.py
    load_data.py
    add_country.py / add_follows.py / add_likes.py
    similar_content.py / similar_users.py / save_recommendations.py
  netflix_titles.csv
frontend/
  src/
    api.js
    App.jsx
    main.jsx
    components/ (Layout, VirtualTable, Pagination)
    pages/ (Home, Catalog, Users, Actors, Directors, Genres,
            Recommendations, Queries, DataScience, Upload)
docs/
  cypher_queries.md
```
