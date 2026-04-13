from flask import Flask, render_template, request, redirect, session
from models import db, User, Event, Registration
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'secret123'

db.init_app(app)

with app.app_context():
    db.create_all()
with app.app_context():
    db.create_all()

    admin = User.query.filter_by(username="admin").first()
    if not admin:
        admin = User(
            username="admin",
            password=generate_password_hash("admin123"),
            role="admin"
        )
        db.session.add(admin)
        db.session.commit()

@app.route('/')
def index():
    events = Event.query.all()
    return render_template('index.html', events=events)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return "Username already exists!"

        hashed_password = generate_password_hash(password)

        user = User(username=username, password=hashed_password)
        db.session.add(user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            return redirect('/')
        else:
            return "Invalid credentials"

    return render_template('login.html')
@app.route('/create_event', methods=['GET', 'POST'])
def create_event():
    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])
    if user.role != "admin":
        return "Access Denied"

    if request.method == 'POST':
        event = Event(
            name=request.form['name'],
            date=request.form['date'],
            location=request.form['location'],
            capacity=int(request.form['capacity']),
            booked=0
        )
        db.session.add(event)
        db.session.commit()
        return redirect('/')

    return render_template('create_event.html')
@app.route('/register_event/<int:event_id>')
def register_event(event_id):
    if 'user_id' not in session:
        return redirect('/login')

    event = Event.query.get(event_id)

    # Check if full
    if event.booked >= event.capacity:
        return "Sorry, Event is Full"

    # Prevent duplicate registration
    existing = Registration.query.filter_by(
        user_id=session['user_id'],
        event_id=event_id
    ).first()

    if existing:
        return "Already Registered"

    # Register user
    reg = Registration(
        user_id=session['user_id'],
        event_id=event_id
    )

    event.booked += 1

    db.session.add(reg)
    db.session.commit()

    return redirect('/')
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')
@app.route('/dashboard')
def dashboard():
    total_users = User.query.count()
    total_events = Event.query.count()
    total_registrations = Registration.query.count()

    events = Event.query.all()

    return render_template(
        'dashboard.html',
        total_users=total_users,
        total_events=total_events,
        total_registrations=total_registrations,
        events=events)
@app.route('/clear')
def clear():
    session.clear()
    return "Session cleared"
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)