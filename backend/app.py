from flask import Flask, request, redirect
import mysql.connector
import os
import time

app = Flask(__name__)


def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "secret"),
        database=os.getenv("DB_NAME", "appdb")
    )


def init_db():
    for _ in range(30):
        try:
            db = get_db()
            cursor = db.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL
                )
            """)

            db.commit()
            cursor.close()
            db.close()
            return

        except mysql.connector.Error:
            time.sleep(2)

    raise Exception("Database is not ready")


@app.route("/", methods=["GET"])
def index():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT id, name FROM users")
    users = cursor.fetchall()

    cursor.close()
    db.close()

    html = """
    <html>
    <head>
        <title>Docker Compose Lab</title>
    </head>
    <body>
        <h1>Users</h1>

        <form method="POST" action="/add">
            <input type="text" name="name" placeholder="Enter name" required>
            <button type="submit">Add</button>
        </form>

        <h2>All Records</h2>
        <ul>
    """

    for user in users:
        html += f"<li>{user[0]} - {user[1]}</li>"

    html += """
        </ul>
    </body>
    </html>
    """

    return html


@app.route("/add", methods=["POST"])
def add_user():
    name = request.form["name"]

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO users (name) VALUES (%s)",
        (name,)
    )

    db.commit()

    cursor.close()
    db.close()

    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
