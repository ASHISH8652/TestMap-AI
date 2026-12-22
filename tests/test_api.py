from fastapi.testclient import TestClient

from backend.app.main import app

# Create a test client
client = TestClient(app)


# Test 1: Root endpoint
def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200


# Test 2: Health endpoint
def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200


# Test 3: Get restaurant list
def test_get_restaurants():
    response = client.get("/api/v1/restaurants/")

    assert response.status_code == 200


# Test 4: Get restaurant details
def test_get_restaurant_details():
    response = client.get("/api/v1/restaurants/6317637")

    assert response.status_code == 200


# Test 5: Get restaurant recommendations
def test_get_recommendations():
    response = client.get(
        "/api/v1/recommendations/6317637"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert "recommendations" in data


# Test 6: Invalid recommendation count
def test_invalid_recommendation_count():
    response = client.get(
        "/api/v1/recommendations/6317637?top_n=100"
    )

    assert response.status_code == 422


# Test 7: Search restaurants
def test_search_restaurants():
    response = client.get(
        "/api/v1/search/restaurants"
    )

    assert response.status_code == 200


# Test 8: Nearby restaurants
def test_nearby_restaurants():
    response = client.get(
        "/api/v1/search/nearby",
        params={
            "latitude": 28.574309,
            "longitude": 77.353663,
            "radius_km": 5,
            "limit": 10
        }
    )

    assert response.status_code == 200


# Test 9: Invalid latitude
def test_invalid_latitude():
    response = client.get(
        "/api/v1/search/nearby",
        params={
            "latitude": 120,
            "longitude": 77.353663,
            "radius_km": 5
        }
    )

    assert response.status_code == 422


# Test 10: Invalid restaurant ID
def test_unknown_restaurant():
    response = client.get(
        "/api/v1/restaurants/999999999"
    )

    assert response.status_code == 404