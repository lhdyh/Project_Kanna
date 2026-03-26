from core.ai_client import generate_text
from config.prompts import JUDGE_PROMPT
from memory.database import get_recent_messages, get_last_chat_time
from datetime import datetime
from utils.time_utils import is_within_quiet_hours, get_time_of_day_greeting
from typing import Tuple

async def evaluate_proactive_action() -> Tuple[bool, str]:
    if is_within_quiet_hours(start_hour=3, end_hour=7):
        return False, "当前是免打扰休息时间"
    last_chat_time = await get_last_chat_time() or "无"
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history_raw = await get_recent_messages(limit=5)
    history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history_raw])

    prompt = JUDGE_PROMPT.format(
        current_time=current_time,
        last_chat_time=last_chat_time,
        history=history_text
    )

    # 询问大模型是否要发消息
    result = await generate_text("你是一个决策引擎，严格按照规则输出。", [{"role": "user", "content": prompt}])

    # 解析 "YES|催他睡觉"
    if result.startswith("YES"):
        topic = result.split("|")[1] if "|" in result else "问候一下"
        return True, topic
    return False, ""