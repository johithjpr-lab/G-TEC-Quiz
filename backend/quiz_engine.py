from typing import List, Dict, Any
from sqlalchemy.orm import Session
from backend.models import Question
import random

class QuizEngine:
    def __init__(self):
        self.passing_threshold = 60
    
    def calculate_results(self, submission, db: Session) -> Dict[str, Any]:
        """Calculate quiz results"""
        correct_count = 0
        topic_performance = {}
        
        for response in submission.responses:
            question = db.query(Question).filter(Question.id == response.question_id).first()
            
            if question:
                is_correct = (response.selected_answer.strip().lower() == 
                            question.correct_answer.strip().lower())
                
                if is_correct:
                    correct_count += 1
                
                # Track topic performance
                topic = question.topic
                if topic not in topic_performance:
                    topic_performance[topic] = {"correct": 0, "total": 0}
                
                topic_performance[topic]["total"] += 1
                if is_correct:
                    topic_performance[topic]["correct"] += 1
        
        total_questions = len(submission.responses)
        score_percentage = (correct_count / total_questions * 100) if total_questions > 0 else 0
        
        # Calculate topic-wise percentages
        topic_breakdown = {}
        for topic, stats in topic_performance.items():
            percentage = (stats["correct"] / stats["total"] * 100) if stats["total"] > 0 else 0
            topic_breakdown[topic] = {
                "correct": stats["correct"],
                "total": stats["total"],
                "percentage": percentage
            }
        
        return {
            "total_questions": total_questions,
            "correct_count": correct_count,
            "score_percentage": round(score_percentage, 2),
            "passed": score_percentage >= self.passing_threshold,
            "topic_breakdown": topic_breakdown
        }
    
    def get_question_bank(self, domain: str, db: Session, count: int = 30) -> List[Question]:
        """Get randomized questions for a domain"""
        questions = db.query(Question).filter(
            Question.domain == domain
        ).all()
        
        if len(questions) > count:
            questions = random.sample(questions, count)
        
        return questions