import { useQuery } from '@tanstack/react-query'
import { healthCheck, usersSummary, contentByType } from '../api'
import { Link } from 'react-router-dom'

function StatCard({ label, value, color = 'text-red-400' }) {
  return (
    <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-5">
      <p className="text-zinc-400 text-sm">{label}</p>
      <p className={`text-3xl font-bold mt-1 ${color}`}>{value ?? '—'}</p>
    </div>
  )
}

export default function Home() {
  const { data: health } = useQuery({ queryKey: ['health'], queryFn: () => healthCheck().then(r => r.data) })
  const { data: summary } = useQuery({ queryKey: ['users-summary'], queryFn: () => usersSummary().then(r => r.data) })
  const { data: types } = useQuery({ queryKey: ['content-types'], queryFn: () => contentByType().then(r => r.data) })

  const movies = types?.find(t => t.type === 'Movie')?.count ?? 0
  const shows = types?.find(t => t.type === 'TV Show')?.count ?? 0

  return (
    <div className="max-w-4xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white">DBLikes</h1>
        <p className="text-zinc-400 mt-1">Sistema de recomendación Netflix · Neo4j AuraDB</p>
        <span className={`inline-flex items-center gap-1 mt-2 text-xs px-2 py-1 rounded-full ${
          health?.status === 'ok' ? 'bg-green-900/50 text-green-400' : 'bg-red-900/50 text-red-400'
        }`}>
          {health?.status === 'ok' ? '● Conectado' : '● Sin conexión'}
        </span>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard label="Nodos totales" value={health?.totalNodes?.toLocaleString()} />
        <StatCard label="Usuarios" value={summary?.total} color="text-blue-400" />
        <StatCard label="Películas" value={movies?.toLocaleString()} color="text-purple-400" />
        <StatCard label="TV Shows" value={shows?.toLocaleString()} color="text-yellow-400" />
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
        {[
          { to: '/catalog', label: '🎬 Explorar catálogo', desc: 'Busca y filtra miles de títulos' },
          { to: '/users', label: '👤 Gestionar usuarios', desc: 'CRUD completo de usuarios' },
          { to: '/recommendations', label: '⭐ Recomendaciones', desc: 'Algoritmos colaborativos y por contenido' },
          { to: '/queries', label: '🔍 Consultas Cypher', desc: '6 consultas sobre el grafo' },
          { to: '/data-science', label: '🤖 Data Science', desc: 'Jaccard · Cosine similarity' },
          { to: '/upload', label: '📤 Subir CSV', desc: 'Carga masiva desde archivo' },
        ].map(({ to, label, desc }) => (
          <Link key={to} to={to}
            className="bg-zinc-900 border border-zinc-700 rounded-xl p-4 hover:border-red-500 transition-colors group">
            <p className="font-semibold text-white group-hover:text-red-400 transition-colors">{label}</p>
            <p className="text-zinc-500 text-sm mt-1">{desc}</p>
          </Link>
        ))}
      </div>
    </div>
  )
}
