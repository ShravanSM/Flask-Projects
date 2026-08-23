from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

DATABASE = "helpdesk.db"


# ---------------- DATABASE ----------------

def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'medium',
            status TEXT NOT NULL DEFAULT 'open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            comment TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (ticket_id) REFERENCES tickets(id)
        )
    """)

    connection.commit()
    connection.close()


# ---------------- WEB APPLICATION ----------------

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        if not name or not email or not password:
            return "All fields are required", 400

        connection = get_connection()

        try:
            connection.execute("""
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
            """, (name, email, password))

            connection.commit()

        except sqlite3.IntegrityError:
            connection.rollback()
            connection.close()
            return "Email already registered", 400

        connection.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        connection = get_connection()

        user = connection.execute("""
            SELECT * FROM users
            WHERE email = ? AND password = ?
        """, (email, password)).fetchone()

        connection.close()

        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["role"] = user["role"]

            return redirect(url_for("dashboard"))

        return "Invalid email or password", 401

    return render_template("login.html")


@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_connection()

    tickets = connection.execute("""
        SELECT tickets.*, users.name
        FROM tickets
        JOIN users ON tickets.user_id = users.id
        WHERE tickets.user_id = ?
        ORDER BY tickets.id DESC
    """, (session["user_id"],)).fetchall()

    connection.close()

    return render_template("dashboard.html", tickets=tickets)


@app.route("/tickets/create", methods=["GET", "POST"])
def create_ticket():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        title = request.form.get("title")
        description = request.form.get("description")
        priority = request.form.get("priority")

        if not title or not description:
            return "Title and description are required", 400

        connection = get_connection()

        try:
            connection.execute("""
                INSERT INTO tickets
                (user_id, title, description, priority)
                VALUES (?, ?, ?, ?)
            """, (
                session["user_id"],
                title,
                description,
                priority
            ))

            connection.commit()

        except Exception:
            connection.rollback()
            connection.close()
            return "Unable to create ticket", 500

        connection.close()

        return redirect(url_for("dashboard"))

    return render_template("create_ticket.html")


@app.route("/tickets/<int:ticket_id>")
def ticket_detail(ticket_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_connection()

    ticket = connection.execute("""
        SELECT tickets.*, users.name
        FROM tickets
        JOIN users ON tickets.user_id = users.id
        WHERE tickets.id = ? AND tickets.user_id = ?
    """, (ticket_id, session["user_id"])).fetchone()

    if ticket is None:
        connection.close()
        return "Ticket not found", 404

    comments = connection.execute("""
        SELECT comments.*, users.name
        FROM comments
        JOIN users ON comments.user_id = users.id
        WHERE comments.ticket_id = ?
        ORDER BY comments.id
    """, (ticket_id,)).fetchall()

    connection.close()

    return render_template(
        "ticket_detail.html",
        ticket=ticket,
        comments=comments
    )


@app.route("/tickets/<int:ticket_id>/comment", methods=["POST"])
def add_comment(ticket_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    comment = request.form.get("comment")

    if not comment:
        return "Comment cannot be empty", 400

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO comments
            (ticket_id, user_id, comment)
            VALUES (?, ?, ?)
        """, (
            ticket_id,
            session["user_id"],
            comment
        ))

        connection.commit()

    except Exception:
        connection.rollback()
        connection.close()
        return "Unable to add comment", 500

    connection.close()

    return redirect(url_for("ticket_detail", ticket_id=ticket_id))


# ---------------- REST API ----------------

@app.route("/api/tickets", methods=["GET"])
def api_get_tickets():

    connection = get_connection()

    tickets = connection.execute("""
        SELECT * FROM tickets
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    result = []

    for ticket in tickets:
        result.append({
            "id": ticket["id"],
            "user_id": ticket["user_id"],
            "title": ticket["title"],
            "description": ticket["description"],
            "priority": ticket["priority"],
            "status": ticket["status"],
            "created_at": ticket["created_at"]
        })

    return jsonify({
        "tickets": result
    }), 200


@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
def api_get_ticket(ticket_id):

    connection = get_connection()

    ticket = connection.execute("""
        SELECT * FROM tickets
        WHERE id = ?
    """, (ticket_id,)).fetchone()

    connection.close()

    if ticket is None:
        return jsonify({
            "message": "Ticket not found"
        }), 404

    return jsonify({
        "id": ticket["id"],
        "user_id": ticket["user_id"],
        "title": ticket["title"],
        "description": ticket["description"],
        "priority": ticket["priority"],
        "status": ticket["status"],
        "created_at": ticket["created_at"]
    }), 200


@app.route("/api/tickets", methods=["POST"])
def api_create_ticket():

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "JSON request body is required"
        }), 400

    if "user_id" not in data or "title" not in data or "description" not in data:
        return jsonify({
            "message": "user_id, title and description are required"
        }), 400

    priority = data.get("priority", "medium")

    if priority not in ["low", "medium", "high"]:
        return jsonify({
            "message": "Invalid priority"
        }), 400

    connection = get_connection()

    try:

        user = connection.execute("""
            SELECT id FROM users
            WHERE id = ?
        """, (data["user_id"],)).fetchone()

        if user is None:
            connection.close()

            return jsonify({
                "message": "User not found"
            }), 404

        cursor = connection.execute("""
            INSERT INTO tickets
            (user_id, title, description, priority)
            VALUES (?, ?, ?, ?)
        """, (
            data["user_id"],
            data["title"],
            data["description"],
            priority
        ))

        connection.commit()

        new_id = cursor.lastrowid

    except Exception:

        connection.rollback()
        connection.close()

        return jsonify({
            "message": "Internal server error"
        }), 500

    connection.close()

    return jsonify({
        "message": "Ticket created successfully",
        "id": new_id
    }), 201


@app.route("/api/tickets/<int:ticket_id>", methods=["PUT"])
def api_update_ticket(ticket_id):

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "JSON request body is required"
        }), 400

    required = ["title", "description", "priority", "status"]

    for field in required:
        if field not in data:
            return jsonify({
                "message": f"{field} is required"
            }), 400

    if data["priority"] not in ["low", "medium", "high"]:
        return jsonify({
            "message": "Invalid priority"
        }), 400

    if data["status"] not in ["open", "in_progress", "resolved", "closed"]:
        return jsonify({
            "message": "Invalid status"
        }), 400

    connection = get_connection()

    try:

        cursor = connection.execute("""
            UPDATE tickets
            SET title = ?,
                description = ?,
                priority = ?,
                status = ?
            WHERE id = ?
        """, (
            data["title"],
            data["description"],
            data["priority"],
            data["status"],
            ticket_id
        ))

        if cursor.rowcount == 0:
            connection.close()

            return jsonify({
                "message": "Ticket not found"
            }), 404

        connection.commit()

    except Exception:

        connection.rollback()
        connection.close()

        return jsonify({
            "message": "Internal server error"
        }), 500

    connection.close()

    return jsonify({
        "message": "Ticket updated successfully"
    }), 200


@app.route("/api/tickets/<int:ticket_id>", methods=["PATCH"])
def api_patch_ticket(ticket_id):

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "JSON request body is required"
        }), 400

    connection = get_connection()

    ticket = connection.execute("""
        SELECT * FROM tickets
        WHERE id = ?
    """, (ticket_id,)).fetchone()

    if ticket is None:
        connection.close()

        return jsonify({
            "message": "Ticket not found"
        }), 404

    title = data.get("title", ticket["title"])
    description = data.get("description", ticket["description"])
    priority = data.get("priority", ticket["priority"])
    status = data.get("status", ticket["status"])

    if priority not in ["low", "medium", "high"]:
        connection.close()

        return jsonify({
            "message": "Invalid priority"
        }), 400

    if status not in ["open", "in_progress", "resolved", "closed"]:
        connection.close()

        return jsonify({
            "message": "Invalid status"
        }), 400

    try:

        connection.execute("""
            UPDATE tickets
            SET title = ?,
                description = ?,
                priority = ?,
                status = ?
            WHERE id = ?
        """, (
            title,
            description,
            priority,
            status,
            ticket_id
        ))

        connection.commit()

    except Exception:

        connection.rollback()
        connection.close()

        return jsonify({
            "message": "Internal server error"
        }), 500

    connection.close()

    return jsonify({
        "message": "Ticket partially updated successfully"
    }), 200


@app.route("/api/tickets/<int:ticket_id>", methods=["DELETE"])
def api_delete_ticket(ticket_id):

    connection = get_connection()

    try:

        cursor = connection.execute("""
            DELETE FROM tickets
            WHERE id = ?
        """, (ticket_id,))

        if cursor.rowcount == 0:
            connection.close()

            return jsonify({
                "message": "Ticket not found"
            }), 404

        connection.commit()

    except Exception:

        connection.rollback()
        connection.close()

        return jsonify({
            "message": "Internal server error"
        }), 500

    connection.close()

    return jsonify({
        "message": "Ticket deleted successfully"
    }), 200


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
