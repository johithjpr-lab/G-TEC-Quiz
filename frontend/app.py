import streamlit as st
import requests
import json
import time
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import asyncio
import websockets
from frontend.animations import QuizAnimations

# Configuration
BACKEND_URL = "http://localhost:8000"
WEBSOCKET_URL = "ws://localhost:8000/ws"

# Initialize session state
if 'student_id' not in st.session_state:
    st.session_state.student_id = None
if 'quiz_started' not in st.session_state:
    st.session_state.quiz_started = False
if 'current_question' not in st.session_state:
    st.session_state.current_question = 0
if 'responses' not in st.session_state:
    st.session_state.responses = {}
if 'quiz_questions' not in st.session_state:
    st.session_state.quiz_questions = []
if 'start_time' not in st.session_state:
    st.session_state.start_time = None
if 'results' not in st.session_state:
    st.session_state.results = None

# Initialize animations
animations = QuizAnimations()

# Custom CSS for anti-cheat and styling
st.markdown("""
<style>
    /* Disable text selection and copy-paste */
    * {
        -webkit-user-select: none !important;
        -moz-user-select: none !important;
        -ms-user-select: none !important;
        user-select: none !important;
    }
    
    /* Disable right-click */
    .stApp {
        -webkit-touch-callout: none;
        -webkit-user-select: none;
        -khtml-user-select: none;
        -moz-user-select: none;
        -ms-user-select: none;
        user-select: none;
    }
    
    /* Quiz styling */
    .stApp {
        background: radial-gradient(circle at center, #003B73 0%, #001A33 100%);
        background-attachment: fixed;
        color: white;
    }

    /* 3D Animated Background layer */
    .stApp::before {
        content: "";
        position: fixed;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: 
            radial-gradient(2px 2px at 40px 60px, #ffffff33, transparent),
            radial-gradient(2px 2px at 150px 150px, #ffffff44, transparent),
            radial-gradient(3px 3px at 200px 80px, #ffffff33, transparent),
            radial-gradient(2px 2px at 300px 200px, #ffffff44, transparent),
            radial-gradient(3px 3px at 400px 350px, #ffffff33, transparent);
        background-size: 500px 500px;
        animation: rotate-bg 60s linear infinite;
        z-index: -1;
        opacity: 0.5;
        transform-style: preserve-3d;
        perspective: 1000px;
    }

    @keyframes rotate-bg {
        0% { transform: rotate(0deg) translateZ(0); }
        50% { transform: rotate(180deg) translateZ(100px); }
        100% { transform: rotate(360deg) translateZ(0); }
    }

    /* Sidebar styling to match theme */
    [data-testid="stSidebar"] {
        background-color: rgba(0, 26, 51, 0.9) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    /* Adjust main content for readability on dark blue */
    .stMarkdown, .stText, p, span, h1, h2, h3 {
        color: white !important;
    }

    .quiz-question {
        font-size: 1.2rem;
        font-weight: bold;
        margin-bottom: 20px;
        padding: 15px;
        background: linear-gradient(135deg, #004b93 0%, #002b5b 100%);
        color: white;
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        border: 1px solid rgba(255,255,255,0.1);
    }
    
    .quiz-option {
        padding: 12px;
        margin: 8px 0;
        background: rgba(173, 216, 230, 0.6);
        color: white;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.3s ease;
        border: 1px solid rgba(173, 216, 230, 1);
    }
    
    .quiz-option:hover {
        background: rgba(173, 216, 230, 0.9);
        color: #001a33;
        transform: translateX(5px);
        border-color: #00d2ff;
    }
    
    .quiz-option.selected {
        background: #4CAF50;
        color: white;
        border-left: 5px solid #2E7D32;
    }
    
    .result-pass {
        color: #4CAF50;
        font-weight: bold;
        font-size: 1.5rem;
    }
    
    .result-fail {
        color: #f44336;
        font-weight: bold;
        font-size: 1.5rem;
    }
    
    /* 3D Animation Container */
    .animation-container {
        height: 200px;
        width: 100%;
        margin: 20px 0;
    }

    /* Style the registration submit button */
    div[data-testid="stForm"] button[data-testid="stBaseButton-secondaryFormSubmit"] {
        background-color: #00d2ff !important;
        color: blue !important;
        border: none !important;
        font-weight: bold !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(0, 210, 255, 0.3) !important;
    }
    
    div[data-testid="stForm"] button[data-testid="stBaseButton-secondaryFormSubmit"]:hover {
        background-color: #00a8cc !important;
        transform: scale(1.02) !important;
        box-shadow: 0 6px 20px rgba(0, 210, 255, 0.5) !important;
    }
</style>

<script>
    // Disable right-click
    document.addEventListener('contextmenu', event => event.preventDefault());
    
    // Disable keyboard shortcuts for copy/paste
    document.addEventListener('keydown', function(e) {
        if ((e.ctrlKey || e.metaKey) && 
            (e.key === 'c' || e.key === 'C' || 
             e.key === 'v' || e.key === 'V' || 
             e.key === 'x' || e.key === 'X')) {
            e.preventDefault();
            alert('Copy-paste functionality is disabled during the quiz.');
        }
        
        // Also disable print screen
        if (e.key === 'PrintScreen') {
            e.preventDefault();
        }
    });
    
    // Disable text selection
    document.onselectstart = function() { return false; };
    
    // Monitor tab/window changes
    let visibilityChange;
    if (typeof document.hidden !== "undefined") {
        visibilityChange = "visibilitychange";
    }
    
    document.addEventListener(visibilityChange, function() {
        if (document.hidden) {
            // User switched tabs/windows
            window.parent.postMessage({
                type: 'TAB_CHANGE',
                timestamp: Date.now()
            }, '*');
        }
    }, false);
</script>
""", unsafe_allow_html=True)

def register_student():
    """Student registration form"""
    st.title("🎓G-Tec Quiz Platform Registration")
    
    with st.form("registration_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name", placeholder="Enter your full name")
            email = st.text_input("Email Address", placeholder="your.email@example.com")
        
        with col2:
            course = st.selectbox(
                "Select Course",
                ["Python Full Stack", "Java Full Stack", "MERN Stack", "MEAN Stack", 
                 "Data Analytics", "Data Science", "UI & UX", "AI", "Machine Learning", "SAP"]
            )
            phone = st.text_input("Phone Number", placeholder="+91 XXXXX XXXXX")
        
        
        submitted = st.form_submit_button("Register & Start Quiz")
        
        if submitted:
            if not all([name, email, course, phone]):
                st.error("Please fill in all fields")
                return
            
            try:
                response = requests.post(
                    f"{BACKEND_URL}/api/students/register",
                    json={
                        "student_name": name,
                        "email": email,
                        "course_name": course,
                        "phone_number": phone
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    st.session_state.student_id = data["student_id"]
                    st.success("Registration successful! Redirecting to quiz...")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(f"Registration failed: {response.json().get('detail', 'Unknown error')}")
            
            except Exception as e:
                st.error(f"Connection error: {str(e)}")

def select_domain():
    """Domain selection page"""
    st.title("📚 Select Technology Domain")
    
    try:
        response = requests.get(f"{BACKEND_URL}/api/domains")
        domains = response.json().get("domains", [])
        
        if not domains:
            st.error("No domains available")
            return
        
        cols = st.columns(2)
        for idx, domain in enumerate(domains):
            with cols[idx % 2]:
                if st.button(f"**{domain}**", 
                           use_container_width=True,
                           key=f"domain_{domain}"):
                    start_quiz(domain)
    
    except Exception as e:
        st.error(f"Error loading domains: {str(e)}")

def start_quiz(domain):
    """Start the quiz for selected domain"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/questions/{domain}")
        data = response.json()
        
        st.session_state.quiz_questions = data["questions"]
        st.session_state.current_domain = domain
        st.session_state.quiz_started = True
        st.session_state.start_time = time.time()
        st.session_state.current_question = 0
        st.session_state.responses = {}
        
        st.rerun()
    
    except Exception as e:
        st.error(f"Error starting quiz: {str(e)}")

def display_question():
    """Display current question"""
    if not st.session_state.quiz_questions:
        st.error("No questions loaded")
        return
    
    question = st.session_state.quiz_questions[st.session_state.current_question]
    
    # Display progress
    progress = (st.session_state.current_question + 1) / len(st.session_state.quiz_questions)
    st.progress(progress)
    st.caption(f"Question {st.session_state.current_question + 1} of {len(st.session_state.quiz_questions)}")
    
    # Display question with anti-cheat measures
    st.markdown(f'<div class="quiz-question">{question["question_text"]}</div>', 
                unsafe_allow_html=True)
    
    # Display options based on question type
    if question["question_type"] == "multiple_choice":
        options = question["options"]
        selected = st.session_state.responses.get(st.session_state.current_question)
        
        cols = st.columns(2)
        option_keys = ["A", "B", "C", "D"]
        
        for idx, key in enumerate(option_keys):
            with cols[idx % 2]:
                option_text = options.get(key, "")
                if option_text:
                    if st.button(
                        f"**{key}.** {option_text}",
                        key=f"option_{st.session_state.current_question}_{key}",
                        use_container_width=True,
                        type="secondary" if selected != key else "primary"
                    ):
                        st.session_state.responses[st.session_state.current_question] = key
                        st.rerun()
    
    elif question["question_type"] == "true_false":
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ True", use_container_width=True,
                        type="secondary" if st.session_state.responses.get(st.session_state.current_question) != "True" else "primary"):
                st.session_state.responses[st.session_state.current_question] = "True"
                st.rerun()
        with col2:
            if st.button("❌ False", use_container_width=True,
                        type="secondary" if st.session_state.responses.get(st.session_state.current_question) != "False" else "primary"):
                st.session_state.responses[st.session_state.current_question] = "False"
                st.rerun()
    
    elif question["question_type"] == "short_answer":
        answer = st.text_input(
            "Your answer:",
            value=st.session_state.responses.get(st.session_state.current_question, ""),
            key=f"short_answer_{st.session_state.current_question}"
        )
        if answer:
            st.session_state.responses[st.session_state.current_question] = answer
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.session_state.current_question > 0:
            if st.button("← Previous"):
                st.session_state.current_question -= 1
                st.rerun()
    
    with col3:
        if st.session_state.current_question < len(st.session_state.quiz_questions) - 1:
            if st.button("Next →"):
                st.session_state.current_question += 1
                st.rerun()
        else:
            if st.button("Submit Quiz", type="primary"):
                submit_quiz()

def submit_quiz():
    """Submit quiz and calculate results"""
    # Prepare submission data
    submission = {
        "student_id": st.session_state.student_id,
        "domain": st.session_state.current_domain,
        "responses": [],
        "time_taken": time.time() - st.session_state.start_time
    }
    
    # Format responses
    for idx, question in enumerate(st.session_state.quiz_questions):
        if idx in st.session_state.responses:
            submission["responses"].append({
                "question_id": question["id"],
                "selected_answer": st.session_state.responses[idx]
            })
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/quiz/submit",
            json=submission
        )
        
        if response.status_code == 200:
            st.session_state.results = response.json()
            st.session_state.quiz_started = False
            st.rerun()
        else:
            st.error("Error submitting quiz")
    
    except Exception as e:
        st.error(f"Submission error: {str(e)}")

def display_results():
    """Display quiz results with analytics"""
    if not st.session_state.results:
        st.error("No results to display")
        return
    
    results = st.session_state.results["results"]
    ai_insights = st.session_state.results.get("ai_insights", {})
    
    st.title("📊 Quiz Results")
    
    
    
    
    
    
    
    
    
    
       
    
    # Overall result with animation
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if results["passed"]:
            st.markdown('<p class="result-pass">🎉 PASSED! 🎉</p>', unsafe_allow_html=True)
        else:
            st.markdown('<p class="result-fail">❌ NEEDS IMPROVEMENT</p>', unsafe_allow_html=True)
        
        # Score display with gauge chart
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=results["score_percentage"],
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Score"},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 60], 'color': "lightgray"},
                    {'range': [60, 100], 'color': "gray"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 60
                }
            }
        ))
        
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    # Score breakdown
    st.subheader("📈 Performance Breakdown")
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Total Questions", results["total_questions"])
        st.metric("Correct Answers", results["correct_count"])
    
    with col2:
        st.metric("Score Percentage", f"{results['score_percentage']}%")
        st.metric("Passing Threshold", "60%")
    
    # Topic-wise breakdown
    st.subheader("📚 Topic-wise Performance")
    
    if results.get("topic_breakdown"):
        topic_data = []
        for topic, stats in results["topic_breakdown"].items():
            topic_data.append({
                "Topic": topic,
                "Correct": stats["correct"],
                "Total": stats["total"],
                "Percentage": stats["percentage"]
            })
        
        df = pd.DataFrame(topic_data)
        st.dataframe(df, use_container_width=True)
        
        # Bar chart for topic performance
        fig = px.bar(df, x='Topic', y='Percentage', 
                     title='Performance by Topic',
                     color='Percentage',
                     color_continuous_scale='RdYlGn')
        st.plotly_chart(fig, use_container_width=True)
    
    # AI Insights
    if ai_insights.get("ai_generated"):
        st.subheader("🤖 AI Analysis & Recommendations")
        
        with st.expander("View Detailed Analysis"):
            if ai_insights.get("weak_topics"):
                st.write("**Areas for Improvement:**")
                for weak in ai_insights["weak_topics"][:3]:
                    st.write(f"- {weak['topic']}: {weak['percentage']}%")
            
            if ai_insights.get("time_analysis"):
                st.write("**Response Time Analysis:**")
                time_stats = ai_insights["time_analysis"]
                st.write(f"- Average time per question: {time_stats.get('average_time', 0):.1f}s")
            
            if ai_insights.get("recommendations"):
                st.write("**Personalized Recommendations:**")
                for rec in ai_insights["recommendations"]:
                    st.write(f"✓ {rec}")
    
    # Correct/Incorrect answers review
    st.subheader("🔍 Review Answers")
    
    with st.expander("Click to review all questions"):
        for idx, question in enumerate(st.session_state.quiz_questions):
            user_answer = st.session_state.responses.get(idx, "Not answered")
            # In production, you would fetch correct answers from backend
            
            st.write(f"**Q{idx+1}: {question['question_text']}**")
            st.write(f"Your answer: {user_answer}")
            st.write("---")
    
    # Navigation buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Take Another Quiz"):
            st.session_state.quiz_started = False
            st.session_state.results = None
            st.rerun()
    
    with col2:
        if st.button("📊 View All Results"):
            view_all_results()
    
    with col3:
        if st.button("🏠 Back to Home"):
            for key in list(st.session_state.keys()):
                if key != 'student_id':
                    del st.session_state[key]
            st.rerun()

def view_all_results():
    """View all quiz results for student"""
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/student/{st.session_state.student_id}/results"
        )
        
        if response.status_code == 200:
            data = response.json()
            
            st.title("📈 All Quiz Results")
            
            if data["results"]:
                results_data = []
                for result in data["results"]:
                    results_data.append({
                        "Domain": result["domain"],
                        "Date": result["date"],
                        "Score": f"{result['score']}%",
                        "Status": "Pass" if result["passed"] else "Fail",
                        "Questions": result["details"]["total_questions"],
                        "Correct": result["details"]["correct_answers"]
                    })
                
                df = pd.DataFrame(results_data)
                st.dataframe(df, use_container_width=True)
                
                # Progress chart
                fig = px.line(df, x='Date', y=df['Score'].str.replace('%', '').astype(float),
                             color='Domain', markers=True,
                             title='Score Progress Over Time')
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No quiz results found")
        
        else:
            st.error("Error fetching results")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")

def main():
    """Main application controller"""
    
    # Sidebar with student info
    with st.sidebar:
        st.image("https://slelguoygbfzlpylpxfs.supabase.co/storage/v1/render/image/public/project-uploads/6c3cc7b5-f296-4561-a49e-7ec22092e9ce/logo-1769755039722.webp", width=150)
        st.title("🎓 Quiz Platform")
        
        if st.session_state.student_id:
            st.success("✅ Student Registered")
            st.write(f"ID: {st.session_state.student_id[:8]}...")
            
            if st.button("🚪 Logout"):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()
        else:
            st.info("Please register to start")
        
        st.markdown("---")
        st.markdown("### Categories")
        categories = [
            "Python Full Stack", "Java Full Stack", "MERN Stack", "MEAN Stack",
            "Data Analytics", "Data Science", "UI & UX", "AI", "Machine Learning", "SAP"
        ]
        
        for category in categories:
            st.write(f"• {category}")
        
        st.markdown("---")
        st.markdown("### Anti-Cheat Features")
        st.write("• Copy-paste disabled")
        st.write("• Tab switching monitored")
        st.write("• Real-time monitoring")
    
    # Main content area
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image("https://slelguoygbfzlpylpxfs.supabase.co/storage/v1/render/image/public/project-uploads/6c3cc7b5-f296-4561-a49e-7ec22092e9ce/logo-1769755039722.webp", width=250)
    
    if not st.session_state.student_id:
        register_student()
    elif st.session_state.results:
        display_results()
    elif st.session_state.quiz_started:
        display_question()
    else:
        select_domain()

if __name__ == "__main__":
    main()