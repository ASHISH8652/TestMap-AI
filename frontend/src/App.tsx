import { Navigate, Route, Routes } from 'react-router-dom'

import Home from './pages/Home'
import Explore from './pages/Explore'
import Favorites from './pages/Favorites'
import Profile from './pages/Profile'
import RestaurantDetails from './pages/RestaurantDetails'
import AIAssistant from './pages/AIAssistant'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/explore" element={<Explore />} />
      <Route path="/ai-assistant" element={<AIAssistant />} />
      <Route path="/favorites" element={<Favorites />} />
      <Route path="/profile" element={<Profile />} />
      <Route
        path="/restaurant/:id"
        element={<RestaurantDetails />}
      />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App