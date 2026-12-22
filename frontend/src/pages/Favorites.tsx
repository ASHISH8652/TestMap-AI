import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Heart,
  MapPin,
  Star,
  Trash2,
  UtensilsCrossed,
  ArrowUpRight,
} from 'lucide-react'

import Navbar from '../components/common/Navbar'
import type { FavoriteRestaurant } from '../utils/favorites'
import { getFavorites, toggleFavorite } from '../utils/favorites'

function Favorites() {
  const [favorites, setFavorites] = useState<FavoriteRestaurant[]>([])

  // Load saved restaurants
  useEffect(() => {
    setFavorites(getFavorites())
  }, [])

  // Remove a restaurant from favorites
  const handleRemove = (restaurant: FavoriteRestaurant) => {
    toggleFavorite(restaurant)

    setFavorites(getFavorites())
  }

  return (
    <>
      <Navbar />

      <main className="favorites-page">

        {/* Page heading */}
        <section className="favorites-header">
          <div className="favorites-heading-icon">
            <Heart size={30} />
          </div>

          <div>
            <span className="section-label">
              YOUR COLLECTION
            </span>

            <h1>Your Favorite Restaurants</h1>

            <p>
              Keep your favorite places together and find them whenever
              you need them.
            </p>
          </div>
        </section>

        {/* Favorite count */}
        <div className="favorites-count">
          <Heart size={18} />

          <span>
            {favorites.length}{' '}
            {favorites.length === 1 ? 'restaurant' : 'restaurants'} saved
          </span>
        </div>

        {/* Empty state */}
        {favorites.length === 0 ? (
          <section className="favorites-empty">
            <div className="favorites-empty-icon">
              <Heart size={42} />
            </div>

            <h2>No favorites yet</h2>

            <p>
              Explore restaurants and save the ones you love.
              They will appear here.
            </p>

            <Link to="/explore" className="favorites-explore-button">
              <UtensilsCrossed size={18} />
              Explore Restaurants
            </Link>
          </section>
        ) : (

          /* Favorite restaurant cards */
          <section className="favorites-grid">

            {favorites.map((restaurant) => (
              <article
                className="favorite-card"
                key={restaurant.restaurant_id}
              >

                <div className="favorite-card-top">
                  <div className="favorite-card-icon">
                    <UtensilsCrossed size={27} />
                  </div>

                  <button
                    type="button"
                    className="favorite-remove-button"
                    onClick={() => handleRemove(restaurant)}
                    aria-label={`Remove ${restaurant.restaurant_name} from favorites`}
                    title="Remove from favorites"
                  >
                    <Trash2 size={19} />
                  </button>
                </div>

                <div className="favorite-card-content">

                  <h2>{restaurant.restaurant_name}</h2>

                  <p className="favorite-cuisine">
                    {restaurant.cuisine_text ||
                      'Cuisine information unavailable'}
                  </p>

                  <div className="favorite-card-info">

                    <span>
                      <MapPin size={16} />
                      {restaurant.city_clean || 'Location unavailable'}
                    </span>

                    {restaurant.has_rating &&
                    restaurant.rating_value !== null ? (
                      <span>
                        <Star size={16} />
                        {restaurant.rating_value.toFixed(1)}
                      </span>
                    ) : (
                      <span className="rating-unavailable">
                        Rating unavailable
                      </span>
                    )}

                  </div>

                  <div className="favorite-card-actions">

                    <Link
                      to={`/restaurant/${restaurant.restaurant_id}`}
                      className="favorite-view-button"
                    >
                      View Details
                      <ArrowUpRight size={17} />
                    </Link>

                    <button
                      type="button"
                      className="favorite-heart-button"
                      onClick={() => handleRemove(restaurant)}
                      aria-label="Remove favorite"
                    >
                      <Heart size={19} fill="currentColor" />
                    </button>

                  </div>

                </div>
              </article>
            ))}

          </section>
        )}

      </main>
    </>
  )
}

export default Favorites