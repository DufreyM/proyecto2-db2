import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Home from './pages/Home'
import Catalog from './pages/Catalog'
import Users from './pages/Users'
import Actors from './pages/Actors'
import Directors from './pages/Directors'
import Genres from './pages/Genres'
import Recommendations from './pages/Recommendations'
import Queries from './pages/Queries'
import DataScience from './pages/DataScience'
import Upload from './pages/Upload'

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/catalog" element={<Catalog />} />
        <Route path="/users" element={<Users />} />
        <Route path="/actors" element={<Actors />} />
        <Route path="/directors" element={<Directors />} />
        <Route path="/genres" element={<Genres />} />
        <Route path="/recommendations" element={<Recommendations />} />
        <Route path="/queries" element={<Queries />} />
        <Route path="/data-science" element={<DataScience />} />
        <Route path="/upload" element={<Upload />} />
      </Routes>
    </Layout>
  )
}
