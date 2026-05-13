import os
import json
from skills.office_docs import OfficeDocsSkill

class TestOfficeDocsSkill:
    def setup_method(self):
        self.office = OfficeDocsSkill()

    def test_write_word_doc(self, temp_dir):
        path = os.path.join(temp_dir, "report.docx")
        result = self.office.write_word_doc(path, "标题", ["段落1", "段落2"])
        assert "Word文档已保存" in result
        assert os.path.exists(path)

    def test_read_excel_to_json(self, temp_dir):
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["姓名", "年龄"])
        ws.append(["张三", 25])
        excel_path = os.path.join(temp_dir, "data.xlsx")
        wb.save(excel_path)

        json_str = self.office.read_excel_to_json(excel_path)
        data = json.loads(json_str)
        assert len(data) == 1
        assert data[0]["姓名"] == "张三"
        assert data[0]["年龄"] == 25

    def test_read_excel_nonexistent(self):
        result = self.office.read_excel_to_json("nofile.xlsx")
        assert "错误" in result