import json
import yaml
from core.roleplay_ai import generate_reply

# 加载配置中的主人QQ号
with open("config/config.yaml", 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)
MASTER_QQ = config['bot']['master_qq']


async def handle_message(raw_msg, websocket):
    data = json.loads(raw_msg)

    # 1. 过滤掉心跳包、系统通知等非聊天事件
    if data.get("post_type") != "message":
        return

    # 2. 只处理私聊消息，忽略群聊
    if data.get("message_type") != "private":
        return

    sender_id = data.get("user_id")
    text = data.get("raw_message", "")

    # 3. 核心安全白名单
    if sender_id != MASTER_QQ:
        print(f"🔒 拦截了来自非主人 QQ ({sender_id}) 的消息")
        return

    print(f"📩 收到主人消息: {text}")

    # 4. 呼叫“大脑B”生成回复
    reply = await generate_reply(text)
    print(f"✉️ AI 准备回复: {reply}")

    # 5. 将回复打包成 NapCat 指令，发回给QQ
    payload = {
        "action": "send_private_msg",
        "params": {
            "user_id": sender_id,
            "message": reply
        }
    }
    await websocket.send(json.dumps(payload))