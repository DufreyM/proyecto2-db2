export default function Pagination({ skip, limit, total, onChange }) {
  const page = Math.floor(skip / limit)
  const totalPages = Math.ceil(total / limit)

  return (
    <div className="flex items-center gap-3 mt-4 text-sm text-zinc-400">
      <button
        disabled={page === 0}
        onClick={() => onChange(Math.max(0, skip - limit))}
        className="px-3 py-1 rounded bg-zinc-800 hover:bg-zinc-700 disabled:opacity-30 disabled:cursor-not-allowed"
      >
        ← Anterior
      </button>
      <span>
        Página <strong className="text-white">{page + 1}</strong> de{' '}
        <strong className="text-white">{totalPages || 1}</strong>
        {total > 0 && <span className="ml-2 text-zinc-500">({total} total)</span>}
      </span>
      <button
        disabled={skip + limit >= total}
        onClick={() => onChange(skip + limit)}
        className="px-3 py-1 rounded bg-zinc-800 hover:bg-zinc-700 disabled:opacity-30 disabled:cursor-not-allowed"
      >
        Siguiente →
      </button>
    </div>
  )
}
