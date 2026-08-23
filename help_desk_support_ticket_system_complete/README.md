# Help Desk / Support Ticket System

A Flask + SQLite real-world style support ticket application.

## Current Features

### Web Application
- User registration
- Login and logout
- Session-based access
- Create support tickets
- View own tickets
- View ticket details
- Add comments
- SQLite database
- Parameterized SQL
- commit / rollback
- Database error handling

### REST API
- GET all tickets
- GET ticket by ID
- POST ticket
- PUT ticket
- PATCH ticket
- DELETE ticket
- JSON responses
- Request JSON using request.get_json()
- HTTP status codes
- Basic API error handling
- Postman testing

## Run

Create a virtual environment:

python -m venv venv

Windows:

venv\Scripts\activate

Install Flask:

pip install -r requirements.txt

Run:

python app.py

Open:

http://127.0.0.1:5000

## REST API Endpoints

GET:
http://127.0.0.1:5000/api/tickets

GET one:
http://127.0.0.1:5000/api/tickets/1

POST:
http://127.0.0.1:5000/api/tickets

Example JSON:

{
    "user_id": 1,
    "title": "Laptop Wi-Fi issue",
    "description": "Wi-Fi is not connecting",
    "priority": "high"
}

PUT:
http://127.0.0.1:5000/api/tickets/1

Example JSON:

{
    "title": "Laptop Wi-Fi issue",
    "description": "Wi-Fi is still not connecting",
    "priority": "high",
    "status": "in_progress"
}

PATCH:

http://127.0.0.1:5000/api/tickets/1

Example JSON:

{
    "status": "resolved"
}

DELETE:

http://127.0.0.1:5000/api/tickets/1

## Important

This version intentionally keeps the architecture simple so that the code uses concepts already learned in the Flask Modules rather than introducing Blueprints, application factories, service layers, or other advanced architecture.
