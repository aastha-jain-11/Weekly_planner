"""
Database migration script to add new columns to Task table
Run this once to update existing database schema
"""
from app import app, db
from sqlalchemy import text

def migrate_database():
    """Add new columns to task table"""
    with app.app_context():
        try:
            # Using SQLAlchemy to execute raw SQL
            db.session.execute(text('''
                ALTER TABLE task
                ADD COLUMN IF NOT EXISTS priority VARCHAR(20) DEFAULT 'medium',
                ADD COLUMN IF NOT EXISTS category VARCHAR(50) DEFAULT 'personal',
                ADD COLUMN IF NOT EXISTS estimated_time INTEGER DEFAULT 0,
                ADD COLUMN IF NOT EXISTS notes TEXT DEFAULT '';
            '''))
            db.session.commit()
            print("✅ Database migration successful!")
            print("✅ Added columns: priority, category, estimated_time, notes")
        except Exception as e:
            db.session.rollback()
            print(f"❌ Migration failed: {e}")
            raise

if __name__ == '__main__':
    print("Starting database migration...")
    migrate_database()
