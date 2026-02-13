from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Needed for flash messages

# Use absolute path for the database to ensure Apache can find it
DB = '/var/www/html/flaskapp/users.db'

# Ensure the uploads folder exists
UPLOAD_FOLDER = '/var/www/html/flaskapp/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------- ROUTES ----------

@app.route('/')
def index():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('username')
    password = request.form.get('password')
    firstname = request.form.get('firstname')
    lastname = request.form.get('lastname')
    email = request.form.get('email')
    address = request.form.get('address')
    
    # Handle the file upload and word count (Requirement 4e)
    file = request.files.get('file')
    word_count = 0
    if file and file.filename != '':
        content = file.read().decode('utf-8')
        word_count = len(content.split())
        # Save file to uploads folder
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.seek(0)
        file.save(filepath)

    # Hash password for security
    hashed_password = generate_password_hash(password)

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    try:
        # Inserting 7 values to match the table structure
        c.execute("INSERT INTO users (username, password, firstname, lastname, email, address, word_count) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (username, hashed_password, firstname, lastname, email, address, word_count))
        conn.commit()
    except Exception as e:
        print(f"Error: {e}")
        flash("Registration failed. Username might already exist.")
        return redirect(url_for('index'))
    finally:
        conn.close()
    
    return redirect(url_for('profile', username=username))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        user = c.fetchone()
        conn.close()
        
        # Fixed logic: Check if user exists BEFORE checking password
        if user and check_password_hash(user[2], password):
            return redirect(url_for('profile', username=username))
        else:
            flash("Invalid username or password")
            return redirect(url_for('login'))
            
    return render_template('login.html')

@app.route('/profile/<username>')
def profile(username):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=?", (username,))
    user = c.fetchone()
    conn.close()
    
    if not user:
        flash("User not found!")
        return redirect(url_for('index'))
    
    return render_template('profile.html', user=user)

@app.route('/download/<filename>')
def download_file(filename):
    # Requirement 4e.ii: Allow downloading the file
    return send_file(os.path.join(UPLOAD_FOLDER, filename), as_attachment=True)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
