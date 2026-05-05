import { FixedSizeList as List } from 'react-window'
import { useRef, useEffect, useState } from 'react'

/**
 * Tabla virtualizada para manejar miles de filas sin crashear.
 * Solo renderiza las filas visibles.
 */
export default function VirtualTable({ columns, data, rowHeight = 42, maxHeight = 520 }) {
  const containerRef = useRef(null)
  const [width, setWidth] = useState(800)

  useEffect(() => {
    if (!containerRef.current) return
    const ro = new ResizeObserver(([e]) => setWidth(e.contentRect.width))
    ro.observe(containerRef.current)
    return () => ro.disconnect()
  }, [])

  const height = Math.min(data.length * rowHeight + 2, maxHeight)

  const Row = ({ index, style }) => {
    const row = data[index]
    const bg = index % 2 === 0 ? 'bg-zinc-900' : 'bg-zinc-800/60'
    return (
      <div style={style} className={`flex items-center ${bg} border-b border-zinc-700/50`}>
        {columns.map((col) => (
          <div
            key={col.key}
            style={{ width: col.width ?? `${100 / columns.length}%`, minWidth: col.minWidth ?? 80 }}
            className="px-3 text-sm text-zinc-300 truncate"
            title={String(row[col.key] ?? '')}
          >
            {col.render ? col.render(row[col.key], row) : (row[col.key] ?? '—')}
          </div>
        ))}
      </div>
    )
  }

  return (
    <div ref={containerRef} className="rounded-lg overflow-hidden border border-zinc-700">
      {/* Header */}
      <div className="flex bg-zinc-800 border-b border-zinc-600">
        {columns.map((col) => (
          <div
            key={col.key}
            style={{ width: col.width ?? `${100 / columns.length}%`, minWidth: col.minWidth ?? 80 }}
            className="px-3 py-2 text-xs font-semibold text-zinc-400 uppercase tracking-wide"
          >
            {col.label}
          </div>
        ))}
      </div>
      {data.length === 0 ? (
        <div className="py-10 text-center text-zinc-500 text-sm">Sin resultados</div>
      ) : (
        <List
          height={height}
          itemCount={data.length}
          itemSize={rowHeight}
          width={width}
        >
          {Row}
        </List>
      )}
    </div>
  )
}
