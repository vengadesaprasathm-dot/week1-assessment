from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CustomerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    city: str = Field(min_length=1, max_length=100)


class CustomerUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    city: str = Field(min_length=1, max_length=100)


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    city: str
