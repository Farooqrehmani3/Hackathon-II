from flask import Flask, jsonify, send_from_directory, request,  render_template
import os
from datetime import datetime

app = Flask(__name__)

# Folder paths
VAULT = 'vault'
DONE = os.path.join(VAULT, 'Done')
REJECTED = os.path.join(VAULT, 'Rejected')
NEEDS_ACTION = os.path.join(VAULT, 'Needs_Action')

LOG_FILE = 'static/Activity_Log.md'

# Ensure folders exist
for folder in [DONE, REJECTED, NEEDS_ACTION]:
    os.makedirs(folder, exist_ok=True)
os.makedirs('static', exist_ok=True)
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, 'w') as f:
        f.write("2026-02-08 21:00:00 | Activity log started\n")

def log_activity(message: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, 'a') as f:
        f.write(f"{timestamp} | {message}\n")

# API endpoint for counts

FOLDERS = {
    "Done": DONE,
    "Rejected": REJECTED,
    "Needs_Action": NEEDS_ACTION
}

@app.route("/api/counts")
def counts():
    data = {}
    for key, path in FOLDERS.items():
        if os.path.exists(path):
            data[key] = len(os.listdir(path))
        else:
            data[key] = 0
    return jsonify(data)

# Serve dashboard
@app.route("/")
def dashboard():
    return send_from_directory('.', 'dashboard.html')

# Serve activity log
@app.route("/static/Activity_Log.md")
def activity_log():
    return send_from_directory('static', 'Activity_Log.md')

# Set folder to save uploaded files
UPLOAD_FOLDER = 'vault/Needs_Action'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    # Optionally, add log entry
    with open('static/Activity_Log.md', 'a') as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | File uploaded: {file.filename}\n")

    return jsonify({"success": True, "filename": file.filename})


# Optional: simple file move simulation (for testing)
@app.route("/move/<filename>/<folder>")
def move_file(filename, folder):
    src_paths = [os.path.join(DONE, filename),
                 os.path.join(REJECTED, filename),
                 os.path.join(NEEDS_ACTION, filename)]
    src = next((p for p in src_paths if os.path.exists(p)), None)
    if not src:
        return f"File {filename} not found!", 404

    dest_folder = {'done': DONE, 'rejected': REJECTED, 'needs_action': NEEDS_ACTION}.get(folder.lower())
    if not dest_folder:
        return "Invalid folder!", 400

    dest_path = os.path.join(dest_folder, filename)
    os.rename(src, dest_path)
    log_activity(f"File {filename} moved to {folder}")
    return f"File {filename} moved to {folder}"

if __name__ == "__main__":
    app.run(debug=True)
