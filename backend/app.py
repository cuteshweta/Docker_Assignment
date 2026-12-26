
from flask import Flask, render_template, request, redirect, url_for, jsonify
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv
import os
import logging

# Load environment variables
load_dotenv()

# Create Flask application
app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise RuntimeError("MONGO_URI is missing from .env file")

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

# Select database and collection
db = client["student_database"]
students_collection = db["students"]


# Common function to save student data
def save_student(name, email, course):
    student_data = {
        "name": name,
        "email": email,
        "course": course
    }

    students_collection.insert_one(student_data)


# Home page
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


# Existing Flask form submission
@app.route("/submit", methods=["POST"])
def submit():

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    course = request.form.get("course", "").strip()

    if not name or not email or not course:
        return render_template(
            "index.html",
            error="All fields are required.",
            name=name,
            email=email,
            course=course
        ), 400

    try:
        save_student(name, email, course)

        return redirect(url_for("success"))

    except PyMongoError:
        logger.exception("MongoDB insertion failed")

        return render_template(
            "index.html",
            error="Unable to save data. Please try again.",
            name=name,
            email=email,
            course=course
        ), 500


# NEW API endpoint for Express frontend
@app.route("/api/submit", methods=["POST"])
def api_submit():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Invalid JSON request."
        }), 400

    name = str(data.get("name") or "").strip()
    email = str(data.get("email") or "").strip()
    course = str(data.get("course") or "").strip()

    # Validate required fields
    if not name or not email or not course:
        return jsonify({
            "success": False,
            "error": "Name, email and course are required."
        }), 400

    try:
        # Save student information in MongoDB
        save_student(name, email, course)

        logger.info("Student data saved successfully")

        return jsonify({
            "success": True,
            "message": "Student information saved successfully!",
            "student": {
                "name": name,
                "email": email,
                "course": course
            }
        }), 200

    except PyMongoError:
        logger.exception("MongoDB insertion failed")

        return jsonify({
            "success": False,
            "error": "Unable to save student information."
        }), 500


# Success page
@app.route("/success", methods=["GET"])
def success():
    return render_template("success.html")


# Start Flask server
if __name__ == "__main__":
    app.run(
         host="0.0.0.0",
        port=5000,
        debug=True
    )
