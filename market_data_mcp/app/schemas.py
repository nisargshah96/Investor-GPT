from pydantic import BaseModel
from typing import List, Dict, Any

class ToolCall(BaseModel):
    name: str
    arguments: Dict[str, Any]

class GetOHLCIn(BaseModel):
    symbol: str
    interval: str
    range: str

class OHLCPoint(BaseModel):
    t: str
    o: float
    h: float
    l: float
    c: float
    v: float
