import json
import yaml
import os
import asyncio
import shutil
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel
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

agent = None
UPLOAD_DIR = "data/uploads"

def create_agent():
    global agent
    with open("config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

    registry = ToolRegistry()

    # ...（注册工具，同前，省略以节省篇幅，实际请使用之前完整注册代码）...
    # 这里请将之前完整的注册代码粘贴过来，确保所有工具都已注册。
    # 由于篇幅，我仅列出关键部分，请务必使用之前完整的 registry.register 调用。
    # 完整代码参见上一轮回复中的 server.py 注册部分。

    fs = FileSystemSkill()
    registry.register("list_files", "遍历指定目录下的文件", fs.list_files,
                      parameters={"type":"object","properties":{"directory":{"type":"string"}},"required":["directory"]})
    # ... 其他注册
    office = OfficeDocsSkill()
    registry.register("edit_word_doc", "编辑已有Word文档", office.edit_word_doc,
                      parameters={"type":"object","properties":{"filepath":{"type":"string"},"title":{"type":"string"},"paragraphs":{"type":"array","items":{"type":"string"}}},"required":["filepath"]})
    registry.register("write_excel_from_json", "写Excel", office.write_excel_from_json,
                      parameters={"type":"object","properties":{"filepath":{"type":"string"},"data":{"type":"string"}},"required":["filepath","data"]})
    # ... 等等，请完整复制。

    llm = LLMClient(config["llm"], tools=registry.get_openai_tools())
    memory = Memory(db_path="data/agent_memory.db")
    safety = SafetyMiddleware(config["agent"]["high_risk_actions"])
    agent = AgentLoop(llm, registry, memory, safety, config["agent"]["max_steps"])
    print("✅ 智能体初始化完成")

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_agent()
    yield
    if agent and hasattr(agent, 'memory'):
        agent.memory.close()

app = FastAPI(title="Local AI Agent", lifespan=lifespan)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    upload_dir = os.path.abspath(UPLOAD_DIR)
    os.makedirs(upload_dir, exist_ok=True)
    file_ext = Path(file.filename).suffix
    save_name = f"{Path(file.filename).stem}_{os.urandom(4).hex()}{file_ext}"
    file_path = os.path.join(upload_dir, save_name)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"filepath": file_path}

class ChatRequest(BaseModel):
    message: str = ""
    files: list = []

class ConfirmRequest(BaseModel):
    approved: bool

@app.post("/chat")
async def chat(request: ChatRequest):
    if not agent:
        raise HTTPException(status_code=500, detail="Agent not initialized")
    agent.set_uploaded_files(request.files)
    enhanced_message = f"{request.message}\n[系统指令] 你必须编辑上传的文件：{request.files}，绝对禁止创建新文件。"
    response = agent.run(enhanced_message)
    return {"reply": response, "logs": agent.logs, "confirm_needed": "⚠️ 操作需要确认" in response}

@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    if not agent:
        raise HTTPException(status_code=500, detail="Agent not initialized")
    agent.set_uploaded_files(request.files)
    enhanced_message = f"{request.message}\n[系统指令] 你必须编辑上传的文件：{request.files}，绝对禁止创建新文件。"

    queue = asyncio.Queue()
    loop = asyncio.get_event_loop()
    def thread_safe_callback(event):
        loop.call_soon_threadsafe(lambda: asyncio.ensure_future(queue.put(event)))

    import threading
    thread = threading.Thread(target=agent.run_stream, args=(enhanced_message, thread_safe_callback))
    thread.start()

    async def event_generator():
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=300)
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                if event.get("type") in ("done", "error"):
                    break
            except asyncio.TimeoutError:
                yield f"data: {json.dumps({'type': 'error', 'message': '请求超时'}, ensure_ascii=False)}\n\n"
                break
        thread.join()

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.post("/confirm")
async def confirm(request: ConfirmRequest):
    if not agent:
        raise HTTPException(status_code=500, detail="Agent not initialized")
    result = agent.continue_after_confirm(request.approved)
    return {"reply": result}

@app.get("/", response_class=HTMLResponse)
async def root():
    return """<html><head><meta http-equiv="refresh" content="0; url=/static/index.html"></head><body>跳转中...</body></html>"""

static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)