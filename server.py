# server.py
from fastapi import FastAPI
from ingest import ingest_repo
from query import query_repo
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from summarizer import summarize_answer

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class IngestRequest(BaseModel):
    repo_path: str

@app.post("/ingest")
def ingest(req: IngestRequest):
    count = ingest_repo(req.repo_path)
    return {"status": "ok", "files_indexed": count}

@app.get("/query")
def query(q: str):
    results = query_repo(q, top_k=3)
    summary = summarize_answer(q, results)
    return summary

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=5000)
