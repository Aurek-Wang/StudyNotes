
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
    return note


def list_notes():
    notes = load_notes()

    if not notes:
        print("目前没有笔记。")
        return

    for note in notes:
        print(f"\nID: {note['id']}")
        print(f"标题: {note['title']}")
        print(f"内容: {note['content']}")


def search_notes(keyword):
    notes = load_notes()

    results = [
        note for note in notes
        if keyword.lower() in note["title"].lower()
        or keyword.lower() in note["content"].lower()
    ]

    if not results:
        print("没有找到相关笔记。")
        return

    for note in results:
        print(f"\nID: {note['id']}")
        print(f"标题: {note['title']}")
        print(f"内容: {note['content']}")


def delete_note(note_id):
    notes = load_notes()

    new_notes = [
        note for note in notes
        if note["id"] != note_id
    ]

    if len(new_notes) == len(notes):
        print("没有找到对应的笔记。")
        return

    save_notes(new_notes)
    print("笔记删除成功！")
