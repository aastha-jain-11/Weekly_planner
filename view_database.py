from app import app, User, Task
import os

try:
    from tabulate import tabulate
except ImportError:
    print("Installing tabulate package...")
    os.system("pip install tabulate")
    from tabulate import tabulate

print("=" * 80)
print("WEEKLY PLANNER DATABASE CONTENTS")
print("=" * 80)

with app.app_context():
    # Show Users
    print("\n📋 USERS TABLE:")
    print("-" * 80)
    users = User.query.all()
    if users:
        user_data = [[user.id, user.username] for user in users]
        print(tabulate(user_data, headers=['ID', 'Username'], tablefmt='grid'))
    else:
        print("No users found")

    # Show Tasks
    print("\n✅ TASKS TABLE:")
    print("-" * 80)
    tasks = Task.query.order_by(Task.date).all()
    if tasks:
        task_data = [[
            task.id,
            task.user.username,
            task.title,
            task.description,
            task.date,
            'Yes' if task.completed else 'No'
        ] for task in tasks]
        print(tabulate(task_data, headers=['Task ID', 'User', 'Title', 'Description', 'Date', 'Completed'], tablefmt='grid'))
    else:
        print("No tasks found")

    # Summary Statistics
    print("\n📊 SUMMARY:")
    print("-" * 80)
    user_count = User.query.count()
    task_count = Task.query.count()
    completed_count = Task.query.filter_by(completed=True).count()

    print(f"Total Users: {user_count}")
    print(f"Total Tasks: {task_count}")
    print(f"Completed Tasks: {completed_count}")
    print(f"Pending Tasks: {task_count - completed_count}")
