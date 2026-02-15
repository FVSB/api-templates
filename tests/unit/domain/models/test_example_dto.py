from datetime import datetime

import pytest
from app.domain.models.example_dto import ExampleRequestDto, ExampleResponseDto
from pydantic import ValidationError


def test_example_request_dto_valid():
    dto = ExampleRequestDto(
        id="abc123",
        name="Jane Doe",
        created_at=datetime(2025, 7, 9, 12, 0),
        description="A test description",
        message_request="Test message",
    )
    assert dto.id == "abc123"
    assert dto.name == "Jane Doe"
    assert dto.message_request == "Test message"


def test_example_response_dto_valid():
    dto = ExampleResponseDto(
        id="xyz789",
        name="John Doe",
        created_at=datetime(2025, 7, 9, 14, 30),
        description=None,
        message_response="All good",
    )
    assert dto.message_response == "All good"
    assert dto.description is None


def test_example_request_dto_missing_required_fields():
    with pytest.raises(ValidationError) as exc_info:
        ExampleRequestDto(name="Missing ID", created_at=datetime.now())
    errors = exc_info.value.errors()
    assert any(err["loc"] == ("id",) for err in errors)


def test_example_response_dto_missing_required_fields():
    with pytest.raises(ValidationError) as exc_info:
        ExampleResponseDto(name="Missing ID", created_at=datetime.now())
    errors = exc_info.value.errors()
    assert any(err["loc"] == ("id",) for err in errors)
