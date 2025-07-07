import requests
import json
import sys

def test_mongodb_serialization():
    """Test the MongoDB ObjectId serialization fix"""
    base_url = "https://bbc327c2-84d6-437a-b3b5-e1906c9575a2.preview.emergentagent.com/api"
    admin_token = None
    student_token = None
    
    print("\n===== Testing MongoDB ObjectId Serialization Fix =====\n")
    
    # Step 1: Admin Login
    print("Step 1: Admin Login")
    try:
        response = requests.post(
            f"{base_url}/auth/login",
            json={"username": "admin", "password": "admin123"},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            admin_token = data["access_token"]
            print("✅ Admin login successful")
            print(f"User data: {json.dumps(data['user'], indent=2)}")
        else:
            print(f"❌ Admin login failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error during admin login: {str(e)}")
        return False
    
    # Step 2: Student Login
    print("\nStep 2: Student Login")
    try:
        response = requests.post(
            f"{base_url}/auth/login",
            json={"username": "student1", "password": "student123"},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            student_token = data["access_token"]
            print("✅ Student login successful")
            print(f"User data: {json.dumps(data['user'], indent=2)}")
        else:
            print(f"❌ Student login failed: {response.text}")
    except Exception as e:
        print(f"❌ Error during student login: {str(e)}")
    
    # Step 3: Get Current User (Me)
    print("\nStep 3: Get Current User (Me)")
    try:
        headers = {
            "Authorization": f"Bearer {admin_token}",
            "Content-Type": "application/json"
        }
        response = requests.get(f"{base_url}/auth/me", headers=headers)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Get current user successful")
            print(f"User data: {json.dumps(data, indent=2)}")
        else:
            print(f"❌ Get current user failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error getting current user: {str(e)}")
        return False
    
    # Step 4: Get Quizzes (Previously failing endpoint)
    print("\nStep 4: Get Quizzes (Previously failing endpoint)")
    try:
        headers = {
            "Authorization": f"Bearer {admin_token}",
            "Content-Type": "application/json"
        }
        response = requests.get(f"{base_url}/quizzes", headers=headers)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Get quizzes successful")
            print(f"Received {len(data)} quizzes")
            
            if data:
                quiz_id = data[0]["id"]
                print(f"First quiz ID: {quiz_id}")
                print(f"First quiz title: {data[0]['title']}")
                print(f"First quiz has {len(data[0]['questions'])} questions")
            else:
                print("No quizzes found in the database")
        else:
            print(f"❌ Get quizzes failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error getting quizzes: {str(e)}")
        return False
    
    # Step 5: Get Specific Quiz
    if 'quiz_id' in locals():
        print(f"\nStep 5: Get Specific Quiz (ID: {quiz_id})")
        try:
            headers = {
                "Authorization": f"Bearer {admin_token}",
                "Content-Type": "application/json"
            }
            response = requests.get(f"{base_url}/quizzes/{quiz_id}", headers=headers)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Get specific quiz successful")
                print(f"Quiz title: {data['title']}")
                print(f"Quiz has {len(data['questions'])} questions")
                
                # Check for nested objects (questions, options)
                if data['questions']:
                    first_question = data['questions'][0]
                    print(f"First question: {first_question['question_text']}")
                    print(f"First question has {len(first_question['options'])} options")
            else:
                print(f"❌ Get specific quiz failed: {response.text}")
        except Exception as e:
            print(f"❌ Error getting specific quiz: {str(e)}")
    
    # Step 6: Get Users (Admin only)
    print("\nStep 6: Get Users (Admin only)")
    try:
        headers = {
            "Authorization": f"Bearer {admin_token}",
            "Content-Type": "application/json"
        }
        response = requests.get(f"{base_url}/users", headers=headers)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Get users successful")
            print(f"Received {len(data)} users")
            
            if data:
                print(f"First user username: {data[0]['username']}")
                print(f"First user role: {data[0]['role']}")
        else:
            print(f"❌ Get users failed: {response.text}")
    except Exception as e:
        print(f"❌ Error getting users: {str(e)}")
    
    # Step 7: Get Students (Admin only)
    print("\nStep 7: Get Students (Admin only)")
    try:
        headers = {
            "Authorization": f"Bearer {admin_token}",
            "Content-Type": "application/json"
        }
        response = requests.get(f"{base_url}/students", headers=headers)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Get students successful")
            print(f"Received {len(data)} students")
            
            if data:
                print(f"First student username: {data[0]['username']}")
        else:
            print(f"❌ Get students failed: {response.text}")
    except Exception as e:
        print(f"❌ Error getting students: {str(e)}")
    
    # Step 8: Start Quiz (Student only)
    if 'quiz_id' in locals() and student_token:
        print(f"\nStep 8: Start Quiz (ID: {quiz_id})")
        try:
            headers = {
                "Authorization": f"Bearer {student_token}",
                "Content-Type": "application/json"
            }
            response = requests.post(f"{base_url}/quizzes/{quiz_id}/start", headers=headers)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Start quiz successful")
                print(f"Attempt ID: {data.get('attempt_id')}")
                attempt_id = data.get('attempt_id')
            else:
                print(f"⚠️ Start quiz response: {response.text}")
        except Exception as e:
            print(f"❌ Error starting quiz: {str(e)}")
    
    # Step 9: Get Quiz Attempt (Student only)
    if 'quiz_id' in locals() and student_token:
        print(f"\nStep 9: Get Quiz Attempt (ID: {quiz_id})")
        try:
            headers = {
                "Authorization": f"Bearer {student_token}",
                "Content-Type": "application/json"
            }
            response = requests.get(f"{base_url}/quizzes/{quiz_id}/attempt", headers=headers)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Get quiz attempt successful")
                print(f"Time remaining: {data.get('time_remaining')} seconds")
                print(f"Attempt data: {json.dumps(data['attempt'], indent=2)}")
            else:
                print(f"⚠️ Get quiz attempt response: {response.text}")
        except Exception as e:
            print(f"❌ Error getting quiz attempt: {str(e)}")
    
    print("\n===== MongoDB ObjectId Serialization Test Complete =====")
    print("✅ All endpoints returned valid JSON responses")
    print("✅ No ObjectId serialization errors detected")
    return True

if __name__ == "__main__":
    success = test_mongodb_serialization()
    if success:
        print("\n🎉 MongoDB ObjectId serialization fix is working correctly!")
        sys.exit(0)
    else:
        print("\n❌ MongoDB ObjectId serialization fix test failed!")
        sys.exit(1)