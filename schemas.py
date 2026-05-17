from pydantic import BaseModel, Field
from typing import Dict, List, Any

# What the user sends to your API
class QueryRequest(BaseModel):
    user_query: str = Field(..., description="The user's natural language query")

# How Gemini should respond (Structured Output)
class SQLResponse(BaseModel):
    sql: str = Field(..., description="The raw SQL query")
    explanation: str = Field(..., description="Short description of what the query does")
    is_readonly: bool = Field(default=True, description="True if the query only selects data")
    data:List[Dict[str,Any]]
    