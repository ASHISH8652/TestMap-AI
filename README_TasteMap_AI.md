<div align="center">

# 🍽️ TasteMap AI
### AI-Powered Restaurant Discovery & Personalized Recommendation System

<img src="https://img.shields.io/badge/Python-3.13-blue?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
<img src="https://img.shields.io/badge/React-Frontend-61DAFB?style=for-the-badge&logo=react&logoColor=black"/>
<img src="https://img.shields.io/badge/TypeScript-Frontend-3178C6?style=for-the-badge&logo=typescript&logoColor=white"/>
<img src="https://img.shields.io/badge/Scikit--Learn-Machine_Learning-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white"/>
<img src="https://img.shields.io/badge/Google_Gemini-AI-8E75B2?style=for-the-badge"/>
<img src="https://img.shields.io/badge/OpenStreetMap-Global_Discovery-7EBC6F?style=for-the-badge&logo=openstreetmap&logoColor=white"/>
<img src="https://img.shields.io/badge/Render-Deployed-46E3B7?style=for-the-badge&logo=render&logoColor=black"/>

**Discover restaurants, explore places, and get intelligent recommendations — powered by machine learning, AI assistance, and open map data.**

### 🌐 Live Application

**[🚀 Open TasteMap AI →](https://tastemap-ai-frontend.onrender.com)**

[Frontend](https://tastemap-ai-frontend.onrender.com) ·
[Backend API](https://tastemap-ai-backend.onrender.com) ·
[API Documentation](https://tastemap-ai-backend.onrender.com/docs) ·
[Health Check](https://tastemap-ai-backend.onrender.com/health)

</div>

---

## 📌 About the Project

**TasteMap AI** is an AI-powered restaurant discovery and recommendation application. It combines a local restaurant dataset and machine-learning recommendation models with global restaurant discovery using OpenStreetMap services.

Users can search for restaurants, explore restaurant information, discover places by city, request recommendations, and interact with an AI assistant.

The backend is deployed as a FastAPI Docker service, while the React frontend is deployed as a Render static site.

### ✨ Key Highlights

- ✅ Restaurant dataset containing **9,542 records**
- ✅ Machine-learning recommendations using saved TF-IDF and KNN model artifacts
- ✅ Restaurant search with pagination
- ✅ City-based restaurant discovery
- ✅ Global place discovery through OpenStreetMap
- ✅ AI Assistant endpoint with Google Gemini integration
- ✅ Restaurant detail and recommendation API endpoints
- ✅ React + TypeScript frontend
- ✅ FastAPI backend with interactive Swagger documentation
- ✅ Deployed frontend and backend on Render

---

## 🚀 Live Links

| Service | URL |
|---|---|
| **Live Frontend Application** | https://tastemap-ai-frontend.onrender.com |
| **Backend API** | https://tastemap-ai-backend.onrender.com |
| **Swagger API Documentation** | https://tastemap-ai-backend.onrender.com/docs |
| **Backend Health Check** | https://tastemap-ai-backend.onrender.com/health |
| **Backend Root** | https://tastemap-ai-backend.onrender.com/ |
| **GitHub Repository** | https://github.com/ASHISH8652/TestMap-AI |

---

## 🧠 How TasteMap AI Works

```text
                    User Opens TasteMap AI
                              |
                              ▼
                    React + TypeScript UI
                              |
                              ▼
                    FastAPI Backend API
                              |
               ┌──────────────┴──────────────┐
               ▼                             ▼
       Restaurant Search              AI Assistant
               |                             |
               ▼                             ▼
       Local Restaurant Data          Preference Parsing
       (9,542 records)                       |
               |                             ▼
               |                       Gemini Integration
               |
       Is local data available?
               |
        ┌──────┴──────┐
        ▼             ▼
       Yes            No / Global Search
        |             |
        ▼             ▼
   Local Results   Nominatim Geocoding
                      |
                      ▼
                Overpass API
                (OpenStreetMap)
                      |
                      ▼
                Normalize Results
                      |
                      ▼
                Rank / Recommend
                      |
                      ▼
              Results to Frontend
```

### 🤖 Recommendation System

TasteMap AI includes a machine-learning recommendation pipeline built around saved model artifacts:

1. Restaurant information is represented using text features.
2. A saved **TF-IDF vectorizer** transforms restaurant text into numerical features.
3. A saved **K-Nearest Neighbors (KNN)** model identifies similar restaurants.
4. Recommendation results are returned through the backend API.

The deployed backend successfully loads the saved ML artifacts and the restaurant dataset.

### 🌍 Global Restaurant Discovery

When global discovery is used, the backend combines:

- **Nominatim** — converts a city or place query into geographic coordinates.
- **Overpass API** — retrieves restaurant and food-place information from OpenStreetMap.
- **Normalization and ranking** — converts retrieved places into the application's restaurant result format.

OpenStreetMap coverage varies by location. Some places may have incomplete information. Ratings and prices are not fabricated when the source does not provide them.

**Data attribution: © OpenStreetMap contributors**

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend language | Python |
| Backend framework | FastAPI |
| ASGI server | Uvicorn |
| Frontend | React |
| Frontend language | TypeScript |
| Frontend build tool | Vite |
| API communication | Axios |
| Machine learning | Scikit-learn |
| Data processing | Pandas, NumPy |
| Model persistence | Joblib |
| AI integration | Google Gemini (`google-genai`) |
| Geocoding | OpenStreetMap Nominatim |
| Global place data | OpenStreetMap Overpass API |
| HTTP requests | HTTPX |
| Containerization | Docker |
| Deployment | Render |

---

## 📂 Project Structure

```text
TestMap-AI/
│
├── backend/
│   ├── app/
│   │   ├── ai_assistant/
│   │   │   └── preference_parser.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── routes/
│   │   │   ├── ai_routes.py
│   │   │   ├── recommendation_routes.py
│   │   │   └── search_routes.py
│   │   ├── services/
│   │   │   ├── geocoding_service.py
│   │   │   ├── global_restaurant_service.py
│   │   │   └── osm_restaurant_service.py
│   │   └── main.py
│   │
│   ├── models/
│   │   └── recommendation/
│   │       ├── tfidf_vectorizer.joblib
│   │       ├── knn_model.joblib
│   │       └── recommendation_data.csv
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   └── services/
│   │       └── api.ts
│   ├── package.json
│   └── ...
│
├── deployment/
│   └── render.yaml
│
├── .env.example
├── .gitignore
└── README.md
```

*The tree highlights the main application components; additional files may exist in the repository.*

---

## ⚙️ Run the Project Locally

### Prerequisites

- Python 3.10 or newer
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/ASHISH8652/TestMap-AI.git
cd TestMap-AI
```

### 2. Set up the backend

Create a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
pip install -r .\backend\requirements.txt
```

### 3. Configure backend environment variables

Create a `.env` file in the backend directory if you want to enable Gemini-powered AI functionality:

```env
GEMINI_API_KEY=your_gemini_api_key
FRONTEND_ORIGINS=http://localhost:5173
```

Keep API keys private. Never commit real secrets to GitHub.

### 4. Start the backend

Run these commands from the repository root in PowerShell:

```powershell
$env:PYTHONPATH = "$((Get-Location).Path);$((Get-Location).Path)\backend"
uvicorn app.main:app --app-dir .\backend --reload --host 127.0.0.1 --port 8000
```

Backend local URLs:

- API: http://127.0.0.1:8000
- Swagger documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

### 5. Set up the frontend

Open a second terminal:

```powershell
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Start the frontend development server:

```powershell
npm run dev
```

Open the local URL printed by Vite (normally http://localhost:5173).

### 6. Build the frontend

From the `frontend` directory:

```powershell
npm run build
```

The production build is generated in `frontend/dist`.

---

## 🔌 API Endpoints

**Base URL:** `https://tastemap-ai-backend.onrender.com`

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Backend welcome and status |
| `GET` | `/health` | Backend health check |
| `GET` | `/api/v1/restaurants/` | Retrieve restaurants |
| `GET` | `/api/v1/restaurants/{restaurant_id}` | Retrieve restaurant details |
| `GET` | `/api/v1/recommendations/{restaurant_id}` | Get similar restaurant recommendations |
| `POST` | `/api/v1/ai/ask` | Send a request to the AI assistant |
| `GET` | `/api/v1/search/restaurants` | Search restaurants |
| `GET` | `/api/v1/search/cities` | Search cities |

For exact request parameters, request bodies, response schemas, and interactive API testing, visit:

**[Open TasteMap AI Swagger Documentation](https://tastemap-ai-backend.onrender.com/docs)**

### Example: Search restaurants in Puri

```http
GET https://tastemap-ai-backend.onrender.com/api/v1/search/restaurants?city=Puri&page=1&limit=12
```

Example PowerShell request:

```powershell
$response = Invoke-RestMethod "https://tastemap-ai-backend.onrender.com/api/v1/search/restaurants?city=Puri&page=1&limit=12"
$response | ConvertTo-Json -Depth 5
```

---

## 🔐 Environment Variables

| Variable | Application | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Backend | API key for Gemini-powered assistant functionality |
| `FRONTEND_ORIGINS` | Backend | Comma-separated allowed frontend origins for CORS |
| `VITE_API_BASE_URL` | Frontend | Backend API base URL used by the frontend |

### Production configuration

Backend environment:

```env
GEMINI_API_KEY=your_gemini_api_key
FRONTEND_ORIGINS=https://tastemap-ai-frontend.onrender.com,http://localhost:5173
```

Frontend environment:

```env
VITE_API_BASE_URL=https://tastemap-ai-backend.onrender.com/api/v1
```

Configure these values in the corresponding Render service environment settings. After changing a `VITE_` frontend variable, rebuild and redeploy the frontend.

---

## ☁️ Deployment on Render

TasteMap AI is deployed as two Render services:

| Service | Render service type | Deployment |
|---|---|---|
| `tastemap-ai-backend` | Docker Web Service | `backend/Dockerfile` |
| `tastemap-ai-frontend` | Static Site | `frontend` build output (`dist`) |

The Render Blueprint configuration is stored at:

```text
deployment/render.yaml
```

### Deployment checklist

1. Push the latest project changes to the GitHub `main` branch.
2. Confirm the backend service builds and starts successfully.
3. Confirm the backend health endpoint responds.
4. Set the backend `GEMINI_API_KEY` if AI assistant functionality is required.
5. Ensure backend `FRONTEND_ORIGINS` contains the deployed frontend origin.
6. Ensure frontend `VITE_API_BASE_URL` points to the deployed backend `/api/v1` URL.
7. Deploy the frontend and test search and recommendation features.

**Live deployment status:** The backend and frontend were both reported as **Live** on Render on December 22, 2026.

---

## ⚠️ Important Notes & Limitations

- Restaurant data coverage depends on the local dataset and the availability of OpenStreetMap data.
- Global search results can vary by city and by the completeness of OpenStreetMap records.
- Nominatim and Overpass public instances have fair-use policies, rate limits, and availability constraints. They should not be treated as unlimited high-volume production services.
- Configure an appropriate contact-identifying User-Agent and follow the usage policies of public OpenStreetMap services before scaling usage.
- Ratings and prices may be unavailable for global results; the application does not invent missing values.
- Gemini-powered assistant responses require a valid API key and external API availability.
- Render free services may spin down after inactivity, so the first request after a period of inactivity can take longer.
- Always verify restaurant opening hours, prices, and other details with the restaurant before visiting.

---

## 🗺️ Future Improvements

Potential future enhancements:

- More robust global search coverage and provider resilience
- Improved recommendation ranking and evaluation
- Richer restaurant profiles and filters
- Better handling of missing or incomplete restaurant data
- Automated tests and monitoring
- Production-ready caching and rate-limit management
- More detailed explanations for recommendation results

---

## 👨‍💻 Developer

**Ashish Kumar Prusty**  
AI & Machine Learning Engineering Student  
Odisha, India

- **GitHub:** [ASHISH8652](https://github.com/ASHISH8652)
- **LinkedIn:** [Ashish Kumar Prusty](https://www.linkedin.com/in/ashish-kumar-prusty-7947ba263/)

---

## 📄 License

No license is currently specified in this README. Add a `LICENSE` file to the repository if you intend to publish the project under a specific open-source license.

---

<div align="center">

### ⭐ If you find TasteMap AI interesting, consider starring the repository!

**Made with ❤️ by Ashish Kumar Prusty**

</div>
