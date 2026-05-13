import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import os

class EmailSkill:
    def __init__(self, smtp_config: dict = None):
        """
        smtp_config: 包含 host, port, user, password, use_tls 的字典
        """
        self.config = smtp_config or {}

    def send_email(self, to: str, subject: str, body: str, attachments: list = None) -> str:
        """
        发送邮件。参数：
        - to: 收件人邮箱（多个用逗号分隔）
        - subject: 主题
        - body: 正文（纯文本）
        - attachments: 附件路径列表（可选）
        """
        if not self.config:
            return "错误：未配置 SMTP 邮箱信息，请在 config.yaml 中设置 email 字段。"

        to_list = [addr.strip() for addr in to.split(",") if addr.strip()]

        msg = MIMEMultipart()
        msg['From'] = self.config.get("user")
        msg['To'] = ", ".join(to_list)
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        if attachments:
            for filepath in attachments:
                if not os.path.exists(filepath):
                    return f"错误：附件 '{filepath}' 不存在。"
                with open(filepath, 'rb') as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(filepath))
                part['Content-Disposition'] = f'attachment; filename="{os.path.basename(filepath)}"'
                msg.attach(part)

        try:
            host = self.config['host']
            port = self.config.get('port', 465)
            user = self.config.get('user')
            password = self.config.get('password')
            use_tls = self.config.get('use_tls', True)

            if use_tls:
                server = smtplib.SMTP_SSL(host, port, timeout=10)
            else:
                server = smtplib.SMTP(host, port, timeout=10)
                server.starttls()
            server.login(user, password)
            server.sendmail(user, to_list, msg.as_string())
            server.quit()
            return f"邮件已成功发送至：{', '.join(to_list)}"
        except Exception as e:
            return f"邮件发送失败：{str(e)}"