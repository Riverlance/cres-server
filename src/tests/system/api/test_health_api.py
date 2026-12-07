from fastapi.testclient import TestClient
import pytest

from main import app



@pytest.mark.api
@pytest.mark.system
@pytest.mark.fast
def test_ping_healthcheck():
  client = TestClient(app)
  response = client.get('/health/ping')

  assert response.status_code == 200
  assert response.json() == { 'ok': True }
