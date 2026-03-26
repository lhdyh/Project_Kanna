// 刷新系统状态的函数
async function fetchStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();

        // 更新右上角状态徽章
        const badge = document.getElementById('global-status');
        badge.innerText = data.status;
        if (data.status === 'Online') {
            badge.style.backgroundColor = '#03dac6'; // 绿色
        } else {
            badge.style.backgroundColor = '#cf6679'; // 红色
        }

        // 更新卡片数据
        document.getElementById('qq-status').innerText = data.bot_qq;
        document.getElementById('msg-count').innerText = data.messages_today;
        document.getElementById('next-awake').innerText = data.next_awake;

    } catch (error) {
        console.error("无法获取系统状态:", error);
        document.getElementById('global-status').innerText = "连接丢失";
        document.getElementById('global-status').style.backgroundColor = '#cf6679';
    }
}

// 页面加载完成后立即执行一次
document.addEventListener('DOMContentLoaded', () => {
    fetchStatus();
    // 每 5 秒钟自动刷新一次状态
    setInterval(fetchStatus, 10000);
});