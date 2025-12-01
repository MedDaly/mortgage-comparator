# outputs.py
from pydantic import BaseModel
from domain.inputs import CreditInput
from domain.result import Result


class CreditOutput(BaseModel):
    inputs: CreditInput
    result: Result
