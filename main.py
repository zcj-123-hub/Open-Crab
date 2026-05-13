import yaml
from core.agent_loop import AgentLoop
from core.tool_registry import ToolRegistry
from core.llm_client import LLMClient
from core.memory import Memory
from core.safety import SafetyMiddleware
from skills.file_system import FileSystemSkill
from skills.office_docs import OfficeDocsSkill
from skills.browser import BrowserSkill
from skills.extended_file import ExtendedFileSkill
from skills.system_utils import SystemUtilsSkill
from skills.net_utils import NetUtilsSkill
from skills.note_taking import NoteTakingSkill
from skills.email_skill import EmailSkill
from skills.shell_skill import ShellSkill
from skills.ocr_skill import OCRSkill
from utils.logger import setup_logger

def main():
    with open("config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    logger = setup_logger()
    registry = ToolRegistry()

    # 文件系统
    fs = FileSystemSkill()
    registry.register("list_files", "遍历指定目录下的文件", fs.list_files,
                      parameters={"type":"object","properties":{"directory":{"type":"string"}},"required":["directory"]})
    registry.register("create_file", "创建并写入文本文件", fs.create_file,
                      parameters={"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"}},"required":["path","content"]})
    registry.register("organize_folder", "按后缀名归类文件", fs.organize_folder,
                      parameters={"type":"object","properties":{"directory":{"type":"string"}},"required":["directory"]})
    registry.register("move_files_to_folder", "移动文件到子文件夹", fs.move_files_to_folder,
                      parameters={"type":"object","properties":{"source_dir":{"type":"string"},"target_folder_name":{"type":"string"},"file_pattern":{"type":"string"}},"required":["source_dir","target_folder_name"]})
    registry.register("move_file", "移动单个文件", fs.move_file,
                      parameters={"type":"object","properties":{"source":{"type":"string"},"destination":{"type":"string"}},"required":["source","destination"]})

    ef = ExtendedFileSkill()
    registry.register("search_files", "递归搜索文件", ef.search_files,
                      parameters={"type":"object","properties":{"directory":{"type":"string"},"pattern":{"type":"string"},"recursive":{"type":"boolean"}},"required":["directory","pattern"]})
    registry.register("read_text_file", "读取文本文件", ef.read_text_file,
                      parameters={"type":"object","properties":{"filepath":{"type":"string"}},"required":["filepath"]})
    registry.register("append_text_file", "追加文本到文件", ef.append_text_file,
                      parameters={"type":"object","properties":{"filepath":{"type":"string"},"text":{"type":"string"}},"required":["filepath","text"]})
    registry.register("batch_rename", "批量重命名文件", ef.batch_rename,
                      parameters={"type":"object","properties":{"directory":{"type":"string"},"old_pattern":{"type":"string"},"new_pattern":{"type":"string"}},"required":["directory","old_pattern","new_pattern"]})
    registry.register("create_zip", "创建ZIP压缩包", ef.create_zip,
                      parameters={"type":"object","properties":{"source_path":{"type":"string"},"zip_path":{"type":"string"}},"required":["source_path","zip_path"]})
    registry.register("extract_zip", "解压ZIP文件", ef.extract_zip,
                      parameters={"type":"object","properties":{"zip_path":{"type":"string"},"extract_to":{"type":"string"}},"required":["zip_path","extract_to"]})

    sys_util = SystemUtilsSkill()
    registry.register("get_system_info", "获取系统信息", sys_util.get_system_info,
                      parameters={"type":"object","properties":{}})
    registry.register("get_clipboard", "读取剪贴板", sys_util.get_clipboard,
                      parameters={"type":"object","properties":{}})
    registry.register("set_clipboard", "设置剪贴板", sys_util.set_clipboard,
                      parameters={"type":"object","properties":{"text":{"type":"string"}},"required":["text"]})

    net = NetUtilsSkill()
    registry.register("http_get", "GET请求", net.http_get,
                      parameters={"type":"object","properties":{"url":{"type":"string"}},"required":["url"]})
    registry.register("http_post", "POST请求", net.http_post,
                      parameters={"type":"object","properties":{"url":{"type":"string"},"data":{"type":"string"}},"required":["url"]})
    registry.register("check_website", "检查网站连通性", net.check_website,
                      parameters={"type":"object","properties":{"url":{"type":"string"}},"required":["url"]})

    notes = NoteTakingSkill()
    registry.register("take_note", "记录笔记", notes.take_note,
                      parameters={"type":"object","properties":{"note":{"type":"string"},"notebook":{"type":"string"}},"required":["note"]})

    office = OfficeDocsSkill()
    registry.register("write_word_doc", "生成Word文档", office.write_word_doc,
                      parameters={"type":"object","properties":{"filename":{"type":"string"},"title":{"type":"string"},"paragraphs":{"type":"array","items":{"type":"string"}}},"required":["filename","title","paragraphs"]})
    registry.register("read_excel_to_json", "读取Excel转JSON", office.read_excel_to_json,
                      parameters={"type":"object","properties":{"filepath":{"type":"string"}},"required":["filepath"]})

    browser = BrowserSkill()
    registry.register("open_and_get_title", "打开网页抓标题", browser.open_and_get_title,
                      parameters={"type":"object","properties":{"url":{"type":"string"}},"required":["url"]})

    # 新增
    email_config = config.get("email", {})
    email_skill = EmailSkill(email_config) if email_config else EmailSkill()
    registry.register("send_email", "发送邮件。参数：to, subject, body, attachments(可选)",
                      email_skill.send_email,
                      parameters={
                          "type":"object",
                          "properties":{
                              "to":{"type":"string"},
                              "subject":{"type":"string"},
                              "body":{"type":"string"},
                              "attachments":{"type":"array","items":{"type":"string"}}
                          },
                          "required":["to","subject","body"]
                      })

    shell_skill = ShellSkill()
    registry.register("run_shell", "执行系统命令", shell_skill.run_shell,
                      parameters={
                          "type":"object",
                          "properties":{
                              "command":{"type":"string"},
                              "timeout":{"type":"integer"}
                          },
                          "required":["command"]
                      })

    ocr_skill = OCRSkill()
    registry.register("image_to_text", "识别图片文字", ocr_skill.image_to_text,
                      parameters={
                          "type":"object",
                          "properties":{
                              "image_path":{"type":"string"},
                              "language":{"type":"string"}
                          },
                          "required":["image_path"]
                      })

    llm = LLMClient(config["llm"], tools=registry.get_openai_tools())
    memory = Memory(db_path="data/agent_memory.db")
    safety = SafetyMiddleware(config["agent"]["high_risk_actions"])

    agent = AgentLoop(llm, registry, memory, safety, config["agent"]["max_steps"])
    print("🚀 本地 AI 智能体已启动（增强版），输入指令（输入 exit 退出）：")

    while True:
        user_input = input("👤 用户：")
        if user_input.lower() == "exit":
            break
        response = agent.run(user_input)
        print(f"🤖 智能体：{response}")

    memory.close()

if __name__ == "__main__":
    main()