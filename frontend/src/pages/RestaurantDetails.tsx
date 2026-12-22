import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  ArrowLeft,
  ArrowUpRight,
  MapPin,
  Star,
  UtensilsCrossed,
  LoaderCircle,
  MapPinned,
  Sparkles,
  Heart,
} from 'lucide-react'

import Navbar from '../components/common/Navbar'
import api from '../services/api'
import {
  isFavorite,
  toggleFavorite,
} from '../utils/favorites'

interface Restaurant {
  restaurant_id: number
  restaurant_name: string
  cuisine_text: string
  city_clean: string
  locality_clean: string
  rating_value: number | null
  has_rating: boolean
  popularity_score: number | null
  latitude: number | null
  longitude: number | null
  has_valid_coordinates: boolean
  price_range: number | null
}

interface RestaurantDetailsResponse {
  status: string
  restaurant: Restaurant
}

interface Recommendation {
  restaurant_id: number
  restaurant_name: string
  cuisines: string
  similarity_score: number
}

interface RecommendationResponse {
  status: string
  restaurant_id: string
  total_recommendations: number
  recommendations: Recommendation[]
}

function RestaurantDetails() {
  const { id } = useParams<{ id: string }>()

  const [restaurant, setRestaurant] = useState<Restaurant | null>(null)
  const [recommendations, setRecommendations] = useState<Recommendation[]>([])

  const [loading, setLoading] = useState(true)
  const [recommendationsLoading, setRecommendationsLoading] = useState(true)
  const [error, setError] = useState('')
  const [favorite, setFavorite] = useState(false)

  // Fetch restaurant details
  useEffect(() => {
    const fetchRestaurant = async () => {
      if (!id) {
        setError('Invalid restaurant ID.')
        setLoading(false)
        return
      }

      try {
        setLoading(true)
        setError('')
        setRestaurant(null)

        const response = await api.get<RestaurantDetailsResponse>(
          `/restaurants/${id}`,
        )

        setRestaurant(response.data.restaurant)
      } catch {
        setError('Unable to load restaurant details.')
      } finally {
        setLoading(false)
      }
    }

    fetchRestaurant()
  }, [id])

  // Fetch AI-powered recommendations
  useEffect(() => {
    const fetchRecommendations = async () => {
      if (!id) {
        setRecommendations([])
        setRecommendationsLoading(false)
        return
      }

      try {
        setRecommendationsLoading(true)

        const response = await api.get<RecommendationResponse>(
          `/recommendations/${id}?top_n=5`,
        )

        setRecommendations(response.data.recommendations || [])
      } catch (error) {
        console.error('Unable to load recommendations:', error)
        setRecommendations([])
      } finally {
        setRecommendationsLoading(false)
      }
    }

    fetchRecommendations()
  }, [id])

  // Synchronize favorite state
  useEffect(() => {
    if (restaurant) {
      setFavorite(isFavorite(restaurant.restaurant_id))
    }
  }, [restaurant])

  // Add or remove favorite
  const handleFavoriteToggle = () => {
    if (!restaurant) return

    const updatedStatus = toggleFavorite(restaurant)

    setFavorite(updatedStatus)
  }

  // Loading state
  if (loading) {
    return (
      <>
        <Navbar />

        <main className="details-state">
          <LoaderCircle className="loading-icon" size={35} />
          <p>Loading restaurant details...</p>
        </main>
      </>
    )
  }

  // Error state
  if (error || !restaurant) {
    return (
      <>
        <Navbar />

        <main className="details-state">
          <h2>Restaurant not found</h2>
          <p>{error || 'Restaurant information is unavailable.'}</p>

          <Link to="/explore" className="back-button">
            <ArrowLeft size={17} />
            Back to Explore
          </Link>
        </main>
      </>
    )
  }

  // Validate restaurant coordinates
  const hasCoordinates =
    restaurant.has_valid_coordinates &&
    restaurant.latitude !== null &&
    restaurant.longitude !== null

  const mapUrl = hasCoordinates
    ? `https://www.google.com/maps?q=${restaurant.latitude},${restaurant.longitude}`
    : null

  return (
    <>
      <Navbar />

      <main className="restaurant-details-page">
        <Link to="/explore" className="details-back-link">
          <ArrowLeft size={17} />
          Back to Explore
        </Link>

        {/* Restaurant heading */}
        <section className="restaurant-details-header">
          <div className="restaurant-details-icon">
            <UtensilsCrossed size={38} />
          </div>

          <div className="restaurant-details-heading">
            <span className="section-label">
              RESTAURANT DETAILS
            </span>

            <h1>{restaurant.restaurant_name}</h1>

            <p>
              {restaurant.cuisine_text ||
                'Cuisine information unavailable'}
            </p>
          </div>

          <button
            type="button"
            className={`details-favorite-button ${
              favorite ? 'is-favorite' : ''
            }`}
            onClick={handleFavoriteToggle}
          >
            <Heart
              size={20}
              fill={favorite ? 'currentColor' : 'none'}
            />

            {favorite ? 'Saved to Favorites' : 'Add to Favorites'}
          </button>
        </section>

        {/* Restaurant information */}
        <section className="restaurant-info-grid">
          <article className="restaurant-info-card">
            <MapPin size={21} />

            <div>
              <span>Location</span>
              <strong>
                {restaurant.locality_clean || 'Not available'}
              </strong>
            </div>
          </article>

          <article className="restaurant-info-card">
            <Star size={21} />

            <div>
              <span>Rating</span>

              <strong>
                {restaurant.has_rating &&
                restaurant.rating_value !== null
                  ? `${restaurant.rating_value.toFixed(1)} / 5`
                  : 'Not available'}
              </strong>
            </div>
          </article>

          <article className="restaurant-info-card">
            <UtensilsCrossed size={21} />

            <div>
              <span>City</span>

              <strong>
                {restaurant.city_clean || 'Not available'}
              </strong>
            </div>
          </article>
        </section>

        {/* AI recommendations */}
        <section className="recommendations-section">
          <div className="details-section-heading">
            <Sparkles size={22} />
            <h2>You May Also Like</h2>
          </div>

          <p className="recommendations-description">
            Discover restaurants with similar cuisines and characteristics.
          </p>

          {recommendationsLoading ? (
            <div className="recommendations-message">
              <LoaderCircle className="loading-icon" size={25} />
              <span>Finding similar restaurants...</span>
            </div>
          ) : recommendations.length > 0 ? (
            <div className="recommendations-grid">
              {recommendations.map((item) => (
                <article
                  className="recommendation-card"
                  key={item.restaurant_id}
                >
                  <div className="recommendation-icon">
                    <UtensilsCrossed size={23} />
                  </div>

                  <div className="recommendation-content">
                    <h3>{item.restaurant_name}</h3>

                    <p>
                      {item.cuisines ||
                        'Cuisine information unavailable'}
                    </p>

                    <span className="similarity-score">
                      {(item.similarity_score * 100).toFixed(1)}% similarity
                    </span>
                  </div>

                  <Link
                    to={`/restaurant/${item.restaurant_id}`}
                    className="recommendation-link"
                    aria-label={`View ${item.restaurant_name}`}
                  >
                    <ArrowUpRight size={19} />
                  </Link>
                </article>
              ))}
            </div>
          ) : (
            <div className="recommendations-message">
              No similar restaurants are available right now.
            </div>
          )}
        </section>

        {/* Restaurant map */}
        <section className="restaurant-map-section">
          <div className="details-section-heading">
            <MapPinned size={22} />
            <h2>Restaurant Location</h2>
          </div>

          {mapUrl ? (
            <>
              <iframe
                title="Restaurant location map"
                src={`https://www.google.com/maps?q=${restaurant.latitude},${restaurant.longitude}&output=embed`}
                className="restaurant-map"
                loading="lazy"
                referrerPolicy="no-referrer-when-downgrade"
              />

              <a
                href={mapUrl}
                target="_blank"
                rel="noreferrer"
                className="map-external-link"
              >
                Open in Google Maps
              </a>
            </>
          ) : (
            <div className="map-unavailable">
              <MapPin size={30} />

              <p>Map location is not available.</p>

              <small>
                No valid coordinates are available for this restaurant.
              </small>
            </div>
          )}
        </section>
      </main>
    </>
  )
}

export default RestaurantDetails