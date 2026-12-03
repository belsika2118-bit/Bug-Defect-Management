
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DB_NAME = "bugtrack.db"

STATUSES = [
    "New",
    "Assigned",
    "Open",
    "Fixed",
    "Retest",
    "Closed",
    "Reopened",
    "Rejected",
    "Duplicate"
]

SEVERITIES = [
    "Critical",
    "High",
    "Medium",
    "Low"
]

PRIORITIES = [
    "P1 - Urgent",
    "P2 - High",
    "P3 - Medium",
    "P4 - Low"
]


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS bugs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            steps TEXT NOT NULL,
            expected TEXT NOT NULL,
            actual TEXT NOT NULL,
            severity TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'New',
            duplicate_of INTEGER,
            reopen_count INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def index():

    message = ""

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        steps = request.form.get("steps", "").strip()
        expected = request.form.get("expected", "").strip()
        actual = request.form.get("actual", "").strip()
        severity = request.form.get("severity", "")
        priority = request.form.get("priority", "")

        if not title or not description or not steps:
            message = "Title, description and steps are required!"

        elif not expected or not actual:
            message = "Expected and actual results are required!"

        elif severity not in SEVERITIES:
            message = "Select a valid severity!"

        elif priority not in PRIORITIES:
            message = "Select a valid priority!"

        else:
            conn = get_db()

            # Detect duplicate bug by exact title
            duplicate = conn.execute(
                """
                SELECT id FROM bugs
                WHERE LOWER(TRIM(title)) = LOWER(TRIM(?))
                AND status != 'Rejected'
                LIMIT 1
                """,
                (title,)
            ).fetchone()

            if duplicate:
                conn.execute("""
                    INSERT INTO bugs
                    (title, description, steps, expected, actual,
                     severity, priority, status, duplicate_of)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    title, description, steps, expected, actual,
                    severity, priority, "Duplicate", duplicate["id"]
                ))

                message = (
                    f"Duplicate bug detected! "
                    f"Original Bug ID: BUG-{duplicate['id']}"
                )

            else:
                conn.execute("""
                    INSERT INTO bugs
                    (title, description, steps, expected, actual,
                     severity, priority, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    title, description, steps, expected, actual,
                    severity, priority, "New"
                ))

                message = "Bug reported successfully!"

            conn.commit()
            conn.close()

    conn = get_db()

    bugs = conn.execute(
        "SELECT * FROM bugs ORDER BY id DESC"
    ).fetchall()

    total = len(bugs)

    open_count = conn.execute("""
        SELECT COUNT(*) FROM bugs
        WHERE status IN ('New', 'Assigned', 'Open', 'Reopened')
    """).fetchone()[0]

    closed_count = conn.execute("""
        SELECT COUNT(*) FROM bugs WHERE status = 'Closed'
    """).fetchone()[0]

    duplicate_count = conn.execute("""
        SELECT COUNT(*) FROM bugs WHERE status = 'Duplicate'
    """).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        bugs=bugs,
        message=message,
        statuses=STATUSES,
        severities=SEVERITIES,
        priorities=PRIORITIES,
        total=total,
        open_count=open_count,
        closed_count=closed_count,
        duplicate_count=duplicate_count
    )


@app.route("/update/<int:bug_id>", methods=["POST"])
def update_bug(bug_id):

    new_status = request.form.get("status", "")

    if new_status not in STATUSES:
        return redirect(url_for("index"))

    conn = get_db()

    bug = conn.execute(
        "SELECT * FROM bugs WHERE id = ?",
        (bug_id,)
    ).fetchone()

    if bug:

        old_status = bug["status"]

        # Reopening a closed bug
        if old_status == "Closed" and new_status == "Reopened":

            conn.execute("""
                UPDATE bugs
                SET status = ?,
                    reopen_count = reopen_count + 1
                WHERE id = ?
            """, (new_status, bug_id))

        # Prevent duplicate records from being reopened
        elif old_status == "Duplicate" and new_status == "Reopened":
            pass

        else:
            conn.execute("""
                UPDATE bugs SET status = ?
                WHERE id = ?
            """, (new_status, bug_id))

        conn.commit()

    conn.close()

    return redirect(url_for("index"))


@app.route("/delete/<int:bug_id>", methods=["POST"])
def delete_bug(bug_id):

    conn = get_db()

    conn.execute(
        "DELETE FROM bugs WHERE id = ?",
        (bug_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
