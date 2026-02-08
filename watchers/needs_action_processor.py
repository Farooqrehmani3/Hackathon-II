import time
from pathlib import Path
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent
NEEDS_ACTION = PROJECT_ROOT / 'vault' / 'Needs_Action'
DONE = PROJECT_ROOT / 'vault' / 'Done'
REJECTED = PROJECT_ROOT / 'vault' / 'Rejected'
LOG_FILE = PROJECT_ROOT / 'Activity_Log.md'

# Keywords for categorization
DONE_KEYWORDS = ['approved', 'success', 'complete']
REJECTED_KEYWORDS = ['error', 'fail', 'rejected']

def write_log(message):
    """Append a log entry with timestamp."""
    timestamp = datetime.now().strftime("%d-%b-%Y %H:%M:%S")
    with open(LOG_FILE, 'a') as f:
        f.write(f"[{timestamp}] {message}\n")

class NeedsActionHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        file_path = Path(event.src_path)
        time.sleep(1)  # Ensure file is fully written
        self.process_file(file_path)

    def process_file(self, file_path):
        try:
            content = file_path.read_text().lower()
        except Exception:
            content = ""

        if any(word in content for word in DONE_KEYWORDS):
            shutil.move(str(file_path), DONE / file_path.name)
            message = f"{file_path.name} moved → Done"
            print(message)
            write_log(message)
        elif any(word in content for word in REJECTED_KEYWORDS):
            shutil.move(str(file_path), REJECTED / file_path.name)
            message = f"{file_path.name} moved → Rejected"
            print(message)
            write_log(message)
        else:
            message = f"No match for {file_path.name}, remains in Needs_Action"
            print(message)
            write_log(message)

if __name__ == "__main__":
    event_handler = NeedsActionHandler()
    observer = Observer()
    observer.schedule(event_handler, str(NEEDS_ACTION), recursive=False)
    observer.start()
    print("Watching Needs_Action folder for new files...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
