from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DB_NAME = 'Study_Planner'
client = MongoClient(MONGO_URI)
db = client[DB_NAME]

def seed_database():
    # Clear existing data
    db['Users'].delete_many({})
    db['Courses'].delete_many({})
    db['Deadlines'].delete_many({})
    
    print("Cleared existing data...")
    
    # Create teacher
    teacher_id = db['Users'].insert_one({
        'username': 'teacher1',
        'email': 'teacher@test.com',
        'password_hash': generate_password_hash('teacher123'),
        'name': 'Professor John',
        'role': 'teacher',
        'enrolled_courses': [],
        'created_at': datetime.utcnow()
    }).inserted_id
    print(f"✓ Created teacher: teacher@test.com")
    
    # Create students
    student1_id = db['Users'].insert_one({
        'username': 'student1',
        'email': 'student1@test.com',
        'password_hash': generate_password_hash('student123'),
        'name': 'Alice Smith',
        'role': 'student',
        'enrolled_courses': [],
        'created_at': datetime.utcnow()
    }).inserted_id
    print(f"✓ Created student: student1@test.com")
    
    student2_id = db['Users'].insert_one({
        'username': 'student2',
        'email': 'student2@test.com',
        'password_hash': generate_password_hash('student123'),
        'name': 'Bob Johnson',
        'role': 'student',
        'enrolled_courses': [],
        'created_at': datetime.utcnow()
    }).inserted_id
    print(f"✓ Created student: student2@test.com")
    
    # Create courses
    course1_id = db['Courses'].insert_one({
        'name': 'CS 101 - Introduction to Programming',
        'code': 'CS101',
        'creator_id': teacher_id,
        'syllabus_file': None,
        'created_at': datetime.utcnow()
    }).inserted_id
    print(f"✓ Created course: CS 101")
    
    course2_id = db['Courses'].insert_one({
        'name': 'CS 201 - Data Structures',
        'code': 'CS201',
        'creator_id': teacher_id,
        'syllabus_file': None,
        'created_at': datetime.utcnow()
    }).inserted_id
    print(f"✓ Created course: CS 201")
    
    # Enroll students
    db['Users'].update_one({'_id': student1_id}, {'$set': {'enrolled_courses': [course1_id, course2_id]}})
    db['Users'].update_one({'_id': student2_id}, {'$set': {'enrolled_courses': [course1_id]}})
    
    # Create deadlines
    deadlines_data = [
        {
            'course_id': course1_id,
            'title': 'Assignment 1: Hello World Program',
            'due_date': datetime.utcnow() + timedelta(days=7),
            'type': 'Assignment',
            'source': 'Manual-Entry'
        },
        {
            'course_id': course1_id,
            'title': 'Quiz 1: Basic Syntax',
            'due_date': datetime.utcnow() + timedelta(days=14),
            'type': 'Quiz',
            'source': 'Manual-Entry'
        },
        {
            'course_id': course1_id,
            'title': 'Midterm Exam',
            'due_date': datetime.utcnow() + timedelta(days=30),
            'type': 'Exam',
            'source': 'Manual-Entry'
        },
        {
            'course_id': course2_id,
            'title': 'Project: Implement Linked List',
            'due_date': datetime.utcnow() + timedelta(days=21),
            'type': 'Assignment',
            'source': 'Manual-Entry'
        },
        {
            'course_id': course2_id,
            'title': 'Final Exam',
            'due_date': datetime.utcnow() + timedelta(days=60),
            'type': 'Exam',
            'source': 'Manual-Entry'
        }
    ]
    
    for deadline in deadlines_data:
        deadline['created_at'] = datetime.utcnow()
        db['Deadlines'].insert_one(deadline)
    
    print(f"✓ Created 5 deadlines")
    print("\n✅ Database seeding completed successfully!")
    print("\nTest Credentials:")
    print("━" * 50)
    print("Teacher Account:")
    print("  Email: teacher@test.com")
    print("  Password: teacher123")
    print("\nStudent Accounts:")
    print("  Email: student1@test.com")
    print("  Password: student123")
    print("  Email: student2@test.com")
    print("  Password: student123")
    print("━" * 50)

if __name__ == '__main__':
    seed_database()
