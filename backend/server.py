from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
import uuid
from datetime import datetime, timedelta
import bcrypt
import jwt
import json
import csv
import io
from PIL import Image
import random
import pandas as pd


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer()
JWT_SECRET = "quiz_app_secret_key_2024"
JWT_ALGORITHM = "HS256"

# Create uploads directory
uploads_dir = ROOT_DIR / "uploads"
uploads_dir.mkdir(exist_ok=True)

# Mount static files for image serving
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")

# User Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    email: str
    password_hash: str
    role: str  # admin, teacher, student
    profile: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    role: str
    profile: Dict[str, Any] = {}

class UserLogin(BaseModel):
    username: str
    password: str

class StudentProfile(BaseModel):
    surname: str
    first_name: str
    other_name: Optional[str] = ""
    class_name: str
    category: str
    age: int
    phone: str
    address: str

# Quiz Models
class QuizOption(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    image_url: Optional[str] = None
    is_correct: bool = False

class QuizQuestion(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question_text: str
    question_image_url: Optional[str] = None
    options: List[QuizOption]
    subject: str
    difficulty: str = "medium"
    points: int = 1

class Quiz(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    subject: str
    duration_minutes: int
    questions: List[QuizQuestion]
    settings: Dict[str, Any] = {
        "randomize_questions": False,
        "randomize_options": False,
        "show_results": True,
        "show_correct_answers": False,
        "max_attempts": 1
    }
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

class QuizAttempt(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    quiz_id: str
    student_id: str
    answers: Dict[str, str]  # question_id -> selected_option_id
    start_time: datetime
    end_time: Optional[datetime] = None
    score: Optional[float] = None
    is_completed: bool = False
    time_remaining: Optional[int] = None

class QuizSubmission(BaseModel):
    quiz_id: str
    answers: Dict[str, str]

# Subject and Class Models
class Subject(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ClassCategory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Helper Functions
def clean_mongo_doc(doc: Union[Dict, List, Any]) -> Union[Dict, List, Any]:
    """
    Recursively clean MongoDB documents by removing _id fields and converting ObjectIds to strings.
    This ensures JSON serialization compatibility.
    """
    if isinstance(doc, dict):
        cleaned = {}
        for key, value in doc.items():
            # Skip the _id field entirely
            if key == "_id":
                continue
            # Recursively clean nested dictionaries and lists
            cleaned[key] = clean_mongo_doc(value)
        return cleaned
    elif isinstance(doc, list):
        return [clean_mongo_doc(item) for item in doc]
    elif isinstance(doc, ObjectId):
        return str(doc)
    else:
        return doc

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_jwt_token(user_id: str, role: str) -> str:
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        role = payload.get("role")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user = await db.users.find_one({"id": user_id})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        return {"id": user_id, "role": role, "user_data": user}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Authentication Routes
@api_router.post("/auth/login")
async def login(user_login: UserLogin):
    user = await db.users.find_one({"username": user_login.username})
    if not user or not verify_password(user_login.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(user["id"], user["role"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "role": user["role"],
            "profile": user.get("profile", {})
        }
    }

@api_router.post("/auth/register")
async def register(user_create: UserCreate, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Only admins and teachers can create users")
    
    existing_user = await db.users.find_one({"username": user_create.username})
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    existing_email = await db.users.find_one({"email": user_create.email})
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    password_hash = hash_password(user_create.password)
    user_dict = user_create.dict()
    user_dict["password_hash"] = password_hash
    del user_dict["password"]
    
    user = User(**user_dict)
    await db.users.insert_one(user.dict())
    
    return {"message": "User created successfully", "user_id": user.id}

@api_router.get("/auth/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    # Clean MongoDB document to ensure JSON serialization
    return clean_mongo_doc(current_user["user_data"])

# Quiz Routes
@api_router.get("/quizzes")
async def get_quizzes(current_user: dict = Depends(get_current_user)):
    if current_user["role"] == "student":
        quizzes = await db.quizzes.find({"is_active": True}).to_list(1000)
    else:
        quizzes = await db.quizzes.find().to_list(1000)
    
    # Clean MongoDB documents to ensure JSON serialization
    return clean_mongo_doc(quizzes)

@api_router.post("/quizzes")
async def create_quiz(quiz_data: Quiz, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Only admins and teachers can create quizzes")
    
    quiz_dict = quiz_data.dict()
    quiz_dict["created_by"] = current_user["id"]
    quiz = Quiz(**quiz_dict)
    
    await db.quizzes.insert_one(quiz.dict())
    return {"message": "Quiz created successfully", "quiz_id": quiz.id}

@api_router.get("/quizzes/{quiz_id}")
async def get_quiz(quiz_id: str, current_user: dict = Depends(get_current_user)):
    quiz = await db.quizzes.find_one({"id": quiz_id})
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    # For students, don't show correct answers unless settings allow it
    if current_user["role"] == "student":
        for question in quiz["questions"]:
            for option in question["options"]:
                if not quiz["settings"].get("show_correct_answers", False):
                    option.pop("is_correct", None)
    
    # Clean MongoDB document to ensure JSON serialization
    return clean_mongo_doc(quiz)

@api_router.post("/quizzes/{quiz_id}/start")
async def start_quiz(quiz_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Only students can start quizzes")
    
    quiz = await db.quizzes.find_one({"id": quiz_id})
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    # Check if student has already attempted this quiz
    existing_attempt = await db.quiz_attempts.find_one({
        "quiz_id": quiz_id,
        "student_id": current_user["id"],
        "is_completed": False
    })
    
    if existing_attempt:
        return {"message": "Quiz already started", "attempt_id": existing_attempt["id"]}
    
    # Check max attempts
    completed_attempts = await db.quiz_attempts.count_documents({
        "quiz_id": quiz_id,
        "student_id": current_user["id"],
        "is_completed": True
    })
    
    max_attempts = quiz["settings"].get("max_attempts", 1)
    if completed_attempts >= max_attempts:
        raise HTTPException(status_code=400, detail="Maximum attempts reached")
    
    attempt = QuizAttempt(
        quiz_id=quiz_id,
        student_id=current_user["id"],
        answers={},
        start_time=datetime.utcnow(),
        time_remaining=quiz["duration_minutes"] * 60
    )
    
    await db.quiz_attempts.insert_one(attempt.dict())
    return {"message": "Quiz started", "attempt_id": attempt.id}

@api_router.get("/quizzes/{quiz_id}/attempt")
async def get_quiz_attempt(quiz_id: str, current_user: dict = Depends(get_current_user)):
    attempt = await db.quiz_attempts.find_one({
        "quiz_id": quiz_id,
        "student_id": current_user["id"],
        "is_completed": False
    })
    
    if not attempt:
        raise HTTPException(status_code=404, detail="No active attempt found")
    
    # Calculate time remaining
    elapsed_time = (datetime.utcnow() - attempt["start_time"]).total_seconds()
    quiz = await db.quizzes.find_one({"id": quiz_id})
    total_time = quiz["duration_minutes"] * 60
    time_remaining = max(0, total_time - elapsed_time)
    
    if time_remaining <= 0:
        # Auto-submit if time is up
        await submit_quiz(quiz_id, QuizSubmission(quiz_id=quiz_id, answers=attempt["answers"]), current_user)
        return {"message": "Quiz time expired and has been submitted"}
    
    return {
        "attempt": clean_mongo_doc(attempt),
        "time_remaining": int(time_remaining)
    }

@api_router.post("/quizzes/{quiz_id}/submit")
async def submit_quiz(quiz_id: str, submission: QuizSubmission, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Only students can submit quizzes")
    
    attempt = await db.quiz_attempts.find_one({
        "quiz_id": quiz_id,
        "student_id": current_user["id"],
        "is_completed": False
    })
    
    if not attempt:
        raise HTTPException(status_code=404, detail="No active attempt found")
    
    quiz = await db.quizzes.find_one({"id": quiz_id})
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    # Calculate score
    total_questions = len(quiz["questions"])
    correct_answers = 0
    
    for question in quiz["questions"]:
        student_answer = submission.answers.get(question["id"])
        if student_answer:
            for option in question["options"]:
                if option["id"] == student_answer and option["is_correct"]:
                    correct_answers += 1
                    break
    
    score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
    
    # Update attempt
    await db.quiz_attempts.update_one(
        {"id": attempt["id"]},
        {
            "$set": {
                "answers": submission.answers,
                "end_time": datetime.utcnow(),
                "score": score,
                "is_completed": True
            }
        }
    )
    
    return {
        "message": "Quiz submitted successfully",
        "score": score,
        "correct_answers": correct_answers,
        "total_questions": total_questions
    }

@api_router.get("/quizzes/{quiz_id}/results")
async def get_quiz_results(quiz_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] == "student":
        # Students can only see their own results
        attempts = await db.quiz_attempts.find({
            "quiz_id": quiz_id,
            "student_id": current_user["id"],
            "is_completed": True
        }).to_list(1000)
    else:
        # Teachers and admins can see all results
        attempts = await db.quiz_attempts.find({
            "quiz_id": quiz_id,
            "is_completed": True
        }).to_list(1000)
    
    # Clean MongoDB documents to ensure JSON serialization
    return clean_mongo_doc(attempts)

# Image Upload Routes
@api_router.post("/upload/image")
async def upload_image(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Only admins and teachers can upload images")
    
    # Validate file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Generate unique filename
    file_extension = file.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = uploads_dir / filename
    
    # Save file
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)
    
    # Generate URL
    image_url = f"/uploads/{filename}"
    
    return {"image_url": image_url}

# User Management Routes
@api_router.get("/users")
async def get_users(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    users = await db.users.find().to_list(1000)
    # Remove password hashes from response and clean MongoDB documents
    for user in users:
        user.pop("password_hash", None)
    
    return clean_mongo_doc(users)

@api_router.get("/students")
async def get_students(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    students = await db.users.find({"role": "student"}).to_list(1000)
    # Remove password hashes from response and clean MongoDB documents
    for student in students:
        student.pop("password_hash", None)
    
    return clean_mongo_doc(students)

# CSV Import/Export Routes
@api_router.post("/import/students")
async def import_students(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV")
    
    content = await file.read()
    df = pd.read_csv(io.StringIO(content.decode('utf-8')))
    
    created_count = 0
    for _, row in df.iterrows():
        # Check if user already exists
        existing_user = await db.users.find_one({"username": row["username"]})
        if existing_user:
            continue
        
        # Create user
        user_data = {
            "username": row["username"],
            "email": row["email"],
            "password": row["password"],
            "role": "student",
            "profile": {
                "surname": row.get("surname", ""),
                "first_name": row.get("first_name", ""),
                "other_name": row.get("other_name", ""),
                "class_name": row.get("class_name", ""),
                "category": row.get("category", ""),
                "age": int(row.get("age", 0)),
                "phone": row.get("phone", ""),
                "address": row.get("address", "")
            }
        }
        
        password_hash = hash_password(user_data["password"])
        user_dict = user_data.copy()
        user_dict["password_hash"] = password_hash
        del user_dict["password"]
        
        user = User(**user_dict)
        await db.users.insert_one(user.dict())
        created_count += 1
    
    return {"message": f"Successfully imported {created_count} students"}

@api_router.get("/export/students")
async def export_students(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    students = await db.users.find({"role": "student"}).to_list(1000)
    
    # Create CSV data
    csv_data = []
    for student in students:
        profile = student.get("profile", {})
        csv_data.append({
            "username": student["username"],
            "email": student["email"],
            "surname": profile.get("surname", ""),
            "first_name": profile.get("first_name", ""),
            "other_name": profile.get("other_name", ""),
            "class_name": profile.get("class_name", ""),
            "category": profile.get("category", ""),
            "age": profile.get("age", ""),
            "phone": profile.get("phone", ""),
            "address": profile.get("address", "")
        })
    
    # Clean data to ensure JSON serialization
    return {"students": clean_mongo_doc(csv_data)}

# Initialize default admin user
async def create_default_admin():
    existing_admin = await db.users.find_one({"username": "admin"})
    if not existing_admin:
        admin_user = User(
            username="admin",
            email="admin@quiz.com",
            password_hash=hash_password("admin123"),
            role="admin",
            profile={"name": "System Administrator"}
        )
        await db.users.insert_one(admin_user.dict())
        print("Default admin user created: admin/admin123")

# Startup event
@app.on_event("startup")
async def startup_event():
    await create_default_admin()

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()