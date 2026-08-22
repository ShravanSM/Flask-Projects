import sqlite3

DATABASE = "database.db"


def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row 
    #it helps me access by column name ex student["name"],student["email"] instead of student[1]
    return connection


def init_db():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                course TEXT NOT NULL,
                age INTEGER NOT NULL
            )
        """)
        connection.commit()
    finally:
        connection.close()


def insert_student(name, email, course, age):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO students (name, email, course, age)
            VALUES (?, ?, ?, ?)
        """, (name, email, course, age))
        connection.commit()
        return True
    except sqlite3.IntegrityError:
        connection.rollback()
        return False
    finally:
        connection.close()


def get_students():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT id, name, email, course, age
            FROM students
            ORDER BY id
        """)
        return cursor.fetchall()
    finally:
        connection.close()


def get_student(student_id):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT id, name, email, course, age
            FROM students
            WHERE id = ?
        """, (student_id,))
        return cursor.fetchone()
    finally:
        connection.close()


def update_student(student_id, name, email, course, age):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE students
            SET name = ?, email = ?, course = ?, age = ?
            WHERE id = ?
        """, (name, email, course, age, student_id))

        if cursor.rowcount == 0:
            connection.rollback()
            return False

        connection.commit()
        return True
    except sqlite3.IntegrityError:
        connection.rollback()
        return False
    finally:
        connection.close()


def delete_student(student_id):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            DELETE FROM students
            WHERE id = ?
        """, (student_id,))

        if cursor.rowcount == 0:
            connection.rollback()
            return False

        connection.commit()
        return True
    finally:
        connection.close()
