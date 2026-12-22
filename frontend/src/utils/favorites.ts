export interface FavoriteRestaurant {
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

const FAVORITES_KEY = 'tastemap_favorites'

export function getFavorites(): FavoriteRestaurant[] {
  try {
    const storedFavorites = localStorage.getItem(FAVORITES_KEY)

    if (!storedFavorites) return []

    const parsedFavorites: unknown = JSON.parse(storedFavorites)

    if (!Array.isArray(parsedFavorites)) return []

    return parsedFavorites as FavoriteRestaurant[]
  } catch {
    return []
  }
}

export function isFavorite(restaurantId: number): boolean {
  return getFavorites().some(
    (restaurant) => restaurant.restaurant_id === restaurantId,
  )
}

export function toggleFavorite(
  restaurant: FavoriteRestaurant,
): boolean {
  const favorites = getFavorites()

  const alreadySaved = favorites.some(
    (item) => item.restaurant_id === restaurant.restaurant_id,
  )

  const updatedFavorites = alreadySaved
    ? favorites.filter(
        (item) => item.restaurant_id !== restaurant.restaurant_id,
      )
    : [...favorites, restaurant]

  localStorage.setItem(
    FAVORITES_KEY,
    JSON.stringify(updatedFavorites),
  )

  return !alreadySaved
}