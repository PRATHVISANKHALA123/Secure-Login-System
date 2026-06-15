import sqlite3
from flask import Flask, request, render_template_string, redirect, session, url_for
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.secret_key = 'super_secret_security_key_for_sessions'
bcrypt = Bcrypt(app)

# ==================== DATABASE SETUP ====================
def init_db():
    """Initializes the secure SQLite database and creates the user table."""
    conn = sqlite3.connect('secure_user_system.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# ==================== HTML TEMPLATES (In-line UI) ====================
# HTML and CSS layout combined together to avoid creating extra files
BASE_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Secure Login System</title>
    <style>
        body { font-family: 'Arial', sans-serif; background-color: #f4f6f9; margin: 0; padding: 0; display: flex; justify-content: center; align-items: center; height: 100vh; }
        .container { background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 360px; text-align: center; }
        h2 { color: #2c3e50; margin-bottom: 20px; }
        input[type="text"], input[type="password"] { width: 100%; padding: 10px; margin: 10px 0; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
        button { width: 100%; padding: 10px; background-color: #1a73e8; color: white; border: none; border-radius: 4px; font-size: 16px; cursor: pointer; }
        button:hover { background-color: #1557b0; }
        .msg { padding: 10px; margin-bottom: 15px; border-radius: 4px; font-size: 14px; }
        .error { background-color: #fce8e6; color: #c5221f; }
        .success { background-color: #e6f4ea; color: #137333; }
        a { color: #1a73e8; text-decoration: none; font-size: 14px; display: inline-block; margin-top: 15px; }
    </style>
</head>
<body>
    <div class="container">
        {% if msg %} <div class="msg {{ 'error' if 'Invalid' in msg or 'exists' in msg else 'success' }}">{{ msg }}</div> {% endif %}
        {{ content | safe }}
    </div>
</body>
</html>
'''

# ==================== APPLICATION ROUTES ====================

@app.route('/')
def home():
    """Renders Dashboard if logged in, otherwise redirects to Login."""
    if 'username' in session:
        dashboard_html = f'''
            <h2>Welcome, {session['username']}!</h2>
            <p style="color: #5f6368;">You have successfully bypassed unauthorized threats via session token validation.</p>
            <form action="/logout" method="POST"><button type="submit" style="background-color: #d93025;">Secure Logout</button></form>
        '''
        return render_template_string(BASE_TEMPLATE, content=dashboard_html)
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handles secure user registration using bcrypt hashing."""
    msg = None
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        
        if username and password:
            # Password Hashing using Bcrypt (Requirement 1)
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            
            try:
                conn = sqlite3.connect('secure_user_system.db')
                cursor = conn.cursor()
                # Parameterized Query to prevent SQL Injection (Requirement 2)
                cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_password))
                conn.commit()
                conn.close()
                return render_template_string(BASE_TEMPLATE, msg="Registration Successful! Please Login.", content='<a href="/login">Go to Login</a>')
            except sqlite3.IntegrityError:
                msg = "Username already exists!"
        else:
            msg = "Fields cannot be empty!"
            
    register_html = '''
        <h2>User Registration</h2>
        <form method="POST">
            <input type="text" name="username" placeholder="Create Username" required autocomplete="off">
            <input type="password" name="password" placeholder="Create Password" required>
            <button type="submit">Register Account</button>
        </form>
        <a href="/login">Already have an account? Login</a>
    '''
    return render_template_string(BASE_TEMPLATE, msg=msg, content=register_html)


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Validates user authorization credentials securely via safe queries."""
    msg = None
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        
        conn = sqlite3.connect('secure_user_system.db')
        cursor = conn.cursor()
        # Secure query parameter structure preventing SQL Manipulation
        cursor.execute("SELECT password FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        
        if row and bcrypt.check_password_hash(row[0], password):
            # Session Management initiation (Requirement 3)
            session['username'] = username
            return redirect(url_for('home'))
        else:
            msg = "Invalid Username or Password!"
            
    login_html = '''
        <h2>Secure User Login</h2>
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required autocomplete="off">
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Secure Login</button>
        </form>
        <a href="/register">Don't have an account? Register</a>
    '''
    return render_template_string(BASE_TEMPLATE, msg=msg, content=login_html)


@app.route('/logout', methods=['POST'])
def logout():
    """Destroys current authenticated session cookie state."""
    session.pop('username', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    # Runs local server on port 5000
    app.run(debug=True, port=5000)