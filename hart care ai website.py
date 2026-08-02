from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import pickle
import numpy as np
import os

app = Flask(__name__)
app.secret_key = "super_secret_key"  # in production, use a secure secret key

# Load ML Model
if os.path.exists("model.pkl"):
    model = pickle.load(open("model.pkl", "rb"))
else:
    model = None

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            age REAL, sex REAL, cp REAL, trestbps REAL, chol REAL, 
            fbs REAL, restecg REAL, thalach REAL, exang REAL, 
            oldpeak REAL, slope REAL, ca REAL, thal REAL,
            result TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()

# Initialize DB on start
init_db()

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', 
                         (username, hashed_password))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists!', 'danger')
        finally:
            conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login to access the dashboard.', 'warning')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    predictions = conn.execute('SELECT * FROM predictions WHERE user_id = ? ORDER BY timestamp DESC', 
                               (session['user_id'],)).fetchall()
    conn.close()
    
    return render_template('dashboard.html', username=session['username'], predictions=predictions)

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'user_id' not in session:
        flash('Please login to use the prediction tool.', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        if not model:
            flash('Machine Learning Model is missing. Cannot predict.', 'danger')
            return redirect(url_for('dashboard'))
            
        try:
            # Extract inputs
            feature_names = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", 
                             "thalach", "exang", "oldpeak", "slope", "ca", "thal"]
            
            features_dict = {name: float(request.form[name]) for name in feature_names}
            features_list = [features_dict[name] for name in feature_names]
            final_features = [np.array(features_list)]
            
            # Predict
            prediction = model.predict(final_features)
            
            disease_map = {
                0: "No Heart Disease",
                1: "Coronary Artery Disease",
                2: "Arrhythmia",
                3: "Cardiomyopathy",
                4: "Heart Valve Disease",
                5: "Congestive Heart Failure"
            }
            
            risk_map = {
                0: "Low",
                1: "High",
                2: "Medium",
                3: "High",
                4: "Medium",
                5: "High"
            }
            
            rec_map = {
                0: "Maintain a healthy lifestyle with regular exercise and a balanced diet.",
                1: "Consult a cardiologist immediately. Adopt a heart-healthy diet and avoid smoking.",
                2: "Monitor your heart rate and avoid caffeine/alcohol. Seek medical evaluation.",
                3: "Limit salt intake, manage stress, and schedule a specialist appointment.",
                4: "Follow up with an echocardiogram. Avoid strenuous activities until cleared.",
                5: "Seek emergency care or specialized treatment. Strictly adhere to prescribed medications and diet."
            }
            
            pred_class = int(prediction[0])
            result_text = disease_map.get(pred_class, "Unknown Condition")
            risk_level = risk_map.get(pred_class, "Unknown")
            recommendation = rec_map.get(pred_class, "Please consult a doctor.")
                
            # Save to Database
            conn = get_db_connection()
            conn.execute('''
                INSERT INTO predictions (user_id, age, sex, cp, trestbps, chol, fbs, restecg, 
                                         thalach, exang, oldpeak, slope, ca, thal, result)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (session['user_id'], features_dict['age'], features_dict['sex'], features_dict['cp'], 
                  features_dict['trestbps'], features_dict['chol'], features_dict['fbs'], 
                  features_dict['restecg'], features_dict['thalach'], features_dict['exang'], 
                  features_dict['oldpeak'], features_dict['slope'], features_dict['ca'], 
                  features_dict['thal'], result_text))
            conn.commit()
            conn.close()
            
            # Pass prediction details to result page
            return render_template('result.html', result=result_text, features=features_dict, risk_level=risk_level, recommendation=recommendation)
            
        except Exception as e:
            flash(f'Error making prediction: {str(e)}', 'danger')
            return redirect(url_for('predict'))

    return render_template('predict.html')

if __name__ == "__main__":
    app.run(debug=True)