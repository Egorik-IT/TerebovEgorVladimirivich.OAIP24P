from flask import Flask, render_template, request

app = Flask(__name__)
applications = []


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
        return render_template("result.html", error="Укажите возраст целым числом."), 400

    if not name or not direction or not goal or not 1 <= age <= 120:
        return render_template(
            "result.html",
            error="Заполните все поля. Возраст должен быть от 1 до 120 лет.",
        ), 400

    application = {
        "name": name,
        "age": age,
        "direction": direction,
        "goal": goal,
    }
    applications.append(application)
    return render_template("result.html", application=application)


@app.route("/applications")
def show_applications():
    return render_template("applications.html", applications=applications)


if __name__ == "__main__":
    app.run(debug=True)
