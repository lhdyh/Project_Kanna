import os

PROMPT_FILE = os.path.join(os.path.dirname(__file__), "roleplay_prompt.txt")
try:
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        ROLEPLAY_PROMPT = f.read()
except FileNotFoundError:
    ROLEPLAY_PROMPT = "你是一个虚拟助手。"


JUDGE_PROMPT = """你是一个后台判断系统。你需要根据当前时间和最近的聊天记录，判断现在是否适合主动给用户发消息。
当前时间：{current_time}
最后一次聊天时间：{last_chat_time}
最近的聊天记录：
{history}

规则：
1. 如果现在是凌晨 3 点到 7 点，回复 NO。
2. 如果适合发消息，回复 YES，并给出一个不超过 20 个字的主动开启话题的提示，注意，一定要以第一人称形式说出来！（比如：你复习得怎么样了，早上好，或者催他睡觉）。
格式严格为：YES/NO|话题提示"""
