import { NavLink } from 'react-router-dom'

const links = [
  { to: '/', label: '🏠 Inicio' },
  { to: '/catalog', label: '🎬 Catálogo' },
  { to: '/users', label: '👤 Usuarios' },
  { to: '/actors', label: '🎭 Actores' },
  { to: '/directors', label: '🎥 Directores' },
  { to: '/genres', label: '🏷️ Géneros' },
  { to: '/recommendations', label: '⭐ Recomendaciones' },
  { to: '/queries', label: '🔍 Consultas' },
  { to: '/data-science', label: '🤖 Data Science' },
  { to: '/upload', label: '📤 Subir CSV' },
]

export default function Layout({ children }) {
  return (
    <div className="flex min-h-screen">
      <nav className="w-52 shrink-0 bg-zinc-900 border-r border-zinc-700 flex flex-col">
        <div className="px-4 py-5 border-b border-zinc-700">
          <h1 className="text-red-500 font-bold text-xl">DBLikes</h1>
          <p className="text-zinc-500 text-xs mt-1">Neo4j · Netflix</p>
        </div>
        <ul className="flex-1 py-3 overflow-y-auto">
          {links.map(({ to, label }) => (
            <li key={to}>
              <NavLink
                to={to}
                end={to === '/'}
                className={({ isActive }) =>
                  `block px-4 py-2 text-sm transition-colors ${
                    isActive
                      ? 'bg-red-600 text-white font-semibold'
                      : 'text-zinc-400 hover:text-white hover:bg-zinc-800'
                  }`
                }
              >
                {label}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
      <main className="flex-1 overflow-y-auto p-6 bg-zinc-950">{children}</main>
    </div>
  )
}
