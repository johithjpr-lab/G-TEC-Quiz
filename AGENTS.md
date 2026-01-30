## Project Summary
A real-time AI-powered quiz platform for G-tec Education students to test their skills in various technology domains. Features anti-cheat measures, real-time performance analytics, and AI-generated insights.

## Tech Stack
- **Backend**: Python (FastAPI, Uvicorn, SQLite)
- **Frontend**: Streamlit, Plotly, WebSockets
- **Key Libraries**: `requests`, `pandas`, `plotly`, `websockets`, `pydantic`

## Architecture
- `backend/`: FastAPI server and API endpoints
- `frontend/`: Streamlit web interface
- `database/`: SQLite database storage
- `frontend/animations.py`: Custom animations for the quiz interface

## User Preferences
- No comments in code unless explicitly requested.
- Use distinctive typography and motion in frontend design.
- Sidebar should include navigation and status info.

## Project Guidelines
- Disable text selection and copy-paste for anti-cheat.
- Use Plotly for analytics and gauge charts.
- API routes should be under `/api/`.

## Common Patterns
- Streamlit session state for managing quiz progress.
- Sidebar for persistent branding and student info.
