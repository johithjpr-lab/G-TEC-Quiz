import time
from typing import Dict, List, Any
from datetime import datetime
import numpy as np

class AntiCheatSystem:
    def __init__(self):
        self.active_sessions = {}
        self.suspicious_patterns = {}
    
    def start_monitoring(self, student_id: str):
        """Start monitoring a student session"""
        self.active_sessions[student_id] = {
            "start_time": time.time(),
            "last_activity": time.time(),
            "response_times": [],
            "tab_changes": 0,
            "copy_attempts": 0,
            "paste_attempts": 0,
            "window_focus_changes": 0
        }
    
    def stop_monitoring(self, student_id: str):
        """Stop monitoring a student session"""
        if student_id in self.active_sessions:
            del self.active_sessions[student_id]
    
    def record_activity(self, student_id: str, activity_type: str):
        """Record student activity"""
        if student_id not in self.active_sessions:
            return
        
        session = self.active_sessions[student_id]
        session["last_activity"] = time.time()
        
        if activity_type == "tab_change":
            session["tab_changes"] += 1
        elif activity_type == "copy_attempt":
            session["copy_attempts"] += 1
        elif activity_type == "paste_attempt":
            session["paste_attempts"] += 1
        elif activity_type == "window_focus":
            session["window_focus_changes"] += 1
    
    def record_response_time(self, student_id: str, response_time: float):
        """Record time taken to answer a question"""
        if student_id not in self.active_sessions:
            return
        
        self.active_sessions[student_id]["response_times"].append(response_time)
    
    def check_patterns(self, student_id: str) -> Dict[str, Any]:
        """Check for suspicious patterns"""
        if student_id not in self.active_sessions:
            return {"cheating_detected": False, "suspicious_activities": []}
        
        session = self.active_sessions[student_id]
        suspicious = []
        
        # Check for unusually fast responses
        if session["response_times"]:
            avg_time = np.mean(session["response_times"])
            if avg_time < 2.0:  # Less than 2 seconds average
                suspicious.append("Unusually fast response times")
        
        # Check for excessive tab changes
        if session["tab_changes"] > 10:  # More than 10 tab changes
            suspicious.append("Excessive tab/window switching")
        
        # Check for copy/paste attempts
        if session["copy_attempts"] > 5 or session["paste_attempts"] > 5:
            suspicious.append("Copy/paste attempts detected")
        
        # Check for inactivity followed by fast answers
        if len(session["response_times"]) > 5:
            # Look for patterns of inconsistency
            times = session["response_times"]
            std_dev = np.std(times)
            if std_dev > np.mean(times) * 2:  # High variance
                suspicious.append("Inconsistent response patterns")
        
        return {
            "cheating_detected": len(suspicious) > 0,
            "suspicious_activities": suspicious,
            "session_stats": {
                "total_questions": len(session["response_times"]),
                "tab_changes": session["tab_changes"],
                "copy_attempts": session["copy_attempts"],
                "paste_attempts": session["paste_attempts"],
                "window_focus_changes": session["window_focus_changes"]
            }
        }