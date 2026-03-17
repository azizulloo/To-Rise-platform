#!/bin/bash
# COMPLETE WORKING MIGRATION SCRIPT FOR TO RISE

# ============================================================
# STEP 1: RESET DATABASE (SAFE - Creates backup)
# ============================================================
# 1. Backup current database
copy db.sqlite3 db.sqlite3.backup

# 2. Delete old database
del db.sqlite3

# 3. Delete old migrations (ONLY for development)
# For users app:
del users\migrations\0001_initial.py
del users\migrations\0002_*.py
# For courses app:
del courses\migrations\0001_initial.py
del courses\migrations\0002_*.py
del courses\migrations\0003_*.py
del courses\migrations\0004_*.py
del courses\migrations\0005_*.py
del courses\migrations\0006_*.py
del courses\migrations\0007_*.py
del courses\migrations\0008_*.py

# Keep only __init__.py in migrations folders

# ============================================================
# STEP 2: CREATE NEW MIGRATIONS
# ============================================================
python manage.py makemigrations users
python manage.py makemigrations courses
python manage.py makemigrations core

# ============================================================
# STEP 3: APPLY MIGRATIONS
# ============================================================
python manage.py migrate

# ============================================================
# STEP 4: CREATE SUPERUSER
# ============================================================
# Run this and enter credentials when prompted:
python manage.py createsuperuser

# ============================================================
# STEP 5: TEST SERVER
# ============================================================
python manage.py runserver

# ============================================================
# DONE! Access:
# - Admin: http://127.0.0.1:8000/admin/
# - Dashboard: http://127.0.0.1:8000/courses/
# - Login: http://127.0.0.1:8000/auth/login/
# ============================================================
