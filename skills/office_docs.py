from docx import Document
import openpyxl
import json
import os

class OfficeDocsSkill:
    def write_word_doc(self, filename: str, title: str, paragraphs: list) -> str:
        """生成带标题和段落的Word文档"""
        try:
            doc = Document()
            doc.add_heading(title, level=1)
            for p in paragraphs:
                doc.add_paragraph(p)
            os.makedirs(os.path.dirname(filename), exist_ok=True) if os.path.dirname(filename) else None
            doc.save(filename)
            return f"Word文档已保存至：{filename}"
        except Exception as e:
            return f"生成Word文档失败：{str(e)}"

    def read_excel_to_json(self, filepath: str) -> str:
        """读取Excel，返回JSON字符串"""
        if not os.path.exists(filepath):
            return f"错误：文件 '{filepath}' 不存在。"
        try:
            wb = openpyxl.load_workbook(filepath, data_only=True)
            ws = wb.active
            data = []
            rows = list(ws.iter_rows(values_only=True))
            if not rows:
                return "Excel为空。"
            headers = rows[0]
            for row in rows[1:]:
                row_dict = {}
                for idx, cell in enumerate(row):
                    row_dict[str(headers[idx]) if headers[idx] else f"列{idx+1}"] = cell
                data.append(row_dict)
            return json.dumps(data, ensure_ascii=False, indent=2)
        except Exception as e:
            return f"读取Excel失败：{str(e)}"

    def read_word_text(self, filepath: str) -> str:
        """读取 Word 文档的全部文本内容（所有段落）"""
        if not os.path.exists(filepath):
            return f"错误：文件 '{filepath}' 不存在。"
        try:
            doc = Document(filepath)
            paragraphs = []
            for p in doc.paragraphs:
                if p.text.strip():
                    paragraphs.append(p.text.strip())
            if not paragraphs:
                return "文档内容为空。"
            return "\n".join(paragraphs)
        except Exception as e:
            return f"读取Word文档失败：{str(e)}"

    def edit_word_doc(self, filepath: str, title: str = None, paragraphs: list = None) -> str:
        """
        编辑一个已有的 Word 文档。
        参数：
        - filepath: 文档路径
        - title: 新标题（可选，若不传则保留原标题）
        - paragraphs: 新的段落列表（可选，若传递则替换所有正文段落）
        """
        if not os.path.exists(filepath):
            return f"错误：文件 '{filepath}' 不存在。"
        try:
            doc = Document(filepath)
            # 修改标题
            if title is not None:
                if doc.paragraphs and doc.paragraphs[0].style.name.startswith('Heading'):
                    doc.paragraphs[0].text = title
                else:
                    new_heading = doc.add_heading(title, level=1)
                    doc.element.body.insert(0, new_heading._element)

            # 修改段落：删除所有非标题段落，然后添加新段落
            if paragraphs is not None:
                for p in doc.paragraphs:
                    if not p.style.name.startswith('Heading'):
                        p._element.getparent().remove(p._element)
                for text in paragraphs:
                    doc.add_paragraph(text)

            doc.save(filepath)
            return f"文档已更新：{filepath}"
        except Exception as e:
            return f"编辑Word文档失败：{str(e)}"

    def write_excel_from_json(self, filepath: str, data: str) -> str:
        """
        将 JSON 数据写入 Excel 文件（覆盖原文件）。
        参数：
        - filepath: 目标 Excel 文件路径（如已存在将被覆盖）
        - data: JSON 字符串，格式为包含多个对象的数组，例如 '[{"姓名":"张三","成绩":90}]'
        """
        try:
            # 解析 JSON
            records = json.loads(data)
            if not isinstance(records, list) or len(records) == 0:
                return "错误：数据格式不正确，应为包含至少一个对象的 JSON 数组。"
            # 提取表头（取第一个对象的所有键）
            headers = list(records[0].keys())
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.append(headers)
            for record in records:
                row = [record.get(h, "") for h in headers]
                ws.append(row)
            os.makedirs(os.path.dirname(filepath), exist_ok=True) if os.path.dirname(filepath) else None
            wb.save(filepath)
            return f"Excel 文件已写入：{filepath}，共 {len(records)} 条记录。"
        except Exception as e:
            return f"写入Excel失败：{str(e)}"