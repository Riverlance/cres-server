from fastapi.testclient import TestClient

from main import app



def test_ping_healthcheck():
  client = TestClient(app)
  response = client.get('/health/ping')

  assert response.status_code == 200
  assert response.json() == { 'ok': True }
