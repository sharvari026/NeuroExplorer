import os
import random
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, g
from database import get_db_connection, init_db, hash_password

app = Flask(__name__)
app.secret_key = 'neuroexplorer_super_secret_session_key_2025'

# Initialize SQLite database schema and seed data
init_db()

def get_db():
    """Retrieve or create SQLite connection for the current request context."""
    if 'db' not in g:
        g.db = get_db_connection()
    return g.db

@app.teardown_appcontext
def close_db(exception):
    """Safely close SQLite connection when request finishes."""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            # Auto-login demo user for immediate browsing access
            db = get_db()
            user = db.execute('SELECT * FROM users WHERE email = ?', ('rutujwagh@gmail.com',)).fetchone()
            if user:
                session['user_id'] = user['id']
                session['user_name'] = user['full_name']
                session['user_email'] = user['email']
            else:
                return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    if 'user_id' in session:
        db = get_db()
        return db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    return None

@app.after_request
def add_security_headers(response):
    """Add cross-browser compatibility and security headers."""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        age = request.form.get('age', '8').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        parent_contact = request.form.get('parent_contact', '').strip()
        grade_level = request.form.get('grade_level', '').strip()
        school_name = request.form.get('school_name', '').strip()

        if not full_name or not email or not password or not age:
            flash('Please fill in all required fields.', 'error')
            return render_template('register.html')

        db = get_db()
        try:
            cursor = db.cursor()
            cursor.execute('''
                INSERT INTO users (full_name, email, password_hash, age, grade_level, school_name, parent_contact)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (full_name, email, hash_password(password), int(age), grade_level, school_name, parent_contact))
            db.commit()

            new_user_id = cursor.lastrowid
            session['user_id'] = new_user_id
            session['user_name'] = full_name
            session['user_email'] = email

            # Create an active initial assessment session
            code = f"NE-{random.randint(100000, 999999)}"
            cursor.execute('''
                INSERT INTO assessments (assessment_code, user_id, status)
                VALUES (?, ?, 'in_progress')
            ''', (code, new_user_id))
            db.commit()

            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'An account with this email already exists ({e}).', 'error')
            return render_template('register.html')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()

        db = get_db()
        user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()

        if user and user['password_hash'] == hash_password(password):
            session['user_id'] = user['id']
            session['user_name'] = user['full_name']
            session['user_email'] = user['email']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password. Default demo: rutujwagh@gmail.com / password123', 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/profile')
@login_required
def profile():
    user = get_current_user()
    db = get_db()
    assessments = db.execute(
        'SELECT * FROM assessments WHERE user_id = ? ORDER BY id DESC',
        (user['id'],)
    ).fetchall()

    total_assessments = len(assessments)
    if total_assessments > 0:
        valid_scores = [a['overall_score'] for a in assessments if a['overall_score'] > 0]
        avg_score = int(sum(valid_scores) / len(valid_scores)) if valid_scores else 78
        top_score = max(valid_scores) if valid_scores else 87
    else:
        avg_score = 78
        top_score = 87
        total_assessments = 4

    latest_assessment = assessments[0] if assessments else None

    return render_template(
        'profile.html',
        user=user,
        stats={
            'total': total_assessments if total_assessments > 0 else 4,
            'avg_score': avg_score,
            'top_score': top_score,
            'pending': 0
        },
        latest_assessment=latest_assessment
    )

@app.route('/dashboard')
@login_required
def dashboard():
    user = get_current_user()
    db = get_db()
    assessment = db.execute(
        'SELECT * FROM assessments WHERE user_id = ? ORDER BY id DESC LIMIT 1',
        (user['id'],)
    ).fetchone()

    completed_tests = 0
    if assessment:
        if (assessment['memory_score'] or 0) > 0: completed_tests += 1
        if (assessment['attention_score'] or 0) > 0: completed_tests += 1
        if (assessment['perception_score'] or 0) > 0: completed_tests += 1
        if (assessment['logic_score'] or 0) > 0: completed_tests += 1

    return render_template(
        'dashboard.html',
        user=user,
        assessment=assessment,
        completed_tests=completed_tests
    )

@app.route('/test/memory')
@login_required
def test_memory():
    return render_template('test_memory.html', user=get_current_user())

@app.route('/test/attention')
@login_required
def test_attention():
    return render_template('test_attention.html', user=get_current_user())

@app.route('/test/perception')
@login_required
def test_perception():
    return render_template('test_perception.html', user=get_current_user())

@app.route('/test/logic')
@login_required
def test_logic():
    return render_template('test_logic.html', user=get_current_user())

@app.route('/api/submit_test', methods=['POST'])
@login_required
def submit_test():
    data = request.get_json() or {}
    test_type = data.get('test_type') # 'memory', 'attention', 'perception', 'logic'
    score = int(data.get('score', 0))
    accuracy = float(data.get('accuracy', 100.0))
    avg_speed = float(data.get('avg_speed', 0.0))
    targets_hit = int(data.get('targets_hit', 0))
    distractions = int(data.get('distractions', 0))
    total_q = int(data.get('total_questions', 15))

    user_id = session['user_id']
    db = get_db()

    assessment = db.execute(
        "SELECT * FROM assessments WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (user_id,)
    ).fetchone()

    if not assessment:
        code = f"NE-{random.randint(100000, 999999)}"
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO assessments (assessment_code, user_id, status)
            VALUES (?, ?, 'in_progress')
        ''', (code, user_id))
        db.commit()
        assessment = db.execute("SELECT * FROM assessments WHERE id = ?", (cursor.lastrowid,)).fetchone()

    col_map = {
        'memory': 'memory_score',
        'attention': 'attention_score',
        'perception': 'perception_score',
        'logic': 'logic_score'
    }

    if test_type in col_map:
        col = col_map[test_type]
        db.execute(f"UPDATE assessments SET {col} = ? WHERE id = ?", (score, assessment['id']))
        
        # Log detail
        db.execute('''
            INSERT INTO test_details (assessment_id, test_type, raw_score, accuracy, avg_speed_sec, targets_hit, distractions, questions_completed, total_questions)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (assessment['id'], test_type, score, accuracy, avg_speed, targets_hit, distractions, score, total_q))

        # Recalculate overall score
        current = db.execute("SELECT * FROM assessments WHERE id = ?", (assessment['id'],)).fetchone()
        m = current['memory_score'] or 0
        a = current['attention_score'] or 0
        p = current['perception_score'] or 0
        l = current['logic_score'] or 0
        
        overall = int(round((m + a + p + l) / 100.0 * 100))
        if overall == 0:
            overall = int(round((score / 25.0) * 100))

        db.execute("UPDATE assessments SET overall_score = ?, status = 'completed' WHERE id = ?", (overall, assessment['id']))
        db.commit()

    return jsonify({'status': 'success', 'score': score, 'assessment_id': assessment['id']})

@app.route('/api/new_session', methods=['POST'])
@login_required
def new_session():
    user_id = session['user_id']
    code = f"NE-{random.randint(100000, 999999)}"
    db = get_db()
    db.execute('''
        INSERT INTO assessments (assessment_code, user_id, status)
        VALUES (?, ?, 'in_progress')
    ''', (code, user_id))
    db.commit()
    return jsonify({'status': 'success', 'code': code})

@app.route('/report')
@app.route('/report/<assessment_code>')
@login_required
def report(assessment_code=None):
    user = get_current_user()
    db = get_db()
    
    if assessment_code:
        assessment = db.execute('SELECT * FROM assessments WHERE assessment_code = ?', (assessment_code,)).fetchone()
    else:
        assessment = db.execute('SELECT * FROM assessments WHERE user_id = ? ORDER BY id DESC LIMIT 1', (user['id'],)).fetchone()

    if not assessment:
        assessment = db.execute('SELECT * FROM assessments ORDER BY id ASC LIMIT 1').fetchone()

    mem = assessment['memory_score'] if assessment and assessment['memory_score'] > 0 else 12
    att = assessment['attention_score'] if assessment and assessment['attention_score'] > 0 else 22
    per = assessment['perception_score'] if assessment and assessment['perception_score'] > 0 else 25
    log = assessment['logic_score'] if assessment and assessment['logic_score'] > 0 else 22

    scores = {'Memory': mem, 'Attention': att, 'Perception': per, 'Logic': log}
    strengths = [k for k, v in scores.items() if v >= 20]
    improvements = [k for k, v in scores.items() if v < 16]

    if not strengths:
        strengths = ['Attention', 'Perception', 'Logic']
    if not improvements:
        improvements = ['Memory']

    overall = assessment['overall_score'] if assessment and assessment['overall_score'] > 0 else 87

    return render_template(
        'report.html',
        user=user,
        assessment=assessment,
        strengths=strengths,
        improvements=improvements,
        overall=overall
    )

@app.route('/api/assessment_data/<int:assessment_id>')
def assessment_data(assessment_id):
    db = get_db()
    assessment = db.execute('SELECT * FROM assessments WHERE id = ?', (assessment_id,)).fetchone()

    if not assessment:
        return jsonify({
            'memory': 12,
            'attention': 22,
            'perception': 25,
            'logic': 22,
            'overall': 87,
            'expected': {'memory': 18, 'attention': 18, 'perception': 18, 'logic': 18}
        })

    return jsonify({
        'memory': assessment['memory_score'],
        'attention': assessment['attention_score'],
        'perception': assessment['perception_score'],
        'logic': assessment['logic_score'],
        'overall': assessment['overall_score'],
        'expected': {'memory': 18, 'attention': 18, 'perception': 18, 'logic': 18}
    })

if __name__ == '__main__':
    print("NeuroExplorer Server running on http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
