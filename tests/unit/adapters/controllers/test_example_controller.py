from datetime import datetime
from unittest.mock import MagicMock

import pytest
from app.domain.models.example_dto import ExampleRequestDto, ExampleResponseDto
from app.domain.services.example_service import ExampleService
from app.main import app
from dependency_injector import providers
from fastapi import status
from fastapi.testclient import TestClient

example_id = "abc123"

example_request = ExampleRequestDto(
    id=example_id,
    name="Jane Doe",
    created_at=datetime(2025, 7, 9, 12, 0),
    description="Request description",
    message_request="Request message",
)

example_response = ExampleResponseDto(
    id=example_id,
    name="Jane Doe",
    created_at=datetime(2025, 7, 9, 12, 0),
    description="Response description",
    message_response="Response message",
)

url_post = "/{{cookiecutter.service_path}}"
url_get_by_id = f"/{{cookiecutter.service_path}}/{example_id}"
url_list = "/{{cookiecutter.service_path}}"
headers = {"Content-Type": "application/json"}


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def example_service_mock():
    service_mock = MagicMock(spec=ExampleService)
    service_mock.create_item.return_value = example_response
    service_mock.get_item.return_value = example_response
    service_mock.list_examples.return_value = [example_response]
    return service_mock


def test_when_create_example(client, example_service_mock):
    with app.container.example_service.override(providers.Object(example_service_mock)):
        response = client.post(
            url=url_post,
            json=example_request.model_dump(mode="json"),
            headers=headers
        )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == example_response.model_dump(mode="json")
    example_service_mock.create_item.assert_called_once_with(example_request)


def test_when_get_example_by_id(client, example_service_mock):
    with app.container.example_service.override(providers.Object(example_service_mock)):
        response = client.get(url=url_get_by_id)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == example_response.model_dump(mode="json")
    example_service_mock.get_item.assert_called_once_with(example_id)


def test_when_list_examples(client, example_service_mock):
    with app.container.example_service.override(providers.Object(example_service_mock)):
        response = client.get(url=url_list)

    assert response.status_code == status.HTTP_200_OK
    assert isinstance(response.json(), list)
    assert response.json() == [example_response.model_dump(mode="json")]
    example_service_mock.list_examples.assert_called_once()