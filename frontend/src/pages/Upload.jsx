import { useState, useRef } from 'react'
import { useMutation } from '@tanstack/react-query'
import { uploadCSV } from '../api'

export default function Upload() {
  const [file, setFile] = useState(null)
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef()

  const mutation = useMutation({ mutationFn: uploadCSV })

  const handleFile = (f) => {
    if (f && f.name.endsWith('.csv')) setFile(f)
    else alert('Solo se aceptan archivos .csv')
  }

  const onDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    handleFile(e.dataTransfer.files[0])
  }

  const submit = () => {
    if (!file) return
    mutation.mutate(file)
  }

  return (
    <div className="max-w-2xl">
      <h2 className="text-2xl font-bold text-white mb-2">📤 Subir CSV</h2>
      <p className="text-zinc-400 text-sm mb-6">
        Carga nuevos títulos al grafo desde un CSV. El archivo debe tener columnas compatibles con netflix_titles.csv:<br />
        <code className="text-green-400 text-xs">show_id, type, title, release_year</code> (mínimo requerido).
        Columnas opcionales: <code className="text-xs text-zinc-400">cast, director, listed_in, country, rating, duration, date_added</code>
      </p>

      <div
        onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        onClick={() => inputRef.current.click()}
        className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-colors ${
          dragging ? 'border-red-500 bg-red-900/10' : 'border-zinc-600 hover:border-zinc-400 bg-zinc-900'
        }`}
      >
        <input ref={inputRef} type="file" accept=".csv" className="hidden"
          onChange={e => handleFile(e.target.files[0])} />
        <p className="text-4xl mb-3">📂</p>
        {file ? (
          <div>
            <p className="text-white font-semibold">{file.name}</p>
            <p className="text-zinc-400 text-sm mt-1">{(file.size / 1024).toFixed(1)} KB</p>
          </div>
        ) : (
          <div>
            <p className="text-zinc-300 font-semibold">Arrastra un archivo CSV aquí</p>
            <p className="text-zinc-500 text-sm mt-1">o haz click para seleccionar</p>
          </div>
        )}
      </div>

      {file && (
        <div className="mt-4 flex gap-3">
          <button onClick={submit} disabled={mutation.isPending}
            className="px-5 py-2 bg-red-600 hover:bg-red-700 disabled:opacity-50 text-white rounded-lg text-sm font-semibold">
            {mutation.isPending ? 'Cargando...' : 'Cargar al grafo'}
          </button>
          <button onClick={() => { setFile(null); mutation.reset() }}
            className="px-5 py-2 bg-zinc-700 hover:bg-zinc-600 text-white rounded-lg text-sm">
            Cancelar
          </button>
        </div>
      )}

      {mutation.isSuccess && (
        <div className="mt-5 bg-green-900/30 border border-green-600 rounded-xl p-5">
          <p className="text-green-400 font-semibold mb-3">✅ Carga completada</p>
          <div className="grid grid-cols-3 gap-3 text-center">
            {[
              ['Filas procesadas', mutation.data.data.rowsProcessed],
              ['Nodos creados', mutation.data.data.nodesCreated],
              ['Relaciones creadas', mutation.data.data.relationsCreated],
            ].map(([l, v]) => (
              <div key={l} className="bg-zinc-800 rounded-lg p-3">
                <p className="text-zinc-400 text-xs">{l}</p>
                <p className="text-white text-xl font-bold">{v?.toLocaleString()}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {mutation.isError && (
        <div className="mt-5 bg-red-900/30 border border-red-600 rounded-xl p-4">
          <p className="text-red-400 font-semibold">❌ Error al cargar</p>
          <p className="text-zinc-400 text-sm mt-1">
            {mutation.error?.response?.data?.detail ?? mutation.error?.message}
          </p>
        </div>
      )}

      <div className="mt-8 bg-zinc-900 border border-zinc-700 rounded-xl p-5">
        <h3 className="text-white font-semibold mb-3">Formato esperado del CSV</h3>
        <div className="overflow-x-auto">
          <table className="text-xs text-zinc-400 w-full">
            <thead>
              <tr className="border-b border-zinc-700">
                {['Columna', 'Requerida', 'Descripción'].map(h => (
                  <th key={h} className="text-left py-2 pr-4 text-zinc-300">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {[
                ['show_id', '✅ Sí', 'ID único del contenido (ej: s9000)'],
                ['type', '✅ Sí', '"Movie" o "TV Show"'],
                ['title', '✅ Sí', 'Nombre del contenido'],
                ['release_year', '✅ Sí', 'Año de lanzamiento (número)'],
                ['cast', 'Opcional', 'Actores separados por coma'],
                ['director', 'Opcional', 'Directores separados por coma'],
                ['listed_in', 'Opcional', 'Géneros separados por coma'],
                ['country', 'Opcional', 'Países separados por coma'],
                ['rating', 'Opcional', 'Clasificación (PG, R, TV-MA, etc.)'],
                ['duration', 'Opcional', 'Duración ("90 min" o "3 Seasons")'],
                ['date_added', 'Opcional', 'Fecha agregada a Netflix'],
              ].map(([col, req, desc]) => (
                <tr key={col} className="border-b border-zinc-800">
                  <td className="py-1.5 pr-4 font-mono text-green-400">{col}</td>
                  <td className="py-1.5 pr-4">{req}</td>
                  <td className="py-1.5">{desc}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
