import sys
import os

# Add backend to path
sys.path.append(os.getcwd())

from app.core.db import init_db, get_session
from app.api.auth import register_user
from app.models.schemas import UserCreate
from app.models.sql_models import User
from sqlmodel import select

def test_db_connection():
    print("1. Testing DB Initialization...")
    try:
        init_db()
        print("[OK] DB Initialized.")
    except Exception as e:
        print(f"[FAIL] DB Init Failed: {e}")
        import traceback
        traceback.print_exc()
        return

    print("\n2. Testing User Creation...")
    try:
        # Create a mock session
        session_gen = get_session()
        session = next(session_gen)
        
        # Check if user exists
        username = "debug_test_user"
        statement = select(User).where(User.username == username)
        existing = session.exec(statement).first()
        if existing:
            print(f"User {username} already exists. Deleting...")
            session.delete(existing)
            session.commit()
            
        # Try register
        user_in = UserCreate(username=username, password="password123")
        user = register_user(user_in, session)
        print(f"[OK] User created: {user.id} - {user.username}")
        
    except Exception as e:
        print(f"[FAIL] User Creation Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_db_connection()
