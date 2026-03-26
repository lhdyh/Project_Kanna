import yaml
from openai import AsyncOpenAI
import os

config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "config.yaml")
with open(config_path, 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

client = AsyncOpenAI(
    api_key=config['ai']['api_key'],
    base_url=config['ai']['base_url']
)

async def generate_text(system_prompt: str, messages: list) -> str:
    full_messages = [{"role": "system", "content": system_prompt}] + messages
    try:
        response = await client.chat.completions.create(
            model=config['ai']['model'],
            messages=full_messages,
            temperature=0.7
        )
        return response.choices[0].message.content

    except Exception as e:
        print(f"\n⚠️ 大模型 API 遇到了点小问题: {e}")
        return "【系统提示：栞那正在喝水/思考(API限制)，请稍等一分钟再跟我说话哦~】"