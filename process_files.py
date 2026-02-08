from pathlib import Path
from datetime import datetime
import shutil
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import docx
import PyPDF2

PROJECT_ROOT = Path(__file__).resolve().parents[0]
NEEDS_ACTION = PROJECT_ROOT / "vault" / "Needs_Action"
PROCESSED = PROJECT_ROOT / "vault" / "Processed"
ACTIVITY_LOG = PROJECT_ROOT / "vault" / "Activity_Log.md"

# Ensure folders exist
NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)

def log_activity(message: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(ACTIVITY_LOG, "a", encoding="utf-8") as f:
        f.write(f"{timestamp} | {message}\n")
    print(f"[Log] {message}")

def extract_text(file_path: Path) -> str:
    text = ""
    try:
        if file_path.suffix.lower() == ".pdf":
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() or ""
        elif file_path.suffix.lower() == ".docx":
            doc = docx.Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
        elif file_path.suffix.lower() == ".txt":
            text = file_path.read_text(encoding="utf-8")
        else:
            log_activity(f"Unsupported file type: {file_path.name}")
    except Exception as e:
        log_activity(f"Error extracting {file_path.name}: {e}")
    return text

class NeedsActionHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        file_path = Path(event.src_path)
        log_activity(f"Processing file: {file_path.name}")

        # Wait until file is ready (not locked)
        for attempt in range(5):
            try:
                file_path.open("rb").close()
                break
            except Exception:
                log_activity(f"File {file_path.name} is locked, retrying... ({attempt+1}/5)")
                time.sleep(1)

        content = extract_text(file_path)

        # Save extracted text as .txt in Processed folder
        processed_file = PROCESSED / file_path.with_suffix(".txt").name
        processed_file.write_text(content, encoding="utf-8")
        log_activity(f"File processed and saved to {processed_file.name}")

        # Optionally remove original
        # file_path.unlink()
        # log_activity(f"Original file removed: {file_path.name}")

if __name__ == "__main__":
    event_handler = NeedsActionHandler()
    observer = Observer()
    observer.schedule(event_handler, str(NEEDS_ACTION), recursive=False)
    observer.start()
    print("[Processor] Monitoring Needs_Action folder...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
