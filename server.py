"""
FastAPI Backend Server for Multi-Agent Research System using LangGraph.
"""

import sys
import os
import uuid
import threading
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware

# Ensure src is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from research_system.graph import ResearchWorkflow
from research_system.config import Config

app = FastAPI(
    title="Multi-Agent Research System API",
    description="FastAPI REST Backend for LangGraph Autonomous Multi-Agent Deep Research Workflows",
    version="0.2.0"
)

# Enable CORS for Streamlit and web frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for active and completed research tasks
task_store: Dict[str, Dict[str, Any]] = {}

class ResearchRequest(BaseModel):
    topic: str = Field(..., description="Research topic or query")
    max_revisions: int = Field(default=3, ge=1, le=5, description="Max reflection loop iterations")
    llm_provider: Optional[str] = Field(default="gemini", description="LLM provider: gemini, openai, or ollama")

class ResearchResponse(BaseModel):
    task_id: str
    topic: str
    status: str
    message: str

def execute_research_background(task_id: str, topic: str, max_revisions: int, provider: Optional[str]):
    """
    Background worker function executing the LangGraph research workflow.
    """
    if provider:
        Config.LLM_PROVIDER = provider
        
    task_store[task_id]["status"] = "processing"
    task_store[task_id]["logs"].append("[Server] Started research background worker...")
    
    try:
        workflow = ResearchWorkflow()
        result = workflow.run(topic=topic, max_revisions=max_revisions, thread_id=task_id)
        
        task_store[task_id]["status"] = "completed"
        task_store[task_id]["result"] = result
        task_store[task_id]["logs"].extend(result.get("agent_logs", []))
        task_store[task_id]["logs"].append("[Server] Research workflow finished successfully.")
    except Exception as e:
        task_store[task_id]["status"] = "failed"
        task_store[task_id]["error"] = str(e)
        task_store[task_id]["logs"].append(f"[Server Error] Research execution failed: {e}")

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "Multi-Agent Research System API", "version": "0.2.0"}

@app.post("/api/research", response_model=ResearchResponse)
def start_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    """
    Triggers a new asynchronous multi-agent research workflow.
    """
    if not request.topic.strip():
        raise HTTPException(status_code=400, detail="Research topic cannot be empty.")
        
    task_id = str(uuid.uuid4())
    task_store[task_id] = {
        "task_id": task_id,
        "topic": request.topic,
        "status": "pending",
        "logs": [f"[Server] Task {task_id} initialized."],
        "result": None,
        "error": None
    }
    
    background_tasks.add_task(
        execute_research_background,
        task_id=task_id,
        topic=request.topic,
        max_revisions=request.max_revisions,
        provider=request.llm_provider
    )
    
    return ResearchResponse(
        task_id=task_id,
        topic=request.topic,
        status="pending",
        message="Research workflow initiated in background."
    )

@app.get("/api/research/{task_id}")
def get_research_status(task_id: str):
    """
    Get state, logs, and results of a research task.
    """
    if task_id not in task_store:
        raise HTTPException(status_code=404, detail="Task ID not found.")
    return task_store[task_id]

@app.get("/api/reports")
def list_saved_reports():
    """
    List all generated markdown report files saved on disk.
    """
    output_dir = Config.OUTPUT_DIR
    if not os.path.exists(output_dir):
        return {"reports": []}
        
    files = [f for f in os.listdir(output_dir) if f.endswith(".md")]
    return {"reports": files}

@app.get("/api/reports/{filename}")
def get_report_file(filename: str):
    """
    Retrieve contents of a specific report file.
    """
    filepath = os.path.join(Config.OUTPUT_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Report file not found.")
        
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    return {"filename": filename, "content": content}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
