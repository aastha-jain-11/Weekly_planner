# Weekly Planner Web Application

A web-based weekly planner application built with Python, Flask, HTML, and CSS. Users can create accounts, log in, and manage their weekly tasks with an intuitive interface.

## Features

- **User Authentication**: Secure login and registration system
- **Weekly Dashboard**: View and manage tasks for the entire week
- **Task Management**: Add, complete, and delete tasks for each day
- **Strike-through**: Completed tasks are marked with a strikethrough and visual indicator
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Persistent Storage**: All tasks and user data are stored in SQLite database

## Project Structure

```
Weekly_Planner/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── planner.db            # SQLite database (created automatically)
├── templates/
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   └── dashboard.html    # Main dashboard with weekly tasks
└── static/
    ├── css/
    │   └── style.css     # Application styling
    └── js/
        └── script.js     # JavaScript for task interactions
```

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Setup Steps

1. **Navigate to the project directory**:
   ```bash
   cd Weekly_Planner
   ```

2. **Create a virtual environment** (optional but recommended):
   ```bash
   # On Windows
   python -m venv venv
   venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   python app.py
   ```

5. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

## Usage

### Creating an Account
1. Click on "Register here" on the login page
2. Enter a username and password
3. Confirm your password and click "Register"
4. You'll be redirected to the login page

### Logging In
1. Enter your username and password
2. Click "Login"
3. You'll be taken to your weekly dashboard

### Managing Tasks

**Adding a Task**:
1. Find the day you want to add a task to
2. Enter the task in the text field
3. Click the "+" button or press Enter
4. The task will appear in that day's list

**Completing a Task**:
1. Check the checkbox next to a task
2. The task will be marked as completed (strikethrough and grayed out)
3. Uncheck to mark as incomplete

**Deleting a Task**:
1. Click the "×" button on the right side of a task
2. Confirm the deletion
3. The task will be removed

**Viewing Your Week**:
- All tasks for the current week are displayed in a 7-day grid
- Each day shows Monday through Sunday with the date
- Tasks persist across sessions

### Logging Out
- Click the "Logout" button in the top right corner
- You'll be redirected to the login page

## Configuration

### Change Secret Key
For production use, change the `SECRET_KEY` in `app.py`:
```python
app.config['SECRET_KEY'] = 'your-unique-secret-key-here'
```

### Database
- The application uses SQLite for data storage
- Database file: `planner.db` (created automatically on first run)
- No additional database setup required

## Technologies Used

- **Backend**: Flask, Flask-SQLAlchemy, Flask-Login
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Security**: Werkzeug password hashing

## Tips

- Tasks are automatically organized by the current week (Monday-Sunday)
- Next week's tasks can be added by selecting the appropriate dates
- All data is user-specific and secure
- The application is mobile-responsive for on-the-go planning

## Troubleshooting

**"Address already in use" error**:
- The port 5000 is already in use. Change the port in `app.py`:
  ```python
  if __name__ == '__main__':
      with app.app_context():
          db.create_all()
      app.run(debug=True, port=5001)
  ```

**Database errors**:
- Delete `planner.db` and restart the application to reset the database

**Tasks not saving**:
- Make sure you're logged in
- Check browser console for errors (F12)
- Ensure the Flask server is running

## Future Enhancements

- Email reminders for tasks
- Task categories/priorities
- Recurring tasks
- Task due times
- Dark mode
- Cloud synchronization
- Mobile app

## License

This project is open source and available for personal and educational use.
