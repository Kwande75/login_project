
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
 
app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a secure random key
 
# --- Database Setup ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
 
# --- User Model ---
class User(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
 
    def __repr__(self):
        return f'<User {self.username}>'
 
# --- Register Route ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username         = request.form.get('username', '').strip()
        email            = request.form.get('email', '').strip()
        password         = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
 
        # --- Validation ---
        if not username or not email or not password:
            flash('All fields are required.')
            return redirect(url_for('register'))
 
        if len(password) < 8:
            flash('Password must be at least 8 characters.')
            return redirect(url_for('register'))
 
        if password != confirm_password:
            flash('Passwords do not match.')
            return redirect(url_for('register'))
 
        if User.query.filter_by(username=username).first():
            flash('Username already taken.')
            return redirect(url_for('register'))
 
        if User.query.filter_by(email=email).first():
            flash('Email already registered.')
            return redirect(url_for('register'))
 
        # --- Save User ---
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
 
        flash('Account created successfully! Please log in.')
        return redirect(url_for('login'))
 
    return render_template('register.html')
 
# --- Login Route (placeholder) ---
@app.route('/login')
def login():
    return render_template('login.html')
 
# --- Create DB and run ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
 
