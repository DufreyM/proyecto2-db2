import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getUsers, createUser, createPremiumUser, deleteUser, updateUser, usersSummary } from '../api'
import VirtualTable from '../components/VirtualTable'
import Pagination from '../components/Pagination'

const LIMIT = 50

export default function Users() {
  const qc = useQueryClient()
  const [filters, setFilters] = useState({ skip: 0, country: '', isActive: '' })
  const [mode, setMode] = useState(null) // 'create' | 'premium'
  const [form, setForm] = useState({ userId: '', name: '', age: '', country: '', preferences: '' })
  const [editId, setEditId] = useState(null)
  const [editName, setEditName] = useState('')

  const { data, isLoading } = useQuery({
    queryKey: ['users', filters],
    queryFn: () => getUsers({ ...filters, limit: LIMIT, isActive: filters.isActive === '' ? undefined : filters.isActive === 'true' }).then(r => r.data),
    keepPreviousData: true,
  })
  const { data: summary } = useQuery({ queryKey: ['users-summary'], queryFn: () => usersSummary().then(r => r.data) })

  const createMut = useMutation({ mutationFn: createUser, onSuccess: () => { qc.invalidateQueries(['users']); setMode(null) } })
  const premiumMut = useMutation({ mutationFn: createPremiumUser, onSuccess: () => { qc.invalidateQueries(['users']); setMode(null) } })
  const deleteMut = useMutation({ mutationFn: deleteUser, onSuccess: () => qc.invalidateQueries(['users']) })
  const updateMut = useMutation({ mutationFn: ({ id, data }) => updateUser(id, data), onSuccess: () => { qc.invalidateQueries(['users']); setEditId(null) } })

  const columns = [
    { key: 'userId', label: 'ID', width: 60 },
    { key: 'name', label: 'Nombre', minWidth: 140 },
    { key: 'age', label: 'Edad', width: 60 },
    { key: 'country', label: 'País', width: 130 },
    { key: 'isActive', label: 'Activo', width: 70, render: v => v ? '✅' : '❌' },
    {
      key: 'userId', label: 'Acciones', width: 150,
      render: (id, row) => (
        <div className="flex gap-2">
          <button onClick={() => { setEditId(id); setEditName(row.name) }}
            className="text-blue-400 hover:text-blue-300 text-xs">Editar</button>
          <button onClick={() => { if (confirm('¿Eliminar?')) deleteMut.mutate(id) }}
            className="text-red-400 hover:text-red-300 text-xs">Eliminar</button>
        </div>
      )
    }
  ]

  const submit = () => {
    const payload = {
      userId: Number(form.userId), name: form.name,
      age: Number(form.age), country: form.country,
      preferences: form.preferences ? form.preferences.split(',').map(s => s.trim()) : [],
      isActive: true,
    }
    mode === 'premium' ? premiumMut.mutate(payload) : createMut.mutate(payload)
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-5">
        <h2 className="text-2xl font-bold text-white">👤 Usuarios</h2>
        <div className="flex gap-2">
          <button onClick={() => setMode('create')}
            className="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-sm rounded-lg">+ Usuario</button>
          <button onClick={() => setMode('premium')}
            className="px-3 py-1.5 bg-yellow-500 hover:bg-yellow-600 text-black text-sm rounded-lg">+ Premium</button>
        </div>
      </div>

      {summary && (
        <div className="grid grid-cols-4 gap-3 mb-5">
          {[['Total', summary.total, 'text-white'], ['Activos', summary.activeCount, 'text-green-400'],
            ['Premium', summary.premiumCount, 'text-yellow-400'], ['Edad prom.', Math.round(summary.avgAge ?? 0), 'text-blue-400']
          ].map(([l, v, c]) => (
            <div key={l} className="bg-zinc-900 border border-zinc-700 rounded-lg p-3 text-center">
              <p className="text-zinc-500 text-xs">{l}</p>
              <p className={`text-xl font-bold ${c}`}>{v}</p>
            </div>
          ))}
        </div>
      )}

      {mode && (
        <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-5 mb-5 grid grid-cols-3 gap-3">
          <h3 className="col-span-3 text-white font-semibold">
            {mode === 'premium' ? '⭐ Nuevo usuario Premium (2 labels: User + Premium)' : '+ Nuevo usuario'}
          </h3>
          {[['userId', 'User ID'], ['name', 'Nombre'], ['age', 'Edad'],
            ['country', 'País'], ['preferences', 'Preferencias (separadas por coma)']
          ].map(([k, label]) => (
            <div key={k} className={k === 'preferences' ? 'col-span-2' : ''}>
              <label className="text-xs text-zinc-400 block mb-1">{label}</label>
              <input value={form[k]} onChange={e => setForm(f => ({ ...f, [k]: e.target.value }))}
                className="w-full bg-zinc-800 border border-zinc-600 rounded px-3 py-1.5 text-sm text-white" />
            </div>
          ))}
          <div className="col-span-3 flex gap-2">
            <button onClick={submit} className="px-4 py-1.5 bg-green-600 hover:bg-green-700 text-white text-sm rounded-lg">Guardar</button>
            <button onClick={() => setMode(null)} className="px-4 py-1.5 bg-zinc-700 text-white text-sm rounded-lg">Cancelar</button>
          </div>
        </div>
      )}

      {editId !== null && (
        <div className="bg-zinc-900 border border-yellow-600 rounded-xl p-4 mb-5 flex gap-3 items-end">
          <div>
            <label className="text-xs text-zinc-400 block mb-1">Editar nombre (User {editId})</label>
            <input value={editName} onChange={e => setEditName(e.target.value)}
              className="bg-zinc-800 border border-zinc-600 rounded px-3 py-1.5 text-sm text-white" />
          </div>
          <button onClick={() => updateMut.mutate({ id: editId, data: { name: editName } })}
            className="px-4 py-1.5 bg-yellow-500 hover:bg-yellow-600 text-black text-sm rounded-lg">Actualizar</button>
          <button onClick={() => setEditId(null)} className="px-4 py-1.5 bg-zinc-700 text-white text-sm rounded-lg">Cancelar</button>
        </div>
      )}

      <div className="flex gap-3 mb-4">
        <input placeholder="Filtrar por país..." onChange={e => setFilters(f => ({ ...f, country: e.target.value, skip: 0 }))}
          className="bg-zinc-800 border border-zinc-600 rounded-lg px-3 py-2 text-sm text-white w-48 focus:outline-none focus:border-red-500" />
        <select onChange={e => setFilters(f => ({ ...f, isActive: e.target.value, skip: 0 }))}
          className="bg-zinc-800 border border-zinc-600 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-red-500">
          <option value="">Todos</option>
          <option value="true">Activos</option>
          <option value="false">Inactivos</option>
        </select>
      </div>

      {isLoading ? <div className="text-zinc-500 py-10 text-center">Cargando...</div> : (
        <>
          <VirtualTable columns={columns} data={data ?? []} />
          <Pagination skip={filters.skip} limit={LIMIT} total={data?.length >= LIMIT ? filters.skip + LIMIT + 1 : filters.skip + (data?.length ?? 0)}
            onChange={s => setFilters(f => ({ ...f, skip: s }))} />
        </>
      )}
    </div>
  )
}
