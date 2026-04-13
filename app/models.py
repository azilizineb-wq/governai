from pydantic import BaseModel
from typing import Optional, Union


class Message(BaseModel):
    role: str
    content: Union[str, list]


class ChatRequest(BaseModel):
    model: Optional[str] = None
    messages: list[Message]
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 1000
    stream: Optional[bool] = False

    class Config:
        extra = "allow"  # Forward any extra OpenAI params


class GovernAIResponse(BaseModel):
    destination: str
    sensitivity: str
    categories: list[str]
    response: dict
