import os
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from backend.knowledge_engine import SRMKnowledgeEngine
from backend.gemini_service import GeminiSRMCounselor

app = FastAPI(
    title="SRMIST Kattankulathur Admissions Chatbot API",
    description="Intelligent Admissions and Counseling Bot for SRMIST KTR campus, covering courses, fees in INR, SRMJEEE & JEE Main.",
    version="1.0.0"
)

# Enable CORS for local testing if needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = SRMKnowledgeEngine()
counselor = GeminiSRMCounselor(engine)

# Request Models
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = None
    api_key: Optional[str] = None

class FeeCalculationRequest(BaseModel):
    course_id: str
    hostel_type_index: int = 0
    scholarship_pct: float = 0.0

class AddCourseRequest(BaseModel):
    name: str
    degree: str
    department: str
    duration: str
    annual_tuition_fee: int
    entrance_exams: List[str]
    expected_cutoff_rank: Optional[str] = "Merit Based"
    eligibility: str
    highlights: Optional[str] = ""
    career_scope: Optional[str] = ""

# API Endpoints
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "campus": "SRMIST Kattankulathur (KTR)",
        "courses_count": len(engine.get_all_courses()),
        "exams_count": len(engine.get_all_exams())
    }

@app.post("/api/chat")
def chat_endpoint(req: ChatRequest):
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    
    history_dicts = [{"role": m.role, "content": m.content} for m in req.history] if req.history else None
    result = counselor.generate_response(
        user_query=req.message,
        chat_history=history_dicts,
        api_key=req.api_key
    )
    return result

@app.get("/api/data")
def get_all_data():
    return engine.data

@app.get("/api/courses")
def get_courses():
    return engine.get_all_courses()

@app.get("/api/exams")
def get_exams():
    return engine.get_all_exams()

@app.post("/api/calculate-fees")
def calculate_fees(req: FeeCalculationRequest):
    result = engine.calculate_annual_total(
        course_id=req.course_id,
        hostel_type_index=req.hostel_type_index,
        scholarship_pct=req.scholarship_pct
    )
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@app.post("/api/knowledge/add")
def add_course(req: AddCourseRequest):
    course_data = req.model_dump()
    course_data["fee_currency"] = "INR (₹)"
    course_data["approx_total_tuition"] = course_data["annual_tuition_fee"] * 4
    created = engine.add_custom_course(course_data)
    return {"status": "success", "course": created}

# Static files for frontend
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

    @app.get("/")
    def serve_frontend():
        index_file = os.path.join(frontend_dir, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return {"message": "Frontend not found. Please check frontend/index.html"}
