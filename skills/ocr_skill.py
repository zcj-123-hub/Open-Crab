import os
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'D:\123\tesseract.exe'

class OCRSkill:
    def _resolve_path(self, path: str):
        if not path:
            return path
        return os.path.abspath(os.path.expanduser(path))

    def image_to_text(self, image_path: str, language: str = "chi_sim+eng") -> str:
        """
        识别图片中的文字，返回提取的文本。
        参数：
        - image_path: 图片文件路径
        - language: 语言代码，如 'chi_sim' 中文简体，'eng' 英文。默认中文+英文
        需要安装 Tesseract OCR 和 pytesseract 库。
        """
        image_path = self._resolve_path(image_path)
        if not os.path.isfile(image_path):
            return f"错误：图片文件 '{image_path}' 不存在。"

        try:
            import pytesseract
            from PIL import Image
            img = Image.open(image_path)
            text = pytesseract.image_to_string(img, lang=language)
            if not text.strip():
                return "图片中未识别到文字。"
            return text.strip()
        except ImportError:
            return ("错误：缺少 pytesseract 或 Pillow 库，请安装：\n"
                    "pip install pytesseract Pillow\n"
                    "并安装 Tesseract OCR 引擎：https://github.com/tesseract-ocr/tesseract")
        except Exception as e:
            return f"OCR 识别失败：{str(e)}"