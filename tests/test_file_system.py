import os
import pytest
from skills.file_system import FileSystemSkill

class TestFileSystemSkill:
    def setup_method(self):
        self.fs = FileSystemSkill()

    def test_list_files_empty(self, temp_dir):
        result = self.fs.list_files(temp_dir)
        assert "目录为空" in result

    def test_list_files_with_items(self, temp_dir):
        open(os.path.join(temp_dir, "test.txt"), "w").close()
        result = self.fs.list_files(temp_dir)
        assert "test.txt" in result

    def test_create_file_success(self, temp_dir):
        path = os.path.join(temp_dir, "hello.txt")
        result = self.fs.create_file(path, "世界")
        assert "文件已创建" in result
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            assert f.read() == "世界"

    def test_create_file_nested_dir(self, temp_dir):
        path = os.path.join(temp_dir, "a", "b", "c.txt")
        self.fs.create_file(path, "数据")
        assert os.path.exists(path)

    def test_organize_folder(self, temp_dir):
        # 创建不同后缀文件
        open(os.path.join(temp_dir, "img.jpg"), "w").close()
        open(os.path.join(temp_dir, "doc.pdf"), "w").close()
        open(os.path.join(temp_dir, "note.txt"), "w").close()
        self.fs.organize_folder(temp_dir)
        assert os.path.exists(os.path.join(temp_dir, "jpg", "img.jpg"))
        assert os.path.exists(os.path.join(temp_dir, "pdf", "doc.pdf"))
        assert os.path.exists(os.path.join(temp_dir, "txt", "note.txt"))

    def test_move_files_to_folder_pattern(self, temp_dir):
        # 创建文件
        open(os.path.join(temp_dir, "a.pdf"), "w").close()
        open(os.path.join(temp_dir, "b.pdf"), "w").close()
        open(os.path.join(temp_dir, "c.txt"), "w").close()
        result = self.fs.move_files_to_folder(temp_dir, "pdfs", "*.pdf")
        assert "已成功将 2 个文件移动" in result
        assert os.path.exists(os.path.join(temp_dir, "pdfs", "a.pdf"))
        assert os.path.exists(os.path.join(temp_dir, "pdfs", "b.pdf"))
        # txt 文件应保留在原处
        assert os.path.exists(os.path.join(temp_dir, "c.txt"))

    def test_move_files_to_folder_target_created(self, temp_dir):
        open(os.path.join(temp_dir, "x.log"), "w").close()
        self.fs.move_files_to_folder(temp_dir, "logs", "*.log")
        assert os.path.isdir(os.path.join(temp_dir, "logs"))

    def test_move_files_nonexistent_source(self):
        result = self.fs.move_files_to_folder("/fake/path", "sub")
        assert "错误" in result