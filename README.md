# Wedding Invitation Generator

AI-powered romantic wedding invitation generator.

## Tech Stack
- Frontend: React + Vite
- Backend: FastAPI + LangGraph
- AI: Google Gemini 2.5 Pro

## Getting Started

### Prerequisites

- Node.js
- Python 3.10+
- Google Cloud Project with Gemini API enabled

### Installation

1. Clone the repo
2. Install frontend dependencies:
   ```sh
   cd frontend
   npm install
   ```
3. Install backend dependencies:
   ```sh
   cd backend
   pip install -r requirements.txt
   ```
4. Create `.env` file in `backend/` and add your API key.

### Usage

1. Start backend:
   ```sh
   cd backend
   uvicorn app.main:app --reload
   ```
2. Start frontend:
   ```sh
   cd frontend
   npm run dev
   ```
