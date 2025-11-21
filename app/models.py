from pymongo import MongoClient
from datetime import datetime
from bson import ObjectId
from bson.errors import InvalidId

# Create client immediately to ensure connection availability
mongo_client = MongoClient('mongodb://localhost:27017/')
db = mongo_client['Study_Planner'] # Force connection to specific DB

# Note: We keep init_db for compatibility if you use it elsewhere, 
# but the lines above ensure 'db' is never None.
def init_db(app):
    global db
    if 'MONGO_URI' in app.config:
        client = MongoClient(app.config['MONGO_URI'])
        # Extract db name from URI or default
        db = client.get_database('Study_Planner')

class User:
    collection_name = 'Users'
    
    @staticmethod
    def create(username, email, password_hash, name, role='student'):
        user_doc = {
            'username': username,
            'email': email,
            'password_hash': password_hash,
            'name': name,
            'role': role,
            'enrolled_courses': [],
            'created_at': datetime.utcnow()
        }
        return db[User.collection_name].insert_one(user_doc).inserted_id
    
    @staticmethod
    def find_by_username(username):
        return db[User.collection_name].find_one({'username': username})
    
    @staticmethod
    def find_by_email(email):
        return db[User.collection_name].find_one({'email': email})
    
    @staticmethod
    def find_by_id(user_id):
        if not user_id: return None
        try:
            # Safely handle ID conversion
            oid = ObjectId(user_id) if isinstance(user_id, str) else user_id
            return db[User.collection_name].find_one({'_id': oid})
        except Exception as e:
            print(f"⚠️ DB Lookup Error: {e}") # Print error, don't hide it
            return None
    
    @staticmethod
    def add_course(user_id, course_id):
        db[User.collection_name].update_one(
            {'_id': ObjectId(user_id)},
            {'$addToSet': {'enrolled_courses': ObjectId(course_id)}}
        )
    
    @staticmethod
    def remove_course(user_id, course_id):
        db[User.collection_name].update_one(
            {'_id': ObjectId(user_id)},
            {'$pull': {'enrolled_courses': ObjectId(course_id)}}
        )
    
    @staticmethod
    def get_enrolled_courses(user_id):
        user = User.find_by_id(user_id)
        return user.get('enrolled_courses', []) if user else []

class Course:
    collection_name = 'Courses'
    
    @staticmethod
    def create(name, code, creator_id, syllabus_file=None):
        course_doc = {
            'name': name,
            'code': code,
            'creator_id': ObjectId(creator_id),
            'syllabus_file': syllabus_file,
            'created_at': datetime.utcnow()
        }
        return db[Course.collection_name].insert_one(course_doc).inserted_id
    
    @staticmethod
    def find_by_id(course_id):
        try:
            return db[Course.collection_name].find_one({'_id': ObjectId(course_id)})
        except InvalidId:
            return None
    
    @staticmethod
    def find_all():
        return list(db[Course.collection_name].find())
    
    @staticmethod
    def find_by_creator(creator_id):
        return list(db[Course.collection_name].find({'creator_id': ObjectId(creator_id)}))
    
    @staticmethod
    def update_syllabus(course_id, file_path):
        db[Course.collection_name].update_one(
            {'_id': ObjectId(course_id)},
            {'$set': {'syllabus_file': file_path}}
        )
    
    @staticmethod
    def delete_by_id(course_id):
        db[Course.collection_name].delete_one({'_id': ObjectId(course_id)})
    
    @staticmethod
    def delete_course_cascade(course_id):
        course_oid = ObjectId(course_id)
        db[Course.collection_name].delete_one({'_id': course_oid})
        db[Deadline.collection_name].delete_many({'course_id': course_oid})
        db[User.collection_name].update_many(
            {'enrolled_courses': course_oid},
            {'$pull': {'enrolled_courses': course_oid}}
        )

class Deadline:
    collection_name = 'Deadlines'
    
    @staticmethod
    def create(course_id, title, due_date, deadline_type, source):
        deadline_doc = {
            'course_id': ObjectId(course_id),
            'title': title,
            'due_date': due_date,
            'type': deadline_type,
            'source': source,
            'created_at': datetime.utcnow()
        }
        return db[Deadline.collection_name].insert_one(deadline_doc).inserted_id
    
    @staticmethod
    def find_by_course(course_id):
        return list(db[Deadline.collection_name].find(
            {'course_id': ObjectId(course_id)}
        ).sort('due_date', 1))
    
    @staticmethod
    def delete_by_id(deadline_id):
        db[Deadline.collection_name].delete_one({'_id': ObjectId(deadline_id)})