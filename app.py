from flask import Flask, render_template, request, redirect, abort
import sqlite3
import os

app = Flask(__name__)

# ── Database ────────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect('blog.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    try:
        conn = get_db()
        conn.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                title   TEXT    NOT NULL,
                content TEXT    NOT NULL
            )
        ''')
        conn.commit()
    except sqlite3.Error as e:
        print(f"[DB] init error: {e}")
    finally:
        conn.close()

init_db()

# ── Routes ───────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    try:
        conn = get_db()
        posts = conn.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()
    except sqlite3.Error:
        abort(500)
    finally:
        conn.close()
    return render_template('index.html', posts=posts)


@app.route('/add', methods=['POST'])
def add_post():
    title   = request.form.get('title',   '').strip()
    content = request.form.get('content', '').strip()

    if not title or not content:
        abort(400, description="Title and content are required.")
    if len(title) > 200:
        abort(400, description="Title must be 200 characters or fewer.")
    if len(content) > 10_000:
        abort(400, description="Content must be 10,000 characters or fewer.")

    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO posts (title, content) VALUES (?, ?)",
            (title, content)
        )
        conn.commit()
    except sqlite3.Error:
        abort(500)
    finally:
        conn.close()

    return redirect('/')


@app.route('/delete/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    try:
        conn = get_db()
        conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
        conn.commit()
    except sqlite3.Error:
        abort(500)
    finally:
        conn.close()
    return redirect('/')


# ── Error handlers ────────────────────────────────────────────────────────────

@app.errorhandler(400)
def bad_request(e):
    return render_template('error.html', code=400, message=e.description), 400

@app.errorhandler(500)
def server_error(e):
    return render_template('error.html', code=500, message="Something went wrong."), 500


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == '__main__':
    debug = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug)