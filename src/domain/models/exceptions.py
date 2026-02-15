"""Domain exceptions"""


class DomainException(Exception):
    """Base exception for domain errors"""

    def __init__(self, message: str, code: str = "DOMAIN_ERROR", details: dict | None = None):
        super().__init__(message)
        self.code = code
        self.details = details or {}


class NotFoundException(DomainException):
    """Raised when a resource is not found"""

    def __init__(self, message: str):
        super().__init__(
            message=message,
            code="NOT_FOUND"
        )


class ValidationException(DomainException):
    """Raised when validation fails"""

    def __init__(self, message: str, validation_errors: list | None = None):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            details={"errors": validation_errors or []}
        )
