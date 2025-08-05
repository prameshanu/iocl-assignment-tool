from flask import Flask, request, render_template_string, redirect, url_for, send_file
import pandas as pd
import hashlib
from datetime import datetime
import os
import math

app = Flask(__name__)

ASSIGNMENT_PERCENTAGE = 25
ASSIGNMENT_FILE = 'assigned_people.csv'

# Load or create assignment file
def load_assignments():
    if os.path.exists(ASSIGNMENT_FILE):
        return pd.read_csv(ASSIGNMENT_FILE)
    else:
        return pd.DataFrame(columns=["Name", "Assigned", "DateTime Assigned"])

def save_assignments(df):
    df.to_csv(ASSIGNMENT_FILE, index=False)

def reset_assignments():
    if os.path.exists(ASSIGNMENT_FILE):
        os.remove(ASSIGNMENT_FILE)

def select_assigned(names):
    total = len(names)
    min_assign = max(1, math.ceil((ASSIGNMENT_PERCENTAGE / 100) * total))
    hashed_names = sorted([(name, int(hashlib.sha256(name.encode()).hexdigest(), 16)) for name in names], key=lambda x: x[1])
    return set(name for name, _ in hashed_names[:min_assign])

HTML_TEMPLATE = """
<!doctype html>
<title>Alcohol Test Assignment Tool</title>
<h1>Assign 25% People for Alcohol Test</h1>
<form action="/assign" method=post>
  <textarea name=names rows=10 cols=40 placeholder="Enter names, one per line..."></textarea><br>
  <input type=submit value=Assign>
</form>
<br>
<form action="/download" method=get>
  <button type=submit>Download Assigned People CSV</button>
</form>
<br>
<form action="/reset" method=post onsubmit="return confirm('Are you sure you want to reset all assignments?');">
  <button type=submit style="color:red">Reset All Assignments</button>
</form>
{% if assigned %}
<h2>Assigned People:</h2>
<table border=1>
<tr><th>Name</th><th>DateTime Assigned</th></tr>
{% for row in assigned %}
<tr><td>{{ row['Name'] }}</td><td>{{ row['DateTime Assigned'] }}</td></tr>
{% endfor %}
</table>
{% endif %}
"""

@app.route('/', methods=['GET'])
def index():
    return render_template_string(HTML_TEMPLATE, assigned=None)

@app.route('/assign', methods=['POST'])
def assign():
    input_text = request.form['names']
    names = [name.strip() for name in input_text.strip().split('\n') if name.strip()]

    df = load_assignments()
    already_assigned_names = set(df['Name'].values)
    new_names = [name for name in names if name not in already_assigned_names]
    assigned_set = select_assigned(names)

    new_rows = []
    for name in new_names:
        assigned = name in assigned_set
        new_rows.append({
            "Name": name,
            "Assigned": "Yes" if assigned else "No",
            "DateTime Assigned": datetime.now().strftime("%Y-%m-%d %H:%M:%S") if assigned else ""
        })

    if new_rows:
        new_df = pd.DataFrame(new_rows)
        df = pd.concat([df, new_df], ignore_index=True)
        save_assignments(df)

    assigned_people = df[df['Assigned'] == 'Yes'][['Name', 'DateTime Assigned']].to_dict(orient='records')
    return render_template_string(HTML_TEMPLATE, assigned=assigned_people)

@app.route('/download', methods=['GET'])
def download():
    if os.path.exists(ASSIGNMENT_FILE):
        return send_file(ASSIGNMENT_FILE, as_attachment=True)
    else:
        return "No assignment file found.", 404

@app.route('/reset', methods=['POST'])
def reset():
    reset_assignments()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
