from fastapi import FastAPI, HTTPException
from schemas import QueryRequest, SQLResponse
from llm import generate_sql_response as get_sql_from_ai
from validator import is_safe_sql
from sqlalchemy import text
from database import SessionLocal
import json

from contextlib import asynccontextmanager
from sqlalchemy import text

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Test connection on startup
    db = SessionLocal()
    try:
        db.execute(text("SELECT 1"))
        print("✅ Database connection successful!")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
    finally:
        db.close()
    yield

app = FastAPI(lifespan=lifespan)
# Mock schema context for V1
SCHEMA_CONTEXT = """
Table: users
Columns: id (integer), name (varchar), email (varchar), signup_date (date), total_spent (integer)
"""
@app.post("/generate", response_model=SQLResponse)
async def handle_query(request: QueryRequest):
    # 1. Get the raw JSON string from Groq
    raw_ai_response = await get_sql_from_ai(request.user_query, SCHEMA_CONTEXT)
    # 2. Parse the string into your SQLResponse object
    try:
        # This converts the string into an object with .sql and .explanation attributes
        ai_output = SQLResponse.model_validate_json(raw_ai_response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse AI response: {str(e)}")

    # 3. Validate (Now ai_output.sql will work!)
    if not is_safe_sql(ai_output.sql):
        raise HTTPException(status_code=400, detail="Unsafe or non-SELECT query generated.")
    # 3. Execution on Postgres
    db = SessionLocal()
    try:
        # We wrap the string in text() for SQLAlchemy 2.0 compliance
        result = db.execute(text(ai_output.sql))
        # Use .mappings() to get dictionaries directly
        rows = result.mappings().all() 
        # Convert to a list of dicts for the JSON response
        data_as_dicts = [dict(row) for row in rows]
        
        return {
            "sql": ai_output.sql, 
            "explanation": ai_output.explanation,
            "data": data_as_dicts
        }
    except Exception as e:
        # Catch DB-specific errors (like bad table names from the AI)
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")
    finally:
        db.close()
