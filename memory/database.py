import aiosqlite
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "chat.db")

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT,
                content TEXT,
                timestamp DATETIME
            )
        ''')
        await db.commit()

async def save_message(role: str, content: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('INSERT INTO messages (role, content, timestamp) VALUES (?, ?, ?)',
                       (role, content, datetime.now()))
        await db.commit()

async def get_recent_messages(limit=10):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute('SELECT role, content FROM messages ORDER BY id DESC LIMIT ?', (limit,)) as cursor:
            rows = await cursor.fetchall()
            return [{"role": row[0], "content": row[1]} for row in reversed(rows)]

async def get_last_chat_time():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute('SELECT timestamp FROM messages ORDER BY id DESC LIMIT 1') as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def get_all_messages(limit=50):
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute('SELECT id, role, content, timestamp FROM messages ORDER BY id DESC LIMIT ?', (limit,)) as cursor:
                rows = await cursor.fetchall()
                return [{"id": row[0], "role": row[1], "content": row[2], "timestamp": row[3]} for row in reversed(rows)]
    except Exception:
        return []

async def delete_message(msg_id: int):
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute('DELETE FROM messages WHERE id = ?', (msg_id,))
            await db.commit()
    except Exception as e:
        print(f"删除记忆失败: {e}")

async def get_message_count_today() -> int:
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute("SELECT COUNT(*) FROM messages WHERE DATE(timestamp) = DATE('now', 'localtime')") as cursor:
                row = await cursor.fetchone()
                return row[0] if row else 0
    except Exception:
        return 0

async def clear_all_messages():
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute('DELETE FROM messages')
            await db.commit()
    except Exception as e:
        print(f"清空所有记忆失败: {e}")
