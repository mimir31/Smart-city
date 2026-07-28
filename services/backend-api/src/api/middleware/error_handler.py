import logging
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.api.v1.schemas.common import ErrorDetail, ErrorResponseSchema
from src.domain.exceptions import DomainException, EntityNotFoundException, ValidationException

logger = logging.getLogger("smart_city_backend.exceptions")


def register_exception_handlers(app: FastAPI) -> None:
    """
    Registers global exception handlers to map domain and system errors to standard JSON responses.
    """

    @app.exception_handler(EntityNotFoundException)
    async def entity_not_found_handler(request: Request, exc: EntityNotFoundException) -> JSONResponse:
        logger.warning(f"EntityNotFoundException [{request.method} {request.url.path}]: {exc.message}")
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseSchema(
                error_code=exc.code,
                message=exc.message,
            ).model_dump(mode="json"),
        )

    @app.exception_handler(ValidationException)
    async def domain_validation_handler(request: Request, exc: ValidationException) -> JSONResponse:
        logger.warning(f"ValidationException [{request.method} {request.url.path}]: {exc.message}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseSchema(
                error_code=exc.code,
                message=exc.message,
            ).model_dump(mode="json"),
        )

    @app.exception_handler(DomainException)
    async def generic_domain_exception_handler(request: Request, exc: DomainException) -> JSONResponse:
        logger.error(f"DomainException [{request.method} {request.url.path}]: {exc.message}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=ErrorResponseSchema(
                error_code=exc.code,
                message=exc.message,
            ).model_dump(mode="json"),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        logger.warning(f"RequestValidationError [{request.method} {request.url.path}]: {exc.errors()}")
        details = [
            ErrorDetail(
                field=".".join([str(loc) for loc in err["loc"]]),
                message=err["msg"],
            )
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=ErrorResponseSchema(
                error_code="HTTP_VALIDATION_ERROR",
                message="Request payload validation failed.",
                details=details,
            ).model_dump(mode="json"),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        logger.warning(f"HTTPException {exc.status_code} [{request.method} {request.url.path}]: {exc.detail}")
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponseSchema(
                error_code=f"HTTP_{exc.status_code}",
                message=str(exc.detail),
            ).model_dump(mode="json"),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.critical(f"Unhandled Internal Server Error [{request.method} {request.url.path}]: {exc}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseSchema(
                error_code="INTERNAL_SERVER_ERROR",
                message="An unexpected error occurred. Please try again later.",
            ).model_dump(mode="json"),
        )
