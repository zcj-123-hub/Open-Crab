# 🤖 本地 AI 智能体 (Local AI Agent)

一个基于大语言模型（支持 DeepSeek、OpenAI、Ollama 等）的**本地自动化助手**，能通过自然语言执行文件管理、Office 文档处理、浏览器自动化、OCR、邮件发送等复杂任务。提供 Web 聊天界面，支持流式输出、文件上传与编辑。

---

## ✨ 功能特点

- 🧠 **多模型支持**：可连接 DeepSeek、OpenAI、Ollama 等任何兼容 OpenAI 接口的模型。
- 📂 **文件系统操作**：创建、移动、重命名、搜索、批量整理、压缩/解压。
- 📄 **Office 文档处理**：读取/生成/编辑 Word 文档、读取 Excel 并转为 JSON 或写回原文件。
- 🌐 **网络与系统工具**：发送 HTTP 请求、检查网站连通性、执行系统命令、读写剪贴板。
- 📷 **图片文字识别 (OCR)**：集成 Tesseract，支持中英文。
- ✉️ **邮件发送**：通过 SMTP 发送邮件（支持附件）。
- ⚡ **流式输出**：Web 界面支持类似 ChatGPT 的逐字输出，可暂停/继续。
- 🔒 **安全确认**：高风险操作（如修改文件、执行命令）需用户二次确认。
- 🧩 **技能热插拔**：所有工具以插件形式注册，易于扩展。

---

## 📁 项目结构
Local_AI_Agent/
├── main.py # 命令行启动入口
├── server.py # Web 服务启动入口
├── config.yaml # 模型密钥、系统路径等配置
├── requirements.txt # Python 依赖
├── core/ # 核心引擎
│ ├── agent_loop.py # ReAct 调度引擎（思考-行动-观察循环）
│ ├── llm_client.py # 大模型调用客户端
│ ├── tool_registry.py # 工具注册表
│ ├── memory.py # 本地记忆存储（SQLite）
│ └── safety.py # 安全中间件
├── skills/ # 技能插件
│ ├── file_system.py # 基础文件操作
│ ├── extended_file.py # 扩展文件操作（搜索、重命名、压缩）
│ ├── office_docs.py # Word/Excel 读写
│ ├── browser.py # 浏览器自动化（Playwright）
│ ├── net_utils.py # HTTP 请求
│ ├── system_utils.py # 系统信息、剪贴板
│ ├── note_taking.py # 快速笔记
│ ├── email_skill.py # 邮件发送
│ ├── shell_skill.py # 命令行执行
│ └── ocr_skill.py # 图片文字识别
├── static/ # 前端文件
│ └── index.html # 聊天界面
├── data/ # 运行时数据
│ ├── agent_memory.db # 记忆数据库
│ ├── agent.log # 日志
│ └── uploads/ # 上传文件暂存
└── tests/ # 单元测试

text

---

## 🚀 快速开始

### 1. 环境准备
- **Python 3.10+**
- **Tesseract OCR 引擎**（如需 OCR 功能）：  
  从 [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki) 下载 Windows 安装版并安装，**勾选中英文语言包**。  
  或使用 `winget`：
  ```bash
  winget install --id=UB-Mannheim.TesseractOCR -e
2. 安装依赖
bash
git clone https://github.com/zcj-123-hub/local_ai_agent.git
cd local_ai_agent
python -m venv venv
# Windows 激活
venv\Scripts\activate
# 安装依赖
pip install -r requirements.txt
playwright install chromium   # 浏览器自动化驱动
3. 配置模型
将项目根目录下的 config.example.yaml 复制为 config.yaml，并填入你的 API Key 等信息。

4. 启动服务
bash
# Web 界面（推荐）
python server.py
# 命令行交互
python main.py
Web 地址：http://localhost:8000

API 文档：http://localhost:8000/docs

5. 开始使用
在聊天框输入自然语言指令，例如：

“在桌面创建一个 test.txt，内容写 Hello World”

“读取这个 Word 模板，把实验目的、步骤填进去，保存到桌面”

“把成绩.xlsx 按成绩升序排序，写回原文件”

“识别这张图片里的文字，结果保存到 ocr_result.txt”

“用我的邮箱给 example@qq.com 发一封邮件，主题‘测试’，正文‘你好’”

🧪 运行测试
bash
pytest tests/ -v
🛠️ 扩展技能
在 skills/ 目录新建一个类，编写功能方法。

在 main.py 或 server.py 中使用 registry.register(...) 注册工具。

无需修改核心引擎即可使用。

📌 常见问题
文件修改后找不到：修改后的文件会自动移动到桌面，请检查桌面。

OCR 识别乱码：确保 Tesseract 语言包已安装，可在 config.yaml 配置路径。

超时错误：复杂任务可调大 max_steps 和 LLM 超时时间。

📄 许可证
MIT License

text

现在你的项目已经完善了文档，并且知道了如何推送到 `zcj-123-hub` 的 GitHub 仓库。按以上命令操作即可。