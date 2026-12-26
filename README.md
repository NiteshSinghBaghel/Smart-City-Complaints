# Smart City Complaint System

A simple, functional Django web application for registering and managing civic complaints (MCA Minor Project).

## Technology Stack

- **Backend:** Python, Django 6
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3, Bootstrap 5, Bootstrap Icons
- **Template Engine:** Django Templates

## Setup & Run Instructions

1. **Navigate to the project directory:**
   ```bash
   cd SmartCityComplaint
   ```

2. **Activate the virtual environment:**
   ```bash
   source venv/bin/activate
   ```
   *(If setting up from scratch: `python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`)*

3. **Apply database migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create an administrator (superuser) account:**
   ```bash
   python manage.py createsuperuser
   ```

5. **Run the development server:**
   ```bash
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000/ in your browser.

6. **Run automated tests:**
   ```bash
   python manage.py test -v 2
   ```
