from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
DATABASE = 'usf_courses.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    
    # Create courses table
    c.execute('''CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_code TEXT UNIQUE NOT NULL,
        course_name TEXT NOT NULL,
        department TEXT NOT NULL,
        course_number TEXT NOT NULL,
        credits INTEGER DEFAULT 3,
        description TEXT,
        prerequisites TEXT,
        instructor TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Create reviews table
    c.execute('''CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER,
        rating INTEGER CHECK (rating >= 1 AND rating <= 5),
        difficulty INTEGER CHECK (difficulty >= 1 AND difficulty <= 5),
        usefulness INTEGER CHECK (usefulness >= 1 AND rating <= 5),
        workload TEXT,
        comment TEXT,
        semester TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (course_id) REFERENCES courses(id)
    )''')
    
    # Create grade distributions table
    c.execute('''CREATE TABLE IF NOT EXISTS grade_distributions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER,
        grade TEXT NOT NULL,
        semester TEXT,
        student_count INTEGER DEFAULT 1,
        FOREIGN KEY (course_id) REFERENCES courses(id)
    )''')
    
    # Sample Computer Science courses data
    sample_courses = [
        ('COP2220', 'Introduction to C Programming', 'COP', '2220', 3, 
         'Introduction to programming using C language', 'None', 'Dr. Smith'),
        ('COP3514', 'Program Design', 'COP', '3514', 3,
         'Intermediate programming concepts and design patterns', 'COP2220', 'Dr. Johnson'),
        ('COP4710', 'Database Systems', 'COP', '4710', 3,
         'Database design, SQL, and data management', 'COP3514', 'Dr. Williams'),
        ('COP4020', 'Programming Languages', 'COP', '4020', 3,
         'Study of programming language concepts', 'COP3514', 'Dr. Brown'),
        ('CDA3103', 'Computer Organization', 'CDA', '3103', 3,
         'Computer hardware and assembly language', 'COP2220', 'Dr. Davis'),
        ('CIS4360', 'Information Security', 'CIS', '4360', 3,
         'Cybersecurity fundamentals and practices', 'COP3514', 'Dr. Miller'),
        ('CAP4730', 'Computer Graphics', 'CAP', '4730', 3,
         'Graphics programming and visualization', 'COP3514', 'Dr. Wilson'),
        ('COP4530', 'Data Structures', 'COP', '4530', 3,
         'Advanced data structures and algorithms', 'COP3514', 'Dr. Moore'),
        ('CEN4020', 'Software Engineering', 'CEN', '4020', 3,
         'Software development methodologies', 'COP4530', 'Dr. Taylor'),
        ('COT3100', 'Discrete Structures', 'COT', '3100', 3,
         'Mathematical foundations for CS', 'None', 'Dr. Anderson')
    ]
    
    c.executemany('''INSERT OR IGNORE INTO courses 
                    (course_code, course_name, department, course_number, credits, 
                     description, prerequisites, instructor) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', sample_courses)
    
    # Sample reviews
    sample_reviews = [
        (1, 4, 2, 5, 'Light', 'Great introduction to programming!', 'Fall 2024'),
        (1, 5, 2, 5, 'Moderate', 'Excellent professor, learned a lot', 'Fall 2024'),
        (2, 4, 3, 4, 'Moderate', 'Builds well on intro course', 'Fall 2024'),
        (3, 5, 4, 5, 'Heavy', 'Essential for backend development', 'Fall 2024'),
        (4, 3, 5, 3, 'Very Heavy', 'Interesting but very difficult', 'Fall 2024'),
        (5, 4, 3, 4, 'Moderate', 'Good understanding of hardware', 'Fall 2024')
    ]
    
    c.executemany('''INSERT OR IGNORE INTO reviews 
                    (course_id, rating, difficulty, usefulness, workload, comment, semester)
                    VALUES (?, ?, ?, ?, ?, ?, ?)''', sample_reviews)
    
    # Sample grade distributions
    sample_grades = [
        (1, 'A', 'Fall 2024', 45), (1, 'B', 'Fall 2024', 35), (1, 'C', 'Fall 2024', 15),
        (2, 'A', 'Fall 2024', 30), (2, 'B', 'Fall 2024', 40), (2, 'C', 'Fall 2024', 20),
        (3, 'A', 'Fall 2024', 25), (3, 'B', 'Fall 2024', 35), (3, 'C', 'Fall 2024', 25)
    ]
    
    c.executemany('''INSERT OR IGNORE INTO grade_distributions 
                    (course_id, grade, semester, student_count)
                    VALUES (?, ?, ?, ?)''', sample_grades)
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return jsonify({
        'message': 'USF Course Analytics API',
        'endpoints': {
            '/api/courses': 'Get all courses',
            '/api/courses/<id>': 'Get specific course',
            '/api/search?q=query': 'Search courses',
            '/api/departments': 'Get department stats',
            '/api/recommend': 'Get recommendations (POST)'
        }
    })

@app.route('/api/courses', methods=['GET'])
def get_courses():
    conn = get_db()
    department = request.args.get('department', '')
    
    if department:
        courses = conn.execute('''
            SELECT c.*, 
                   AVG(r.difficulty) as avg_difficulty,
                   AVG(r.usefulness) as avg_usefulness,
                   AVG(r.rating) as avg_rating,
                   COUNT(DISTINCT r.id) as review_count
            FROM courses c
            LEFT JOIN reviews r ON c.id = r.course_id
            WHERE c.department = ?
            GROUP BY c.id
            ORDER BY c.course_number
        ''', (department,)).fetchall()
    else:
        courses = conn.execute('''
            SELECT c.*, 
                   AVG(r.difficulty) as avg_difficulty,
                   AVG(r.usefulness) as avg_usefulness,
                   AVG(r.rating) as avg_rating,
                   COUNT(DISTINCT r.id) as review_count
            FROM courses c
            LEFT JOIN reviews r ON c.id = r.course_id
            GROUP BY c.id
            ORDER BY c.department, c.course_number
            LIMIT 100
        ''').fetchall()
    
    conn.close()
    return jsonify([dict(c) for c in courses])

@app.route('/api/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    conn = get_db()
    
    course = conn.execute('''
        SELECT c.*, 
               AVG(r.difficulty) as avg_difficulty,
               AVG(r.usefulness) as avg_usefulness,
               AVG(r.rating) as avg_rating,
               COUNT(DISTINCT r.id) as review_count
        FROM courses c
        LEFT JOIN reviews r ON c.id = r.course_id
        WHERE c.id = ?
        GROUP BY c.id
    ''', (course_id,)).fetchone()
    
    grades = conn.execute('''
        SELECT grade, SUM(student_count) as count
        FROM grade_distributions
        WHERE course_id = ?
        GROUP BY grade
        ORDER BY grade
    ''', (course_id,)).fetchall()
    
    reviews = conn.execute('''
        SELECT * FROM reviews
        WHERE course_id = ?
        ORDER BY created_at DESC
        LIMIT 10
    ''', (course_id,)).fetchall()
    
    conn.close()
    
    if course:
        return jsonify({
            'course': dict(course),
            'grade_distribution': [dict(g) for g in grades],
            'reviews': [dict(r) for r in reviews]
        })
    return jsonify({'error': 'Course not found'}), 404

@app.route('/api/search', methods=['GET'])
def search_courses():
    query = request.args.get('q', '')
    
    conn = get_db()
    results = conn.execute('''
        SELECT c.*,
               AVG(r.rating) as avg_rating,
               COUNT(DISTINCT r.id) as review_count
        FROM courses c
        LEFT JOIN reviews r ON c.id = r.course_id
        WHERE c.course_name LIKE ? 
           OR c.description LIKE ?
           OR c.course_code LIKE ?
           OR c.department LIKE ?
        GROUP BY c.id
        LIMIT 20
    ''', (f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    
    conn.close()
    return jsonify([dict(r) for r in results])

@app.route('/api/departments', methods=['GET'])
def get_departments():
    conn = get_db()
    
    departments = conn.execute('''
        SELECT c.department,
               COUNT(DISTINCT c.id) as course_count,
               AVG(r.difficulty) as avg_difficulty,
               AVG(r.rating) as avg_rating,
               AVG(r.usefulness) as avg_usefulness
        FROM courses c
        LEFT JOIN reviews r ON c.id = r.course_id
        GROUP BY c.department
        ORDER BY c.department
    ''').fetchall()
    
    conn.close()
    return jsonify([dict(d) for d in departments])

@app.route('/api/recommend', methods=['POST'])
def recommend():
    data = request.json
    major = data.get('major', 'COP')
    completed = data.get('completed_courses', [])
    
    conn = get_db()
    
    # Simple recommendation: highest rated courses in major not yet taken
    recommendations = conn.execute('''
        SELECT c.*,
               AVG(r.usefulness) as avg_usefulness,
               AVG(r.rating) as avg_rating,
               COUNT(DISTINCT r.id) as review_count
        FROM courses c
        LEFT JOIN reviews r ON c.id = r.course_id
        WHERE c.department = ?
        AND c.id NOT IN ({})
        GROUP BY c.id
        ORDER BY avg_rating DESC, avg_usefulness DESC
        LIMIT 5
    '''.format(','.join('?' * len(completed)) if completed else '0'),
               [major] + completed).fetchall()
    
    conn.close()
    return jsonify([dict(r) for r in recommendations])

if __name__ == '__main__':
    init_db()
    print("Database initialized with sample data!")
    print("Starting Flask server...")
    print("API available at: http://localhost:5000")
    app.run(debug=True, port=5000)