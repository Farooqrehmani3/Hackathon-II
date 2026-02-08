from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import shutil
import time
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DROPZONE = PROJECT_ROOT / "dropzone"
NEEDS_ACTION = PROJECT_ROOT / "vault" / "Needs_Action"
REJECTED = PROJECT_ROOT / "vault" / "Rejected"
ACTIVITY_LOG = PROJECT_ROOT / "vault" / "Activity_Log.md"

# Helper function to log activity
def log_activity(message: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(ACTIVITY_LOG, "a", encoding="utf-8") as f:
        f.write(f"{timestamp} | {message}\n")
    print(f"[Log] {message}")

class DropzoneHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return

        src_path = Path(event.src_path)
        filename = src_path.name

        # Filter temporary files
        if filename.startswith("~$") or filename.endswith(".tmp"):
            log_activity(f"Ignored temp file: {filename}")
            try:
                REJECTED.mkdir(parents=True, exist_ok=True)
                dest_temp = REJECTED / filename
                shutil.copy2(src_path, dest_temp)
                log_activity(f"Temp file moved to Rejected: {filename}")
            except Exception as e:
                log_activity(f"Failed to move temp file {filename}: {e}")
            return

        # Normal processing for valid files
        dest_path = NEEDS_ACTION / filename
        NEEDS_ACTION.mkdir(parents=True, exist_ok=True)

        # Retry copy if file is locked
        for attempt in range(5):
            try:
                shutil.copy2(src_path, dest_path)
                break
            except PermissionError:
                log_activity(f"File {filename} is locked, retrying... ({attempt+1}/5)")
                time.sleep(0.5)
        else:
            log_activity(f"Failed to copy {filename}: file still in use")
            return

        # Create metadata
        meta_file = dest_path.with_suffix(".md")
        meta_file.write_text(f"""---
type: file_drop
original_name: {filename}
status: pending
---

New file detected and moved to Needs_Action.
""")

        log_activity(f"File moved to Needs_Action and metadata created: {filename}")
        print(f"[Watcher] Copied to Needs_Action + metadata created")

if __name__ == "__main__":
    DROPZONE.mkdir(exist_ok=True)
    NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
    REJECTED.mkdir(exist_ok=True)

    event_handler = DropzoneHandler()
    observer = Observer()
    observer.schedule(event_handler, str(DROPZONE), recursive=False)

    observer.start()
    print("[Watcher] Monitoring dropzone folder...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("[Watcher] Stopped monitoring.")

    observer.join()
