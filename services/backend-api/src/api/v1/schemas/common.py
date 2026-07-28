from datetime import datetime
from typing import Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field

DataT = TypeVar("DataT")


class ResponseWrapper(BaseModel, Generic[DataT]):
    """
    Standardized API success response wrapper.
    """

    success: bool = True
    message: str = "Operation completed successfully"
    data: DataT
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorDetail(BaseModel):
    """
    Individual field error detail.
    """

    field: Optional[str] = None
    message: str


class ErrorResponseSchema(BaseModel):
    """
    Standardized API error response structure.
    """

    success: bool = False
    error_code: str
    message: str
    details: Optional[List[ErrorDetail]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
