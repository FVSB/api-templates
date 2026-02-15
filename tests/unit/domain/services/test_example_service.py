from datetime import datetime
from unittest.mock import MagicMock

import pytest
from app.domain.models.example_dto import ExampleRequestDto, ExampleResponseDto
from app.domain.services.example_service import ExampleService


@pytest.fixture
def example_request():
    return ExampleRequestDto(
        id="abc123",
        name="Jane Doe",
        created_at=datetime(2025, 7, 9, 12, 0, 0),
        description="Test description",
        message_request="Test message",
    )


@pytest.fixture
def example_response():
    return ExampleResponseDto(
        id="abc123",
        name="Jane Doe",
        created_at=datetime(2025, 7, 9, 12, 0, 0),
        description="Test description",
        message_response="Response message",
    )


def test_create_item(example_request, example_response):
    client_mock = MagicMock()
    client_mock.send_example.return_value = example_response

    service = ExampleService(config={}, example_client=client_mock)
    result = service.create_item(example_request)

    assert result == example_response
    client_mock.send_example.assert_called_once_with(example_request)


def test_get_item(example_response):
    client_mock = MagicMock()
    client_mock.get_example.return_value = example_response

    service = ExampleService(config={}, example_client=client_mock)
    result = service.get_item("abc123")

    assert result == example_response
    client_mock.get_example.assert_called_once_with("abc123")


def test_list_examples(example_response):
    client_mock = MagicMock()
    client_mock.list_examples.return_value = [example_response]

    service = ExampleService(config={}, example_client=client_mock)
    result = service.list_examples()

    assert isinstance(result, list)
    assert result[0] == example_response
    client_mock.list_examples.assert_called_once()
