import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Search,
  MapPin,
  Star,
  SlidersHorizontal,
  LoaderCircle,
  UtensilsCrossed,
  X,
  MapPinned,
  Globe,
  ExternalLink,
} from 'lucide-react'

import Navbar from '../components/common/Navbar'
import api from '../services/api'

interface Restaurant {
  restaurant_id: number | string
  restaurant_name: string
  cuisine_text: string
  city_clean: string
  locality_clean: string | null
  rating_value: number | null
  has_rating: boolean
  price_range: number | null
  budget_category: string
  average_cost_for_two: number | null
  source?: string
  source_url?: string | null
  latitude?: number | null
  longitude?: number | null
  phone?: string | null
  website?: string | null
  opening_hours?: string | null
}

interface RestaurantResponse {
  status: string
  total_results: number
  page: number
  limit: number
  restaurants: Restaurant[]
  source?: string
  attribution?: string
  message?: string
}

interface CitySuggestion {
  city: string
  value: string
  restaurant_count: number
}

interface CityResponse {
  suggestions: CitySuggestion[]
}

function Explore() {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([])
  const [search, setSearch] = useState('')
  const [city, setCity] = useState('')
  const [cityInput, setCityInput] = useState('')
  const [suggestions, setSuggestions] = useState<CitySuggestion[]>([])
  const [showSuggestions, setShowSuggestions] = useState(false)
  const [minRating, setMinRating] = useState('')
  const [page, setPage] = useState(1)
  const [totalResults, setTotalResults] = useState(0)
  const [loading, setLoading] = useState(true)
  const [cityLoading, setCityLoading] = useState(false)
  const [error, setError] = useState('')
  const [requestVersion, setRequestVersion] = useState(0)
  const [resultSource, setResultSource] = useState('')
  const [attribution, setAttribution] = useState('')

  const cityContainerRef = useRef<HTMLDivElement>(null)

  const limit = 12
  const totalPages = Math.ceil(totalResults / limit)

  // Fetch restaurants from the backend
  useEffect(() => {
    const controller = new AbortController()

    async function fetchRestaurants() {
      try {
        setLoading(true)
        setError('')

        const response = await api.get<RestaurantResponse>(
          '/search/restaurants',
          {
            params: {
              q: search || undefined,
              city: city || undefined,
              min_rating: minRating || undefined,
              page,
              limit,
            },
            signal: controller.signal,
          },
        )

        setRestaurants(response.data.restaurants || [])
        setTotalResults(response.data.total_results || 0)
        setResultSource(response.data.source || 'Local Dataset')
        setAttribution(response.data.attribution || '')
      } catch (err) {
        if (controller.signal.aborted) return

        console.error('Restaurant loading error:', err)

        setError(
          'Unable to load restaurants. Please check whether the backend is running.',
        )
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }

    fetchRestaurants()

    return () => controller.abort()
  }, [search, city, minRating, page, requestVersion])

  // Fetch existing dataset city suggestions
  useEffect(() => {
    const query = cityInput.trim()

    if (query.length < 3 || city) {
      setSuggestions([])
      setCityLoading(false)
      return
    }

    const controller = new AbortController()

    const timer = window.setTimeout(async () => {
      try {
        setCityLoading(true)

        const response = await api.get<CityResponse>(
          '/search/cities',
          {
            params: {
              q: query,
              limit: 10,
            },
            signal: controller.signal,
          },
        )

        setSuggestions(response.data.suggestions || [])
        setShowSuggestions(true)
      } catch (err) {
        if (controller.signal.aborted) return

        console.error('City suggestion error:', err)
        setSuggestions([])
      } finally {
        if (!controller.signal.aborted) {
          setCityLoading(false)
        }
      }
    }, 400)

    return () => {
      window.clearTimeout(timer)
      controller.abort()
    }
  }, [cityInput, city])

  // Close suggestions when clicking outside
  useEffect(() => {
    function handleOutsideClick(event: MouseEvent) {
      if (
        cityContainerRef.current &&
        !cityContainerRef.current.contains(event.target as Node)
      ) {
        setShowSuggestions(false)
      }
    }

    document.addEventListener('mousedown', handleOutsideClick)

    return () => {
      document.removeEventListener('mousedown', handleOutsideClick)
    }
  }, [])

  function handleSearch(value: string) {
    setSearch(value)
    setPage(1)
  }

  function handleCityInput(value: string) {
    setCityInput(value)
    setCity('')
    setPage(1)
    setShowSuggestions(true)
  }

  // Select a city from the existing dataset
  function selectCity(suggestion: CitySuggestion) {
    setCity(suggestion.value)
    setCityInput(suggestion.city)
    setSuggestions([])
    setShowSuggestions(false)
    setPage(1)
  }

  // Search any city globally using OpenStreetMap
  function searchCityGlobally() {
    const query = cityInput.trim()

    if (query.length < 3) return

    setCity(query)
    setCityInput(query)
    setSuggestions([])
    setShowSuggestions(false)
    setPage(1)
  }

  function clearCity() {
    setCity('')
    setCityInput('')
    setSuggestions([])
    setShowSuggestions(false)
    setPage(1)
  }

  function handleRatingChange(value: string) {
    setMinRating(value)
    setPage(1)
  }

  function getPriceLabel(price: number | null) {
    if (!price) return 'Price unavailable'
    return '$'.repeat(Math.min(Math.max(price, 1), 4))
  }

  const isGlobalResults = resultSource === 'OpenStreetMap'

  return (
    <>
      <Navbar />

      <main className="explore-page">
        <section className="explore-header">
          <span className="section-label">
            DISCOVER YOUR NEXT MEAL
          </span>

          <h1>Explore restaurants.</h1>

          <p>
            Find restaurants by name, cuisine, location and rating.
          </p>
        </section>

        <section className="explore-filters">
          {/* Restaurant search */}
          <div className="explore-search">
            <Search size={20} />

            <input
              type="text"
              placeholder="Search restaurants or cuisines..."
              value={search}
              onChange={(event) => handleSearch(event.target.value)}
            />
          </div>

          {/* City autocomplete and global search */}
          <div
            className="city-autocomplete"
            ref={cityContainerRef}
          >
            <div className="filter-control city-input-control">
              <MapPin size={18} />

              <input
                type="text"
                placeholder="Search any city worldwide..."
                value={cityInput}
                onChange={(event) =>
                  handleCityInput(event.target.value)
                }
                onFocus={() => {
                  if (cityInput.trim().length >= 3 && !city) {
                    setShowSuggestions(true)
                  }
                }}
                onKeyDown={(event) => {
                  if (
                    event.key === 'Enter' &&
                    cityInput.trim().length >= 3 &&
                    !city
                  ) {
                    event.preventDefault()
                    searchCityGlobally()
                  }
                }}
                autoComplete="off"
              />

              {cityLoading && (
                <LoaderCircle
                  size={17}
                  className="loading-icon"
                />
              )}

              {cityInput && (
                <button
                  type="button"
                  className="clear-city-button"
                  onClick={clearCity}
                  aria-label="Clear city"
                >
                  <X size={17} />
                </button>
              )}
            </div>

            {showSuggestions &&
              cityInput.trim().length >= 3 &&
              !city && (
                <div className="city-suggestions">
                  {cityLoading && (
                    <p className="city-suggestion-message">
                      Searching existing cities...
                    </p>
                  )}

                  {suggestions.map((suggestion) => (
                    <button
                      type="button"
                      key={suggestion.value}
                      className="city-suggestion"
                      onClick={() => selectCity(suggestion)}
                    >
                      <MapPinned size={18} />

                      <span className="city-suggestion-info">
                        <strong>{suggestion.city}</strong>
                        <small>
                          {suggestion.restaurant_count} restaurants in dataset
                        </small>
                      </span>
                    </button>
                  ))}

                  {/* Global search option */}
                  <button
                    type="button"
                    className="city-suggestion"
                    onClick={searchCityGlobally}
                  >
                    <Globe size={18} />

                    <span className="city-suggestion-info">
                      <strong>
                        Search "{cityInput.trim()}" globally
                      </strong>
                      <small>
                        Discover restaurants using OpenStreetMap
                      </small>
                    </span>
                  </button>
                </div>
              )}
          </div>

          {/* Rating filter */}
          <div className="filter-control">
            <SlidersHorizontal size={18} />

            <select
              value={minRating}
              onChange={(event) =>
                handleRatingChange(event.target.value)
              }
            >
              <option value="">All ratings</option>
              <option value="3">3+ stars</option>
              <option value="4">4+ stars</option>
              <option value="4.5">4.5+ stars</option>
            </select>
          </div>
        </section>

        {/* Selected city */}
        {city && (
          <div className="selected-city">
            <MapPin size={16} />

            Showing restaurants in <strong>{cityInput}</strong>

            <button type="button" onClick={clearCity}>
              Clear filter <X size={14} />
            </button>
          </div>
        )}

        <section className="restaurant-results">
          <div className="results-heading">
            <div>
              <h2>Restaurants</h2>

              <p>
                {totalResults.toLocaleString()} places found
              </p>
            </div>
          </div>

          {loading && (
            <div className="explore-message">
              <LoaderCircle
                className="loading-icon"
                size={32}
              />

              <p>Finding restaurants for you...</p>
            </div>
          )}

          {!loading && error && (
            <div className="explore-message error-message">
              <p>{error}</p>

              <button
                type="button"
                onClick={() =>
                  setRequestVersion((version) => version + 1)
                }
              >
                Try again
              </button>
            </div>
          )}

          {!loading && !error && restaurants.length === 0 && (
            <div className="explore-message">
              <UtensilsCrossed size={36} />

              <h3>No restaurants found</h3>

              <p>
                Try another city or adjust your search filters.
              </p>
            </div>
          )}

          {!loading && !error && restaurants.length > 0 && (
            <>
              <div className="restaurant-grid">
                {restaurants.map((restaurant) => (
                  <article
                    className="restaurant-card"
                    key={restaurant.restaurant_id}
                  >
                    <div className="restaurant-card-visual">
                      <UtensilsCrossed size={38} />

                      <span className="price-badge">
                        {getPriceLabel(restaurant.price_range)}
                      </span>
                    </div>

                    <div className="restaurant-card-content">
                      <h3>{restaurant.restaurant_name}</h3>

                      <p className="restaurant-cuisine">
                        {restaurant.cuisine_text || 'Cuisine not available'}
                      </p>

                      <div className="restaurant-location">
                        <MapPin size={15} />

                        <span>
                          {restaurant.locality_clean ||
                            restaurant.city_clean ||
                            'Location unavailable'}
                        </span>
                      </div>

                      <div className="restaurant-card-footer">
                        <span className="restaurant-rating">
                          <Star size={16} fill="currentColor" />

                          {restaurant.has_rating &&
                          restaurant.rating_value != null
                            ? restaurant.rating_value.toFixed(1)
                            : 'Not rated'}
                        </span>

                        {restaurant.source === 'OpenStreetMap' &&
                        restaurant.source_url ? (
                          <a
                            href={restaurant.source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                          >
                            View on map <ExternalLink size={14} />
                          </a>
                        ) : (
                          <Link
                            to={`/restaurant/${restaurant.restaurant_id}`}
                          >
                            View details
                          </Link>
                        )}
                      </div>
                    </div>
                  </article>
                ))}
              </div>

              {/* OpenStreetMap attribution */}
              {isGlobalResults && attribution && (
                <p className="map-attribution">
                  {attribution}
                </p>
              )}
            </>
          )}

          {/* Pagination */}
          {!loading && !error && totalPages > 1 && (
            <nav
              className="pagination"
              aria-label="Restaurant pages"
            >
              <button
                type="button"
                onClick={() =>
                  setPage((current) => Math.max(1, current - 1))
                }
                disabled={page === 1}
              >
                Previous
              </button>

              <span>
                Page {page} of {totalPages}
              </span>

              <button
                type="button"
                onClick={() =>
                  setPage((current) =>
                    Math.min(totalPages, current + 1)
                  )
                }
                disabled={page >= totalPages}
              >
                Next
              </button>
            </nav>
          )}
        </section>
      </main>
    </>
  )
}

export default Explore