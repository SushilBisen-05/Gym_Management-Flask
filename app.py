from flask import Flask, render_template, request, redirect, session, url_for, flash
import pymysql

app = Flask(__name__)
app.secret_key = "library_secret_key"

# --- Database Connection Helper ---
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="root", # Apna MySQL password yahan likhein (e.g., pitusql)
        database="gym_app_db",
        cursorclass=pymysql.cursors.DictCursor # Data ko dictionary format mein lane ke liye
    )

@app.route('/')
def index():
    if 'gym_user' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        u = request.form.get('username')
        p = request.form.get('password')
        
        db = get_db_connection()
        cursor = db.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (u, p))
            db.commit()
            flash("Registration Successful! Please Login.")
            return redirect(url_for('login'))
        except Exception as e:
            flash("Username already exists or Database Error!")
        finally:
            cursor.close()
            db.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u = request.form.get('username')
        p = request.form.get('password')
        
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("SELECT username FROM users WHERE username=%s AND password=%s", (u, p))
        user = cursor.fetchone()
        cursor.close()
        db.close()
        
        if user:
            session['gym_user'] = user['username']
            return redirect(url_for('dashboard'))
        flash("Invalid Credentials!")
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'gym_user' not in session: 
        return redirect(url_for('login'))
    
    db = get_db_connection()
    cursor = db.cursor()
    # User ke specific goals fetch karna
    cursor.execute("SELECT id, user_name, exercise, target_reps FROM workout_goals WHERE user_name=%s ORDER BY id DESC", [session['gym_user']])
    goals = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('dashboard.html', goals=goals)

@app.route('/add_goal', methods=['POST'])
def add_goal():
    if 'gym_user' in session:
        ex = request.form.get('exercise')
        reps = request.form.get('reps')
        
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("INSERT INTO workout_goals (user_name, exercise, target_reps) VALUES (%s, %s, %s)", 
                       (session['gym_user'], ex, reps))
        db.commit()
        cursor.close()
        db.close()
        flash("Workout Added Successfully!")
    return redirect(url_for('dashboard'))

@app.route('/complete_goal/<int:id>')
def complete_goal(id):
    if 'gym_user' in session:
        db = get_db_connection()
        cursor = db.cursor()
        # Security ke liye user_name bhi check kar rahe hain
        cursor.execute("DELETE FROM workout_goals WHERE id=%s AND user_name=%s", (id, session['gym_user']))
        db.commit()
        cursor.close()
        db.close()
        flash("Boom! Workout Completed! Keep Grinding 🔥")
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Hospital app 5000 par chal raha hoga, isliye ise 5001 par rakha hai
    app.run(debug=True, port=5001)