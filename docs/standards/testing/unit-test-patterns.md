# Unit Test Patterns

## Test Structure

Mirror app structure:
```
tests/unit/
├── domain/
│   ├── models/        # Pydantic validation tests
│   └── services/      # Business logic tests (mocked adapters)
└── adapters/
    ├── controllers/   # HTTP endpoint tests (TestClient)
    └── repositories/  # SQL execution tests (mocked psycopg2)
```

## Service Tests (Mock Adapters)

```python
from unittest.mock import MagicMock
import pytest

def test_create_item(example_request, example_response):
    # Arrange: Mock dependencies
    client_mock = MagicMock()
    client_mock.send_example.return_value = example_response

    service = ExampleService(config={}, example_client=client_mock)

    # Act
    result = service.create_item(example_request)

    # Assert
    assert result == example_response
    client_mock.send_example.assert_called_once_with(example_request)
```

## Controller Tests (Override Container)

```python
from fastapi.testclient import TestClient
from dependency_injector import providers

def test_post_endpoint(client, service_mock, example_request, example_response):
    # Override service dependency
    with app.container.example_service.override(providers.Object(service_mock)):
        response = client.post(
            "/api/endpoint",
            json=example_request.model_dump(mode="json")
        )

    assert response.status_code == 200
    assert response.json() == example_response.model_dump(mode="json")
    service_mock.create_item.assert_called_once()
```

## Repository Tests (Mock psycopg2)

```python
from unittest.mock import MagicMock, patch

@patch("app.adapters.repositories.postgres_repository.psycopg2.connect")
def test_create(mock_connect, repo):
    # Mock cursor behavior
    mock_cursor = MagicMock()
    mock_cursor.fetchone.return_value = {"id": 1, "name": "Test"}

    mock_conn = MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_connect.return_value.__enter__.return_value = mock_conn

    # Act
    result = repo.create(table="items", data={"name": "Test"})

    # Assert
    assert result["id"] == 1
    mock_cursor.execute.assert_called_once()
```

## Fixtures

Use `@pytest.fixture` for reusable test data:
```python
@pytest.fixture
def example_request():
    return ExampleRequestDto(
        id="123",
        name="Test",
        created_at=datetime(2025, 1, 1)
    )
```

## Test Commands

- `poe test` — Run all tests with coverage
- `pytest tests/unit/domain/` — Run domain tests only
- `pytest -v` — Verbose output
- `pytest -k test_create` — Run tests matching name
