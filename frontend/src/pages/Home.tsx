import { ArrowRight, Search, Sparkles } from 'lucide-react'
import { Link } from 'react-router-dom'
import Navbar from '../components/common/Navbar'

function Home() {
  return (
    <>
      <Navbar />

      <main className="home-page">
        <section className="hero">
          <div className="hero-content">
            <div className="eyebrow">
              <Sparkles size={16} />
              AI-POWERED RESTAURANT DISCOVERY
            </div>

            <h1>
              Find food that
              <br />
              <span>feels like you.</span>
            </h1>

            <p>
              Tell us what you're craving. TasteMap AI helps you discover
              restaurants that match your taste, budget and location.
            </p>

            <div className="hero-actions">
              <Link to="/explore" className="primary-button">
                Explore Restaurants <ArrowRight size={18} />
              </Link>

              <Link to="/favorites" className="secondary-button">
                My Favorites
              </Link>
            </div>
          </div>

          <div className="hero-visual">
            <img
              src="https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1000"
              alt="Beautiful restaurant dining atmosphere"
            />

            <div className="floating-card">
              <span>✨</span>
              <div>
                <strong>Smart recommendations</strong>
                <small>Made around your preferences</small>
              </div>
            </div>
          </div>
        </section>

        <section className="search-section">
          <div>
            <span className="section-label">YOUR NEXT FOOD ADVENTURE</span>
            <h2>What are you craving today?</h2>
          </div>

          <Link to="/explore" className="search-box">
            <Search size={20} />
            <span>Search restaurants, cuisines or locations...</span>
            <ArrowRight size={19} />
          </Link>
        </section>

        <section className="feature-section">
          <div className="section-heading">
            <span className="section-label">WHY TASTEMAP AI?</span>
            <h2>More than just restaurant search.</h2>
          </div>

          <div className="feature-grid">
            <article className="feature-card">
              <span>🤖</span>
              <h3>AI Recommendations</h3>
              <p>Discover restaurants based on your food preferences.</p>
            </article>

            <article className="feature-card">
              <span>📍</span>
              <h3>Nearby Discovery</h3>
              <p>Find restaurants around your current location.</p>
            </article>

            <article className="feature-card">
              <span>❤️</span>
              <h3>Save Favorites</h3>
              <p>Keep your favourite places together in one collection.</p>
            </article>
          </div>
        </section>
      </main>
    </>
  )
}

export default Home