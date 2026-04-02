from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:data123@localhost:5432/weekly_planner'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    tasks = db.relationship('Task', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    day = db.Column(db.Integer, nullable=False)  # 0=Monday, 6=Sunday
    date = db.Column(db.Date, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    priority = db.Column(db.String(20), default='medium')  # low, medium, high
    category = db.Column(db.String(50), default='personal')  # work, personal, health, etc.
    estimated_time = db.Column(db.Integer, default=0)  # in minutes
    notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not username or not password:
            return render_template('register.html', error='Username and password required')

        if password != confirm_password:
            return render_template('register.html', error='Passwords do not match')

        if User.query.filter_by(username=username).first():
            return render_template('register.html', error='Username already exists')

        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid username or password')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get the start of the week (Monday)
    today = datetime.now().date()
    start_of_week = today - timedelta(days=today.weekday())
    
    # Get all tasks for the current week
    tasks = Task.query.filter_by(user_id=current_user.id).filter(
        Task.date >= start_of_week,
        Task.date < start_of_week + timedelta(days=7)
    ).all()

    # Organize tasks by day
    week_tasks = {i: [] for i in range(7)}
    for task in tasks:
        day_index = task.date.weekday()
        week_tasks[day_index].append(task)

    # Sort tasks by day
    week_data = []
    for i in range(7):
        date = start_of_week + timedelta(days=i)
        day_name = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][i]
        week_data.append({
            'date': date,
            'day_name': day_name,
            'tasks': week_tasks[i],
            'day_index': i
        })

    return render_template('dashboard.html', week_data=week_data)

@app.route('/api/tasks', methods=['POST'])
@login_required
def add_task():
    data = request.get_json()
    
    try:
        date = datetime.strptime(data.get('date'), '%Y-%m-%d').date()
        task = Task(
            user_id=current_user.id,
            title=data.get('title'),
            description=data.get('description', ''),
            date=date,
            day=date.weekday(),
            priority=data.get('priority', 'medium'),
            category=data.get('category', 'personal'),
            notes=data.get('notes', ''),
            estimated_time=data.get('estimated_time', 0)
        )
        db.session.add(task)
        db.session.commit()
        return jsonify({'success': True, 'task_id': task.id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/tasks/<int:task_id>/toggle', methods=['PUT'])
@login_required
def toggle_task(task_id):
    try:
        task = Task.query.get(task_id)

        if not task:
            return jsonify({'success': False, 'error': 'Task not found'}), 404

        if task.user_id != current_user.id:
            return jsonify({'success': False, 'error': 'Unauthorized access to task'}), 403

        task.completed = not task.completed
        db.session.commit()
        return jsonify({'success': True, 'completed': task.completed})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    task = Task.query.get(task_id)
    
    if not task or task.user_id != current_user.id:
        return jsonify({'success': False, 'error': 'Task not found'}), 404

    db.session.delete(task)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
@login_required
def update_task(task_id):
    task = Task.query.get(task_id)
    
    if not task or task.user_id != current_user.id:
        return jsonify({'success': False, 'error': 'Task not found'}), 404

    try:
        data = request.get_json()
        
        if 'title' in data:
            task.title = data['title']
        if 'description' in data:
            task.description = data['description']
        if 'priority' in data:
            task.priority = data['priority']
        if 'category' in data:
            task.category = data['category']
        if 'notes' in data:
            task.notes = data['notes']
        if 'estimated_time' in data:
            task.estimated_time = data['estimated_time']
            
        db.session.commit()
        return jsonify({'success': True, 'task': {
            'id': task.id,
            'title': task.title,
            'description': task.description,
            'priority': task.priority,
            'category': task.category,
            'notes': task.notes,
            'estimated_time': task.estimated_time
        }})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
