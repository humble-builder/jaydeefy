from typing import Literal
from pydantic import BaseModel, Field

class Uncertainty(BaseModel):
    level: Literal["low", "medium", "high"]
    reason: str
    clarification_question: str|None = None