from datetime import datetime


def get_current_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_time(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def is_within_quiet_hours(start_hour=3, end_hour=7) -> bool:
    """
    判断当前时间是否处于“免打扰/静音”时段。
    默认凌晨 3 点到早上 7 点为免打扰时间。
    在这段时间内，大脑A就算苏醒，也会强制返回不发消息。
    """
    current_hour = datetime.now().hour

    # 处理跨天的情况，比如 23 点到次日 6 点
    if start_hour > end_hour:
        return current_hour >= start_hour or current_hour < end_hour
    else:
    # 正常情况，比如 3 点到 7 点
        return start_hour <= current_hour < end_hour


def get_time_of_day_greeting() -> str:
    hour = datetime.now().hour
    if 5 <= hour < 11:
        return "早晨"
    elif 11 <= hour < 14:
        return "中午"
    elif 14 <= hour < 18:
        return "下午"
    elif 18 <= hour < 23:
        return "晚上"
    else:
        return "深夜"