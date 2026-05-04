@echo off
echo ==========================================
echo BIOMETRIC PROJECT SETUP AND RUN
echo ==========================================
echo.

echo [1/4] Creating Virtual Environment...
python -m venv venv
call venv\Scripts\activate.bat

echo [2/4] Installing Requirements...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo [3/4] Preparing Local Database...
python manage.py makemigrations
python manage.py migrate

echo [4/4] Starting the Cloud Server Locally...
echo ==========================================
echo SERVER IS RUNNING! Open a new terminal to run the client test scripts.
echo ==========================================
python manage.py runserver
pause
