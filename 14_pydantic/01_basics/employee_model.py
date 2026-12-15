from typing import Optional
from pydantic import BaseModel, Field

class Employee(BaseModel):
    id: int
    name: str = Field(
        ...,                          # -> this means field is required 
        min_length=3,
        max_length=50,
        description="Employee Name",
        examples="Snehal Singh"
    ),
department: Optional[str] = 'General',
salary: float = Field(
    ...,
    ge=10000
)


class User(BaseModel):
    email: str = Field(
        ...,
        regex=r''
    ),
    phone = str = Field(..., regex=r''),
    age: int = Field(..., ge=0, le=150, description="age in years",)
    discount: float = Field(
        ...,
        ge=0,
        le=100,
        description="Discount Percentage"
    )
