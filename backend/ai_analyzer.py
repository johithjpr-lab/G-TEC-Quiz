import numpy as np
from sklearn.cluster import KMeans
from typing import Dict, List, Any
from datetime import datetime
from sqlalchemy.orm import Session
from backend.models import QuizResponse, QuizResult
import json

class AIAnalyzer:
    def __init__(self):
        self.learning_patterns = {}
    
    def analyze_performance(self, student_id: str, domain: str, db: Session) -> Dict[str, Any]:
        """Analyze student performance using AI techniques"""
        
        # Get all responses for this student
        responses = db.query(QuizResponse).filter(
            QuizResponse.student_id == student_id
        ).all()
        
        if not responses:
            return {"insights": "No data available"}
        
        # Calculate difficulty analysis
        difficulty_stats = self._analyze_difficulty_patterns(responses, db)
        
        # Time analysis
        time_stats = self._analyze_response_times(responses)
        
        # Topic weakness identification
        weaknesses = self._identify_weak_topics(responses, db)
        
        # Predict future performance
        prediction = self._predict_future_performance(student_id, domain, db)
        
        # Generate study recommendations
        recommendations = self._generate_recommendations(weaknesses, difficulty_stats)
        
        return {
            "difficulty_analysis": difficulty_stats,
            "time_analysis": time_stats,
            "weak_topics": weaknesses,
            "performance_prediction": prediction,
            "recommendations": recommendations,
            "ai_generated": True
        }
    
    def _analyze_difficulty_patterns(self, responses, db) -> Dict[str, Any]:
        """Analyze performance by difficulty level"""
        difficulty_levels = {}
        
        for response in responses:
            # This would require difficulty field in Question model
            # Simplified implementation
            difficulty = "medium"  # Default
            
            if difficulty not in difficulty_levels:
                difficulty_levels[difficulty] = {"correct": 0, "total": 0}
            
            difficulty_levels[difficulty]["total"] += 1
            if response.is_correct:
                difficulty_levels[difficulty]["correct"] += 1
        
        # Calculate percentages
        for diff in difficulty_levels:
            stats = difficulty_levels[diff]
            stats["percentage"] = (stats["correct"] / stats["total"] * 100) if stats["total"] > 0 else 0
        
        return difficulty_levels
    
    def _analyze_response_times(self, responses) -> Dict[str, Any]:
        """Analyze response time patterns"""
        if not responses:
            return {}
        
        times = [r.response_time for r in responses if r.response_time]
        
        if not times:
            return {}
        
        return {
            "average_time": np.mean(times),
            "median_time": np.median(times),
            "fastest": min(times),
            "slowest": max(times),
            "std_deviation": np.std(times)
        }
    
    def _identify_weak_topics(self, responses, db) -> List[Dict[str, Any]]:
        """Identify topics where student struggles"""
        # Group by topic and calculate performance
        topic_performance = {}
        
        for response in responses:
            # Get question topic from database
            # Simplified - in real implementation, fetch question details
            topic = "General"
            
            if topic not in topic_performance:
                topic_performance[topic] = {"correct": 0, "total": 0}
            
            topic_performance[topic]["total"] += 1
            if response.is_correct:
                topic_performance[topic]["correct"] += 1
        
        # Identify weak topics (below 60%)
        weak_topics = []
        for topic, stats in topic_performance.items():
            percentage = (stats["correct"] / stats["total"] * 100) if stats["total"] > 0 else 0
            if percentage < 60:
                weak_topics.append({
                    "topic": topic,
                    "percentage": round(percentage, 2),
                    "correct": stats["correct"],
                    "total": stats["total"]
                })
        
        return sorted(weak_topics, key=lambda x: x["percentage"])
    
    def _predict_future_performance(self, student_id: str, domain: str, db: Session) -> Dict[str, Any]:
        """Predict future quiz performance"""
        # Get historical results
        results = db.query(QuizResult).filter(
            QuizResult.student_id == student_id,
            QuizResult.domain == domain
        ).order_by(QuizResult.completed_at).all()
        
        if len(results) < 2:
            return {"prediction": "Insufficient data", "confidence": 0}
        
        # Simple linear prediction based on trend
        scores = [r.score_percentage for r in results]
        
        # Calculate trend
        if len(scores) >= 2:
            trend = scores[-1] - scores[0]
            predicted = min(100, max(0, scores[-1] + trend * 0.5))
            
            return {
                "predicted_score": round(predicted, 2),
                "confidence": min(80, len(scores) * 15),  # Higher confidence with more data
                "trend": "improving" if trend > 0 else "declining" if trend < 0 else "stable"
            }
        
        return {"prediction": "No trend detected", "confidence": 0}
    
    def _generate_recommendations(self, weaknesses, difficulty_stats) -> List[str]:
        """Generate personalized study recommendations"""
        recommendations = []
        
        if weaknesses:
            weak_topic_names = [w["topic"] for w in weaknesses[:3]]  # Top 3 weak topics
            recommendations.append(
                f"Focus on improving your understanding of: {', '.join(weak_topic_names)}"
            )
        
        # Difficulty-based recommendations
        if "hard" in difficulty_stats and difficulty_stats["hard"].get("percentage", 100) < 50:
            recommendations.append(
                "Practice more difficult questions to build confidence with complex concepts"
            )
        
        # General recommendations
        recommendations.extend([
            "Review incorrect answers to understand mistakes",
            "Take regular practice quizzes to track improvement",
            "Focus on understanding concepts rather than memorizing answers"
        ])
        
        return recommendations