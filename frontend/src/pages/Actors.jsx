import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getActors, topActors } from '../api'
import VirtualTable from '../components/VirtualTable'
import Pagination from '../components/Pagination'

const LIMIT = 50

export default function Actors() {
  const [filters, setFilters] = useState({ skip: 0, search: '', nationality: '' })
  const [view, setView] = useState('list') // 'list' | 'top'

  const { data, isLoading } = useQuery({
    queryKey: ['actors', filters],
    queryFn: () => getActors({ ...filters, limit: LIMIT }).then(r => r.data),
    enabled: view === 'list',
    keepPreviousData: true,
  })

  const { data: top } = useQuery({
    queryKey: ['actors-top'],
    queryFn: () => topActors().then(r => r.data),
    enabled: view === 'top',
  })

  const listColumns = [
    { key: 'name', label: 'Nombre', minWidth: 180 },
    { key: 'nationality', label: 'Nacionalidad', width: 130 },
    { key: 'birthYear', label: 'Nacimiento', width: 100 },
    { key: 'awards', label: 'Premios', minWidth: 200, render: v => Array.isArray(v) ? v.join(', ') || '—' : v ?? '—' },
    { key: 'isActive', label: 'Activo', width: 70, render: v => v ? '✅' : '❌' },
  ]

  const topColumns = [
    { key: 'actor', label: 'Actor', minWidth: 180 },
    { key: 'nationality', label: 'Nacionalidad', width: 130 },
    { key: 'appearances', label: 'Apariciones', width: 110 },
  ]

  return (
    <div>
      <div className="flex items-center justify-between mb-5">
        <h2 className="text-2xl font-bold text-white">🎭 Actores</h2>
        <div className="flex gap-2">
          <button onClick={() => setView('list')} className={`px-3 py-1.5 text-sm rounded-lg ${view === 'list' ? 'bg-red-600 text-white' : 'bg-zinc-800 text-zinc-300'}`}>Lista</button>
          <button onClick={() => setView('top')} className={`px-3 py-1.5 text-sm rounded-lg ${view === 'top' ? 'bg-red-600 text-white' : 'bg-zinc-800 text-zinc-300'}`}>Top 20</button>
        </div>
      </div>

      {view === 'list' && (
        <>
          <div className="flex gap-3 mb-4">
            <input placeholder="Buscar actor..." onChange={e => setFilters(f => ({ ...f, search: e.target.value, skip: 0 }))}
              className="bg-zinc-800 border border-zinc-600 rounded-lg px-3 py-2 text-sm text-white w-56 focus:outline-none focus:border-red-500" />
            <input placeholder="Nacionalidad..." onChange={e => setFilters(f => ({ ...f, nationality: e.target.value, skip: 0 }))}
              className="bg-zinc-800 border border-zinc-600 rounded-lg px-3 py-2 text-sm text-white w-44 focus:outline-none focus:border-red-500" />
          </div>
          {isLoading ? <div className="text-zinc-500 py-10 text-center">Cargando...</div> : (
            <>
              <VirtualTable columns={listColumns} data={data?.data ?? []} />
              <Pagination skip={filters.skip} limit={LIMIT} total={data?.total ?? 0}
                onChange={s => setFilters(f => ({ ...f, skip: s }))} />
            </>
          )}
        </>
      )}

      {view === 'top' && (
        <VirtualTable columns={topColumns} data={top ?? []} />
      )}
    </div>
  )
}
