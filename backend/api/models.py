from pydantic import BaseModel, Field

class RegisterUserRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    camera_index: int = Field(..., ge=0, le=6, example=0)
