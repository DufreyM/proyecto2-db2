import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { runQuery } from '../api'
import VirtualTable from '../components/VirtualTable'

const QUERIES = [
  {
    n: 1,
    author: 'Leonardo Dufrey Mejía (23648)',
    title: 'Top actores por género',
    desc: 'Los 3 actores con más apariciones en cada categoría de contenido.',
    cypher: `MATCH (a:Actor)-[:ACTED_IN]->(c:Content)-[:BELONGS_TO]->(g:Genre)
WITH g.name AS genre, a.name AS actor, count(c) AS appearances
ORDER BY genre, appearances DESC
WITH genre, collect({actor: actor, appearances: appearances})[0..3] AS top
RETURN genre, top ORDER BY genre`,
  },
  {
    n: 2,
    author: 'Leonardo Dufrey Mejía (23648)',
    title: 'Directores con mayor impacto de premios',
    desc: 'Directores ordenados por la suma de premios propios + premios ganados en sus obras.',
    cypher: `MATCH (d:Director)-[r:DIRECTED]->(c:Content)
WITH d.name AS director, d.nationality AS nationality,
     count(c) AS titlesDirected, sum(r.awardsWon) AS totalAwards,
     sum(size(d.awards)) AS personalAwards
WHERE titlesDirected > 1
RETURN director, nationality, titlesDirected, totalAwards, personalAwards,
       (totalAwards + personalAwards) AS combinedImpact
ORDER BY combinedImpact DESC LIMIT 20`,
  },
  {
    n: 3,
    author: 'María José Girón Isidro (23559)',
    title: 'Contenido trending por país',
    desc: 'Títulos marcados como trending y en cuántos países están disponibles.',
    cypher: `MATCH (c:Content)-[r:AVAILABLE_IN]->(co:Country)
WHERE r.isTrending = true
WITH c.title AS title, c.type AS type, count(co) AS trendingCountries,
     avg(r.popularity) AS avgPopularity
WHERE trendingCountries >= 2
RETURN title, type, trendingCountries,
       round(avgPopularity * 100) / 100.0 AS avgPopularity
ORDER BY trendingCountries DESC LIMIT 20`,
  },
  {
    n: 4,
    author: 'María José Girón Isidro (23559)',
    title: 'Red de co-actuaciones',
    desc: 'Pares de actores que más veces han aparecido juntos en el mismo contenido.',
    cypher: `MATCH (a1:Actor)-[:ACTED_IN]->(c:Content)<-[:ACTED_IN]-(a2:Actor)
WHERE a1.name < a2.name
WITH a1.name AS actor1, a2.name AS actor2,
     count(c) AS collaborations,
     collect(c.title)[0..3] AS sharedTitles
WHERE collaborations >= 2
RETURN actor1, actor2, collaborations, sharedTitles
ORDER BY collaborations DESC LIMIT 20`,
  },
  {
    n: 5,
    author: 'Leonardo & María José',
    title: 'Descubrimiento por usuarios similares (2 saltos)',
    desc: 'Contenido que un usuario descubriría a través de su red de usuarios similares.',
    cypher: `MATCH (u:User)-[:SIMILAR_USER]->(similar:User)-[:WATCHED]->(rec:Content)
WHERE NOT (u)-[:WATCHED]->(rec)
WITH u.userId AS userId, u.name AS userName,
     rec.title AS recommendation, rec.type AS type,
     count(similar) AS recommendedByUsers
WHERE recommendedByUsers >= 2
RETURN userId, userName, recommendation, type, recommendedByUsers
ORDER BY userId, recommendedByUsers DESC LIMIT 30`,
  },
  {
    n: 6,
    author: 'Leonardo & María José',
    title: 'Géneros preferidos por franja etaria',
    desc: 'Qué géneros consume más cada grupo de edad de usuarios.',
    cypher: `MATCH (u:User)-[:WATCHED]->(c:Content)-[:BELONGS_TO]->(g:Genre)
WITH CASE
  WHEN u.age < 25 THEN 'Joven (< 25)'
  WHEN u.age < 40 THEN 'Adulto joven (25-39)'
  WHEN u.age < 55 THEN 'Adulto (40-54)'
  ELSE 'Senior (55+)'
END AS ageGroup, g.name AS genre, count(*) AS views
RETURN ageGroup, genre, views
ORDER BY ageGroup, views DESC`,
  },
]

function ResultTable({ results }) {
  if (!results || results.length === 0) return <p className="text-zinc-500 text-sm mt-3">Sin resultados.</p>

  const sample = results[0]
  const keys = Object.keys(sample)

  const columns = keys.map(k => ({
    key: k,
    label: k,
    minWidth: 120,
    render: (v) => {
      if (Array.isArray(v)) return v.map(x => typeof x === 'object' ? JSON.stringify(x) : x).join(' · ')
      if (typeof v === 'object' && v !== null) return JSON.stringify(v)
      return v ?? '—'
    }
  }))

  return <div className="mt-3"><VirtualTable columns={columns} data={results} maxHeight={320} /></div>
}

export default function Queries() {
  const [selected, setSelected] = useState(null)
  const [showCypher, setShowCypher] = useState(false)

  const mutation = useMutation({
    mutationFn: (n) => runQuery(n).then(r => r.data),
  })

  const run = (q) => {
    setSelected(q)
    setShowCypher(false)
    mutation.mutate(q.n)
  }

  return (
    <div>
      <h2 className="text-2xl font-bold text-white mb-2">🔍 Consultas Cypher</h2>
      <p className="text-zinc-400 text-sm mb-5">6 consultas sobre el grafo — 2 por integrante. Haz click en una para ejecutarla.</p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-6">
        {QUERIES.map(q => (
          <button key={q.n} onClick={() => run(q)}
            className={`text-left p-4 rounded-xl border transition-colors ${
              selected?.n === q.n
                ? 'border-red-500 bg-red-900/20'
                : 'border-zinc-700 bg-zinc-900 hover:border-zinc-500'
            }`}>
            <div className="flex items-start justify-between gap-2">
              <div>
                <span className="text-xs text-red-400 font-semibold">Q{q.n}</span>
                <p className="text-white font-semibold text-sm mt-0.5">{q.title}</p>
                <p className="text-zinc-400 text-xs mt-1">{q.desc}</p>
              </div>
              <span className="text-xs text-zinc-500 shrink-0 mt-0.5">{q.author.split(' ')[0]}</span>
            </div>
          </button>
        ))}
      </div>

      {selected && (
        <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-5">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="text-white font-semibold">{selected.title}</h3>
              <p className="text-zinc-400 text-xs mt-0.5">Autor: {selected.author}</p>
            </div>
            <button onClick={() => setShowCypher(s => !s)}
              className="text-xs text-zinc-400 hover:text-white px-3 py-1 border border-zinc-600 rounded-lg">
              {showCypher ? 'Ocultar' : 'Ver'} Cypher
            </button>
          </div>

          {showCypher && (
            <pre className="bg-zinc-800 rounded-lg p-4 text-xs text-green-400 overflow-x-auto mb-3 whitespace-pre-wrap">
              {selected.cypher}
            </pre>
          )}

          {mutation.isPending && (
            <div className="text-zinc-500 text-sm py-4 text-center">Ejecutando consulta...</div>
          )}
          {mutation.isError && (
            <div className="text-red-400 text-sm py-4">Error: {mutation.error?.message}</div>
          )}
          {mutation.isSuccess && (
            <ResultTable results={mutation.data?.results ?? mutation.data} />
          )}
        </div>
      )}
    </div>
  )
}
