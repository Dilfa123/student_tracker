from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

DB_PATH = "activities.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            activity TEXT NOT NULL,
            hours REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

    print("Database ready.")



@app.route("/activities", methods=["POST"])
def add_activity():

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body is missing or not JSON."
        }), 400

    name = str(data.get("name", "")).strip()
    activity = str(data.get("activity", "")).strip()
    hours = data.get("hours")


    if not name:
        return jsonify({
            "error": "Student name is required."
        }), 400

    if not activity:
        return jsonify({
            "error": "Activity description is required."
        }), 400

    if hours is None:
        return jsonify({
            "error": "Hours field is required."
        }), 400

    try:
        hours = float(hours)

        if hours <= 0:
            return jsonify({
                "error": "Hours must be greater than 0."
            }), 400

        if hours > 24:
            return jsonify({
                "error": "Hours cannot exceed 24 in a single entry."
            }), 400

    except (ValueError, TypeError):
        return jsonify({
            "error": "Hours must be a valid number."
        }), 400

    conn = get_db()

    cursor = conn.execute(
        "INSERT INTO activities (name, activity, hours) VALUES (?, ?, ?)",
        (name, activity, hours)
    )

    conn.commit()

    new_id = cursor.lastrowid

    conn.close()

    return jsonify({
        "message": "Activity added successfully.",
        "id": new_id
    }), 201


@app.route("/activities", methods=["GET"])
def get_activities():
   

    conn = get_db()

    rows = conn.execute(
        "SELECT * FROM activities ORDER BY created_at DESC"
    ).fetchall()

    conn.close()

    return jsonify([dict(row) for row in rows]), 200


@app.route("/activities/<int:activity_id>", methods=["DELETE"])
def delete_activity(activity_id):
  

    conn = get_db()

    row = conn.execute(
        "SELECT id FROM activities WHERE id = ?",
        (activity_id,)
    ).fetchone()

    if not row:
        conn.close()

        return jsonify({
            "error": f"Activity with id {activity_id} not found."
        }), 404

    conn.execute(
        "DELETE FROM activities WHERE id = ?",
        (activity_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Activity deleted successfully."
    }), 200


@app.route("/summary", methods=["GET"])
def get_summary():
   

    conn = get_db()

    total_entries = conn.execute(
        "SELECT COUNT(*) FROM activities"
    ).fetchone()[0]

    total_hours = conn.execute(
        "SELECT COALESCE(SUM(hours), 0) FROM activities"
    ).fetchone()[0]

    most_active = conn.execute("""
        SELECT name, SUM(hours) AS total_hours
        FROM activities
        GROUP BY name
        ORDER BY total_hours DESC
        LIMIT 1
    """).fetchone()

    conn.close()

    return jsonify({
        "total_entries": total_entries,
        "total_hours": round(total_hours, 2),
        "most_active_user": dict(most_active) if most_active else None
    }), 200



if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)