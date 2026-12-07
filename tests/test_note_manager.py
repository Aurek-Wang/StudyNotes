import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from src import note_manager


class NoteManagerTests(unittest.TestCase):
    def test_add_note_saves_to_file(self):
        title = "函数学习"
        content = "今天练习了函数传参。"
        with tempfile.TemporaryDirectory() as temp_dir:
            data_file = Path(temp_dir) / "notes.json"
            data_file.write_text("[]", encoding="utf-8")
            with patch.object(note_manager, "DATA_FILE", data_file), redirect_stdout(io.StringIO()):
                note_manager.add_note(title, content)
            saved = json.loads(data_file.read_text(encoding="utf-8"))

        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0]["title"], title)
        self.assertEqual(saved[0]["content"], content)

    def test_list_notes_prints_both_notes(self):
        notes = [
            {"id": 1, "title": "循环练习", "content": "遍历列表"},
            {"id": 2, "title": "字典练习", "content": "按键取值"},
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            data_file = Path(temp_dir) / "notes.json"
            data_file.write_text(json.dumps(notes, ensure_ascii=False), encoding="utf-8")
            output = io.StringIO()
            with patch.object(note_manager, "DATA_FILE", data_file), redirect_stdout(output):
                note_manager.list_notes()

        result = output.getvalue()
        for note in notes:
            self.assertIn(note["title"], result)
            self.assertIn(note["content"], result)

    def test_delete_note_removes_only_selected_note(self):
        kept_note = {"id": 3, "title": "复习清单", "content": "复习列表和字典"}
        target_note = {"id": 8, "title": "临时草稿", "content": "整理后删除"}
        with tempfile.TemporaryDirectory() as temp_dir:
            data_file = Path(temp_dir) / "notes.json"
            notes = [kept_note, target_note]
            data_file.write_text(json.dumps(notes, ensure_ascii=False), encoding="utf-8")
            with patch.object(note_manager, "DATA_FILE", data_file), redirect_stdout(io.StringIO()):
                note_manager.delete_note(target_note["id"])
            saved = json.loads(data_file.read_text(encoding="utf-8"))

        self.assertEqual(saved, [kept_note])

    def test_search_matches_content_case_insensitively(self):
        notes = [
            {
                "id": 1,
                "title": "工具调用入门",
                "content": "今天学习 AI Agent 如何调用工具。",
            },
            {
                "id": 2,
                "title": "文件读写练习",
                "content": "今天学习用 Python 保存 JSON 文件。",
            },
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            data_file = Path(temp_dir) / "notes.json"
            data_file.write_text(json.dumps(notes, ensure_ascii=False), encoding="utf-8")

            output = io.StringIO()
            with patch.object(note_manager, "DATA_FILE", data_file), redirect_stdout(output):
                note_manager.search_notes("agent")

        result = output.getvalue()
        self.assertIn("工具调用入门", result)
        self.assertNotIn("文件读写练习", result)
