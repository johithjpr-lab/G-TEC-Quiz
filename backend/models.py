from sqlalchemy import create_engine, Column, Integer, String, Boolean, Float, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime
import uuid

Base = declarative_base()

class Student(Base):
    __tablename__ = "students"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    student_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    course_name = Column(String(50), nullable=False)
    phone_number = Column(String(20), nullable=False)
    registration_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    responses = relationship("QuizResponse", back_populates="student")
    results = relationship("QuizResult", back_populates="student")

class Question(Base):
    __tablename__ = "questions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    domain = Column(String(50), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(20), nullable=False)  # 'multiple_choice' or 'true_false' or 'short_answer'
    option_a = Column(Text)
    option_b = Column(Text)
    option_c = Column(Text)
    option_d = Column(Text)
    correct_answer = Column(Text, nullable=False)
    difficulty = Column(String(10), default="medium")
    topic = Column(String(100))

class QuizResponse(Base):
    __tablename__ = "quiz_responses"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String, ForeignKey("students.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    selected_answer = Column(Text)
    is_correct = Column(Boolean)
    response_time = Column(Float)  # in seconds
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="responses")
    question = relationship("Question")

class QuizResult(Base):
    __tablename__ = "quiz_results"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String, ForeignKey("students.id"), nullable=False)
    domain = Column(String(50), nullable=False)
    total_questions = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    score_percentage = Column(Float)
    time_taken = Column(Float)  # in seconds
    completed_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="results")