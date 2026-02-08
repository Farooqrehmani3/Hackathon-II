from flask import Flask, render_template, jsonify
from pathlib import Path
import os

app = Flask(__name__)
PROJECT_ROOT = Path(__file__).parent
DONE = PROJECT_ROOT / 'vault' / 'Done'
REJECTED = PROJECT_ROOT / 'vault' / 'Rejected'
NEEDS_ACTION = PROJECT_ROOT / 'vault' / 'Needs_Action'

VAULT_DIR = "vault"

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/vault/Done_count')
def done_count():
    return str(len(list(DONE.iterdir())))

@app.route('/vault/Rejected_count')
def rejected_count():
    return str(len(list(REJECTED.iterdir())))

@app.route('/vault/Needs_Action_count')
def needs_action_count():
    return str(len(list(NEEDS_ACTION.iterdir())))

if __name__ == "__main__":
    app.run(debug=True)

@app.route("/api/counts")
def get_counts():
    # Count files in each folder
    done_count = len(os.listdir(os.path.join(VAULT_DIR, "Done")))
    rejected_count = len(os.listdir(os.path.join(VAULT_DIR, "Rejected")))
    needs_action_count = len(os.listdir(os.path.join(VAULT_DIR, "Needs_Action")))

    return jsonify({
        "Done": done_count,
        "Rejected": rejected_count,
        "Needs_Action": needs_action_count
    })