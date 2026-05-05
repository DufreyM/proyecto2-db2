import { useQuery } from '@tanstack/react-query'
import { getGenres, topGenres } from '../api'
import VirtualTable from '../components/VirtualTable'

export default function Genres() {
  const { data } = useQuery({ queryKey: ['genres'], queryFn: () => getGenres({ limit: 100 }).then(r => r.data.data) })
  const { data: top } = useQuery({ queryKey: ['genres-top'], queryFn: () => topGenres().then(r => r.data) })

  const maxViews = top ? Math.max(...top.map(g => g.views)) : 1

  const columns = [
    { key: 'name', label: 'Género', minWidth: 200 },
    { key: 'description', label: 'Descripción', minWidth: 300 },
    { key: 'popularityScore', label: 'Score', width: 80, render: v => v?.toFixed(1) ?? '—' },
    { key: 'isActive', label: 'Activo', width: 70, render: v => v ? '✅' : '❌' },
  ]

  return (
    <div>
      <h2 className="text-2xl font-bold text-white mb-5">🏷️ Géneros</h2>

      {top && (
        <div className="mb-6">
          <h3 className="text-zinc-400 text-sm font-semibold mb-3">Top géneros por visualizaciones</h3>
          <div className="space-y-2">
            {top.slice(0, 10).map(g => (
              <div key={g.genre} className="flex items-center gap-3">
                <span className="text-sm text-zinc-300 w-48 truncate">{g.genre}</span>
                <div className="flex-1 bg-zinc-800 rounded-full h-2">
                  <div className="bg-red-500 h-2 rounded-full transition-all" style={{ width: `${(g.views / maxViews) * 100}%` }} />
                </div>
                <span className="text-xs text-zinc-500 w-16 text-right">{g.views} vistas</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <VirtualTable columns={columns} data={data ?? []} />
    </div>
  )
}
