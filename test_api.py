import pytest
from fastapi.testclient import TestClient
from main import app

# Создаем клиент для тестирования
client = TestClient(app)

# 1
def test_duplicate_phone_returns_409():
    """Пытаемся создать двух клиентов с одинаковым телефоном"""
    
    # Создаем первого клиента
    response1 = client.post("/clients", json={
        "name": "Иван Иванов",
        "phone": "+7771234567"
    })
    assert response1.status_code == 201  # Первый клиент создан успешно
    
    # Пытаемся создать второго клиента с тем же телефоном
    response2 = client.post("/clients", json={
        "name": "Петр Петров",
        "phone": "+7771234567"  # Тот же телефон
    })
    assert response2.status_code == 409

# 2
def test_visit_deducts_session_and_returns_400_when_empty():
    """Проверяем что посещение списывает занятие, а после окончания - ошибка 400"""
    
    # Создаем клиента
    response = client.post("/clients", json={
        "name": "Тест Тестов",
        "phone": "+71111111111"
    })
    client_id = response.json()["id"]
    
    # Продаем абонемент (1 занятие)
    response = client.post(f"/clients/{client_id}/memberships", json={
        "plan_id": 1  # Разовое = 1 занятие
    })
    assert response.status_code == 201
    
    # Первое посещение - должно пройти успешно
    response = client.post(f"/clients/{client_id}/visits")
    assert response.status_code == 201
    assert response.json()["remaining_sessions"] == 0
    
    # Второе посещение (занятий больше нет)
    response = client.post(f"/clients/{client_id}/visits")
    assert response.status_code == 400
    assert "Нет активного абонемента" in response.json()["detail"]


# 3
def test_unlimited_does_not_deduct_sessions():
    """Проверяем что у безлимита можно посещать бесконечно"""
    
    # Создаем клиента
    response = client.post("/clients", json={
        "name": "Безлимит Тестов",
        "phone": "+79992222222"
    })
    client_id = response.json()["id"]
    
    # Продаем абонемент "Безлимит"
    response = client.post(f"/clients/{client_id}/memberships", json={
        "plan_id": 3
    })
    assert response.status_code == 201
    
    for i in range(1111):
        response = client.post(f"/clients/{client_id}/visits")
        assert response.status_code == 201
        assert response.json()["remaining_sessions"] is None


# 4 
def test_second_active_membership_returns_409():
    """Проверяем, что нельзя купить второй абонемент"""
    
    response = client.post("/clients", json={
        "name": "Брат Тестов",
        "phone": "+7128389123789"
    })
    client_id = response.json()["id"]
    
    # Продаем первый абонемент
    response = client.post(f"/clients/{client_id}/memberships", json={
        "plan_id": 1
    })
    assert response.status_code == 201
    
    # Пытаемся продать второй абонемент
    response = client.post(f"/clients/{client_id}/memberships", json={
        "plan_id": 2
    })
    assert response.status_code == 409
    assert "У клиента уже есть активный абонемент" in response.json()["detail"]