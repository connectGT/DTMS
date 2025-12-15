import sqlite3
import time  # Used for the fake loading delay
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from chatbot import chat_bp  # Only import the blueprint
import datetime
import os

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# Register the Chatbot Logic
app.register_blueprint(chat_bp)

# --- DATABASE HELPER ---
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# --- ROUTES ---

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role_attempt = request.form.get('role', 'faculty') 

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password)).fetchone()
        conn.close()

        if user:
            # Check if they are trying to login to the correct portal
            if user['role'] != role_attempt:
                flash(f"Access Denied: You are not authorized as {role_attempt}.")
                return redirect(url_for('login'))

            # Save User to Session
            session['username'] = user['username']
            session['role'] = user['role']
            session['faculty_id'] = user['faculty_id']

            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('faculty_dashboard'))
        else:
            flash("Invalid Username or Password!")
            return redirect(url_for('login'))

    return render_template('login.html')
# ... (keep imports) ...


@app.route('/dashboard')
def faculty_dashboard():
    # Security Check
    if 'username' not in session or session.get('role') != 'faculty': 
        return redirect(url_for('login'))
    
    faculty_id = session['faculty_id']
    conn = get_db_connection()
    
    # 1. Fetch Data
    faculty = conn.execute('SELECT * FROM faculty WHERE id = ?', (faculty_id,)).fetchone()
    raw_schedule = conn.execute('SELECT * FROM schedule WHERE faculty_id = ?', (faculty_id,)).fetchall()
    conn.close()

    # 2. DYNAMIC SORTING LOGIC
    # Get Real Current Day (e.g., "Thursday")
    today_name = datetime.datetime.now().strftime("%A")
    
    # Define standard week
    week_days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    # Find index of today (e.g., if Thursday, index is 3)
    try:
        today_idx = week_days.index(today_name)
    except:
        today_idx = 0

    # Create a Priority Map: Today = 0, Tomorrow = 1, ... Yesterday = 6
    day_priority = {}
    for i, day in enumerate(week_days):
        # The math: (DayIndex - TodayIndex + 7) % 7 calculates the distance from Today
        priority = (i - today_idx + 7) % 7
        day_priority[day] = priority

    # Sort: First by Day Priority, then by Time
    sorted_schedule = sorted(raw_schedule, key=lambda row: (day_priority.get(row['day'], 99), row['time']))

    # Pass 'today_name' to HTML so we can highlight it
    return render_template('dashboard.html', faculty=faculty, schedule=sorted_schedule, current_day=today_name)




# --- ADMIN SECTION ---

@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'admin': 
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    # Fetch all faculty to show in the list with their status
    all_faculty = conn.execute('SELECT * FROM faculty').fetchall()
    conn.close()
    
    return render_template('admin.html', faculty_list=all_faculty)


@app.route('/admin/upload', methods=['POST'])
def admin_upload_simulation():
    """
    This is the Simulated Upload Route.
    It pretends to process a file, waits 1.5s, then unlocks the faculty dashboard.
    """
    # Security Check
    if session.get('role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Unauthorized'})

    faculty_id = request.form.get('faculty_id')
    
    # 1. Simulate Processing Delay (The "Fake" Loading)
    time.sleep(1.5) 
    
    # 2. UNLOCK THE SCHEDULE IN DATABASE
    # We change 'is_active' from 0 to 1
    conn = get_db_connection()
    conn.execute('UPDATE faculty SET is_active = 1 WHERE id = ?', (faculty_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success', 'message': 'Schedule activated successfully!'})


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)