import sys
import os
import queue
import threading
import time

LOG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "system.log")
log_queue = queue.Queue()

def log_worker():
    """后台独立线程：负责将队列中的日志安全地串行写入文件，避免阻塞异步主线程"""
    while True:
        try:
            items = []
            # 批量获取以减少文件打开次数
            while True:
                try:
                    items.append(log_queue.get_nowait())
                except queue.Empty:
                    break
            
            if items:
                with open(LOG_FILE, 'a', encoding='utf-8') as f:
                    for data in items:
                        if data.strip():
                            f.write(data)
                
                for _ in items:
                    log_queue.task_done()
            
            time.sleep(0.1) # 毫秒级休眠避免打满CPU
        except Exception:
            time.sleep(1) # 如果写入出错则稍等

# 启动后台守护线程
threading.Thread(target=log_worker, daemon=True, name="AsyncLogWorker").start()

class ConsoleTracker:
    def __init__(self, stream):
        self.stream = stream

    def write(self, data):
        try:
            self.stream.write(data)
        except UnicodeEncodeError:
            encoding = getattr(self.stream, 'encoding', 'utf-8') or 'utf-8'
            safe_data = data.encode(encoding, 'replace').decode(encoding)
            self.stream.write(safe_data)
        
        self.stream.flush()
        if data.strip():
            log_queue.put(data)

    def flush(self):
        self.stream.flush()

    def isatty(self):
        if hasattr(self.stream, 'isatty'):
            return self.stream.isatty()
        return False

    def __getattr__(self, name):
        return getattr(self.stream, name)

# 接管系统输出
sys.stdout = ConsoleTracker(sys.stdout)
sys.stderr = ConsoleTracker(sys.stderr)