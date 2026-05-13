from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Smart Logistics API Running"
    }

def test_invalid_route():
    response = client.get("/abc")

    assert response.status_code == 404

def test_unauthorized_product_creation():
    response = client.post(
        "/products",
        json={
            "name": "Laptop",
            "sku": "LP100",
            "price": 1000,
            "quantity": 5
        }
    )

    assert response.status_code == 401