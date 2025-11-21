from flask_socketio import emit, join_room, leave_room
from flask import session
from hashlib import md5
from .models import User
from datetime import datetime
import traceback

study_rooms = {}

def get_room_name(course_id, topic):
    return md5(f"{course_id}_{topic}".encode()).hexdigest()

def register_socketio_events(socketio):
    
    @socketio.on('join_room')
    def handle_join_room(data, callback=None):
        print("\n--- 🚀 JOIN ROOM REQUEST ---")
        
        # ✅ FIX: Try session first, fall back to manual 'user_id' from JS
        user_id = session.get('user_id')
        if not user_id:
            user_id = data.get('user_id')
            print(f"⚠️ Session missing, using manual user_id: {user_id}")

        if not user_id:
            print("❌ Error: No user_id found in session or data.")
            if callback: callback({'success': False, 'message': 'Not authenticated'})
            return

        try:
            # Find user
            user = User.find_by_id(user_id)
            if not user:
                if callback: callback({'success': False, 'message': 'User not found in DB'})
                return

            course_id = data.get('course_id')
            topic = data.get('topic', '').strip()
            
            room_name = get_room_name(course_id, topic)
            
            # Init room
            if room_name not in study_rooms:
                study_rooms[room_name] = { 'peers': [] }
            
            # Add peer if not exists
            peers = study_rooms[room_name]['peers']
            if not any(p['user_id'] == user_id for p in peers):
                peers.append({
                    'user_id': user_id,
                    'name': user.get('name', 'Anonymous')
                })
            
            join_room(room_name)
            print(f"✅ User {user.get('name')} joined {room_name}")

            # Success Response
            response_data = {'success': True, 'peers': peers}
            if callback: callback(response_data)
            
            # Broadcast
            emit('join_room_success', response_data)
            emit('user_joined_room', {'user_name': user.get('name'), 'peers': peers}, room=room_name, skip_sid=True)
        
        except Exception as e:
            traceback.print_exc()
            if callback: callback({'success': False, 'message': str(e)})

    @socketio.on('leave_room')
    def handle_leave_room(data):
        user_id = session.get('user_id') or data.get('user_id')
        if not user_id: return

        course_id = data.get('course_id')
        topic = data.get('topic', '')
        room_name = get_room_name(course_id, topic)
        
        if room_name in study_rooms:
            study_rooms[room_name]['peers'] = [p for p in study_rooms[room_name]['peers'] if p['user_id'] != user_id]
            emit('user_left_room', {'peers': study_rooms[room_name]['peers']}, room=room_name)
            leave_room(room_name)
    @socketio.on('send_message')
    def handle_message(data):
        user_id = session.get('user_id') or data.get('user_id')
        course_id = data.get('course_id')
        topic = data.get('topic')
        message = data.get('message')

        if not user_id or not message:
            return

        # Get User Name (Optional: You could cache this to avoid DB lookup every msg)
        user = User.find_by_id(user_id)
        user_name = user.get('name', 'Anonymous') if user else 'Anonymous'

        room_name = get_room_name(course_id, topic)
        
        # Broadcast to room
        emit('receive_message', {
            'user_id': user_id,
            'user_name': user_name,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        }, room=room_name)