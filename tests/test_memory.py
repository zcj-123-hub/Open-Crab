import pytest
from core.memory import Memory

class TestMemory:
    def test_add_and_get_history(self, tmp_path):
        db = tmp_path / "test.db"
        mem = Memory(str(db))
        mem.add_message("user", "你好")
        mem.add_message("assistant", "你好！")
        history = mem.get_history(limit=2)
        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"
        mem.close()

    def test_preferences(self, tmp_path):
        db = tmp_path / "prefs.db"
        mem = Memory(str(db))
        mem.set_preference("theme", "dark")
        assert mem.get_preference("theme") == "dark"
        mem.close()