from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import api_router
from app.config import settings
from app.core.db import init_db

app = FastAPI(title="Wedding Invitation Generator")

@app.on_event("startup")
def on_startup():
    init_db()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Router
app.include_router(api_router)

# Mount Static Files
# /uploads -> backend/uploads/
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# /i -> backend/invitations/ (Serve generated invitations)
# Visiting /i/{id}/ serves invitations/{id}/index.html
app.mount("/i", StaticFiles(directory=settings.INVITATION_DIR, html=True), name="invitations")

@app.get("/health")
async def health_check():
    return {"status": "ok"}
