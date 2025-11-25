import sqlite3
import os
from models import create_tables, get_db
from auth import get_password_hash

# Test database creation and basic functionality
print("Testing database setup...")

try:
    # Create tables
    create_tables()
    print("✅ Database tables created successfully")
    
    # Test database connection
    db = next(get_db())
    print("✅ Database connection successful")
    
    # Test password hashing
    test_password = "testpassword123"
    hashed = get_password_hash(test_password)
    print(f"✅ Password hashing works: {hashed[:20]}...")
    
    db.close()
    print("✅ All database tests passed!")
    
except Exception as e:
    print(f"❌ Database error: {e}")
    import traceback
    traceback.print_exc()