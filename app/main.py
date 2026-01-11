from fastapi import FastAPI
from pydantic import BaseModel
from app.agent import AI_Agent
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

class QueryRequest(BaseModel):
    query: str
    session_id: str = None

@app.post("/ask")
async def ask_question(request: QueryRequest):
    agent = AI_Agent(session_id=request.session_id)
    response = await agent.process_query(request.query)
    return response