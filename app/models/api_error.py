from pydantic import BaseModel


class APIError(BaseModel):
    """
    Standard API error response.
    """

    status: str
    message: str
