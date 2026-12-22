import pypandoc

readme = r"""# TasteMap AI

**AI-powered Restaurant Discovery and Recommendation System**

TasteMap AI helps users discover restaurants, explore restaurant details, search by city, receive ML-based recommendations, and interact with an AI assistant.

## Live application

| Component | Link |
|---|---|
| **Live frontend application** | https://tastemap-ai-frontend.onrender.com |
| **Backend API** | https://tastemap-ai-backend.onrender.com |
| **Interactive API documentation (Swagger)** | https://tastemap-ai-backend.onrender.com/docs |
| **Backend health check** | https://tastemap-ai-backend.onrender.com/health |
| **Backend root endpoint** | https://tastemap-ai-backend.onrender.com/ |

Both the frontend and backend are deployed on **Render**.

## Features

- **Restaurant discovery:** Browse and search restaurant records.
- **City-based search:** Search for restaurants by city, including supported global discovery through OpenStreetMap data.
- **Machine-learning recommendations:** Generate restaurant recommendations using the project's saved TF-IDF vectorizer and KNN model.
- **AI assistant:** Submit natural-language requests through the AI Assistant endpoint. Gemini integration requires a configured API key.
- **Restaurant details:** Retrieve information for an individual restaurant.
- **Paginated search:** Search results support page and limit parameters.
- **API documentation:** Explore and test endpoints through FastAPI Swagger UI.

## How it works

1. The frontend sends requests to the backend API.
2. The backend searches the local restaurant dataset and uses the global discovery integration when applicable.
3. The recommendation service uses the saved ML artifacts to find similar restaurants.
4. The AI assistant can interpret a user's request and provide an AI-generated response when the Gemini API is configured.
5. Restaurant results are returned to the frontend for display.

### Global restaurant discovery and data attribution

Global discovery uses **OpenStreetMap** data, queried through public Nominatim geocoding and Overpass services. Availability and coverage depend on OpenStreetMap data and the public services.

Map and restaurant data derived from OpenStreetMap must be attributed:

**© OpenStreetMap contributors**

OpenStreetMap data is provided under the Open Database License (ODbL). Public Nominatim and Overpass instances have usage policies and rate limits. They are not intended to serve as unlimited, high-volume production infrastructure. Respect their usage policies when running or extending this project.

The application does not invent ratings or prices for OpenStreetMap results; those values may be unavailable.

## Technology stack

### Backend
- Python
- FastAPI
- Uvicorn
- Pandas and NumPy
- Scikit-learn
- Joblib (saved ML model artifacts)
- HTTPX
- Google Gemini integration (`google-genai`)
- OpenStreetMap Nominatim and Overpass services

### Frontend
- React
- TypeScript
- Vite
- Axios

### Deployment and data
- Render (backend Docker service and frontend static site)
- Local restaurant dataset and saved recommendation model artifacts
- OpenStreetMap for global place discovery

## API endpoints

Base API URL:

`https://tastemap-ai-backend.onrender.com`

The following routes are registered in the deployed API:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Backend welcome/status response |
| GET | `/health` | Health check |
| GET | `/api/v1/restaurants/` | List restaurants |
| GET | `/api/v1/restaurants/{restaurant_id}` | Get restaurant details |
| GET | `/api/v1/recommendations/{restaurant_id}` | Get recommendations for a restaurant |
| POST | `/api/v1/ai/ask` | Ask the AI assistant |
| GET | `/api/v1/search/restaurants` | Search restaurants |
| GET | `/api/v1/search/cities` | Search available cities |

For request parameters, schemas, and interactive testing, see the live [Swagger API documentation](https://tastemap-ai-backend.onrender.com/docs).

### Example API requests

Health check:

```http
GET https://tastemap-ai-backend.onrender.com/health
```

Search restaurants in Puri:

```http
GET https://tastemap-ai-backend.onrender.com/api/v1/search/restaurants?city=Puri&page=1&limit=12
```

The search endpoint may return local dataset results or global discovery results depending on the city and available data.

## Run locally

### Prerequisites

- Python 3.10 or newer (the deployment Docker image uses Python 3.13)
- Node.js and npm
- Git

### 1. Clone the repository

```powershell
git clone https://github.com/ASHISH8652/TestMap-AI.git
cd TestMap-AI
```

### 2. Set up the backend

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
pip install -r backend\requirements.txt
```

Create a local environment file at `backend/.env` if you want to enable Gemini-powered features:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Do not commit real API keys or secrets to Git. Keep them in environment variables or an ignored `.env` file.

Start the backend from the repository root:

```powershell
$env:PYTHONPATH = "$((Get-Location).Path);$((Get-Location).Path)\backend"
uvicorn app.main:app --app-dir .\backend --reload
```

Backend local URLs:

- API: `http://127.0.0.1:8000`
- Swagger docs: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

### 3. Set up the frontend

Open another terminal at the repository root:

```powershell
cd frontend
npm install
```

Create `frontend/.env` with the local backend API base URL:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Start the development server:

```powershell
npm run dev
```

Vite will print the local frontend URL in the terminal (usually `http://localhost:5173`).

### 4. Build the frontend

From the `frontend` directory:

```powershell
npm run build
```

The production build is generated in `frontend/dist`.

## Environment variables

| Variable | Used by | Description |
|---|---|---|
| `GEMINI_API_KEY` | Backend | Gemini API key for AI-powered assistant functionality. Keep it secret. |
| `FRONTEND_ORIGINS` | Backend | Comma-separated list of permitted frontend origins for CORS. Include the deployed frontend URL and local development origin as needed. |
| `VITE_API_BASE_URL` | Frontend | Backend API base URL used by the frontend. For production, use `https://tastemap-ai-backend.onrender.com/api/v1`. |

Example production values:

Backend:

```env
FRONTEND_ORIGINS=https://tastemap-ai-frontend.onrender.com,http://localhost:5173
GEMINI_API_KEY=your_gemini_api_key
```

Frontend:

```env
VITE_API_BASE_URL=https://tastemap-ai-backend.onrender.com/api/v1
```

After changing frontend environment variables on Render, trigger a new frontend deployment because Vite embeds `VITE_` variables into the build.

## Deployment

The project is deployed on Render as two services:

- **Backend:** Docker-based web service using `backend/Dockerfile`.
- **Frontend:** Static site built from the `frontend` directory.

The Render Blueprint configuration is maintained at:

`deployment/render.yaml`

When deploying, verify that:
1. The backend service is healthy and its ML model files are included in the Docker image.
2. `GEMINI_API_KEY` is configured if Gemini features are required.
3. `FRONTEND_ORIGINS` includes the exact deployed frontend origin.
4. The frontend's `VITE_API_BASE_URL` points to the deployed backend `/api/v1` base path.
5. The frontend is rebuilt after changing its environment variables.

## Project structure

```text
TestMap-AI/
├── backend/
│   ├── app/
│   │   ├── ai_assistant/
│   │   ├── core/
│   │   ├── routes/
│   │   └── services/
│   ├── models/
│   │   └── recommendation/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   └── services/
│   └── package.json
├── deployment/
│   └── render.yaml
├── .env.example
└── README.md
```

Some additional files and folders may exist in the repository.

## Troubleshooting

- **Frontend opens but API calls fail:** Check `VITE_API_BASE_URL`, redeploy the frontend, and confirm the frontend origin is included in backend `FRONTEND_ORIGINS`.
- **AI assistant does not return AI-generated results:** Check that `GEMINI_API_KEY` is set correctly in the backend environment. Never expose the key in frontend code.
- **Global search returns few or no results:** OpenStreetMap coverage varies by location. Try a nearby or larger city and check the backend logs.
- **First request is slow:** Render free services may take time to wake after inactivity.
- **API is unavailable:** Check the backend health endpoint and the service logs in Render.

## Responsible use and limitations

- Restaurant coverage depends on the underlying dataset and OpenStreetMap coverage.
- Ratings, prices, and other fields may be missing when the source does not provide them.
- Public geocoding and Overpass services are subject to fair-use policies, rate limits, and availability.
- Gemini-powered responses depend on a valid API key and external service availability.
- This project is an informational discovery and recommendation tool. Users should verify current restaurant details before visiting.

## Author and repository

**GitHub repository:** https://github.com/ASHISH8652/TestMap-AI

For bug reports, feature ideas, or contributions, please use the repository's Issues and Pull Requests.

## License

No license is specified here. Unless a license file is added to the repository, the project should not be assumed to be open source or available for reuse under a particular license.
"""

output_path = "/mnt/data/README.md"
pypandoc.convert_text(readme, "md", format="md", outputfile=output_path, extra_args=["--standalone"])
print(f"Created: {output_path}")
