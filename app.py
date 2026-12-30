import os
import sqlite3
from datetime import date
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  body { font-family: Arial; max-width: 700px; margin: 30px auto; padding: 0 15px; }
  input, button { padding: 8px; margin: 3px; }
  li { padding: 10px; margin: 8px 0; background: #f2f2f2; border-radius: 6px; }
  .overdue { background: #ffd6d6; }
  .done { background: #d9f5d9; }
</style>
"""

PAGE = STYLE + """
<h1>Campus Task Tracker</h1>
<form method="post" action="/add">
  <input name="title" placeholder="Task title" required>
  <input name="subject" placeholder="Subject">
  <input name="deadline" type="date" required>
  <button>Add task</button>
</form>
<ul>
  {% for task in tasks %}
    <li class="{% if task[4] %}done{% elif task[3] < today %}overdue{% endif %}">
      {{ task[1] }} ({{ task[2] }}), due {{ task[3] }}
      {% if task[4] %} ✅ Done {% elif task[3] < today %} ⚠️ Overdue {% endif %}
      <a href="/edit/{{ task[0] }}">Edit</a>
      <form method="post" action="/done/{{ task[0] }}" style="display:inline">
        <button>Mark done</button>
      </form>
      <form method="post" action="/delete/{{ task[0] }}" style="display:inline">
        <button>Delete</button>
      </form>
    </li>
  {% endfor %}
</ul>
"""

EDIT_PAGE = STYLE + """
<h1>Edit task</h1>
<form method="post">
  <input name="title" value="{{ task[1] }}" required>
  <input name="subject" value="{{ task[2] }}">
  <input name="deadline" type="date" value="{{ task[3] }}" required>
  <button>Save changes</button>
</form>
<a href="/">Cancel</a>
"""

def run_query(sql, values=()):
    folder = os.path.dirname(os.path.abspath(__file__))
    connection = sqlite3.connect(os.path.join(folder, "tasks.db"))
    rows = connection.execute(sql, values).fetchall()
    connection.commit()
    connection.close()
    return rows

@app.route("/")
def home():
    tasks = run_query("SELECT * FROM tasks ORDER BY deadline")
    today = date.today().isoformat()
    return render_template_string(PAGE, tasks=tasks, today=today)

@app.route("/add", methods=["POST"])
def add():
    run_query(
        "INSERT INTO tasks (title, subject, deadline) VALUES (?, ?, ?)",
        (request.form["title"], request.form["subject"], request.form["deadline"]),
    )
    return redirect("/")

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit(task_id):
    if request.method == "POST":
        run_query(
            "UPDATE tasks SET title = ?, subject = ?, deadline = ? WHERE id = ?",
            (request.form["title"], request.form["subject"],
             request.form["deadline"], task_id),
        )
        return redirect("/")
    rows = run_query("SELECT * FROM tasks WHERE id = ?", (task_id,))
    if not rows:
        return redirect("/")
    return render_template_string(EDIT_PAGE, task=rows[0])

@app.route("/done/<int:task_id>", methods=["POST"])
def done(task_id):
    run_query("UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,))
    return redirect("/")

@app.route("/delete/<int:task_id>", methods=["POST"])
def delete(task_id):
    run_query("DELETE FROM tasks WHERE id = ?", (task_id,))
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)