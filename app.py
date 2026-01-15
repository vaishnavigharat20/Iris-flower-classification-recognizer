from flask import Flask, render_template, request, redirect, url_for, session, flash
import pickle
import numpy as np

app = Flask(__name__)
app.secret_key = 'iris_intel_secure_key' # Change this to a random string

# Dummy user store (Note: This resets every time you restart the app)
users = {}

# Load ML model with Error Handling
try:
    with open('model/iris_model.pkl', 'rb') as f:
        model = pickle.load(f)
except FileNotFoundError:
    print("❌ Error: model/iris_model.pkl not found! Please run your training script first.")

# --- ROUTES ---

@app.route('/')
def home():
    if 'user' in session:
        # Get the name of the logged-in user to personalize the dashboard
        user_email = session['user']
        user_name = users.get(user_email, {}).get('name', 'Researcher')
        return render_template('index.html', user_name=user_name)
    return redirect(url_for('login'))

@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return redirect(url_for('login'))

    try:
        # 1. Capture specific form fields
        sl = request.form.get('sepal_length')
        sw = request.form.get('sepal_width')
        pl = request.form.get('petal_length')
        pw = request.form.get('petal_width')

        # 2. Convert to float array for the model
        features = [float(sl), float(sw), float(pl), float(pw)]
        final_features = np.array(features).reshape(1, -1)
        
        # 3. Make prediction
        prediction_id = model.predict(final_features)[0]
        species_list = ['Setosa', 'Versicolor', 'Virginica']
        result = species_list[prediction_id]

        # 4. Return the results PLUS the input values for the professional UI
        return render_template('result.html', 
                               prediction=result,
                               sepal_length=sl,
                               sepal_width=sw,
                               petal_length=pl,
                               petal_width=pw)

    except (ValueError, TypeError):
        flash("Invalid input. Please enter numerical values for all fields.", "error")
        return redirect(url_for('home'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if email in users:
            flash('This email is already registered.', 'error')
            return redirect(url_for('register'))

        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('register'))

        # Store user
        users[email] = {'name': name, 'password': password}
        session['user'] = email
        flash(f'Welcome aboard, {name}!', 'success')
        return redirect(url_for('home'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = users.get(email)
        if user and user['password'] == password:
            session['user'] = email
            flash('Access granted. Welcome back.', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials. Please try again.', 'error')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

if __name__ == "__main__":
    # Host 0.0.0.0 makes it accessible across your local network
    app.run(host='0.0.0.0', port=8080, debug=True)