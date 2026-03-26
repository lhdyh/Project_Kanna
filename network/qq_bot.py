import asyncio
import websockets
import json
import yaml
from network.message_handler import handle_message

with open("config/config.yaml", 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

WS_URL = config['bot']['ws_url']

current_ws = None

def is_connected() -> bool:
    return current_ws is not None and current_ws.open

async def connect_to_qq():
    global current_ws
    while True:
        try:
            async with websockets.connect(WS_URL) as websocket:
                current_ws = websocket
                print(f"🔗 成功连接到 NapCatQQ 核心！({WS_URL})")
                async for message in websocket:
                    await handle_message(message, websocket)

        except Exception as e:
            print(f"⚠️ 连接 NapCatQQ 失败或断开，5秒后重试... 错误: {e}")
            current_ws = None
            await asyncio.sleep(5)

async def send_private_message(user_id: int, text: str):
    global current_ws
    if current_ws:
        payload = {
            "action": "send_private_msg",
            "params": {
                "user_id": user_id,
                "message": text
            }
        }
        try:
            await current_ws.send(json.dumps(payload))
        except Exception as e:
            print(f"❌ 发送消息时连接异常中断：{e}")
            current_ws = None
    else:
        print("❌ 发送失败：与 QQ 的连接已断开")