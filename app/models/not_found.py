from pydantic import BaseModel


class NotFoundResponse(BaseModel):
    status: str
    message: str
