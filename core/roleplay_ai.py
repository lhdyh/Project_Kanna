from core.ai_client import generate_text
from config.prompts import ROLEPLAY_PROMPT
from memory.database import get_recent_messages, save_message
import sqlite3
import os

async def generate_reply(user_message: str) -> str:
    # 1. 获取最近记忆
    history = await get_recent_messages(limit=8)
    # 2. 加入当前用户消息
    history.append({"role": "user", "content": user_message})
    await save_message("user", user_message)

    # 3. 呼叫大模型
    reply = await generate_text(ROLEPLAY_PROMPT, history)

    # 4. 保存 AI 的回复
    await save_message("assistant", reply)
    return reply


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "memory", "chat.db")


async def generate_proactive_message(topic: str) -> str:
    from memory.database import get_all_messages, save_message
    from core.ai_client import generate_text
    from config.prompts import ROLEPLAY_PROMPT

    history_data = await get_all_messages(limit=10)
    history_messages = [{"role": msg["role"], "content": msg["content"]} for msg in history_data]

    history_messages.append({
        "role": "system",
        "content": f"【系统后台指令】：请你现在主动向主人搭话。话题灵感：'{topic}'。请直接用你的角色性格和语气说出搭话内容，不要回答指令，不要带任何系统提示。"
    })

    reply = await generate_text(ROLEPLAY_PROMPT, history_messages)

    try:
        await save_message("assistant", reply)
    except Exception as e:
        print(f"主动消息保存记忆失败: {e}")

    return reply