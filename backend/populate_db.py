#!/usr/bin/env python3
"""
Script to populate the database with sample quiz data for testing
"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path
import uuid
from datetime import datetime
import bcrypt

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

async def populate_database():
    print("Populating database with sample data...")
    
    # Create sample users
    users = [
        {
            "id": str(uuid.uuid4()),
            "username": "admin",
            "email": "admin@quiz.com",
            "password_hash": hash_password("admin123"),
            "role": "admin",
            "profile": {"name": "System Administrator"},
            "created_at": datetime.utcnow(),
            "is_active": True
        },
        {
            "id": str(uuid.uuid4()),
            "username": "teacher1",
            "email": "teacher1@quiz.com",
            "password_hash": hash_password("teacher123"),
            "role": "teacher",
            "profile": {"name": "John Smith", "subject": "Mathematics"},
            "created_at": datetime.utcnow(),
            "is_active": True
        },
        {
            "id": str(uuid.uuid4()),
            "username": "student1",
            "email": "student1@quiz.com",
            "password_hash": hash_password("student123"),
            "role": "student",
            "profile": {
                "surname": "Johnson",
                "first_name": "Alice",
                "other_name": "Marie",
                "class_name": "Grade 10",
                "category": "Science",
                "age": 16,
                "phone": "123-456-7890",
                "address": "123 Student St"
            },
            "created_at": datetime.utcnow(),
            "is_active": True
        },
        {
            "id": str(uuid.uuid4()),
            "username": "student2",
            "email": "student2@quiz.com",
            "password_hash": hash_password("student123"),
            "role": "student",
            "profile": {
                "surname": "Williams",
                "first_name": "Bob",
                "other_name": "James",
                "class_name": "Grade 10",
                "category": "Science",
                "age": 15,
                "phone": "123-456-7891",
                "address": "124 Student St"
            },
            "created_at": datetime.utcnow(),
            "is_active": True
        }
    ]
    
    # Clear existing users and insert new ones
    await db.users.delete_many({})
    await db.users.insert_many(users)
    print("✓ Created sample users")
    
    # Create sample quiz
    quiz_questions = [
        {
            "id": str(uuid.uuid4()),
            "question_text": "What is 2 + 2?",
            "question_image_url": None,
            "options": [
                {"id": str(uuid.uuid4()), "text": "3", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "4", "image_url": None, "is_correct": True},
                {"id": str(uuid.uuid4()), "text": "5", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "6", "image_url": None, "is_correct": False}
            ],
            "subject": "Mathematics",
            "difficulty": "easy",
            "points": 1
        },
        {
            "id": str(uuid.uuid4()),
            "question_text": "What is the square root of 16?",
            "question_image_url": None,
            "options": [
                {"id": str(uuid.uuid4()), "text": "2", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "4", "image_url": None, "is_correct": True},
                {"id": str(uuid.uuid4()), "text": "6", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "8", "image_url": None, "is_correct": False}
            ],
            "subject": "Mathematics",
            "difficulty": "easy",
            "points": 1
        },
        {
            "id": str(uuid.uuid4()),
            "question_text": "Solve for x: 2x + 5 = 11",
            "question_image_url": None,
            "options": [
                {"id": str(uuid.uuid4()), "text": "x = 2", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "x = 3", "image_url": None, "is_correct": True},
                {"id": str(uuid.uuid4()), "text": "x = 4", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "x = 5", "image_url": None, "is_correct": False}
            ],
            "subject": "Mathematics",
            "difficulty": "medium",
            "points": 2
        },
        {
            "id": str(uuid.uuid4()),
            "question_text": "What is the derivative of x²?",
            "question_image_url": None,
            "options": [
                {"id": str(uuid.uuid4()), "text": "x", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "2x", "image_url": None, "is_correct": True},
                {"id": str(uuid.uuid4()), "text": "x²", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "2x²", "image_url": None, "is_correct": False}
            ],
            "subject": "Mathematics",
            "difficulty": "medium",
            "points": 2
        },
        {
            "id": str(uuid.uuid4()),
            "question_text": "What is the capital of France?",
            "question_image_url": None,
            "options": [
                {"id": str(uuid.uuid4()), "text": "London", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "Berlin", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "Paris", "image_url": None, "is_correct": True},
                {"id": str(uuid.uuid4()), "text": "Madrid", "image_url": None, "is_correct": False}
            ],
            "subject": "Geography",
            "difficulty": "easy",
            "points": 1
        }
    ]
    
    sample_quiz = {
        "id": str(uuid.uuid4()),
        "title": "Sample Mathematics Quiz",
        "description": "A sample quiz covering basic mathematics concepts including arithmetic, algebra, and calculus.",
        "subject": "Mathematics",
        "duration_minutes": 15,
        "questions": quiz_questions,
        "settings": {
            "randomize_questions": False,
            "randomize_options": False,
            "show_results": True,
            "show_correct_answers": True,
            "max_attempts": 3
        },
        "created_by": users[1]["id"],  # teacher1
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    # Create another quiz
    geography_questions = [
        {
            "id": str(uuid.uuid4()),
            "question_text": "Which is the largest continent by area?",
            "question_image_url": None,
            "options": [
                {"id": str(uuid.uuid4()), "text": "Africa", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "Asia", "image_url": None, "is_correct": True},
                {"id": str(uuid.uuid4()), "text": "North America", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "Europe", "image_url": None, "is_correct": False}
            ],
            "subject": "Geography",
            "difficulty": "easy",
            "points": 1
        },
        {
            "id": str(uuid.uuid4()),
            "question_text": "What is the longest river in the world?",
            "question_image_url": None,
            "options": [
                {"id": str(uuid.uuid4()), "text": "Amazon River", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "Nile River", "image_url": None, "is_correct": True},
                {"id": str(uuid.uuid4()), "text": "Mississippi River", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "Yangtze River", "image_url": None, "is_correct": False}
            ],
            "subject": "Geography",
            "difficulty": "medium",
            "points": 2
        },
        {
            "id": str(uuid.uuid4()),
            "question_text": "Which mountain range contains Mount Everest?",
            "question_image_url": None,
            "options": [
                {"id": str(uuid.uuid4()), "text": "Andes", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "Rocky Mountains", "image_url": None, "is_correct": False},
                {"id": str(uuid.uuid4()), "text": "Himalayas", "image_url": None, "is_correct": True},
                {"id": str(uuid.uuid4()), "text": "Alps", "image_url": None, "is_correct": False}
            ],
            "subject": "Geography",
            "difficulty": "easy",
            "points": 1
        }
    ]
    
    geography_quiz = {
        "id": str(uuid.uuid4()),
        "title": "World Geography Quiz",
        "description": "Test your knowledge of world geography including continents, rivers, and mountains.",
        "subject": "Geography",
        "duration_minutes": 10,
        "questions": geography_questions,
        "settings": {
            "randomize_questions": True,
            "randomize_options": True,
            "show_results": True,
            "show_correct_answers": False,
            "max_attempts": 2
        },
        "created_by": users[1]["id"],  # teacher1
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    # Clear existing quizzes and insert new ones
    await db.quizzes.delete_many({})
    await db.quizzes.insert_many([sample_quiz, geography_quiz])
    print("✓ Created sample quizzes")
    
    # Create sample subjects
    subjects = [
        {
            "id": str(uuid.uuid4()),
            "name": "Mathematics",
            "description": "Mathematical concepts and problem solving",
            "created_by": users[1]["id"],
            "created_at": datetime.utcnow()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Geography",
            "description": "World geography and earth sciences",
            "created_by": users[1]["id"],
            "created_at": datetime.utcnow()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Science",
            "description": "General science topics",
            "created_by": users[1]["id"],
            "created_at": datetime.utcnow()
        }
    ]
    
    await db.subjects.delete_many({})
    await db.subjects.insert_many(subjects)
    print("✓ Created sample subjects")
    
    # Create sample class categories
    categories = [
        {
            "id": str(uuid.uuid4()),
            "name": "Science",
            "description": "Science focused classes",
            "created_by": users[1]["id"],
            "created_at": datetime.utcnow()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Arts",
            "description": "Arts and humanities focused classes",
            "created_by": users[1]["id"],
            "created_at": datetime.utcnow()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Commerce",
            "description": "Commerce and business focused classes",
            "created_by": users[1]["id"],
            "created_at": datetime.utcnow()
        }
    ]
    
    await db.class_categories.delete_many({})
    await db.class_categories.insert_many(categories)
    print("✓ Created sample class categories")
    
    print("\nDatabase populated successfully!")
    print("\nLogin credentials:")
    print("Admin: admin / admin123")
    print("Teacher: teacher1 / teacher123")
    print("Student: student1 / student123")
    print("Student: student2 / student123")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(populate_database())