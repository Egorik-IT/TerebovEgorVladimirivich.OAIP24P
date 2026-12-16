import sqlite3

from flask import Flask, render_template, request, redirect, flash

app = Flask(__name__)
app.secret_key = "change-this-key"


def init_db():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            direction TEXT NOT NULL,
            goal TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/result", methods=["POST"])
def result():
    name = request.form.get("name", "").strip()
    age_value = request.form.get("age", "").strip()
    direction = request.form.get("direction", "").strip()
    goal = request.form.get("goal", "").strip()

    try:
        age = int(age_value)
    except ValueError:
        return (
            render_template("result.html", error="Укажите возраст целым числом."),
            400,
        )

    if not name or not direction or not goal or not 1 <= age <= 120:
        return (
            render_template(
                "result.html",
                error="Заполните все поля. Возраст должен быть от 1 до 120 лет.",
            ),
            400,
        )

    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
        (name, age, direction, goal),
    )
    conn.commit()
    conn.close()

    application = {"name": name, "age": age, "direction": direction, "goal": goal}
    return render_template("result.html", application=application)


@app.route("/applications")
def show_applications():
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM applications ORDER BY id DESC")
    applications = cursor.fetchall()
    cursor.execute("SELECT COUNT(*), AVG(age) FROM applications")
    total, average_age = cursor.fetchone()
    conn.close()

    average_age = round(average_age) if average_age is not None else 0
    return render_template(
        "applications.html",
        applications=applications,
        total=total,
        average_age=average_age,
    )


@app.route("/delete/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM applications WHERE id = ?", (application_id,))

    conn.commit()
    conn.close()
    flash("Заявка успешно удалена!")

    return redirect("/applications")


@app.route("/edit/<int:application_id>", methods=["GET", "POST"])
def edit_application(application_id):
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form.get("username", "").strip()
        age_value = request.form.get("age", "").strip()
        direction = request.form.get("direction", "").strip()
        goal = request.form.get("goal", "").strip()

        try:
            age = int(age_value)
        except ValueError:
            age = None

        if not name:
            error = "Имя не должно быть пустым."
        elif age is None or not 14 <= age <= 100:
            error = "Возраст должен быть от 14 до 100 лет."
        elif len(goal) < 5:
            error = "Цель должна содержать не менее 5 символов."
        else:
            cursor.execute(
                """UPDATE applications
                   SET name = ?, age = ?, direction = ?, goal = ?
                   WHERE id = ?""",
                (name, age, direction, goal, application_id),
            )
            conn.commit()
            conn.close()
            flash("Заявка успешно обновлена!")
            return redirect("/applications")

        application = {
            "id": application_id,
            "name": name,
            "age": age_value,
            "direction": direction,
            "goal": goal,
        }
        conn.close()
        return render_template(
            "edit.html",
            application=application,
            error=error,
        ), 400

    cursor.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,),
    )
    application = cursor.fetchone()
    conn.close()

    if application is None:
        return "Заявка не найдена", 404

    return render_template("edit.html", application=application)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
