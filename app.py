# Import Flask and its helper functions
from flask import Flask, request, session, redirect, url_for, flash, render_template

# Import MySQL connector for Flask
from flask_mysqldb import MySQL

# Import password hashing tools
from werkzeug.security import generate_password_hash, check_password_hash

from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

if __name__ == "__main__":
    app.run(debug=True)
    


# Create the Flask app
app = Flask(__name__)

# Secret key used to protect sessions (change this to something random)
app.secret_key = 'your_secret_key_here'

# --- MySQL Configuration ---
# The host where MySQL is running (localhost = your own computer)
app.config['MYSQL_HOST'] = 'localhost'

# Your MySQL username (usually 'root' by default)
app.config['MYSQL_USER'] = 'root'

app.config['MYSQL_USER'] = 'your_mysql_username'

# Your MySQL password (put your actual password here)
app.config['MYSQL_PASSWORD'] = 'your_mysql_password'

# The name of the database you created in Step 2
app.config['MYSQL_DB'] = 'myapp'

# Initialize the MySQL connection
mysql = MySQL(app)


# --- Login Route ---
# This route handles both loading the page (GET) and submitting the form (POST)
@app.route('/login', methods=['GET', 'POST'])
def login():

    # Check if the user submitted the form
    if request.method == 'POST':

        # Get the username and password from the form
        username = request.form['username']
        password = request.form['password']

        # Open a connection to the database
        cur = mysql.connection.cursor()

        # Search for the user in the database by username
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))

        # Fetch the result (returns one row or None if not found)
        user = cur.fetchone()

        # Close the database connection
        cur.close()

        # Check if the user exists AND the password matches the hashed one in the database
        if user and check_password_hash(user[2], password):

            # Save the user's ID and username in the session (keeps them logged in)
            session['user_id'] = user[0]
            session['username'] = user[1]

            # Redirect to the dashboard page
            return redirect(url_for('dashboard'))
        else:
            # Show an error message if login failed
            flash('Invalid username or password')

    # Load the login HTML page
    return render_template('login.html')


# --- Register Route ---
# This route handles creating a new user account
@app.route('/register', methods=['GET', 'POST'])
def register():

    # Check if the user submitted the registration form
    if request.method == 'POST':

        # Get the username from the form
        username = request.form['username']

        # Get the password and hash it before saving (never save plain text passwords!)
        password = generate_password_hash(request.form['password'])

        # Open a connection to the database
        cur = mysql.connection.cursor()

        # Insert the new user into the database
        cur.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))

        # Save the changes to the database
        mysql.connection.commit()

        # Close the database connection
        cur.close()

        # Show a success message
        flash('Account created! Please login.')

        # Redirect to the login page
        return redirect(url_for('login'))

    # Load the login HTML page for the register form
    return render_template('login.html')


# --- Dashboard Route ---
# This is a protected page — only logged in users can see it
@app.route('/dashboard')
def dashboard():

    # Check if the user is logged in by looking for user_id in the session
    if 'user_id' not in session:

        # If not logged in, send them back to the login page
        return redirect(url_for('login'))

    # If logged in, show a welcome message with a logout link
    return f"Welcome, {session['username']}! <a href='/logout'>Logout</a>"


# --- Logout Route ---
# This route logs the user out
@app.route('/logout')
def logout():

    # Clear all session data (forgets who was logged in)
    session.clear()

    # Redirect back to the login page
    return redirect(url_for('login'))


# --- Run the App ---
# This starts the Flask server when you run app.py directly
if __name__ == '__main__':

    # debug=True shows errors in the browser (turn this off in production!)
    app.run(debug=True)

