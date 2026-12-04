
import json
import os

DATA_FILE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "notes.json"
)


def load_notes():
    if not os.path.exists(DATA_FILE):
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_notes(notes):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=4)


def add_note(title, content):
    notes = load_notes()

    note = {
        "id": max((n["id"] for n in notes), default=0) + 1,
        "title": title,
        "content": content
    }

    notes.append(note)
    save_notes(notes)

    print("笔记添加成功！")
