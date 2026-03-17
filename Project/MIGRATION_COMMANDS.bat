REM COMPLETE WORKING MIGRATION SCRIPT FOR TO RISE
REM Windows Batch Version

REM ============================================================
REM STEP 1: RESET DATABASE (SAFE - Creates backup)
REM ============================================================
REM 1. Backup current database
copy db.sqlite3 db.sqlite3.backup

REM 2. Delete old database
del db.sqlite3

REM 3. Delete old migrations (ONLY for development)
REM For users app:
cd users\migrations
del 0001_initial.py 2>NUL
del /S 0002_*.py 2>NUL
del /S 0003_*.py 2>NUL
cd ..\..

REM For courses app:
cd courses\migrations
del 0001_initial.py 2>NUL
del /S 0002_*.py 2>NUL
del /S 0003_*.py 2>NUL
del /S 0004_*.py 2>NUL
del /S 0005_*.py 2>NUL
del /S 0006_*.py 2>NUL
del /S 0007_*.py 2>NUL
del /S 0008_*.py 2>NUL
cd ..\..

REM For core app:
cd core\migrations
del 0001_initial.py 2>NUL
del /S 0002_*.py 2>NUL
cd ..\..

REM ============================================================
REM STEP 2: CREATE FRESH MIGRATIONS
REM ============================================================
python manage.py makemigrations users
python manage.py makemigrations courses
python manage.py makemigrations core

REM ============================================================
REM STEP 3: APPLY MIGRATIONS
REM ============================================================
python manage.py migrate

REM ============================================================
REM STEP 4: CREATE SUPERUSER (follow prompts)
REM ============================================================
python manage.py createsuperuser

REM ============================================================
REM STEP 5: RUN DEVELOPMENT SERVER
REM ============================================================
python manage.py runserver

REM ============================================================
REM DONE! Access:
REM - Admin: http://127.0.0.1:8000/admin/
REM - Dashboard: http://127.0.0.1:8000/courses/
REM - Login: http://127.0.0.1:8000/auth/login/
REM ============================================================
