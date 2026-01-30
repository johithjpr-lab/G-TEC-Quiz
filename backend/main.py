from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import json
from typing import List, Dict, Any
import asyncio

from backend.database import SessionLocal, engine
from backend.models import Base, Student, Question, QuizResponse, QuizResult
from backend.quiz_engine import QuizEngine
from backend.ai_analyzer import AIAnalyzer
from backend.anti_cheat import AntiCheatSystem
from pydantic import BaseModel, EmailStr
import uuid

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Quiz Platform API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic models
class StudentCreate(BaseModel):
    student_name: str
    email: EmailStr
    course_name: str
    phone_number: str

class QuestionResponse(BaseModel):
    question_id: int
    selected_answer: str

class QuizSubmission(BaseModel):
    student_id: str
    domain: str
    responses: List[QuestionResponse]
    time_taken: float

# Initialize components
quiz_engine = QuizEngine()
ai_analyzer = AIAnalyzer()
anti_cheat = AntiCheatSystem()

# WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

# WebSocket endpoint for real-time updates
@app.websocket("/ws/{student_id}")
async def websocket_endpoint(websocket: WebSocket, student_id: str):
    await manager.connect(websocket)
    anti_cheat.start_monitoring(student_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            # Handle real-time events
            await manager.send_personal_message(f"Message received: {data}", websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        anti_cheat.stop_monitoring(student_id)

# API Endpoints
@app.post("/api/students/register")
async def register_student(student: StudentCreate, db: Session = Depends(get_db)):
    """Register a new student"""
    # Check if email already exists
    existing = db.query(Student).filter(Student.email == student.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new student
    new_student = Student(
        id=str(uuid.uuid4()),
        student_name=student.student_name,
        email=student.email,
        course_name=student.course_name,
        phone_number=student.phone_number
    )
    
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    
    return {"student_id": new_student.id, "message": "Registration successful"}

@app.get("/api/questions/{domain}")
async def get_questions(domain: str, db: Session = Depends(get_db)):
    """Get 30 questions for a specific domain"""
    questions = db.query(Question).filter(Question.domain == domain).limit(30).all()
    
    if not questions:
        raise HTTPException(status_code=404, detail="No questions found for this domain")
    
    # Format response (hide correct answers)
    formatted_questions = []
    for q in questions:
        formatted_questions.append({
            "id": q.id,
            "question_text": q.question_text,
            "question_type": q.question_type,
            "options": {
                "A": q.option_a,
                "B": q.option_b,
                "C": q.option_c,
                "D": q.option_d
            } if q.question_type == "multiple_choice" else None,
            "difficulty": q.difficulty,
            "topic": q.topic
        })
    
    return {"domain": domain, "questions": formatted_questions, "count": len(questions)}

@app.post("/api/quiz/submit")
async def submit_quiz(submission: QuizSubmission, db: Session = Depends(get_db)):
    """Submit quiz responses and calculate results"""
    # Validate student
    student = db.query(Student).filter(Student.id == submission.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Calculate results
    results = quiz_engine.calculate_results(submission, db)
    
    # Store responses
    for response in submission.responses:
        question = db.query(Question).filter(Question.id == response.question_id).first()
        
        quiz_response = QuizResponse(
            student_id=submission.student_id,
            question_id=response.question_id,
            selected_answer=response.selected_answer,
            is_correct=(response.selected_answer == question.correct_answer),
            response_time=submission.time_taken / len(submission.responses) if submission.responses else 0
        )
        db.add(quiz_response)
    
    # Store domain result
    domain_result = QuizResult(
        student_id=submission.student_id,
        domain=submission.domain,
        total_questions=len(submission.responses),
        correct_answers=results["correct_count"],
        score_percentage=results["score_percentage"],
        time_taken=submission.time_taken
    )
    db.add(domain_result)
    
    db.commit()
    
    # AI Analysis
    ai_insights = ai_analyzer.analyze_performance(submission.student_id, submission.domain, db)
    
    # Check cheating
    cheating_detected = anti_cheat.check_patterns(submission.student_id)
    
    return {
        "results": results,
        "ai_insights": ai_insights,
        "cheating_detected": cheating_detected,
        "passed": results["score_percentage"] >= 60
    }

@app.get("/api/student/{student_id}/results")
async def get_student_results(student_id: str, db: Session = Depends(get_db)):
    """Get all results for a student"""
    results = db.query(QuizResult).filter(QuizResult.student_id == student_id).all()
    
    formatted_results = []
    for result in results:
        formatted_results.append({
            "domain": result.domain,
            "score": result.score_percentage,
            "passed": result.score_percentage >= 60,
            "date": result.completed_at,
            "details": {
                "total_questions": result.total_questions,
                "correct_answers": result.correct_answers,
                "time_taken": result.time_taken
            }
        })
    
    return {"student_id": student_id, "results": formatted_results}

@app.get("/api/domains")
async def get_domains(db: Session = Depends(get_db)):
    """Get all available domains"""
    domains = db.query(Question.domain).distinct().all()
    return {"domains": [d[0] for d in domains]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)