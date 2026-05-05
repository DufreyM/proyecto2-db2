import { useState, useCallback } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getContents, deleteContent, getGenres, createContent } from '../api'
import VirtualTable from '../components/VirtualTable'
import Pagination from '../components/Pagination'

const LIMIT = 50

function useDebounce(fn, ms) {
  const timer = { current: null }
  return (...args) => {
    clearTimeout(timer.current)
    timer.current = setTimeout(() => fn(...args), ms)
  }
}

export default function Catalog() {
  const qc = useQueryClient()
  const [filters, setFilters] = useState({ type: '', genre: '', search: '', skip: 0 })
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({ showId: '', title: '', type: 'Movie', releaseYear: 2024, rating: 'NR', duration: '' })

  const { data, isLoading } = useQuery({
    queryKey: ['contents', filters],
    queryFn: () => getContents({ ...filters, limit: LIMIT }).then(r => r.data),
    keepPreviousData: true,
  })

  const { data: genres } = useQuery({
    queryKey: ['genres-list'],
    queryFn: () => getGenres({ limit: 100 }).then(r => r.data.data),
  })

  const deleteMut = useMutation({
    mutationFn: deleteContent,
    onSuccess: () => qc.invalidateQueries(['contents']),
  })

  const createMut = useMutation({
    mutationFn: createContent,
    onSuccess: () => { qc.invalidateQueries(['contents']); setShowCreate(false) },
  })

  const setFilter = (key, val) => setFilters(f => ({ ...f, [key]: val, skip: 0 }))

  const columns = [
    { key: 'title', label: 'Título', minWidth: 200 },
    { key: 'type', label: 'Tipo', width: 90 },
    { key: 'releaseYear', label: 'Año', width: 70 },
    { key: 'rating', label: 'Rating', width: 80 },
    { key: 'duration', label: 'Duración', width: 100 },
    {
      key: 'showId', label: 'Acciones', width: 90,
      render: (showId) => (
        <button
          onClick={() => { if (confirm('¿Eliminar?')) deleteMut.mutate(showId) }}
          className="text-red-400 hover:text-red-300 text-xs"
        >
          Eliminar
        </button>
      )
    }
  ]

  return (
    <div>
      <div className="flex items-center justify-between mb-5">
        <h2 className="text-2xl font-bold text-white">🎬 Catálogo</h2>
        <button onClick={() => setShowCreate(!showCreate)}
          className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white text-sm rounded-lg">
          + Agregar contenido
        </button>
      </div>

      {showCreate && (
        <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-5 mb-5 grid grid-cols-3 gap-3">
          {[
            ['showId', 'Show ID'], ['title', 'Título'], ['type', 'Tipo'],
            ['releaseYear', 'Año'], ['rating', 'Rating'], ['duration', 'Duración']
          ].map(([k, label]) => (
            <div key={k}>
              <label className="text-xs text-zinc-400 block mb-1">{label}</label>
              <input value={form[k]} onChange={e => setForm(f => ({ ...f, [k]: e.target.value }))}
                className="w-full bg-zinc-800 border border-zinc-600 rounded px-3 py-1.5 text-sm text-white" />
            </div>
          ))}
          <div className="col-span-3 flex gap-2 pt-1">
            <button onClick={() => createMut.mutate({ ...form, releaseYear: Number(form.releaseYear) })}
              className="px-4 py-1.5 bg-green-600 hover:bg-green-700 text-white text-sm rounded-lg">
              Guardar
            </button>
            <button onClick={() => setShowCreate(false)}
              className="px-4 py-1.5 bg-zinc-700 text-white text-sm rounded-lg">
              Cancelar
            </button>
          </div>
        </div>
      )}

      {/* Filtros */}
      <div className="flex gap-3 mb-4 flex-wrap">
        <input placeholder="Buscar título..."
          onChange={e => setFilter('search', e.target.value)}
          className="bg-zinc-800 border border-zinc-600 rounded-lg px-3 py-2 text-sm text-white w-56 focus:outline-none focus:border-red-500" />
        <select onChange={e => setFilter('type', e.target.value)}
          className="bg-zinc-800 border border-zinc-600 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-red-500">
          <option value="">Todos los tipos</option>
          <option value="Movie">Movie</option>
          <option value="TV Show">TV Show</option>
        </select>
        <select onChange={e => setFilter('genre', e.target.value)}
          className="bg-zinc-800 border border-zinc-600 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-red-500">
          <option value="">Todos los géneros</option>
          {genres?.map(g => <option key={g.name} value={g.name}>{g.name}</option>)}
        </select>
      </div>

      {isLoading ? (
        <div className="text-zinc-500 py-10 text-center">Cargando...</div>
      ) : (
        <>
          <VirtualTable columns={columns} data={data?.data ?? []} />
          <Pagination
            skip={filters.skip} limit={LIMIT} total={data?.total ?? 0}
            onChange={(s) => setFilters(f => ({ ...f, skip: s }))}
          />
        </>
      )}
    </div>
  )
}
