from fastapi import HTTPException
from groq import AsyncGroq
import os
from dotenv import load_dotenv
from schemas import SQLResponse
load_dotenv()

client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))

async def generate_sql_response(user_query: str, schema_context:str)->SQLResponse:
    system_prompt = f"""
    You are a SQL expert. Use this schema: {schema_context}
    
    Return a JSON object with these exact keys:
    - "sql": The generated SQL string
    - "explanation": A short description
    - "is_readonly": true if it's a SELECT query, false otherwise
    """
    try:
       completion = await client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ],
        response_format={"type": "json_object"}
    )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating SQL response: {e}")
    return completion.choices[0].message.content
