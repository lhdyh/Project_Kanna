from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from datetime import datetime
import os
import yaml

from memory.database import get_message_count_today, get_all_messages, delete_message, clear_all_messages
import network.qq_bot

web_router = APIRouter()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


class SettingsUpdate(BaseModel):
    master_qq: int
    base_url: str
    model: str
    api_key: str
    interval: int
    prompt: str
    random_mode: bool
    random_min: int
    random_max: int

@web_router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@web_router.get("/memory", response_class=HTMLResponse)
async def memory_page(request: Request):
    return templates.TemplateResponse("memory.html", {"request": request})


@web_router.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    with open("config/config.yaml", 'r', encoding='utf-8') as f:
        current_config = yaml.safe_load(f)

    from config.prompts import ROLEPLAY_PROMPT

    return templates.TemplateResponse("settings.html", {
        "request": request,
        "current_prompt": ROLEPLAY_PROMPT,
        "master_qq": current_config.get('bot', {}).get('master_qq', 0),
        "base_url": current_config['ai'].get('base_url', ''),
        "model": current_config['ai'].get('model', ''),
        "api_key": current_config['ai']['api_key'],
        "interval": current_config['scheduler']['check_interval_minutes'],
        "random_mode": current_config['scheduler'].get('random_mode', False),
        "random_min": current_config['scheduler'].get('random_min', 5),
        "random_max": current_config['scheduler'].get('random_max', 30)
    })


@web_router.post("/api/settings")
async def update_settings(data: SettingsUpdate):
    with open("config/config.yaml", 'r', encoding='utf-8') as f:
        c = yaml.safe_load(f)
    if 'bot' not in c:
        c['bot'] = {}
    c['bot']['master_qq'] = data.master_qq
    c['ai']['base_url'] = data.base_url
    c['ai']['model'] = data.model
    c['ai']['api_key'] = data.api_key
    c['scheduler']['check_interval_minutes'] = data.interval
    c['scheduler']['random_mode'] = data.random_mode
    c['scheduler']['random_min'] = data.random_min
    c['scheduler']['random_max'] = data.random_max
    with open("config/config.yaml", 'w', encoding='utf-8') as f:
        yaml.dump(c, f, allow_unicode=True)

    with open("config/roleplay_prompt.txt", 'w', encoding='utf-8') as f:
        f.write(data.prompt)

    return {"status": "success", "message": "配置已保存！请在终端重启程序以应用新人设。"}


@web_router.get("/api/status")
async def get_system_status(request: Request):
    real_count = await get_message_count_today()

    next_awake_str = "获取中..."
    try:
        scheduler = request.app.state.scheduler
        job = scheduler.get_job('proactive_job')

        if job and job.next_run_time:
            now = datetime.now(job.next_run_time.tzinfo)
            diff = job.next_run_time - now

            total_seconds = int(diff.total_seconds())
            if total_seconds <= 0:
                next_awake_str = "正在苏醒..."
            else:
                minutes, seconds = divmod(total_seconds, 60)
                next_awake_str = f"{minutes}分 {seconds}秒后"
    except Exception as e:
        next_awake_str = "读取倒计时失败"

    try:
        # Check connection on every request
        if getattr(network.qq_bot, "current_ws", None) is not None and getattr(network.qq_bot.current_ws, "open", False):
            bot_qq_str = "已接入 (NapCat)"
        elif getattr(network.qq_bot, "current_ws", None) is not None and not getattr(network.qq_bot.current_ws, "closed", True):
            bot_qq_str = "已接入 (NapCat)"
        else:
            bot_qq_str = "未接入 (请检查环境)"
    except Exception as e:
        print(f"Error checking NapCat status: {e}")
        bot_qq_str = "状态未知"

    return {
        "status": "Online",
        "bot_qq": bot_qq_str,
        "messages_today": real_count,
        "next_awake": next_awake_str,
        "memory_status": "正常"
    }


@web_router.get("/api/messages")
async def api_get_messages():
    return {"messages": await get_all_messages(limit=50)}

@web_router.delete("/api/messages/clear_all")
async def api_clear_all_messages():
    await clear_all_messages()
    return {"status": "success", "message": "所有记忆已清除"}

@web_router.delete("/api/messages/{msg_id}")
async def api_delete_message(msg_id: int):
    await delete_message(msg_id)
    return {"status": "success"}

@web_router.get("/api/logs")
async def get_system_logs():
    log_path = os.path.join(os.path.dirname(BASE_DIR), "system.log")

    if not os.path.exists(log_path):
        return {"logs": ["等待系统初始化..."]}

    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        filtered_logs = []
        for line in lines:
            line = line.strip()
            if "GET /api/status HTTP/1.1" in line or "GET /api/messages HTTP/1.1" in line:
                continue
            if line:
                filtered_logs.append(line)

        return {"logs": filtered_logs[-30:]}
    except Exception as e:
        return {"logs": [f"读取日志失败: {e}"]}

