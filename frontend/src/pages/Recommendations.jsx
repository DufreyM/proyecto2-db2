import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getCollaborative, getByGenre, getHybrid, getPrecomputed, getSimilarContent } from '../api'
import VirtualTable from '../components/VirtualTable'

const MODES = [
  { key: 'collaborative', label: '👥 Colaborativo', desc: 'Usuarios con historial similar' },
  { key: 'genre', label: '🏷️ Por género', desc: 'Géneros más vistos por el usuario' },
  { key: 'hybrid', label: '⚡ Híbrido', desc: 'Colaborativo + preferencias de género' },
  { key: 'precomputed', label: '💾 Pre-calculado', desc: 'RECOMMENDED_TO almacenado' },
  { key: 'similar', label: '🎬 Contenido similar', desc: 'Géneros compartidos con un título' },
]

export default function Recommendations() {
  const [mode, setMode] = useState('collaborative')
  const [userId, setUserId] = useState(1)
  const [showId, setShowId] = useState('')

  const enabled = mode !== 'similar' ? true : showId.length > 0

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['recs', mode, userId, showId],
    queryFn: async () => {
      if (mode === 'collaborative') return (await getCollaborative(userId)).data
      if (mode === 'genre') return (await getByGenre(userId)).data
      if (mode === 'hybrid') return (await getHybrid(userId)).data
      if (mode === 'precomputed') return (await getPrecomputed(userId)).data
      if (mode === 'similar') return (await getSimilarContent(showId)).data
    },
    enabled,
  })

  const columns = [
    { key: 'title', label: 'Título', minWidth: 220 },
    { key: 'type', label: 'Tipo', width: 90 },
    { key: 'year', label: 'Año', width: 70 },
    { key: 'genre', label: 'Género', width: 150 },
    { key: 'score', label: 'Score', width: 80, render: v => v != null ? Number(v).toFixed(2) : '—' },
    { key: 'reason', label: 'Razón', width: 130 },
    { key: 'sharedGenres', label: 'Géneros comunes', width: 130 },
  ]

  return (
    <div>
      <h2 className="text-2xl font-bold text-white mb-5">⭐ Recomendaciones</h2>

      <div className="flex gap-2 mb-5 flex-wrap">
        {MODES.map(m => (
          <button key={m.key} onClick={() => setMode(m.key)}
            className={`px-3 py-2 text-sm rounded-lg transition-colors ${mode === m.key ? 'bg-red-600 text-white' : 'bg-zinc-800 text-zinc-300 hover:bg-zinc-700'}`}>
            <span>{m.label}</span>
            <span className="block text-xs opacity-70">{m.desc}</span>
          </button>
        ))}
      </div>

      <div className="flex gap-3 mb-5">
        {mode !== 'similar' && (
          <div>
            <label className="text-xs text-zinc-400 block mb-1">User ID</label>
            <input type="number" value={userId} onChange={e => setUserId(Number(e.target.value))}
              className="bg-zinc-800 border border-zinc-600 rounded-lg px-3 py-2 text-sm text-white w-32 focus:outline-none focus:border-red-500" />
          </div>
        )}
        {mode === 'similar' && (
          <div>
            <label className="text-xs text-zinc-400 block mb-1">Show ID (ej: s1)</label>
            <input value={showId} onChange={e => setShowId(e.target.value)}
              className="bg-zinc-800 border border-zinc-600 rounded-lg px-3 py-2 text-sm text-white w-48 focus:outline-none focus:border-red-500" />
          </div>
        )}
        <div className="flex items-end">
          <button onClick={() => refetch()}
            className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white text-sm rounded-lg">
            Obtener recomendaciones
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="text-zinc-500 py-10 text-center">Calculando recomendaciones...</div>
      ) : data?.length === 0 ? (
        <div className="text-zinc-500 py-10 text-center">Sin recomendaciones. Intenta generar datos de visualización primero.</div>
      ) : (
        <VirtualTable columns={columns} data={data ?? []} />
      )}
    </div>
  )
}
