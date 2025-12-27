from pydantic import BaseModel

class AccountCreate(BaseModel):
    name: str
    email: str

class AmountRequest(BaseModel):
    amount: float
