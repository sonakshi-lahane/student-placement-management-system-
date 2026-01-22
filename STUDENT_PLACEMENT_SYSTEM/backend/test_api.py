import requests
import json

BASE_URL = 'http://localhost:5000/api'

def test_register_student():
    """Test student registration"""
    url = f"{BASE_URL}/register"
    data = {
        "email": "john.doe@example.com",
        "password": "password123",
        "user_type": "student",
        "name": "John Doe",
        "university": "MIT",
        "cgpa": 8.5,
        "skills": "Python, Java, React, SQL"
    }

    response = requests.post(url, json=data)
    print("Student Registration:", response.status_code)
    print(response.json())
    return response.json()

def test_register_company():
    """Test company registration"""
    url = f"{BASE_URL}/register"
    data = {
        "email": "techcorp@example.com",
        "password": "password123",
        "user_type": "company",
        "name": "TechCorp Inc",
        "company_name": "TechCorp Inc",
        "industry": "Technology",
        "location": "Bangalore"
    }

    response = requests.post(url, json=data)
    print("Company Registration:", response.status_code)
    print(response.json())
    return response.json()

def test_login(email, password):
    """Test login"""
    url = f"{BASE_URL}/login"
    data = {
        "email": email,
        "password": password
    }

    response = requests.post(url, json=data)
    print("Login:", response.status_code)
    print(response.json())
    return response.json()

def test_get_jobs():
    """Test getting all jobs"""
    url = f"{BASE_URL}/jobs"
    response = requests.get(url)
    print("Get Jobs:", response.status_code)
    print(response.json())
    return response.json()

if __name__ == "__main__":
    print("Testing Student Placement System API")
    print("=" * 50)

    # Test registration
    print("\n1. Testing Student Registration:")
    student_response = test_register_student()

    print("\n2. Testing Company Registration:")
    company_response = test_register_company()

    # Test login
    print("\n3. Testing Student Login:")
    test_login("john.doe@example.com", "password123")

    print("\n4. Testing Company Login:")
    test_login("techcorp@example.com", "password123")

    # Test getting jobs (should be empty initially)
    print("\n5. Testing Get Jobs:")
    test_get_jobs()

    print("\n" + "=" * 50)
    print("API Testing Complete!")
