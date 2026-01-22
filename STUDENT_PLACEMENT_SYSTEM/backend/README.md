# Student Placement System Backend

A Flask-based REST API for the Student Placement System that handles user authentication, job postings, applications, and interview scheduling.

## Features

- User registration and authentication (Students and Companies)
- Job posting and management
- Application tracking system
- Interview scheduling
- JWT-based authentication
- SQLite database with SQLAlchemy ORM

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   - Create a `.env` file in the backend directory
   - Update the values with your own secrets

4. Run the application:
   ```bash
   python app.py
   ```

The API will be available at `http://localhost:5000`

## API Endpoints

### Authentication

#### Register User
- **POST** `/api/register`
- **Body:**
  ```json
  {
    "email": "user@example.com",
    "password": "password123",
    "user_type": "student", // or "company"
    "name": "John Doe",
    "university": "MIT", // for students
    "cgpa": 8.5, // for students
    "skills": "Python, Java, React", // for students
    "company_name": "Tech Corp", // for companies
    "industry": "Technology", // for companies
    "location": "Bangalore" // for companies
  }
  ```

#### Login
- **POST** `/api/login`
- **Body:**
  ```json
  {
    "email": "user@example.com",
    "password": "password123"
  }
  ```

#### Get Profile
- **GET** `/api/profile`
- **Headers:** `Authorization: Bearer <access_token>`

#### Update Profile
- **PUT** `/api/profile`
- **Headers:** `Authorization: Bearer <access_token>`
- **Body:** Profile fields to update

### Jobs

#### Get All Jobs
- **GET** `/api/jobs`

#### Create Job (Companies only)
- **POST** `/api/jobs`
- **Headers:** `Authorization: Bearer <access_token>`
- **Body:**
  ```json
  {
    "title": "Software Engineer",
    "description": "Job description...",
    "location": "Bangalore",
    "job_type": "full-time",
    "salary_range": "8-12 LPA",
    "requirements": "Requirements..."
  }
  ```

#### Get Job Details
- **GET** `/api/jobs/<job_id>`

#### Apply for Job (Students only)
- **POST** `/api/jobs/<job_id>/apply`
- **Headers:** `Authorization: Bearer <access_token>`

### Applications

#### Get Applications
- **GET** `/api/applications`
- **Headers:** `Authorization: Bearer <access_token>`
- Returns applications for the authenticated user (student's applications or company's job applications)

#### Update Application Status (Companies only)
- **PUT** `/api/applications/<application_id>`
- **Headers:** `Authorization: Bearer <access_token>`
- **Body:**
  ```json
  {
    "status": "interview" // pending, reviewing, interview, selected, rejected
  }
  ```

### Interviews

#### Schedule Interview (Companies only)
- **POST** `/api/interviews`
- **Headers:** `Authorization: Bearer <access_token>`
- **Body:**
  ```json
  {
    "application_id": 1,
    "scheduled_date": "2024-01-25T14:00:00",
    "interview_type": "online",
    "interviewer_name": "Jane Smith",
    "notes": "Interview notes..."
  }
  ```

#### Get Interviews
- **GET** `/api/interviews`
- **Headers:** `Authorization: Bearer <access_token>`
- Returns interviews for the authenticated user

## Database Models

### User
- Students and Companies
- Authentication credentials
- Profile information

### Job
- Job postings by companies
- Application tracking
- Status management

### Application
- Student applications to jobs
- Status tracking
- Application history

### Interview
- Scheduled interviews
- Interview details
- Status tracking

## Security Features

- Password hashing with bcrypt
- JWT token-based authentication
- CORS enabled for frontend integration
- User type-based access control
- Input validation

## Development

### Running in Development Mode
```bash
python app.py
```

### Database Setup

The application supports multiple database types with automatic configuration. The system will use SQLite for development if MySQL is not configured.

#### Quick Setup (Recommended)

1. **Install Dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Run Database Setup:**
   ```bash
   python database_setup.py
   ```
   This will:
   - Test database connectivity
   - Create all necessary tables
   - Optionally seed sample data

3. **Alternative: Manual Setup**
   ```bash
   python run.py
   ```
   This will guide you through the setup process interactively.

#### MySQL Setup (Production)

1. **Install MySQL Server:**
   ```bash
   # Ubuntu/Debian
   sudo apt update
   sudo apt install mysql-server

   # macOS
   brew install mysql

   # Windows - Download from https://dev.mysql.com/downloads/mysql/
   ```

2. **Create Database and User:**
   ```sql
   CREATE DATABASE student_placement;
   CREATE USER 'placement_user'@'localhost' IDENTIFIED BY 'your_secure_password';
   GRANT ALL PRIVILEGES ON student_placement.* TO 'placement_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

3. **Set Environment Variables:**
   Create a `.env` file in the backend directory:
   ```env
   DB_USER=placement_user
   DB_PASSWORD=your_secure_password
   DB_HOST=localhost
   DB_NAME=student_placement
   SECRET_KEY=your-secret-key-change-in-production
   JWT_SECRET_KEY=jwt-secret-key-change-in-production
   ```

#### SQLite Setup (Development)

The system automatically uses SQLite if MySQL is not configured. No additional setup required.

#### Database Migration

The system uses Flask-Migrate for database version control:

```bash
# Create initial migration
python -m flask db migrate -m "Initial migration"

# Apply migrations
python -m flask db upgrade

# Create new migration after model changes
python -m flask db migrate -m "Description of changes"

# Rollback migration
python -m flask db downgrade
```

#### Database Utilities

The system includes several utility functions:

- **Health Check:** `python -c "from db_utils import health_check; print(health_check())"`
- **Statistics:** `python -c "from db_utils import get_database_stats; print(get_database_stats())"`
- **Backup:** `python -c "from db_utils import backup_database; print(backup_database())"`
- **Cleanup:** `python -c "from db_utils import cleanup_old_data; print(cleanup_old_data(30))"`

### Testing
```bash
python -m pytest
```

## Production Deployment

1. Set production environment variables
2. Use a production WSGI server (gunicorn)
3. Set up a production database
4. Configure CORS for your frontend domain
5. Set up SSL/TLS

## API Response Format

All API responses follow this format:
```json
{
  "message": "Success message",
  "data": { ... }
}
```

Error responses:
```json
{
  "message": "Error message"
}
```

## License

This project is licensed under the MIT License.
