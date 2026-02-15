import pytest
from app.domain.models.exception import ExampleError, ExampleResponseError


class TestExampleResponseError:
    def test_initialization(self):
        message = "Test error message"
        code_error = "ERROR_001"
        response = {"key": "value"}

        error = ExampleResponseError(message, code_error, response)

        assert error.message == message
        assert error.code_error == code_error
        assert error.response == response

    def test_initialization_without_response(self):
        message = "Test error message"
        code_error = "ERROR_001"

        error = ExampleResponseError(message, code_error)

        assert error.message == message
        assert error.code_error == code_error
        assert error.response is None

    def test_inheritance(self):
        error = ExampleResponseError("Test message", "ERROR_001")
        assert isinstance(error, Exception)


class TestExampleError:
    def test_initialization(self):
        message = "Test error message"

        error = ExampleError(message)

        assert error.message == message

    def test_inheritance(self):
        error = ExampleError("Test message")
        assert isinstance(error, Exception)
