import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { computeUserSimilarity, computeContentSimilarity, saveRecommendations, dsStats } from '../api'

function StatBox({ label, value, color = 'text-white' }) {
  return (
    <div className="bg-zinc-800 rounded-lg p-4 text-center">
      <p className="text-zinc-400 text-xs mb-1">{label}</p>
      <p className={`text-2xl font-bold ${color}`}>{value ?? '—'}</p>
    </div>
  )
}

function AlgoCard({ title, desc, algo, tag, onRun, loading, result, error }) {
  return (
    <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-5">
      <div className="flex items-start justify-between gap-3 mb-3">
        <div>
          <span className="text-xs text-purple-400 font-semibold">{tag}</span>
          <h3 className="text-white font-semibold mt-0.5">{title}</h3>
          <p className="text-zinc-400 text-sm mt-1">{desc}</p>
        </div>
        <button onClick={onRun} disabled={loading}
          className="shrink-0 px-4 py-2 bg-purple-600 hover:bg-purple-700 disabled:opacity-50 text-white text-sm rounded-lg transition-colors">
          {loading ? 'Ejecutando...' : '▶ Ejecutar'}
        </button>
      </div>

      {error && <p className="text-red-400 text-sm mt-2">Error: {error.message}</p>}

      {result && (
        <div className="mt-3 bg-zinc-800 rounded-lg p-4">
          {Object.entries(result).map(([k, v]) => (
            <div key={k} className="flex justify-between text-sm py-1 border-b border-zinc-700/50 last:border-0">
              <span className="text-zinc-400">{k}</span>
              <span className="text-white font-mono">{typeof v === 'number' ? v.toLocaleString() : String(v)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default function DataScience() {
  const qc = useQueryClient()
  const [results, setResults] = useState({})

  const { data: stats, refetch: refetchStats } = useQuery({
    queryKey: ['ds-stats'],
    queryFn: () => dsStats().then(r => r.data),
  })

  const userSim = useMutation({
    mutationFn: () => computeUserSimilarity().then(r => r.data),
    onSuccess: (data) => { setResults(r => ({ ...r, userSim: data })); refetchStats() },
  })
  const contentSim = useMutation({
    mutationFn: () => computeContentSimilarity().then(r => r.data),
    onSuccess: (data) => { setResults(r => ({ ...r, contentSim: data })); refetchStats() },
  })
  const saveRecs = useMutation({
    mutationFn: () => saveRecommendations().then(r => r.data),
    onSuccess: (data) => { setResults(r => ({ ...r, saveRecs: data })); refetchStats() },
  })

  return (
    <div>
      <h2 className="text-2xl font-bold text-white mb-2">🤖 Data Science</h2>
      <p className="text-zinc-400 text-sm mb-5">
        Algoritmos implementados en Python que calculan similitud y guardan relaciones en Neo4j.
      </p>

      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
          <StatBox label="SIMILAR_USER" value={stats.userSim?.toLocaleString()} color="text-blue-400" />
          <StatBox label="Avg User Similarity" value={stats.avgUserSim} color="text-blue-300" />
          <StatBox label="SIMILAR_TO" value={stats.contentSim?.toLocaleString()} color="text-purple-400" />
          <StatBox label="RECOMMENDED_TO" value={stats.recommendations?.toLocaleString()} color="text-green-400" />
        </div>
      )}

      <div className="space-y-4">
        <AlgoCard
          title="User Similarity (Jaccard)"
          tag="Filtrado Colaborativo"
          desc="Calcula la similitud de Jaccard entre todos los pares de usuarios basándose en su historial de WATCHED. Guarda las top 100 relaciones SIMILAR_USER en Neo4j."
          onRun={() => userSim.mutate()}
          loading={userSim.isPending}
          result={results.userSim}
          error={userSim.error}
        />

        <AlgoCard
          title="Content Similarity (Cosine)"
          tag="Filtrado por Contenido"
          desc="Crea vectores de géneros para cada contenido y calcula cosine similarity. Guarda las top 500 relaciones SIMILAR_TO. Útil para cold start (usuarios nuevos)."
          onRun={() => contentSim.mutate()}
          loading={contentSim.isPending}
          result={results.contentSim}
          error={contentSim.error}
        />

        <AlgoCard
          title="Guardar Recomendaciones"
          tag="RECOMMENDED_TO"
          desc="Genera relaciones RECOMMENDED_TO basándose en las relaciones SIMILAR_USER calculadas. Estas recomendaciones pre-computadas se consultan desde la pestaña Recomendaciones."
          onRun={() => saveRecs.mutate()}
          loading={saveRecs.isPending}
          result={results.saveRecs}
          error={saveRecs.error}
        />
      </div>

      <div className="mt-6 bg-zinc-900 border border-zinc-700 rounded-xl p-5">
        <h3 className="text-white font-semibold mb-3">Explicación de algoritmos</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-zinc-400">
          <div>
            <p className="text-purple-400 font-semibold mb-1">Jaccard (usuarios)</p>
            <p>sim(A,B) = |A ∩ B| / |A ∪ B|</p>
            <p className="mt-1">Compara los conjuntos de contenido visto por cada par de usuarios. Alta similitud = gustos compartidos.</p>
          </div>
          <div>
            <p className="text-blue-400 font-semibold mb-1">Cosine (contenido)</p>
            <p>sim(A,B) = (A·B) / (‖A‖ · ‖B‖)</p>
            <p className="mt-1">Cada contenido es un vector de géneros. Contenidos con géneros similares tienen ángulo pequeño entre sus vectores.</p>
          </div>
        </div>
      </div>
    </div>
  )
}
