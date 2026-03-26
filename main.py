import uvicorn
import yaml
import asyncio
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import random
import utils.logger as logger
from memory.database import init_db, save_message
from core.judge_ai import evaluate_proactive_action
from core.roleplay_ai import generate_reply, generate_proactive_message
from network.qq_bot import connect_to_qq, send_private_message
from web.web_server import web_router

with open("config/config.yaml", 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

scheduler = None
# 定时任务：大脑A苏醒
async def proactive_check():
    print("\n🧠 大脑A苏醒，检查是否需要主动发消息...")
    should_send, topic = await evaluate_proactive_action()

    if should_send:
        print(f"💡 决定主动发消息！话题提示：{topic}")
        print(f"✉️ 执行主动发送: {topic}")
        await send_private_message(config['bot']['master_qq'], topic)
        await save_message("assistant", topic)

    else:
        print("💤 结论：时机不合适，继续潜水。")
    global scheduler
    is_random = config['scheduler'].get('random_mode', False)
    if is_random and scheduler:
        rand_min = config['scheduler'].get('random_min', 5)
        rand_max = config['scheduler'].get('random_max', 30)
        new_interval = random.randint(rand_min, rand_max)
        print(f"🎲 [随机模式] 骰子掷出！栞那将在 {new_interval} 分钟后再次苏醒。")
        scheduler.reschedule_job('proactive_job', trigger='interval', minutes=new_interval)

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 正在初始化 Project Kanna 服务集群...")
    await init_db()
    global scheduler
    scheduler = AsyncIOScheduler()
    is_random = config['scheduler'].get('random_mode', False)
    if is_random:
        start_mins = random.randint(config['scheduler'].get('random_min', 5), config['scheduler'].get('random_max', 30))
        print(f"🎲 随机苏醒已开启，首次苏醒设定为 {start_mins} 分钟后")
    else:
        start_mins = config['scheduler']['check_interval_minutes']

    scheduler.add_job(proactive_check, 'interval', minutes=start_mins, id='proactive_job')
    scheduler.start()
    app.state.scheduler = scheduler
    asyncio.create_task(connect_to_qq())
    print("✅ 服务集群启动完毕！")

    yield

    print("🛑 服务正在关闭...")

app = FastAPI(title="Project Kanna", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="web/static"), name="static")
app.include_router(web_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True, access_log=False)