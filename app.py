import os
import sqlite3
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

# Add base directory to paths
base_dir = os.path.dirname(os.path.abspath(__file__))

# Import model inference function
from models.predict import predict_email

app = Flask(__name__)
app.secret_key = 'spamshield_secret_key_college_nlp_project'

DB_PATH = os.path.join(base_dir, 'database', 'spam.db')

# Ensure database and model directories exist
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
os.makedirs(os.path.join(base_dir, 'models'), exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if DB has the old schema (does not contain the 'sender' column)
    try:
        cursor.execute("SELECT sender FROM scans LIMIT 1")
    except sqlite3.OperationalError:
        # Table has old schema or does not exist, recreate it
        print("Recreating database table for new schema...")
        cursor.execute("DROP TABLE IF EXISTS scans")
        
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            risk_level TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Initialize DB
init_db()

# Login check decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return redirect(url_for('home'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'logged_in' in session:
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        # Dummy login - Accept ANY email & password
        session['logged_in'] = True
        session['email'] = email if email else 'user@spamshield.com'
        return redirect(url_for('home'))
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    session.pop('email', None)
    return redirect(url_for('login'))

@app.route('/home')
@login_required
def home():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get stats counts
    cursor.execute("SELECT COUNT(*) FROM scans")
    total_scans = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM scans WHERE prediction = 'Spam'")
    spam_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM scans WHERE prediction = 'Safe'")
    safe_count = cursor.fetchone()[0]
    
    conn.close()
    
    return render_template('home.html', 
                           total_scans=total_scans, 
                           spam_count=spam_count, 
                           safe_count=safe_count)

@app.route('/scan', methods=['GET', 'POST'])
@login_required
def scan():
    if request.method == 'POST':
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No input data provided'}), 400
            
        sender = data.get('sender', '').strip()
        subject = data.get('subject', '').strip()
        body = data.get('body', '').strip()
        
        if not body:
            return jsonify({'error': 'Email body content cannot be empty'}), 400
            
        # Combine Subject and Body for prediction
        full_text = f"{subject} {body}"
        res = predict_email(full_text)
        
        # Save record
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%I:%M %p")
        
        cursor.execute('''
            INSERT INTO scans (sender, subject, body, prediction, confidence, risk_level, date, time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            sender if sender else 'Unknown', 
            subject if subject else '(No Subject)', 
            body, 
            res['prediction'], 
            res['confidence'], 
            res['risk_level'], 
            date_str, 
            time_str
        ))
        
        conn.commit()
        conn.close()
        
        return jsonify(res)
        
    return render_template('scan.html')

@app.route('/history', methods=['GET', 'POST'])
@login_required
def history():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'delete':
            record_id = request.form.get('id')
            if record_id:
                cursor.execute("DELETE FROM scans WHERE id = ?", (record_id,))
                conn.commit()
        elif action == 'clear_all':
            cursor.execute("DELETE FROM scans")
            conn.commit()
            
        conn.close()
        return redirect(url_for('history'))
        
    search_query = request.args.get('search', '')
    
    if search_query:
        cursor.execute('''
            SELECT id, sender, subject, body, prediction, confidence, date, time 
            FROM scans 
            WHERE sender LIKE ? OR subject LIKE ? OR body LIKE ? OR prediction LIKE ? 
            ORDER BY id DESC
        ''', (f'%{search_query}%', f'%{search_query}%', f'%{search_query}%', f'%{search_query}%'))
    else:
        cursor.execute('''
            SELECT id, sender, subject, body, prediction, confidence, date, time 
            FROM scans 
            ORDER BY id DESC
        ''')
        
    all_scans = cursor.fetchall()
    conn.close()
    
    formatted_scans = []
    for s in all_scans:
        body_preview = s[3][:60] + '...' if len(s[3]) > 60 else s[3]
        formatted_scans.append({
            'id': s[0],
            'sender': s[1],
            'subject': s[2],
            'body_preview': body_preview,
            'prediction': s[4],
            'confidence': s[5],
            'date': s[6],
            'time': s[7]
        })
        
    return render_template('history.html', scans=formatted_scans, search_query=search_query)

@app.route('/about')
@login_required
def about():
    return render_template('about.html')

if __name__ == '__main__':
    # Auto-train models if they don't exist
    model_file = os.path.join(base_dir, 'models', 'model.pkl')
    if not os.path.exists(model_file):
        print("Model not trained yet. Starting auto-trainer...")
        from models.train_model import train
        train()
        
    app.run(debug=True, host='0.0.0.0', port=5000)
