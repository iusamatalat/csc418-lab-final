"""Assignment Submission Portal (Flask), ready for containers."""
import json
import os
from datetime import datetime
from urllib.parse import urlparse

from flask import Flask, redirect, render_template_string, request, url_for

FIELDS = [
    ("student_name", "Student name"),
    ("registration_number", "Registration number"),
    ("assignment_title", "Assignment title"),
    ("submission_url", "Submission URL"),
]

PAGE = """<!doctype html>
<title>Assignment Submission Portal</title>
<style>
 body{font-family:Arial,sans-serif;max-width:800px;margin:30px auto;padding:0 15px}
 input{width:100%;padding:8px;margin:4px 0 12px;box-sizing:border-box}
 button{padding:8px 24px}
 table{width:100%;border-collapse:collapse}
 td,th{border:1px solid #ccc;padding:6px;text-align:left}
 .error{color:#a00}
</style>
<h1>Assignment Submission Portal</h1>
{% for e in errors %}<p class="error">{{ e }}</p>{% endfor %}
<form method="post">
 {% for key, label in fields %}
 <label>{{ label }}<input name="{{ key }}" value="{{ form.get(key, '') }}"></label>
 {% endfor %}
 <button type="submit">Submit</button>
</form>
<h2>Saved Submissions ({{ items|length }})</h2>
<table>
 <tr>{% for key, label in fields %}<th>{{ label }}</th>{% endfor %}<th>Saved at</th></tr>
 {% for s in items %}
 <tr>{% for key, label in fields %}<td>{{ s[key] }}</td>{% endfor %}<td>{{ s["saved_at"] }}</td></tr>
 {% endfor %}
</table>
"""


def validate(data):
    """Return a list of error messages. An empty list means the data is valid."""
    errors = [f"{label} is required." for key, label in FIELDS if not data.get(key, "").strip() and key != "registration_number"]
    url = data.get("submission_url", "").strip()
    if url:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or "." not in parsed.netloc:
            errors.append("Submission URL must be a valid http or https address.")
    return errors


def create_app(data_dir=None):
    app = Flask(__name__)
    data_dir = data_dir or os.environ.get("DATA_DIR", "data")
    os.makedirs(data_dir, exist_ok=True)
    data_file = os.path.join(data_dir, "submissions.json")

    def load():
        if not os.path.exists(data_file):
            return []
        with open(data_file, encoding="utf-8") as f:
            return json.load(f)

    def save(items):
        temp_file = data_file + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(items, f, indent=2)
        os.replace(temp_file, data_file)

    @app.route("/", methods=["GET", "POST"])
    def index():
        errors, form = [], {}
        if request.method == "POST":
            form = request.form
            errors = validate(form)
            if not errors:
                record = {key: form[key].strip() for key, _ in FIELDS}
                record["saved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                save(load() + [record])
                return redirect(url_for("index"))
        status = 400 if errors else 200
        return render_template_string(PAGE, fields=FIELDS, form=form, errors=errors, items=load()), status

    @app.route("/health")
    def health():
        return {"status": "ok"}

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
