from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os
import re

app = Flask(__name__)

app.secret_key = os.environ.get(
    'FLASK_SECRET_KEY',
    'change-this-development-key'
)


# DATABASE CONNECTION
def get_db():
    conn = sqlite3.connect('career.db')
    conn.row_factory = sqlite3.Row
    return conn


# CREATE DATABASE
def init_db():
    conn = get_db()

    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            education TEXT,
            skills TEXT,
            interests TEXT
        )
    ''')

    conn.commit()
    conn.close()


init_db()


# HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')


# REGISTRATION
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        education = request.form['education']
        skills = request.form['skills']
        interests = request.form['interests']

        conn = get_db()

        try:
            conn.execute('''
                INSERT INTO users
                (name, email, password, education, skills, interests)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, email, password, education, skills, interests))

            conn.commit()

            return redirect(url_for('login'))

        except sqlite3.IntegrityError:
            return "Email already exists! <a href='/register'>Back</a>"

        finally:
            conn.close()

    return render_template('register.html')


# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = get_db()

        user = conn.execute('''
            SELECT * FROM users
            WHERE email = ? AND password = ?
        ''', (email, password)).fetchone()

        conn.close()

        if user:

            session['user_id'] = user['id']
            session['name'] = user['name']

            session['role'] = (
                'admin' if email == 'admin@gmail.com'
                else 'user'
            )

            return redirect(url_for('recommend_page'))

        return "Wrong Email/Password <a href='/login'>Try Again</a>"

    return render_template('login.html')


# RECOMMENDATION PAGE
@app.route('/recommend_page')
def recommend_page():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()

    user = conn.execute(
        'SELECT * FROM users WHERE id = ?',
        (session['user_id'],)
    ).fetchone()

    conn.close()

    return render_template('recommend.html', user=user)


# AUTOMATIC CAREER RECOMMENDATION
@app.route('/recommend', methods=['POST'])
def recommend():

    name = request.form.get(
        'name', session.get('name', 'User')
    )

    education = request.form.get('education', '')

    skills = request.form.get('skills', '').lower()

    interests = request.form.get('interests', '').lower()

    user_input = skills + ' ' + interests

    career_profiles = [

        {
            'title': 'Python Developer',
            'keywords': ['python', 'flask', 'django', 'api'],
            'required_skills': ['Python', 'Flask', 'SQL', 'REST API'],
            'job': 'Junior Python Developer'
        },

        {
            'title': 'Full Stack Developer',
            'keywords': ['html', 'css', 'javascript', 'python', 'web development'],
            'required_skills': ['HTML', 'CSS', 'JavaScript', 'Python', 'SQL'],
            'job': 'Junior Full Stack Developer'
        },

        {
            'title': 'Java Developer',
            'keywords': ['java', 'spring boot', 'sql'],
            'required_skills': ['Java', 'Spring Boot', 'SQL'],
            'job': 'Junior Java Developer'
        },

        {
            'title': 'Data Analyst',
            'keywords': ['python', 'sql', 'excel', 'data analysis', 'power bi'],
            'required_skills': ['Python', 'SQL', 'Excel', 'Power BI'],
            'job': 'Junior Data Analyst'
        },

        {
            'title': 'Software Tester',
            'keywords': ['testing', 'manual testing', 'selenium', 'automation testing'],
            'required_skills': ['Manual Testing', 'SQL', 'Selenium'],
            'job': 'Junior Software Tester'
        },

        {
            'title': 'Database Administrator',
            'keywords': ['sql', 'database', 'mysql', 'oracle'],
            'required_skills': ['SQL', 'MySQL', 'Database Management'],
            'job': 'Junior Database Administrator'
        },

        {
            'title': 'Frontend Developer',
            'keywords': ['html', 'css', 'javascript', 'react'],
            'required_skills': ['HTML', 'CSS', 'JavaScript', 'React'],
            'job': 'Junior Frontend Developer'
        },

        {
            'title': 'Cyber Security Analyst',
            'keywords': ['cyber security', 'security', 'networking', 'ethical hacking'],
            'required_skills': ['Networking', 'Linux', 'Security Basics'],
            'job': 'Junior Cyber Security Analyst'
        },

        {
            'title': 'Data Scientist',
            'keywords': ['python', 'machine learning', 'data science', 'ai', 'ml'],
            'required_skills': ['Python', 'Machine Learning', 'Statistics', 'SQL'],
            'job': 'Junior Data Scientist'
        }

    ]

    recommendations = []

    # CALCULATE MATCHING PERCENTAGE
    for career in career_profiles:

        matched_keywords = []

        for keyword in career['keywords']:

            pattern = (
                r'(?<!\w)' +
                re.escape(keyword) +
                r'(?!\w)'
            )

            if re.search(pattern, user_input):

                matched_keywords.append(keyword)

        if matched_keywords:

            percentage = round(
                len(matched_keywords) /
                len(career['keywords']) * 100
            )

            recommendations.append({

                'title': career['title'],

                'match': percentage,

                'required_skills': career['required_skills'],

                'job': career['job']

            })

    # SORT HIGHEST MATCH FIRST
    recommendations.sort(
        key=lambda x: x['match'],
        reverse=True
    )

    return render_template(
        'result.html',
        name=name,
        education=education,
        recommendations=recommendations
    )


# CAREERS PAGE
@app.route('/careers')
def careers():
    return render_template('careers.html')


# CHATBOT
@app.route('/chatbot', methods=['GET', 'POST'])
def chatbot():

    reply = ''

    if request.method == 'POST':

        msg = request.form.get('message', '').lower()

        if 'python' in msg:

            reply = (
                "To become a Python Developer, learn "
                "Python basics, Flask, SQL, and API development."
            )

        elif 'java' in msg:

            reply = (
                "To become a Java Developer, learn "
                "Java, Spring Boot, and SQL."
            )

        elif 'data' in msg or 'analyst' in msg:

            reply = (
                "To become a Data Analyst, learn "
                "Excel, SQL, Python, and Power BI."
            )

        elif 'test' in msg:

            reply = (
                "To become a Software Tester, learn "
                "Manual Testing, SQL, and Selenium."
            )

        elif 'web' in msg or 'full stack' in msg:

            reply = (
                "To become a Full Stack Developer, learn "
                "HTML, CSS, JavaScript, Python Flask, and SQL."
            )

        elif 'salary' in msg:

            reply = (
                "Salary depends on your skills, company, and experience. "
                "Build projects and improve your technical skills."
            )

        elif 'course' in msg:

            reply = (
                "You can learn programming through online courses, "
                "YouTube tutorials, and practice projects."
            )

        elif 'hi' in msg or 'hello' in msg:

            reply = (
                "Hello! I am your Career Assistant. "
                "Ask me about Python, Java, Data Analyst, "
                "Software Testing, or Full Stack Development."
            )

        else:

            reply = (
                "Sorry, I did not understand your question. "
                "Please ask about Python, Java, Data Analyst, "
                "Software Testing, or Full Stack Development."
            )

    return render_template('chatbot.html', reply=reply)

# ADMIN PAGE
@app.route('/admin')
def admin():

    if session.get('role') != 'admin':
        return redirect(url_for('login'))

    return render_template(
        'admin.html',
        name=session.get('name')
    )


# LOGOUT
@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('home'))


# RUN APPLICATION
if __name__ == '__main__':
    app.run(debug=True)