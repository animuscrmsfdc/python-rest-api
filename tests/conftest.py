import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import storage


@pytest.fixture
def client():
    """Fixture que devuelve un TestClient configurado con la app."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_storage():
    """Fixture que se ejecuta automáticamente antes de cada test para resetear el almacenamiento."""
    storage.reset()
    yield
