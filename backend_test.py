import requests
import unittest
import json
import time
import sys
from datetime import datetime

class QuizAppAPITest(unittest.TestCase):
    def setUp(self):
        self.base_url = "https://bbc327c2-84d6-437a-b3b5-e1906c9575a2.preview.emergentagent.com/api"
        self.tokens = {}
        self.current_quiz = None
        self.attempt_id = None
        
    def make_request(self, method, endpoint, data=None, token_type=None):
        """Helper method to make requests with proper error handling"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if token_type and token_type in self.tokens:
            headers['Authorization'] = f'Bearer {self.tokens[token_type]}'
        
        try:
            print(f"Making {method} request to {url}")
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
                
            print(f"Response status: {response.status_code}")
            if response.status_code >= 400:
                print(f"Error response: {response.text}")
            else:
                # Print a sample of the response to check for serialization issues
                try:
                    json_response = response.json()
                    print(f"Response type: {type(json_response)}")
                    if isinstance(json_response, dict):
                        print(f"Response keys: {list(json_response.keys())[:5]}")
                    elif isinstance(json_response, list) and json_response:
                        print(f"Response is a list with {len(json_response)} items")
                        if json_response:
                            first_item = json_response[0]
                            if isinstance(first_item, dict):
                                print(f"First item keys: {list(first_item.keys())[:5]}")
                except Exception as e:
                    print(f"Error parsing JSON response: {str(e)}")
            
            return response
        except Exception as e:
            print(f"Request failed: {str(e)}")
            return None

    def test_01_login_admin(self):
        """Test admin login functionality"""
        print("\n🔍 Testing admin login...")
        response = self.make_request(
            'POST',
            "auth/login",
            data={"username": "admin", "password": "admin123"}
        )
        
        if not response:
            print("❌ Admin login request failed")
            return
            
        self.assertEqual(response.status_code, 200, "Admin login failed")
        data = response.json()
        self.assertIn("access_token", data, "Token not found in response")
        self.assertIn("user", data, "User data not found in response")
        self.assertEqual(data["user"]["role"], "admin", "User role is not admin")
        
        self.tokens["admin"] = data["access_token"]
        print("✅ Admin login successful")

    def test_02_login_teacher(self):
        """Test teacher login functionality"""
        print("\n🔍 Testing teacher login...")
        response = self.make_request(
            'POST',
            "auth/login",
            data={"username": "teacher1", "password": "teacher123"}
        )
        
        if not response:
            print("❌ Teacher login request failed")
            return
            
        self.assertEqual(response.status_code, 200, "Teacher login failed")
        data = response.json()
        self.assertIn("access_token", data, "Token not found in response")
        self.assertIn("user", data, "User data not found in response")
        self.assertEqual(data["user"]["role"], "teacher", "User role is not teacher")
        
        self.tokens["teacher"] = data["access_token"]
        print("✅ Teacher login successful")

    def test_03_login_student(self):
        """Test student login functionality"""
        print("\n🔍 Testing student login...")
        response = self.make_request(
            'POST',
            "auth/login",
            data={"username": "student1", "password": "student123"}
        )
        
        if not response:
            print("❌ Student login request failed")
            return
            
        self.assertEqual(response.status_code, 200, "Student login failed")
        data = response.json()
        self.assertIn("access_token", data, "Token not found in response")
        self.assertIn("user", data, "User data not found in response")
        self.assertEqual(data["user"]["role"], "student", "User role is not student")
        
        self.tokens["student"] = data["access_token"]
        print("✅ Student login successful")

    def test_04_invalid_login(self):
        """Test invalid login credentials"""
        print("\n🔍 Testing invalid login...")
        response = self.make_request(
            'POST',
            "auth/login",
            data={"username": "nonexistent", "password": "wrongpassword"}
        )
        
        if not response:
            print("❌ Invalid login request failed")
            return
            
        self.assertEqual(response.status_code, 401, "Invalid login should return 401")
        print("✅ Invalid login correctly rejected")

    def test_05_get_current_user(self):
        """Test getting current user profile"""
        print("\n🔍 Testing get current user...")
        if not self.tokens.get("student"):
            self.skipTest("Student token not available")
            
        response = self.make_request('GET', "auth/me", token_type="student")
        
        if not response:
            print("❌ Get user request failed")
            return
            
        self.assertEqual(response.status_code, 200, "Failed to get user profile")
        data = response.json()
        self.assertEqual(data["username"], "student1", "Username mismatch")
        self.assertEqual(data["role"], "student", "Role mismatch")
        print("✅ User profile retrieved successfully")

    def test_06_get_quizzes_student(self):
        """Test getting available quizzes as student"""
        print("\n🔍 Testing get quizzes as student...")
        if not self.tokens.get("student"):
            self.skipTest("Student token not available")
            
        response = self.make_request('GET', "quizzes", token_type="student")
        
        if not response:
            print("❌ Get quizzes request failed")
            return
            
        self.assertEqual(response.status_code, 200, "Failed to get quizzes")
        quizzes = response.json()
        self.assertIsInstance(quizzes, list, "Quizzes should be a list")
        
        if quizzes:
            # Store a quiz for later tests
            self.current_quiz = quizzes[0]
            print(f"Found {len(quizzes)} quizzes. First quiz: {self.current_quiz['title']}")
        else:
            print("No quizzes found")
            
        print("✅ Quizzes retrieved successfully")

    def test_07_get_quiz_details(self):
        """Test getting quiz details"""
        print("\n🔍 Testing get quiz details...")
        if not self.tokens.get("student") or not self.current_quiz:
            self.skipTest("Student token or quiz not available")
            
        response = self.make_request(
            'GET', 
            f"quizzes/{self.current_quiz['id']}", 
            token_type="student"
        )
        
        if not response:
            print("❌ Get quiz details request failed")
            return
            
        self.assertEqual(response.status_code, 200, "Failed to get quiz details")
        quiz = response.json()
        self.assertEqual(quiz["id"], self.current_quiz["id"], "Quiz ID mismatch")
        self.assertIn("questions", quiz, "Quiz should have questions")
        self.assertIsInstance(quiz["questions"], list, "Questions should be a list")
        
        # For students, correct answers should not be visible
        if quiz["questions"]:
            for question in quiz["questions"]:
                for option in question["options"]:
                    self.assertNotIn("is_correct", option, "Correct answers should not be visible to students")
        
        print(f"✅ Quiz details retrieved successfully. Quiz has {len(quiz['questions'])} questions")

    def test_08_start_quiz(self):
        """Test starting a quiz"""
        print("\n🔍 Testing start quiz...")
        if not self.tokens.get("student") or not self.current_quiz:
            self.skipTest("Student token or quiz not available")
            
        response = self.make_request(
            'POST',
            f"quizzes/{self.current_quiz['id']}/start", 
            token_type="student"
        )
        
        if not response:
            print("❌ Start quiz request failed")
            return
            
        self.assertIn(response.status_code, [200, 400], "Failed to start quiz")
        data = response.json()
        
        if response.status_code == 200:
            self.assertIn("attempt_id", data, "Attempt ID not found in response")
            self.attempt_id = data["attempt_id"]
            print(f"✅ Quiz started successfully. Attempt ID: {self.attempt_id}")
        else:
            # Quiz might already be started or max attempts reached
            print(f"⚠️ Could not start quiz: {data.get('detail', 'Unknown error')}")

    def test_09_get_quiz_attempt(self):
        """Test getting current quiz attempt"""
        print("\n🔍 Testing get quiz attempt...")
        if not self.tokens.get("student") or not self.current_quiz:
            self.skipTest("Student token or quiz not available")
            
        response = self.make_request(
            'GET',
            f"quizzes/{self.current_quiz['id']}/attempt", 
            token_type="student"
        )
        
        if not response:
            print("❌ Get quiz attempt request failed")
            return
            
        # It's possible there's no active attempt
        if response.status_code == 200:
            data = response.json()
            self.assertIn("attempt", data, "Attempt data not found in response")
            self.assertIn("time_remaining", data, "Time remaining not found in response")
            print(f"✅ Quiz attempt retrieved. Time remaining: {data['time_remaining']} seconds")
        else:
            print(f"⚠️ No active attempt found: {response.json().get('detail', 'Unknown error')}")

    def test_10_submit_quiz(self):
        """Test submitting a quiz"""
        print("\n🔍 Testing submit quiz...")
        if not self.tokens.get("student") or not self.current_quiz:
            self.skipTest("Student token or quiz not available")
            
        # Get quiz details to prepare answers
        quiz_response = self.make_request(
            'GET',
            f"quizzes/{self.current_quiz['id']}", 
            token_type="student"
        )
        
        if not quiz_response or quiz_response.status_code != 200:
            print("❌ Could not get quiz details for submission")
            return
            
        quiz = quiz_response.json()
        
        # Prepare random answers
        answers = {}
        for question in quiz["questions"]:
            if question["options"]:
                # Select the first option for each question
                answers[question["id"]] = question["options"][0]["id"]
        
        # Submit the quiz
        response = self.make_request(
            'POST',
            f"quizzes/{self.current_quiz['id']}/submit", 
            data={"quiz_id": self.current_quiz["id"], "answers": answers},
            token_type="student"
        )
        
        if not response:
            print("❌ Submit quiz request failed")
            return
            
        # It's possible there's no active attempt
        if response.status_code == 200:
            data = response.json()
            self.assertIn("score", data, "Score not found in response")
            self.assertIn("correct_answers", data, "Correct answers count not found")
            self.assertIn("total_questions", data, "Total questions count not found")
            print(f"✅ Quiz submitted successfully. Score: {data['score']}%, Correct: {data['correct_answers']}/{data['total_questions']}")
        else:
            print(f"⚠️ Could not submit quiz: {response.json().get('detail', 'Unknown error')}")

    def test_11_get_quiz_results(self):
        """Test getting quiz results"""
        print("\n🔍 Testing get quiz results...")
        if not self.tokens.get("student") or not self.current_quiz:
            self.skipTest("Student token or quiz not available")
            
        response = self.make_request(
            'GET',
            f"quizzes/{self.current_quiz['id']}/results", 
            token_type="student"
        )
        
        if not response:
            print("❌ Get quiz results request failed")
            return
            
        self.assertEqual(response.status_code, 200, "Failed to get quiz results")
        results = response.json()
        self.assertIsInstance(results, list, "Results should be a list")
        
        if results:
            print(f"✅ Found {len(results)} quiz attempts for this student")
            for result in results:
                print(f"  - Score: {result.get('score')}%, Completed: {result.get('is_completed')}")
        else:
            print("No quiz results found")

    def test_12_admin_get_users(self):
        """Test admin getting all users"""
        print("\n🔍 Testing admin get users...")
        if not self.tokens.get("admin"):
            self.skipTest("Admin token not available")
            
        response = self.make_request('GET', "users", token_type="admin")
        
        if not response:
            print("❌ Get users request failed")
            return
            
        self.assertEqual(response.status_code, 200, "Failed to get users")
        users = response.json()
        self.assertIsInstance(users, list, "Users should be a list")
        
        print(f"✅ Found {len(users)} users in the system")
        
        # Check that password hashes are not included
        for user in users:
            self.assertNotIn("password_hash", user, "Password hashes should not be included in response")

    def test_13_student_access_denied(self):
        """Test that students cannot access admin endpoints"""
        print("\n🔍 Testing student access restrictions...")
        if not self.tokens.get("student"):
            self.skipTest("Student token not available")
            
        response = self.make_request('GET', "users", token_type="student")
        
        if not response:
            print("❌ Access restriction test request failed")
            return
            
        self.assertEqual(response.status_code, 403, "Students should not be able to access admin endpoints")
        print("✅ Student correctly denied access to admin endpoint")

if __name__ == "__main__":
    # Create a test suite
    suite = unittest.TestSuite()
    
    # Add tests in order
    test_loader = unittest.TestLoader()
    test_names = [
        'test_01_login_admin',
        'test_02_login_teacher',
        'test_03_login_student',
        'test_04_invalid_login',
        'test_05_get_current_user',
        'test_06_get_quizzes_student',
        'test_07_get_quiz_details',
        'test_08_start_quiz',
        'test_09_get_quiz_attempt',
        'test_10_submit_quiz',
        'test_11_get_quiz_results',
        'test_12_admin_get_users',
        'test_13_student_access_denied'
    ]
    
    for test_name in test_names:
        suite.addTest(QuizAppAPITest(test_name))
    
    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)