from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from bson.objectid import ObjectId
from .models import User, Course, Deadline, db
from .parsing import PDFExtractor

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
course_bp = Blueprint('courses', __name__, url_prefix='/courses')
main_bp = Blueprint('main', __name__)

UPLOAD_FOLDER = 'app/uploads'
ALLOWED_EXTENSIONS = {'pdf'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def require_teacher(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        user = User.find_by_id(session['user_id'])
        if not user or user.get('role') != 'teacher':
            flash('Only teachers can perform this action.', 'error')
            return redirect(url_for('courses.dashboard'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# ============ Main Routes ============

@main_bp.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('courses.dashboard'))
    return redirect(url_for('auth.login'))

# ============ Authentication Routes ============

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        role = request.form.get('role', 'student')
        
        if not all([username, email, password, name, role]):
            flash('All fields are required.', 'error')
            return render_template('auth/register.html')
        
        if User.find_by_username(username):
            flash('Username already exists.', 'error')
            return render_template('auth/register.html')
        
        if User.find_by_email(email):
            flash('Email already registered.', 'error')
            return render_template('auth/register.html')
        
        password_hash = generate_password_hash(password)
        user_id = User.create(username, email, password_hash, name, role)
        
        session.permanent = True
        session['user_id'] = str(user_id)
        flash(f'Welcome {name}! Account created successfully.', 'success')
        return redirect(url_for('courses.dashboard'))
    
    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username_or_email = request.form.get('username')
        password = request.form.get('password')
        
        # Try to find by email first, then username
        user = User.find_by_email(username_or_email)
        if not user:
            user = User.find_by_username(username_or_email)
        
        if not user or not check_password_hash(user['password_hash'], password):
            flash('Invalid credentials. Please try again.', 'error')
            return render_template('auth/login.html')
        
        session.permanent = True
        session['user_id'] = str(user['_id'])
        return redirect(url_for('courses.dashboard'))
    
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))

# ============ Course Routes ============

@course_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    user_id = session['user_id']
    user = User.find_by_id(user_id)
    
    if not user:
        session.clear()
        flash('Session expired. Please login again.', 'error')
        return redirect(url_for('auth.login'))
    
    enrolled_course_ids = user.get('enrolled_courses', [])
    all_courses = Course.find_all()
    
    enrolled_courses = [Course.find_by_id(cid) for cid in enrolled_course_ids]
    enrolled_courses = [c for c in enrolled_courses if c]
    
    available_courses = [c for c in all_courses if c['_id'] not in enrolled_course_ids]
    
    is_teacher = user.get('role') == 'teacher'
    teacher_courses = []
    if is_teacher:
        teacher_courses = Course.find_by_creator(user_id)
    
    return render_template('courses/dashboard.html', 
                         enrolled_courses=enrolled_courses,
                         available_courses=available_courses,
                         teacher_courses=teacher_courses,
                         is_teacher=is_teacher,
                         user=user)

@course_bp.route('/create', methods=['GET', 'POST'])
@require_teacher
def create_course():
    if request.method == 'POST':
        course_name = request.form.get('course_name', '').strip()
        course_code = request.form.get('course_code', '').strip()
        
        if not course_name or not course_code:
            flash('Course name and code are required.', 'error')
            return redirect(url_for('courses.dashboard'))
        
        try:
            user_id = session.get('user_id')
            if not user_id:
                flash('Session expired. Please login again.', 'error')
                return redirect(url_for('auth.login'))
            
            # Create the course with ObjectId for creator_id
            course_id = Course.create(
                name=course_name,
                code=course_code,
                creator_id=user_id
            )
            
            # Enroll teacher in their own course
            User.add_course(user_id, str(course_id))
            
            flash(f'Course "{course_name}" created successfully!', 'success')
            return redirect(url_for('courses.dashboard'))
        except Exception as e:
            flash(f'Error creating course: {str(e)}', 'error')
            return redirect(url_for('courses.dashboard'))
    
    return redirect(url_for('courses.dashboard'))

@course_bp.route('/<course_id>/timeline')
def timeline(course_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    course = Course.find_by_id(course_id)
    if not course:
        flash('Course not found.', 'error')
        return redirect(url_for('courses.dashboard'))
    
    deadlines = Deadline.find_by_course(course_id)
    
    return render_template('courses/timeline.html', course=course, deadlines=deadlines)

@course_bp.route('/<course_id>/upload-syllabus', methods=['POST'])
@require_teacher
def upload_syllabus(course_id):
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Only PDF files allowed'}), 400
    
    try:
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, f"{course_id}_{filename}")
        file.save(file_path)
        
        deadlines_data = PDFExtractor.extract_deadlines(file_path)
        
        for deadline_info in deadlines_data:
            Deadline.create(
                course_id=course_id,
                title=deadline_info['title'],
                due_date=deadline_info['due_date'],
                deadline_type=deadline_info['type'],
                source=deadline_info['source']
            )
        
        Course.update_syllabus(course_id, file_path)
        
        return jsonify({'success': True, 'deadlines_extracted': len(deadlines_data)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@course_bp.route('/enroll/<course_id>', methods=['POST'])
def enroll(course_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    course = Course.find_by_id(course_id)
    if not course:
        flash('Course not found.', 'error')
        return redirect(url_for('courses.dashboard'))
    
    User.add_course(session['user_id'], course_id)
    flash(f'Successfully enrolled in {course["name"]}!', 'success')
    return redirect(url_for('courses.dashboard'))

@course_bp.route('/<course_id>/unenroll', methods=['POST'])
def unenroll(course_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    user_id = session['user_id']
    course = Course.find_by_id(course_id)
    
    if not course:
        flash('Course not found.', 'error')
        return redirect(url_for('courses.dashboard'))
    
    try:
        User.remove_course(user_id, course_id)
        flash(f'Successfully unenrolled from {course["name"]}.', 'success')
    except Exception as e:
        flash(f'Error unenrolling from course: {str(e)}', 'error')
    
    return redirect(url_for('courses.dashboard'))

@course_bp.route('/<course_id>/delete', methods=['POST'])
@require_teacher
def delete_course(course_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    user_id = session['user_id']
    course = Course.find_by_id(course_id)
    
    if not course:
        flash('Course not found.', 'error')
        return redirect(url_for('courses.dashboard'))
    
    # Verify the user is the course creator
    if str(course['creator_id']) != user_id:
        flash('You do not have permission to delete this course.', 'error')
        return redirect(url_for('courses.dashboard'))
    
    try:
        course_name = course['name']
        Course.delete_course_cascade(course_id)
        flash(f'Course "{course_name}" and all related data have been deleted.', 'success')
    except Exception as e:
        flash(f'Error deleting course: {str(e)}', 'error')
    
    return redirect(url_for('courses.dashboard'))
