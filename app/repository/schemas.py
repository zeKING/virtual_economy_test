from pydantic import BaseModel


class SBasePaginatedResponse(BaseModel):
    page: int
    total: int
    limit: int
    data: list
