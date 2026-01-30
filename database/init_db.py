import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.models import Base, Question
from backend.database import engine, SessionLocal

def load_questions_from_json(json_file="database/questions.json"):
    with open(json_file, 'r') as f:
        questions_data = json.load(f)
    
    session = SessionLocal()
    
    try:
        for domain, questions in questions_data.items():
            for q in questions:
                question = Question(
                    domain=domain,
                    question_text=q["question_text"],
                    question_type=q["question_type"],
                    option_a=q.get("option_a"),
                    option_b=q.get("option_b"),
                    option_c=q.get("option_c"),
                    option_d=q.get("option_d"),
                    correct_answer=q["correct_answer"],
                    difficulty=q.get("difficulty", "medium"),
                    topic=q.get("topic", "General")
                )
                session.add(question)
        
        session.commit()
        print(f"Loaded {sum(len(q) for q in questions_data.values())} questions")
    
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")
    
    finally:
        session.close()

if __name__ == "__main__":
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Load questions
    load_questions_from_json()