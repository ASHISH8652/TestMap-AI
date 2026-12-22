import { useEffect, useState } from 'react'
import Navbar from '../components/common/Navbar'
// @ts-ignore: Vite handles CSS imports
import './Profile.css'

interface UserProfile {
  name: string
  email: string
  city: string
  bio: string
  cuisines: string[]
  dietary: string
  foodType: string
  spiceLevel: string
  minBudget: number
  maxBudget: number
}

const defaultProfile: UserProfile = {
  name: '',
  email: '',
  city: '',
  bio: '',
  cuisines: [],
  dietary: 'No preference',
  foodType: 'Any',
  spiceLevel: 'Medium',
  minBudget: 100,
  maxBudget: 1000,
}

const cuisineOptions = [
  'Indian',
  'Chinese',
  'Italian',
  'Mexican',
  'South Indian',
  'North Indian',
  'Japanese',
  'Thai',
  'Continental',
  'Street Food',
]

const dietaryOptions = [
  'No preference',
  'Vegetarian',
  'Non-Vegetarian',
  'Vegan',
  'Eggetarian',
]

const foodTypes = [
  'Any',
  'Healthy Food',
  'Fast Food',
  'Street Food',
  'Fine Dining',
  'Home Style',
]

function Profile() {
  const [profile, setProfile] = useState<UserProfile>(defaultProfile)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    const storedProfile = localStorage.getItem('tastemap_profile')

    if (storedProfile) {
      try {
        setProfile({
          ...defaultProfile,
          ...JSON.parse(storedProfile),
        })
      } catch {
        localStorage.removeItem('tastemap_profile')
      }
    }
  }, [])

  const updateField = (
    field: keyof UserProfile,
    value: string | number
  ) => {
    setProfile((previous) => ({
      ...previous,
      [field]: value,
    }))

    setSaved(false)
  }

  const toggleCuisine = (cuisine: string) => {
    setProfile((previous) => ({
      ...previous,
      cuisines: previous.cuisines.includes(cuisine)
        ? previous.cuisines.filter((item) => item !== cuisine)
        : [...previous.cuisines, cuisine],
    }))

    setSaved(false)
  }

  const saveProfile = () => {
    localStorage.setItem(
      'tastemap_profile',
      JSON.stringify(profile)
    )

    setSaved(true)
  }

  const initials = profile.name
    ? profile.name
        .trim()
        .split(' ')
        .filter(Boolean)
        .map((word) => word[0])
        .join('')
        .slice(0, 2)
        .toUpperCase()
    : 'TM'

  return (
    <>
      <Navbar />

      <main className="profile-page">

        {/* Page Heading */}
        <section className="profile-heading">
          <span className="profile-eyebrow">
            YOUR PERSONAL SPACE
          </span>

          <h1>Your Food Profile</h1>

          <p>
            Tell TasteMap AI what you love. We'll use your
            preferences to help you discover restaurants
            that match your taste.
          </p>
        </section>

        {/* Profile Header */}
        <section className="profile-card profile-user-card">

          <div className="profile-avatar">
            {initials}
          </div>

          <div className="profile-user-info">
            <h2>{profile.name || 'Your Name'}</h2>

            <p>
              {profile.city || 'Add your city'}
            </p>

            <span className="profile-status">
              {saved ? '✓ Profile Saved' : 'Profile Settings'}
            </span>
          </div>

        </section>

        {/* Personal Information */}
        <section className="profile-card">

          <div className="profile-section-heading">
            <div>
              <h2>Personal Information</h2>
              <p>Basic details about you.</p>
            </div>
          </div>

          <div className="profile-form-grid">

            <div className="profile-field">
              <label>Full Name</label>

              <input
                type="text"
                placeholder="Enter your name"
                value={profile.name}
                onChange={(e) =>
                  updateField('name', e.target.value)
                }
              />
            </div>

            <div className="profile-field">
              <label>Email Address</label>

              <input
                type="email"
                placeholder="Enter your email"
                value={profile.email}
                onChange={(e) =>
                  updateField('email', e.target.value)
                }
              />
            </div>

            <div className="profile-field">
              <label>Your City</label>

              <input
                type="text"
                placeholder="e.g. Bhubaneswar"
                value={profile.city}
                onChange={(e) =>
                  updateField('city', e.target.value)
                }
              />
            </div>

            <div className="profile-field">
              <label>About You</label>

              <input
                type="text"
                placeholder="Describe your food interests"
                value={profile.bio}
                onChange={(e) =>
                  updateField('bio', e.target.value)
                }
              />
            </div>

          </div>

        </section>

        {/* Cuisine Preferences */}
        <section className="profile-card">

          <div className="profile-section-heading">
            <div>
              <h2>Favourite Cuisines</h2>
              <p>Select the cuisines you enjoy.</p>
            </div>
          </div>

          <div className="profile-options">

            {cuisineOptions.map((cuisine) => (
              <button
                type="button"
                key={cuisine}
                className={`profile-option ${
                  profile.cuisines.includes(cuisine)
                    ? 'selected'
                    : ''
                }`}
                onClick={() => toggleCuisine(cuisine)}
              >
                {profile.cuisines.includes(cuisine) ? '✓ ' : '+ '}
                {cuisine}
              </button>
            ))}

          </div>

        </section>

        {/* Dietary Preferences */}
        <section className="profile-card">

          <div className="profile-section-heading">
            <div>
              <h2>Dietary Preferences</h2>
              <p>Choose the type of food you prefer.</p>
            </div>
          </div>

          <div className="profile-options">

            {dietaryOptions.map((option) => (
              <button
                type="button"
                key={option}
                className={`profile-option ${
                  profile.dietary === option ? 'selected' : ''
                }`}
                onClick={() => updateField('dietary', option)}
              >
                {option}
              </button>
            ))}

          </div>

        </section>

        {/* Food Type */}
        <section className="profile-card">

          <div className="profile-section-heading">
            <div>
              <h2>Food Interests</h2>
              <p>What kind of dining experience do you enjoy?</p>
            </div>
          </div>

          <div className="profile-options">

            {foodTypes.map((type) => (
              <button
                type="button"
                key={type}
                className={`profile-option ${
                  profile.foodType === type ? 'selected' : ''
                }`}
                onClick={() => updateField('foodType', type)}
              >
                {type}
              </button>
            ))}

          </div>

        </section>

        {/* Taste Preferences */}
        <section className="profile-card">

          <div className="profile-section-heading">
            <div>
              <h2>Spice Preference</h2>
              <p>How spicy do you like your food?</p>
            </div>
          </div>

          <div className="profile-options">

            {['Mild', 'Medium', 'Hot', 'Extra Hot'].map((level) => (
              <button
                type="button"
                key={level}
                className={`profile-option ${
                  profile.spiceLevel === level ? 'selected' : ''
                }`}
                onClick={() => updateField('spiceLevel', level)}
              >
                {level}
              </button>
            ))}

          </div>

        </section>

        {/* Budget Preferences */}
        <section className="profile-card">

          <div className="profile-section-heading">
            <div>
              <h2>Restaurant Budget</h2>
              <p>Your preferred spending range per person.</p>
            </div>
          </div>

          <div className="profile-budget-grid">

            <div className="profile-field">
              <label>Minimum Budget (₹)</label>

              <input
                type="number"
                min="0"
                value={profile.minBudget}
                onChange={(e) =>
                  updateField(
                    'minBudget',
                    Number(e.target.value)
                  )
                }
              />
            </div>

            <div className="profile-field">
              <label>Maximum Budget (₹)</label>

              <input
                type="number"
                min="0"
                value={profile.maxBudget}
                onChange={(e) =>
                  updateField(
                    'maxBudget',
                    Number(e.target.value)
                  )
                }
              />
            </div>

          </div>

          <div className="profile-budget-preview">
            Preferred budget: ₹{profile.minBudget} – ₹{profile.maxBudget}
          </div>

        </section>

        {/* Save Button */}
        <section className="profile-save-section">

          <div>
            <h3>Ready to update your taste?</h3>

            <p>
              Save your preferences to personalize your
              TasteMap AI experience.
            </p>
          </div>

          <button
            type="button"
            className="profile-save-button"
            onClick={saveProfile}
          >
            {saved ? '✓ Saved Successfully' : 'Save My Profile'}
          </button>

        </section>

      </main>
    </>
  )
}

export default Profile