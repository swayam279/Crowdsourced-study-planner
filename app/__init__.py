from flask import Flask
from flask_socketio import SocketIO
from .config import Config
from .models import init_db

# Initialize SocketIO with CORS enabled
socketio = SocketIO(cors_allowed_origins="*", manage_session=False)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    init_db(app)
    socketio.init_app(app)
    
    # Register blueprints
    from .routes import auth_bp, course_bp, main_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(course_bp)
    
    # Register SocketIO events
    from .events import register_socketio_events
    register_socketio_events(socketio)
    
    return app