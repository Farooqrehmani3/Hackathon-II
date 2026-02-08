from pathlib import Path
from docx import Document
import PyPDF2
import shutil
import time

NEEDS_ACTION = Path(__file__).resolve().parents[1] / "vault" / "Needs_Action"
DONE = NEEDS_ACTION.parent / "Done"
REJECTED = NEEDS_ACTION.parent / "Rejected"

def extract_docx_text(file_path):
    doc = Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

def extract_pdf_text(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text.strip()

def process_file(file_path):
    ext = file_path.suffix.lower()
    content = ""

    try:
        if ext == ".docx":
            content = extract_docx_text(file_path)
        elif ext == ".pdf":
            content = extract_pdf_text(file_path)
        else:
            print(f"[Processor] Unsupported file type: {file_path.name}")
            shutil.move(file_path, REJECTED / file_path.name)
            return

        # Classification based on simple keywords
        destination = DONE
        if len(content.strip()) == 0:
            print(f"[Processor] Empty content, moving to Done: {file_path.name}")
        elif any(k in content.lower() for k in ["invoice", "amount", "payment"]):
            print(f"[Processor] Classified as Accounting: {file_path.name}")
        elif any(k in content.lower() for k in ["meeting", "briefing", "notes"]):
            print(f"[Processor] Classified as Briefing: {file_path.name}")
        else:
            print(f"[Processor] General document: {file_path.name}")

        shutil.move(file_path, destination / file_path.name)

    except Exception as e:
        print(f"[Processor] Error processing {file_path.name}: {e}")
        shutil.move(file_path, REJECTED / file_path.name)

def main():
    while True:
        for f in NEEDS_ACTION.iterdir():
            if f.is_file() and not f.name.startswith("~$") and f.suffix.lower() in [".docx", ".pdf"]:
                print(f"[Processor] Processing file: {f.name}")
                process_file(f)
        time.sleep(1)  # minimal CPU usage

if __name__ == "__main__":
    main()
