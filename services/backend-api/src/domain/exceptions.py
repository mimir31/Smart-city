class DomainException(Exception):
    """
    Base domain exception class for Clean Architecture.
    """

    def __init__(self, message: str, code: str = "DOMAIN_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class EntityNotFoundException(DomainException):
    """
    Raised when a requested domain entity is not found.
    """

    def __init__(self, entity_name: str, entity_id: str):
        super().__init__(
            message=f"{entity_name} with identifier '{entity_id}' was not found.",
            code="ENTITY_NOT_FOUND",
        )


class ValidationException(DomainException):
    """
    Raised when business rules or data constraints are violated.
    """

    def __init__(self, message: str):
        super().__init__(message=message, code="VALIDATION_ERROR")


class DatabaseException(DomainException):
    """
    Raised when database operations fail.
    """

    def __init__(self, message: str = "Database transaction error occurred."):
        super().__init__(message=message, code="DATABASE_ERROR")


class ExternalServiceException(DomainException):
    """
    Raised when communication with an external microservice fails.
    """

    def __init__(self, service_name: str, details: str = ""):
        super().__init__(
            message=f"Failed to communicate with microservice '{service_name}'. {details}".strip(),
            code="EXTERNAL_SERVICE_ERROR",
        )
