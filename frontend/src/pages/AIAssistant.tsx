import { useState } from 'react'

import {
  Bot,
  Send,
  Sparkles,
  MapPin,
  Star,
  LoaderCircle,
  UserRound,
  ArrowUpRight,
  UtensilsCrossed,
} from 'lucide-react'

import { Link } from 'react-router-dom'

import Navbar from '../components/common/Navbar'

import api from '../services/api'

// @ts-ignore CSS is loaded by the bundler; TypeScript has no declaration for side-effect CSS imports.
import './AIAssistant.css'


// --------------------------------------------------
// TYPES
// --------------------------------------------------

interface UserProfile {
  city?: string
  cuisines?: string[]
}

interface Restaurant {
  restaurant_id: number
  restaurant_name: string
  cuisine_text: string
  city_clean: string
  rating_value: number | null
  price_range: number | null
  similarity_score: number
  recommendation_score: number
  distance_km?: number
}

interface AIResponse {
  success: boolean
  assistant_message: string
  recommendation_count: number
  recommendations: Restaurant[]
  preferences: {
    cuisines?: string[]
    city?: string | null
  }
}

interface ChatMessage {
  id: number
  role: 'user' | 'assistant'
  content: string
  recommendations?: Restaurant[]
}


// --------------------------------------------------
// READ SAVED PROFILE
// --------------------------------------------------

function getSavedProfile(): UserProfile {

  try {

    const storedProfile = localStorage.getItem(
      'tastemap_profile'
    )

    if (!storedProfile) {
      return {}
    }

    return JSON.parse(storedProfile)

  } catch {

    return {}

  }
}


// --------------------------------------------------
// INITIAL MESSAGE
// --------------------------------------------------

const initialMessage: ChatMessage = {

  id: 1,

  role: 'assistant',

  content:
    "Hello! I'm your TasteMap AI food assistant. 🍽️\n\nTell me what kind of food you're craving, and I'll help you discover restaurants that match your preferences.",

}


// --------------------------------------------------
// COMPONENT
// --------------------------------------------------

function AIAssistant() {

  const [input, setInput] = useState('')

  const [loading, setLoading] = useState(false)

  const [messages, setMessages] = useState<ChatMessage[]>([
    initialMessage,
  ])

  const [error, setError] = useState('')


  // ------------------------------------------------
  // SEND MESSAGE
  // ------------------------------------------------

  const sendMessage = async (message?: string) => {

    const userMessage = (message || input).trim()

    if (userMessage.length < 3 || loading) {
      return
    }

    setInput('')
    setError('')
    setLoading(true)

    const userChatMessage: ChatMessage = {

      id: Date.now(),

      role: 'user',

      content: userMessage,

    }

    setMessages(previous => [
      ...previous,
      userChatMessage,
    ])

    try {

      // Read latest profile information.
      const profile = getSavedProfile()

      // Only send recommendation-relevant information.
      const profilePreferences = {

        cuisines: Array.isArray(profile.cuisines)
          ? profile.cuisines
          : [],

        city: profile.city?.trim() || null,

      }

      // Call backend AI endpoint.
      const response = await api.post<AIResponse>(
        '/ai/ask',
        {

          message: userMessage,

          top_n: 5,

          profile_preferences: profilePreferences,

        }
      )

      const data = response.data

      const assistantChatMessage: ChatMessage = {

        id: Date.now() + 1,

        role: 'assistant',

        content: data.assistant_message,

        recommendations: data.recommendations,

      }

      setMessages(previous => [
        ...previous,
        assistantChatMessage,
      ])

    } catch (err: any) {

      const errorMessage =
        err.response?.data?.detail ||
        'Something went wrong. Please check whether the backend server is running.'

      setError(errorMessage)

    } finally {

      setLoading(false)

    }

  }


  // ------------------------------------------------
  // QUICK SUGGESTIONS
  // ------------------------------------------------

  const suggestions = [

    'Find Indian restaurants',

    'Suggest Chinese food',

    'Show me Italian restaurants',

    'Find restaurants with rating above 4',

  ]


  // ------------------------------------------------
  // RESTAURANT CARD
  // ------------------------------------------------

  const RestaurantCard = ({
    restaurant,
  }: {
    restaurant: Restaurant
  }) => {

    return (

      <div className="ai-restaurant-card">

        <div className="ai-restaurant-icon">
          <UtensilsCrossed size={25} />
        </div>

        <div className="ai-restaurant-info">

          <h3>
            {restaurant.restaurant_name}
          </h3>

          <p className="ai-restaurant-cuisine">
            {restaurant.cuisine_text || 'Cuisine information unavailable'}
          </p>

          <div className="ai-restaurant-meta">

            <span>
              <MapPin size={14} />
              {restaurant.city_clean || 'Location unavailable'}
            </span>

            {restaurant.rating_value != null && (

              <span>
                <Star size={14} />
                {Number(restaurant.rating_value).toFixed(1)}
              </span>

            )}

            {restaurant.price_range != null && (

              <span>
                Price level {restaurant.price_range}
              </span>

            )}

          </div>

          {restaurant.distance_km != null && (

            <p className="ai-distance">
              Approximately {restaurant.distance_km.toFixed(2)} km away
            </p>

          )}

          <Link
            to={`/restaurant/${restaurant.restaurant_id}`}
            className="ai-view-restaurant"
          >
            View Restaurant
            <ArrowUpRight size={16} />
          </Link>

        </div>

      </div>

    )

  }


  // ------------------------------------------------
  // RENDER
  // ------------------------------------------------

  return (

    <>

      <Navbar />

      <main className="ai-page">

        {/* HEADER */}

        <section className="ai-header">

          <div className="ai-header-icon">
            <Sparkles size={28} />
          </div>

          <span className="ai-eyebrow">
            INTELLIGENT FOOD DISCOVERY
          </span>

          <h1>
            Your Personal
            <span> AI Food Assistant</span>
          </h1>

          <p>
            Discover restaurants through intelligent recommendations
            powered by your food preferences and TasteMap AI.
          </p>

        </section>


        {/* PROFILE PREFERENCE SUMMARY */}

        <section className="ai-profile-summary">

          <div className="ai-profile-summary-icon">
            <UserRound size={21} />
          </div>

          <div>

            <h3>Your saved food preferences</h3>

            <p>

              {getSavedProfile().cuisines?.join(', ') || 'No favourite cuisines selected'}

              {' · '}

              {getSavedProfile().city || 'No city selected'}

            </p>

          </div>

          <Link to="/profile">
            Edit Profile
          </Link>

        </section>


        {/* CHAT CONTAINER */}

        <section className="ai-chat-container">

          <div className="ai-chat-header">

            <div className="ai-chat-avatar">
              <Bot size={23} />
            </div>

            <div>

              <h2>TasteMap AI</h2>

              <span>
                Restaurant Discovery Assistant
              </span>

            </div>

            <div className="ai-online-status">
              <span />
              Ready
            </div>

          </div>


          {/* MESSAGES */}

          <div className="ai-messages">

            {messages.map(message => (

              <div
                key={message.id}
                className={`ai-message ${
                  message.role === 'user'
                    ? 'user-message'
                    : 'assistant-message'
                }`}
              >

                {message.role === 'assistant' && (

                  <div className="ai-message-avatar">
                    <Bot size={18} />
                  </div>

                )}

                <div className="ai-message-content">

                  <div className="ai-message-bubble">

                    {message.content}

                  </div>

                  {message.recommendations &&
                    message.recommendations.length > 0 && (

                    <div className="ai-recommendations">

                      <h3>
                        <Sparkles size={18} />
                        Recommended Restaurants
                      </h3>

                      {message.recommendations.map(restaurant => (

                        <RestaurantCard
                          key={restaurant.restaurant_id}
                          restaurant={restaurant}
                        />

                      ))}

                    </div>

                  )}

                </div>

                {message.role === 'user' && (

                  <div className="ai-user-avatar">
                    <UserRound size={18} />
                  </div>

                )}

              </div>

            ))}


            {/* LOADING */}

            {loading && (

              <div className="ai-loading">

                <LoaderCircle
                  size={20}
                  className="ai-spinner"
                />

                <span>
                  TasteMap AI is finding restaurants...
                </span>

              </div>

            )}

            <div />

          </div>


          {/* ERROR */}

          {error && (

            <div className="ai-error">
              {error}
            </div>

          )}


          {/* QUICK SUGGESTIONS */}

          {messages.length === 1 && (

            <div className="ai-suggestions">

              <p>Try asking:</p>

              <div>

                {suggestions.map(suggestion => (

                  <button
                    key={suggestion}
                    type="button"
                    onClick={() => sendMessage(suggestion)}
                    disabled={loading}
                  >
                    {suggestion}
                  </button>

                ))}

              </div>

            </div>

          )}


          {/* INPUT */}

          <form
            className="ai-input-area"
            onSubmit={event => {
              event.preventDefault()
              sendMessage()
            }}
          >

            <input
              type="text"
              value={input}
              onChange={event => setInput(event.target.value)}
              placeholder="Ask me to find your favourite restaurants..."
              disabled={loading}
            />

            <button
              type="submit"
              disabled={loading || input.trim().length < 3}
              aria-label="Send message"
            >

              {loading
                ? <LoaderCircle size={20} className="ai-spinner" />
                : <Send size={20} />
              }

            </button>

          </form>

          <p className="ai-disclaimer">
            Recommendations are generated from the available restaurant dataset.
          </p>

        </section>

      </main>

    </>

  )

}

export default AIAssistant