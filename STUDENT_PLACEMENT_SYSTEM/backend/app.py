import os
import json
from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from datetime import datetime, timedelta
import werkzeug

app = Flask(__name__)

# Basic Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)

# Initialize extensions
CORS(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# Data directory
DATA_DIR = 'data'
os.makedirs(DATA_DIR, exist_ok=True)

# JSON file paths
USERS_FILE = os.path.join(DATA_DIR, 'users.json')
JOBS_FILE = os.path.join(DATA_DIR, 'jobs.json')
APPLICATIONS_FILE = os.path.join(DATA_DIR, 'applications.json')
INTERVIEWS_FILE = os.path.join(DATA_DIR, 'interviews.json')
NOTIFICATIONS_FILE = os.path.join(DATA_DIR, 'notifications.json')
ANNOUNCEMENTS_FILE = os.path.join(DATA_DIR, 'announcements.json')

# Helper functions for JSON storage
def load_data(file_path):
    if not os.path.exists(file_path):
        return []
    with open(file_path, 'r') as f:
        return json.load(f)

def save_data(file_path, data):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4, default=str)

def get_next_id(data):
    if not data:
        return 1
    return max(item['id'] for item in data) + 1

# User functions
def get_user_by_id(user_id):
    users = load_data(USERS_FILE)
    return next((u for u in users if u['id'] == user_id), None)

def get_user_by_email(email):
    users = load_data(USERS_FILE)
    return next((u for u in users if u['email'] == email), None)

def save_user(user):
    users = load_data(USERS_FILE)
    existing = next((u for u in users if u['id'] == user['id']), None)
    if existing:
        users.remove(existing)
    users.append(user)
    save_data(USERS_FILE, users)

# Job functions
def get_job_by_id(job_id):
    jobs = load_data(JOBS_FILE)
    return next((j for j in jobs if j['id'] == job_id), None)

def save_job(job):
    jobs = load_data(JOBS_FILE)
    existing = next((j for j in jobs if j['id'] == job['id']), None)
    if existing:
        jobs.remove(existing)
    jobs.append(job)
    save_data(JOBS_FILE, jobs)

# Application functions
def get_application_by_id(app_id):
    applications = load_data(APPLICATIONS_FILE)
    return next((a for a in applications if a['id'] == app_id), None)

def save_application(application):
    applications = load_data(APPLICATIONS_FILE)
    existing = next((a for a in applications if a['id'] == application['id']), None)
    if existing:
        applications.remove(existing)
    applications.append(application)
    save_data(APPLICATIONS_FILE, applications)

# Interview functions
def save_interview(interview):
    interviews = load_data(INTERVIEWS_FILE)
    existing = next((i for i in interviews if i['id'] == interview['id']), None)
    if existing:
        interviews.remove(existing)
    interviews.append(interview)
    save_data(INTERVIEWS_FILE, interviews)

# Notification functions
def save_notification(notification):
    notifications = load_data(NOTIFICATIONS_FILE)
    existing = next((n for n in notifications if n['id'] == notification['id']), None)
    if existing:
        notifications.remove(existing)
    notifications.append(notification)
    save_data(NOTIFICATIONS_FILE, notifications)

# Announcement functions
def load_announcements():
    return load_data(ANNOUNCEMENTS_FILE)

def save_announcements(data):
    save_data(ANNOUNCEMENTS_FILE, data)

def get_announcement_by_id(ann_id):
    announcements = load_announcements()
    return next((a for a in announcements if a['id'] == ann_id), None)

def save_announcement(announcement):
    announcements = load_announcements()
    existing = next((a for a in announcements if a['id'] == announcement['id']), None)
    if existing:
        announcements.remove(existing)
    announcements.append(announcement)
    save_announcements(announcements)

# Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data or not all(k in data for k in ['email', 'password', 'user_type', 'name']):
        return jsonify({'message': 'Missing required fields'}), 400

    if data['user_type'] not in ['student', 'company', 'admin']:
        return jsonify({'message': 'Invalid user type'}), 400

    if get_user_by_email(data['email']):
        return jsonify({'message': 'Email already exists'}), 400

    hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')

    user = {
        'id': get_next_id(load_data(USERS_FILE)),
        'email': data['email'],
        'password': hashed_password,
        'user_type': data['user_type'],
        'name': data['name'],
        'university': data.get('university'),
        'cgpa': data.get('cgpa'),
        'skills': data.get('skills'),
        'company_name': data.get('company_name'),
        'industry': data.get('industry'),
        'location': data.get('location'),
        'resume_filename': None,
        'created_at': datetime.utcnow().isoformat()
    }

    save_user(user)

    return jsonify({'message': 'User registered successfully', 'user': user}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or not all(k in data for k in ['email', 'password']):
        return jsonify({'message': 'Missing credentials'}), 400

    user = get_user_by_email(data['email'])

    if not user or not bcrypt.check_password_hash(user['password'], data['password']):
        return jsonify({'message': 'Invalid credentials'}), 401

    access_token = create_access_token(identity=user['id'])
    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'user': user
    }), 200

@app.route('/api/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
    return jsonify(user), 200

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads', 'resumes')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB max file size

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/profile/resume', methods=['POST'])
@jwt_required()
def upload_resume():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)

    if not user or user['user_type'] != 'student':
        return jsonify({'message': 'Only students can upload resumes'}), 403

    if 'resume' not in request.files:
        return jsonify({'message': 'No file part'}), 400

    file = request.files['resume']

    if file.filename == '':
        return jsonify({'message': 'No selected file'}), 400

    if file and allowed_file(file.filename):
        filename = werkzeug.utils.secure_filename(file.filename)
        # To avoid filename collisions, prepend user id and timestamp
        filename = f"user_{user_id}_{int(datetime.utcnow().timestamp())}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        # Update user resume filename in JSON
        user['resume_filename'] = filename
        save_user(user)

        return jsonify({'message': 'Resume uploaded successfully', 'resume_filename': filename}), 201
    else:
        return jsonify({'message': 'Invalid file type. Allowed types: pdf, doc, docx'}), 400

@app.route('/uploads/resumes/<filename>', methods=['GET'])
def uploaded_resume(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    data = request.get_json()

    if 'name' in data:
        user['name'] = data['name']
    if 'email' in data:
        user['email'] = data['email']

    # Update user-specific fields
    if user['user_type'] == 'student':
        if 'university' in data:
            user['university'] = data['university']
        if 'cgpa' in data:
            user['cgpa'] = data['cgpa']
        if 'skills' in data:
            user['skills'] = data['skills']
    else:
        if 'company_name' in data:
            user['company_name'] = data['company_name']
        if 'industry' in data:
            user['industry'] = data['industry']
        if 'location' in data:
            user['location'] = data['location']

    save_user(user)
    return jsonify({'message': 'Profile updated successfully', 'user': user}), 200

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    jobs = load_data(JOBS_FILE)

    # Filter only active jobs
    jobs = [j for j in jobs if j.get('status') == 'active']

    # Get query parameters
    location = request.args.get('location')
    job_type = request.args.get('job_type')
    title = request.args.get('title')
    salary_range = request.args.get('salary_range')
    college = request.args.get('college')

    if location:
        jobs = [j for j in jobs if location.lower() in j['location'].lower()]
    if job_type:
        jobs = [j for j in jobs if j['job_type'] == job_type]
    if title:
        jobs = [j for j in jobs if title.lower() in j['title'].lower()]
    if salary_range:
        jobs = [j for j in jobs if salary_range.lower() in j['salary_range'].lower()]
    if college:
        jobs = [j for j in jobs if college.lower() in [c.lower() for c in j.get('eligible_colleges', [])]]

    # Add company info
    users = load_data(USERS_FILE)
    for job in jobs:
        company = next((u for u in users if u['id'] == job['company_id']), None)
        job['company'] = company if company else {}

    return jsonify(jobs), 200

@app.route('/api/jobs', methods=['POST'])
@jwt_required()
def create_job():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)

    if not user or user['user_type'] != 'company':
        return jsonify({'message': 'Only companies can post jobs'}), 403

    data = request.get_json()

    if not data or not all(k in data for k in ['title', 'description', 'location', 'job_type']):
        return jsonify({'message': 'Missing required fields'}), 400

    job = {
        'id': get_next_id(load_data(JOBS_FILE)),
        'title': data['title'],
        'description': data['description'],
        'company_id': user_id,
        'location': data['location'],
        'job_type': data['job_type'],
        'salary_range': data.get('salary_range'),
        'requirements': data.get('requirements'),
        'eligible_colleges': data.get('eligible_colleges', []),
        'status': 'active',
        'created_at': datetime.utcnow().isoformat(),
        'updated_at': datetime.utcnow().isoformat()
    }

    save_job(job)

    return jsonify({'message': 'Job posted successfully', 'job': job}), 201

@app.route('/api/jobs/<int:job_id>', methods=['GET'])
def get_job(job_id):
    job = get_job_by_id(job_id)
    if not job:
        return jsonify({'message': 'Job not found'}), 404

    # Add company info
    users = load_data(USERS_FILE)
    company = next((u for u in users if u['id'] == job['company_id']), None)
    job['company'] = company if company else {}

    return jsonify(job), 200

@app.route('/api/jobs/<int:job_id>/apply', methods=['POST'])
@jwt_required()
def apply_job(job_id):
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)

    if not user or user['user_type'] != 'student':
        return jsonify({'message': 'Only students can apply for jobs'}), 403

    job = get_job_by_id(job_id)

    if not job or job['status'] != 'active':
        return jsonify({'message': 'Job is not accepting applications'}), 400

    # Check if already applied
    applications = load_data(APPLICATIONS_FILE)
    if any(a['job_id'] == job_id and a['student_id'] == user_id for a in applications):
        return jsonify({'message': 'Already applied for this job'}), 400

    application = {
        'id': get_next_id(applications),
        'job_id': job_id,
        'student_id': user_id,
        'status': 'pending',
        'applied_at': datetime.utcnow().isoformat(),
        'updated_at': datetime.utcnow().isoformat()
    }

    applications.append(application)
    save_data(APPLICATIONS_FILE, applications)

    return jsonify({'message': 'Application submitted successfully', 'application': application}), 201

@app.route('/api/applications', methods=['GET'])
@jwt_required()
def get_applications():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    applications = load_data(APPLICATIONS_FILE)
    jobs = load_data(JOBS_FILE)
    users = load_data(USERS_FILE)

    if user['user_type'] == 'student':
        applications = [a for a in applications if a['student_id'] == user_id]
    else:
        # Get applications for jobs posted by this company
        user_jobs = [j['id'] for j in jobs if j['company_id'] == user_id]
        applications = [a for a in applications if a['job_id'] in user_jobs]

    # Add job and student info
    for app in applications:
        job = next((j for j in jobs if j['id'] == app['job_id']), None)
        student = next((u for u in users if u['id'] == app['student_id']), None)
        app['job'] = job if job else {}
        app['student'] = student if student else {}

    return jsonify(applications), 200

@app.route('/api/applications/<int:app_id>', methods=['PUT'])
@jwt_required()
def update_application(app_id):
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    application = get_application_by_id(app_id)
    if not application:
        return jsonify({'message': 'Application not found'}), 404

    # Check if user owns this application or posted the job
    jobs = load_data(JOBS_FILE)
    job = next((j for j in jobs if j['id'] == application['job_id']), None)
    if user['user_type'] == 'student' and application['student_id'] != user_id:
        return jsonify({'message': 'Access denied'}), 403

    if user['user_type'] == 'company' and (not job or job['company_id'] != user_id):
        return jsonify({'message': 'Access denied'}), 403

    data = request.get_json()

    if 'status' in data:
        application['status'] = data['status']
        application['updated_at'] = datetime.utcnow().isoformat()

    save_application(application)

    return jsonify({'message': 'Application updated successfully', 'application': application}), 200

@app.route('/api/interviews', methods=['POST'])
@jwt_required()
def schedule_interview():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    data = request.get_json()

    if not data or not all(k in data for k in ['application_id', 'scheduled_date', 'interview_type']):
        return jsonify({'message': 'Missing required fields'}), 400

    application = get_application_by_id(data['application_id'])
    if not application:
        return jsonify({'message': 'Application not found'}), 404

    # Check if user posted the job
    jobs = load_data(JOBS_FILE)
    job = next((j for j in jobs if j['id'] == application['job_id']), None)
    if not job or job['company_id'] != user_id:
        return jsonify({'message': 'Access denied'}), 403

    interview = {
        'id': get_next_id(load_data(INTERVIEWS_FILE)),
        'application_id': data['application_id'],
        'scheduled_date': data['scheduled_date'],
        'interview_type': data['interview_type'],
        'interviewer_name': data.get('interviewer_name'),
        'notes': data.get('notes'),
        'round': data.get('round', 1),
        'status': 'scheduled',
        'created_at': datetime.utcnow().isoformat()
    }

    save_interview(interview)

    return jsonify({'message': 'Interview scheduled successfully', 'interview': interview}), 201

@app.route('/api/interviews', methods=['GET'])
@jwt_required()
def get_interviews():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    interviews = load_data(INTERVIEWS_FILE)
    applications = load_data(APPLICATIONS_FILE)
    jobs = load_data(JOBS_FILE)

    if user['user_type'] == 'student':
        user_applications = [a['id'] for a in applications if a['student_id'] == user_id]
        interviews = [i for i in interviews if i['application_id'] in user_applications]
    else:
        user_jobs = [j['id'] for j in jobs if j['company_id'] == user_id]
        user_applications = [a['id'] for a in applications if a['job_id'] in user_jobs]
        interviews = [i for i in interviews if i['application_id'] in user_applications]

    # Add application info
    for interview in interviews:
        app = next((a for a in applications if a['id'] == interview['application_id']), None)
        interview['application'] = app if app else {}

    return jsonify(interviews), 200

@app.route('/api/notifications', methods=['GET'])
@jwt_required()
def get_notifications():
    user_id = get_jwt_identity()
    notifications = load_data(NOTIFICATIONS_FILE)
    notifications = [n for n in notifications if n['user_id'] == user_id]
    notifications.sort(key=lambda x: x['created_at'], reverse=True)
    return jsonify(notifications), 200

@app.route('/api/notifications/<int:notification_id>/read', methods=['PUT'])
@jwt_required()
def mark_notification_read(notification_id):
    user_id = get_jwt_identity()
    notifications = load_data(NOTIFICATIONS_FILE)
    notification = next((n for n in notifications if n['id'] == notification_id and n['user_id'] == user_id), None)
    if not notification:
        return jsonify({'message': 'Notification not found'}), 404
    notification['is_read'] = True
    save_data(NOTIFICATIONS_FILE, notifications)
    return jsonify({'message': 'Notification marked as read'}), 200

@app.route('/api/admin/users', methods=['GET'])
@jwt_required()
def get_all_users():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user or user['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403
    users = load_data(USERS_FILE)
    return jsonify(users), 200

@app.route('/api/admin/jobs', methods=['GET'])
@jwt_required()
def get_all_jobs():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user or user['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403
    jobs = load_data(JOBS_FILE)
    # Add company info
    users = load_data(USERS_FILE)
    for job in jobs:
        company = next((u for u in users if u['id'] == job['company_id']), None)
        job['company'] = company if company else {}
    return jsonify(jobs), 200

@app.route('/api/admin/jobs/<int:job_id>', methods=['PUT'])
@jwt_required()
def update_job(job_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    job = get_job_by_id(job_id)
    if not job:
        return jsonify({'message': 'Job not found'}), 404

    data = request.get_json()

    if 'title' in data:
        job['title'] = data['title']
    if 'description' in data:
        job['description'] = data['description']
    if 'location' in data:
        job['location'] = data['location']
    if 'job_type' in data:
        job['job_type'] = data['job_type']
    if 'salary_range' in data:
        job['salary_range'] = data['salary_range']
    if 'requirements' in data:
        job['requirements'] = data['requirements']
    if 'eligible_colleges' in data:
        job['eligible_colleges'] = data['eligible_colleges']
    if 'status' in data:
        job['status'] = data['status']

    job['updated_at'] = datetime.utcnow().isoformat()

    save_job(job)
    return jsonify({'message': 'Job updated successfully', 'job': job}), 200

@app.route('/api/admin/jobs/<int:job_id>', methods=['DELETE'])
@jwt_required()
def delete_job(job_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    job = get_job_by_id(job_id)
    if not job:
        return jsonify({'message': 'Job not found'}), 404

    jobs = load_data(JOBS_FILE)
    jobs = [j for j in jobs if j['id'] != job_id]
    save_data(JOBS_FILE, jobs)

    return jsonify({'message': 'Job deleted successfully'}), 200

@app.route('/api/admin/applications', methods=['GET'])
@jwt_required()
def get_all_applications():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user or user['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403
    applications = load_data(APPLICATIONS_FILE)
    jobs = load_data(JOBS_FILE)
    users = load_data(USERS_FILE)
    # Add job and student info
    for app in applications:
        job = next((j for j in jobs if j['id'] == app['job_id']), None)
        student = next((u for u in users if u['id'] == app['student_id']), None)
        app['job'] = job if job else {}
        app['student'] = student if student else {}
    return jsonify(applications), 200

@app.route('/api/admin/applications/<int:app_id>', methods=['PUT'])
@jwt_required()
def update_application_admin(app_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    application = get_application_by_id(app_id)
    if not application:
        return jsonify({'message': 'Application not found'}), 404

    data = request.get_json()

    if 'status' in data:
        application['status'] = data['status']
        application['updated_at'] = datetime.utcnow().isoformat()

    save_application(application)
    return jsonify({'message': 'Application updated successfully', 'application': application}), 200

@app.route('/api/admin/applications/<int:app_id>', methods=['DELETE'])
@jwt_required()
def delete_application_admin(app_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    application = get_application_by_id(app_id)
    if not application:
        return jsonify({'message': 'Application not found'}), 404

    applications = load_data(APPLICATIONS_FILE)
    applications = [a for a in applications if a['id'] != app_id]
    save_data(APPLICATIONS_FILE, applications)

    return jsonify({'message': 'Application deleted successfully'}), 200

@app.route('/api/admin/interviews', methods=['GET'])
@jwt_required()
def get_all_interviews():
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    if not user or user['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403
    interviews = load_data(INTERVIEWS_FILE)
    applications = load_data(APPLICATIONS_FILE)
    # Add application info
    for interview in interviews:
        app = next((a for a in applications if a['id'] == interview['application_id']), None)
        interview['application'] = app if app else {}
    return jsonify(interviews), 200

@app.route('/api/admin/interviews/<int:interview_id>', methods=['PUT'])
@jwt_required()
def update_interview_admin(interview_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    interviews = load_data(INTERVIEWS_FILE)
    interview = next((i for i in interviews if i['id'] == interview_id), None)
    if not interview:
        return jsonify({'message': 'Interview not found'}), 404

    data = request.get_json()

    if 'scheduled_date' in data:
        interview['scheduled_date'] = data['scheduled_date']
    if 'interview_type' in data:
        interview['interview_type'] = data['interview_type']
    if 'interviewer_name' in data:
        interview['interviewer_name'] = data['interviewer_name']
    if 'notes' in data:
        interview['notes'] = data['notes']
    if 'round' in data:
        interview['round'] = data['round']
    if 'status' in data:
        interview['status'] = data['status']

    save_data(INTERVIEWS_FILE, interviews)
    return jsonify({'message': 'Interview updated successfully', 'interview': interview}), 200

@app.route('/api/admin/interviews/<int:interview_id>', methods=['DELETE'])
@jwt_required()
def delete_interview_admin(interview_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    interviews = load_data(INTERVIEWS_FILE)
    interview = next((i for i in interviews if i['id'] == interview_id), None)
    if not interview:
        return jsonify({'message': 'Interview not found'}), 404

    interviews.remove(interview)
    save_data(INTERVIEWS_FILE, interviews)

    return jsonify({'message': 'Interview deleted successfully'}), 200

@app.route('/api/admin/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    data = request.get_json()

    # Update common fields
    if 'name' in data:
        user['name'] = data['name']
    if 'email' in data:
        user['email'] = data['email']

    # Update user-specific fields
    if user['user_type'] == 'student':
        if 'university' in data:
            user['university'] = data['university']
        if 'cgpa' in data:
            user['cgpa'] = data['cgpa']
        if 'skills' in data:
            user['skills'] = data['skills']
    elif user['user_type'] == 'company':
        if 'company_name' in data:
            user['company_name'] = data['company_name']
        if 'industry' in data:
            user['industry'] = data['industry']
        if 'location' in data:
            user['location'] = data['location']

    save_user(user)
    return jsonify({'message': 'User updated successfully', 'user': user}), 200

@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    user = get_user_by_id(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    users = load_data(USERS_FILE)
    users = [u for u in users if u['id'] != user_id]
    save_data(USERS_FILE, users)

    # Optionally, remove related data (jobs, applications, etc.)
    # For simplicity, just delete user; related data may become orphaned

    return jsonify({'message': 'User deleted successfully'}), 200

@app.route('/api/admin/announcements', methods=['GET'])
@jwt_required()
def get_announcements():
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403
    announcements = load_announcements()
    return jsonify(announcements), 200

@app.route('/api/admin/announcements', methods=['POST'])
@jwt_required()
def create_announcement():
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    data = request.get_json()

    if not data or not all(k in data for k in ['title', 'content']):
        return jsonify({'message': 'Missing required fields'}), 400

    announcement = {
        'id': get_next_id(load_announcements()),
        'title': data['title'],
        'content': data['content'],
        'target_audience': data.get('target_audience', 'all'),
        'created_at': datetime.utcnow().isoformat(),
        'updated_at': datetime.utcnow().isoformat()
    }

    save_announcement(announcement)
    return jsonify({'message': 'Announcement created successfully', 'announcement': announcement}), 201

@app.route('/api/admin/announcements/<int:ann_id>', methods=['PUT'])
@jwt_required()
def update_announcement(ann_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    announcement = get_announcement_by_id(ann_id)
    if not announcement:
        return jsonify({'message': 'Announcement not found'}), 404

    data = request.get_json()

    if 'title' in data:
        announcement['title'] = data['title']
    if 'content' in data:
        announcement['content'] = data['content']
    if 'target_audience' in data:
        announcement['target_audience'] = data['target_audience']

    announcement['updated_at'] = datetime.utcnow().isoformat()

    save_announcement(announcement)
    return jsonify({'message': 'Announcement updated successfully', 'announcement': announcement}), 200

@app.route('/api/admin/announcements/<int:ann_id>', methods=['DELETE'])
@jwt_required()
def delete_announcement(ann_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    announcements = load_announcements()
    announcement = next((a for a in announcements if a['id'] == ann_id), None)
    if not announcement:
        return jsonify({'message': 'Announcement not found'}), 404

    announcements.remove(announcement)
    save_announcements(announcements)
    return jsonify({'message': 'Announcement deleted successfully'}), 200

@app.route('/api/admin/eligibility/<int:job_id>/<int:student_id>', methods=['GET'])
@jwt_required()
def check_eligibility(job_id, student_id):
    admin_id = get_jwt_identity()
    admin = get_user_by_id(admin_id)
    if not admin or admin['user_type'] != 'admin':
        return jsonify({'message': 'Access denied'}), 403

    job = get_job_by_id(job_id)
    if not job:
        return jsonify({'message': 'Job not found'}), 404

    student = get_user_by_id(student_id)
    if not student or student['user_type'] != 'student':
        return jsonify({'message': 'Student not found'}), 404

    eligible = True
    reasons = []

    # Check CGPA
    required_cgpa = job.get('requirements', {}).get('min_cgpa')
    if required_cgpa and student.get('cgpa'):
        if student['cgpa'] < required_cgpa:
            eligible = False
            reasons.append(f"CGPA {student['cgpa']} < required {required_cgpa}")

    # Check skills
    required_skills = job.get('requirements', {}).get('skills', [])
    student_skills = student.get('skills', [])
    if required_skills:
        missing_skills = [s for s in required_skills if s not in student_skills]
        if missing_skills:
            eligible = False
            reasons.append(f"Missing skills: {', '.join(missing_skills)}")

    # Check college
    eligible_colleges = job.get('eligible_colleges', [])
    if eligible_colleges and student.get('university') not in eligible_colleges:
        eligible = False
        reasons.append(f"University {student['university']} not in eligible colleges")

    return jsonify({
        'eligible': eligible,
        'reasons': reasons,
        'job': job,
        'student': student
    }), 200

@app.route('/api/announcements', methods=['GET'])
def get_public_announcements():
    announcements = load_announcements()
    user_type = request.args.get('user_type')  # Optional filter

    if user_type:
        announcements = [a for a in announcements if a.get('target_audience', 'all') in ['all', user_type]]

    announcements.sort(key=lambda x: x['created_at'], reverse=True)
    return jsonify(announcements), 200

@app.route('/login.html')
def serve_login():
    return send_from_directory('..', 'login.html')

@app.route('/register.html')
def serve_register():
    return send_from_directory('..', 'register.html')

@app.route('/index.html')
def serve_index():
    return send_from_directory('..', 'index.html')

@app.route('/admin-portal.html')
def serve_admin_portal():
    return send_from_directory('..', 'admin-portal.html')

@app.route('/company-portal.html')
def serve_company_portal():
    return send_from_directory('..', 'company-portal.html')

@app.route('/student-portal.html')
def serve_student_portal():
    return send_from_directory('..', 'student-portal.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
