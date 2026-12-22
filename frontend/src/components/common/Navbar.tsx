import { NavLink } from 'react-router-dom'

import {
  Compass,
  Heart,
  Home,
  MapPin,
  UserRound,
  Bot,
} from 'lucide-react'

function Navbar() {
  return (
    <header className="navbar">

      <NavLink to="/" className="logo">

        <span className="logo-icon">🍽️</span>

        TasteMap <span>AI</span>

      </NavLink>

      <nav className="nav-links">

        <NavLink to="/" end>
          <Home size={18} />
          Home
        </NavLink>

        <NavLink to="/explore">
          <Compass size={18} />
          Explore
        </NavLink>

        <NavLink to="/ai-assistant">
          <Bot size={18} />
          AI Assistant
        </NavLink>

        <NavLink to="/favorites">
          <Heart size={18} />
          Favorites
        </NavLink>

        <NavLink to="/profile">
          <UserRound size={18} />
          Profile
        </NavLink>

      </nav>

      <div className="location-label">

        <MapPin size={16} />

        <span>Discover nearby</span>

      </div>

    </header>
  )
}

export default Navbar