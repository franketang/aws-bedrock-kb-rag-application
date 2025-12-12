from fastapi import FastAPI
from pydantic import BaseModel

from bedrock_utils import (
    valid_prompt,
    query_knowledge_base,
    generate_response
)

app = FastAPI()


class Question(BaseModel):
    prompt: str


@app.get("/")
def root():
    return {"message": "Bedrock RAG API Running"}


@app.post("/chat")
def chat(question: Question):
    prompt = question.prompt

    # STEP 1 — Validate user prompt
    if not valid_prompt(prompt):
        return {"error": "Prompt rejected by validation filter"}

    # STEP 2 — Query Knowledge Base
    docs = query_knowledge_base(prompt)

    # STEP 3 — Generate final answer
    answer = generate_response(prompt, docs)
    return {"answer": answer}
