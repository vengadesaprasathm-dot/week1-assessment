from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CustomerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr


class CustomerUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr


class CustomerList(BaseModel):
    items: list[CustomerResponse]
    page: int
    page_size: int
    total: int