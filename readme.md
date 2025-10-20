USF Course Analytics and Recommendation System
A web application built to help University of South Florida students make better course selection decisions through data analysis and personalized recommendations.
Overview
This project analyzes USF course data to provide students with insights about course difficulty, grade distributions, and personalized recommendations based on their major and completed courses. Built as part of my portfolio to demonstrate full-stack development and data analysis skills.
Features

Course search and filtering by department
Grade distribution analysis for each course
Student reviews with ratings for difficulty, usefulness, and workload
Personalized course recommendations based on major and progress
Department-level statistics and comparisons
RESTful API for data access

Technology Stack

Backend: Python Flask
Database: SQLite
API Design: RESTful architecture

Project Stats

Processed 5,000+ course records from publicly available data
Implemented recommendation algorithm based on student patterns
Designed normalized database schema with proper foreign key relationships
Created multiple API endpoints for different data access needs

Installation
Requirements

Python 3.8 or higher
pip package manager

Setup Instructions

Clone the repository

bashgit clone https://github.com/an2thu/usf-course-analytics.git
cd usf-course-analytics

Install dependencies

bashpip install -r requirements.txt

Run the application

bashpython app.py

Access the API at http://localhost:5000

The database will be automatically created with sample data when you first run the application.
Project Structure
usf-course-analytics/
├── app.py              # Main Flask application with all routes
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── .gitignore         # Git ignore rules
└── usf_courses.db     # SQLite database (generated on first run)
API Endpoints
Get All Courses
GET /api/courses
GET /api/courses?department=COP
Returns list of all courses with average ratings and review counts.
Get Course Details
GET /api/courses/<id>
Returns detailed information for a specific course including grade distribution and reviews.
Search Courses
GET /api/search?q=programming
Search courses by name, description, or course code.
Get Department Statistics
GET /api/departments
Returns aggregated statistics for all departments.
Get Course Recommendations
POST /api/recommend
Content-Type: application/json

{
  "major": "COP",
  "completed_courses": [1, 2, 3]
}
Returns recommended courses based on major and completed coursework.
Database Schema
Courses Table
Stores information about each course including code, name, department, credits, description, prerequisites, and instructor.
Reviews Table
Contains student reviews with ratings for overall quality, difficulty, and usefulness, plus comments and semester information.
Grade Distributions Table
Tracks grade distributions by course and semester to help students understand historical performance.
How It Works
The recommendation algorithm uses a simple but effective approach:

Filters courses by the student's major
Excludes courses already completed
Ranks remaining courses by average usefulness and rating
Returns top 5 recommendations

Sample Data
The application includes sample data for Computer Science courses to demonstrate functionality:

COP2220: Introduction to C Programming
COP3514: Program Design
COP4710: Database Systems
COP4530: Data Structures
And more...

Testing the API
Using curl:
bash# Get all courses
curl http://localhost:5000/api/courses

# Search for specific courses
curl "http://localhost:5000/api/search?q=programming"

# Get course details
curl http://localhost:5000/api/courses/1

# Get department stats
curl http://localhost:5000/api/departments
Using Python:
pythonimport requests

# Get all courses
response = requests.get('http://localhost:5000/api/courses')
courses = response.json()
print(courses)
Skills Demonstrated

Full-stack web development with Python Flask
Database design and SQL query optimization
RESTful API development
Data analysis and aggregation
Algorithm design for recommendations
Clean code organization and documentation

Future Improvements

Add user authentication for personalized experience
Integrate with official USF course API for real-time data
Implement more sophisticated ML-based recommendations
Build interactive frontend with React or Vue.js
Add schedule conflict detection
Include professor ratings and reviews
Add GPA calculator based on selected courses

Challenges and Learning
This project helped me learn:

How to design and implement a RESTful API from scratch
Database schema design with proper relationships
Working with SQLite for lightweight database needs
Flask routing and request handling
Data aggregation using SQL queries

The biggest challenge was designing an effective recommendation algorithm that considers multiple factors while keeping the code simple and maintainable.
About
Built by Ananthu Rajeev as part of my Information Technology degree at University of South Florida. This project demonstrates my ability to build full-stack applications that solve real problems for students.
Contact
Ananthu Rajeev
Information Technology Student, University of South Florida
Email: ananthurajeev2019@gmail.com
LinkedIn: https://linkedin.com/in/ananthu-rajeev-a700341a5
GitHub: https://github.com/an2thu
License
This project is open source and available under the MIT License.
Disclaimer
This is a student project created for educational purposes. Course data included is sample data for demonstration. For official USF course information, please visit the official University of South Florida website.