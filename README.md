# Crowdsourced Study Planner

A collaborative web application that helps students sync academic deadlines from syllabus and connect with peers in real-time.

## Features
* **Syllabus Parser:** Upload a PDF and automatically extract exam dates and assignments using Python & Regex.
* **Real-Time Study Rooms:** Join live focus groups with peers using WebSockets (Socket.IO).
* **Live Chat:** Chat with other students in the same study room.
* **Dashboard:** Visual timeline of upcoming deadlines.

## Tech Stack
* **Backend:** Flask (Python)
* **Database:** MongoDB
* **Real-time Chat:** Flask-SocketIO
* **Frontend:** Bootstrap 5, Vanilla JS

## Configuration
Before running the app, you must configure the environment variables.

1. Create a file named `.env` similar to `.env.example` in the root directory.
2. Add the following content to it:
   ```env
   SECRET_KEY=your_secret_key_here
   MONGO_URI=mongodb://localhost:27017/Study_Planner

## Installation
1. Clone the repo
   ```sh
   git clone [https://github.com/swayam279/Crowdsourced-study-planner](https://github.com/swayam279/Crowdsourced-study-planner)
   cd Crowdsourced-study-planner
2. Install Dependancies
   ```sh
   pip install -r requirements.txt
3. Add sample data to database
   ```sh
   python seed_db.py
4. Clone the repo
   ```sh
   python run.py