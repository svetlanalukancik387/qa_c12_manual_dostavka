"""Стартовые тесты клиента из предыдущего спринта."""

import os

import pytest
import requests
from dotenv import load_dotenv

from api_client import CourierAPIClient

from models import CourierModel

load_dotenv()


@pytest.fixture(scope="session")
def client():
    """Создаёт клиент API один раз на всю сессию тестов."""
    base_url = os.getenv("API_BASE_URL", "http://127.0.0.1:5001/api")
    token = os.getenv("AUTH_TOKEN", "test_token_123")
    return CourierAPIClient(base_url, token)


@pytest.fixture
def new_courier_data():
    """Возвращает данные для создания курьера."""
    return {
        "first_name": "Мария",
        "last_name": "Сидорова",
        "phone": "+79997654321",
    }

@pytest.mark.usefixtures("fake_server")
class TestCourierClient:
    """Проверяет получение, создание и удаление курьера."""

    def test_get_courier_by_id(self, client):
        courier = client.get_courier_by_id(1)
        validated = CourierModel(**courier) # ← валидация ответа
        assert validated.id == 1
        assert validated.first_name == "Иван"

    def test_create_courier(self, client, new_courier_data):
        result = client.create_courier(new_courier_data)
        validated = CourierModel(**result) # ← валидация созданного курьера
        assert "id" in result
        assert validated.first_name == new_courier_data["first_name"]

    def test_get_nonexistent_courier_raises(self, client):
        """Ожидает HTTPError при запросе несуществующего курьера."""
        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(99999)

    def test_delete_courier(self, client):
        """Удаляет курьера, который уже есть на сервере."""
        result = client.delete_courier(2)
        assert result == {"status": "deleted"}, (
            "Убедитесь, что API подтвердил удаление курьера."
        )

    def test_delete_then_get_returns_404(self, client, new_courier_data):
        # Arrange: создаём курьера, чтобы гарантированно иметь ID для удаления
        created_courier = client.create_courier(new_courier_data)
        courier_id = created_courier["id"]

        # Act: удаляем созданного курьера
        client.delete_courier(courier_id)

        # Assert: проверяем, что после удаления GET возвращает HTTPError (404)
        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(courier_id)

    def test_update_nonexistent_courier(self, client):
        with pytest.raises(requests.exceptions.HTTPError):
            client.update_courier(99999, {"first_name": "НовоеИмя"})

    def test_create_without_required_field(self, client):
        bad_data = {
            "last_name": "Сидорова",
            "phone": "+79997654321"
        }
        with pytest.raises(requests.exceptions.HTTPError):
            client.create_courier(bad_data)

    def test_update_courier(self, client, new_courier_data):
        # Arrange: создаём курьера и запоминаем его ID
        created_courier = client.create_courier(new_courier_data)
        courier_id = created_courier["id"]

        # Данные для обновления — меняем first_name
        update_data = {
            "first_name": "ОбновлённоеИмя"
        }

        # Act: обновляем курьера
        updated_courier = client.update_courier(courier_id, update_data)

        # Assert: проверяем, что имя изменилось
        validated = CourierModel(**updated_courier)  # Pydantic‑валидация ответа
        assert validated.first_name == "ОбновлённоеИмя", "Имя курьера не обновилось"


