import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from src import note_manager


class NoteManagerTests(unittest.TestCase):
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
