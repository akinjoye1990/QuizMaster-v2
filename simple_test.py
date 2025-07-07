import requests
import json

# Base URL for the API
base_url = "https://bbc327c2-84d6-437a-b3b5-e1906c9575a2.preview.emergentagent.com/api"

def test_login(username, password):
    """Test login functionality"""
    print(f"\n🔍 Testing login for {username}...")
    try:
        response = requests.post(
            f"{base_url}/auth/login",
            json={"username": username, "password": password}
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Login successful for {username}")
            print(f"User role: {data['user']['role']}")
            return data.get('access_token')
        else:
            print(f"❌ Login failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Request failed: {str(e)}")
        return None

def test_get_quizzes(token):
    """Test getting quizzes"""
    print("\n🔍 Testing get quizzes...")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{base_url}/quizzes", headers=headers)
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            quizzes = response.json()
            print(f"✅ Found {len(quizzes)} quizzes")
            if quizzes:
                print(f"First quiz: {quizzes[0]['title']}")
                return quizzes[0]
        else:
            print(f"❌ Failed to get quizzes: {response.text}")
        
        return None
    except Exception as e:
        print(f"❌ Request failed: {str(e)}")
        return None

def test_start_quiz(token, quiz_id):
    """Test starting a quiz"""
    print(f"\n🔍 Testing start quiz {quiz_id}...")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(f"{base_url}/quizzes/{quiz_id}/start", headers=headers)
        
        print(f"Response status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Quiz started successfully")
            return data.get('attempt_id')
        else:
            print(f"❌ Failed to start quiz: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Request failed: {str(e)}")
        return None

def main():
    # Test admin login
    admin_token = test_login("admin", "admin123")
    
    # Test teacher login
    teacher_token = test_login("teacher1", "teacher123")
    
    # Test student login
    student_token = test_login("student1", "student123")
    
    # Test invalid login
    invalid_token = test_login("nonexistent", "wrongpassword")
    
    if student_token:
        # Get quizzes
        quiz = test_get_quizzes(student_token)
        
        if quiz:
            # Start quiz
            attempt_id = test_start_quiz(student_token, quiz['id'])

if __name__ == "__main__":
    main()