"""
天气信息获取模块 - 使用 wttr.in 免费天气 API
"""
import logging
import json
import urllib.request
import urllib.parse
from typing import Optional

logger = logging.getLogger(__name__)

# 天气状态码对应中文描述
WEATHER_CODES = {
    113: "晴天",
    116: "局部多云",
    119: "多云",
    122: "阴天",
    143: "有雾",
    176: "有零星小雨",
    179: "有零星小雪",
    182: "有零星冻雨",
    185: "有零星冻雨",
    200: "有雷阵雨",
    227: "有大雪",
    230: "有暴雪",
    248: "有大雾",
    260: "有浓雾",
    263: "有零星小雨",
    266: "小雨",
    281: "有冻雨",
    284: "有冻雨",
    293: "局部小雨",
    296: "小雨",
    299: "中雨",
    302: "中雨",
    305: "大雨",
    308: "大雨",
    311: "有冻雨",
    314: "有冻雨",
    317: "小雪",
    320: "小雪",
    323: "局部小雪",
    326: "小雪",
    329: "中雪",
    332: "中雪",
    335: "大雪",
    338: "大雪",
    350: "有冰雹",
    353: "有零星小雨",
    356: "中到大雨",
    359: "暴雨",
    362: "有小雨夹雪",
    365: "有雨夹雪",
    368: "有小雪",
    371: "有中到大雪",
    374: "有小雨夹冰雹",
    377: "有雨夹冰雹",
    386: "有雷阵雨",
    389: "有大雷雨",
    392: "有雷阵雪",
    395: "有大雷雪",
}


def get_weather(city: str = "北京") -> Optional[dict]:
    """
    获取指定城市的天气信息

    Args:
        city: 城市名称（中文或英文）

    Returns:
        天气信息字典，包含：
        - description: 天气描述（如"晴天"）
        - temp_max: 最高温度
        - temp_min: 最低温度
        - feels_like: 体感温度
        - humidity: 湿度
    """
    try:
        # 使用 wttr.in JSON API
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=j1"
        
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "WeChatReminderBot/1.0"}
        )
        
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
        
        # 解析天气数据
        current = data["current_condition"][0]
        today = data["weather"][0]
        
        weather_code = int(current.get("weatherCode", 113))
        description = WEATHER_CODES.get(weather_code, "天气未知")
        
        temp_max = today.get("maxtempC", "?")
        temp_min = today.get("mintempC", "?")
        feels_like = current.get("FeelsLikeC", "?")
        humidity = current.get("humidity", "?")
        
        # 风速
        wind_speed = int(current.get("windspeedKmph", 0))
        wind_desc = ""
        if wind_speed >= 62:
            wind_desc = "，有大风，注意防风"
        elif wind_speed >= 40:
            wind_desc = "，有中等风力"
        
        # 特殊天气提示
        tips = ""
        if weather_code in [200, 386, 389, 392, 395]:
            tips = "，记得带伞！"
        elif weather_code in [176, 263, 266, 293, 296, 299, 302, 305, 308, 353, 356, 359]:
            tips = "，记得带伞！"
        elif weather_code in [113, 116]:
            if int(temp_max) >= 35:
                tips = "，天气炎热注意防晒！"
        elif weather_code in [227, 230, 317, 320, 323, 326, 329, 332, 335, 338]:
            tips = "，路滑注意安全！"
        
        return {
            "description": description,
            "temp_max": temp_max,
            "temp_min": temp_min,
            "feels_like": feels_like,
            "humidity": humidity,
            "tips": tips,
            "wind_desc": wind_desc,
        }
        
    except Exception as e:
        logger.warning(f"获取天气信息失败: {e}")
        return None


def get_tomorrow_weather(city: str = "北京") -> Optional[dict]:
    """
    获取指定城市明天的天气信息
    """
    try:
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=j1"
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "WeChatReminderBot/1.0"}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        tomorrow = data["weather"][1]  # index 1 = 明天
        # 用明天中午12点的天气code
        hourly = tomorrow.get("hourly", [])
        weather_code = 113
        for h in hourly:
            if h.get("time") in ("1200", "1100", "1300"):
                weather_code = int(h.get("weatherCode", 113))
                break
        if not hourly:
            weather_code = 113

        description = WEATHER_CODES.get(weather_code, "天气未知")
        temp_max = tomorrow.get("maxtempC", "?")
        temp_min = tomorrow.get("mintempC", "?")

        # 特殊天气提示
        tips = ""
        if weather_code in [200, 386, 389, 392, 395,
                             176, 263, 266, 293, 296, 299, 302, 305, 308, 353, 356, 359]:
            tips = "，记得带伞！"
        elif weather_code in [113, 116]:
            try:
                if int(temp_max) >= 35:
                    tips = "，天气炎热注意防晒！"
            except Exception:
                pass
        elif weather_code in [227, 230, 317, 320, 323, 326, 329, 332, 335, 338]:
            tips = "，路滑注意安全！"

        return {
            "description": description,
            "temp_max": temp_max,
            "temp_min": temp_min,
            "tips": tips,
        }

    except Exception as e:
        logger.warning(f"获取明天天气信息失败: {e}")
        return None


def format_tomorrow_weather_message(city: str = "北京") -> str:
    """
    生成明天天气提醒文字
    """
    weather = get_tomorrow_weather(city)
    if not weather:
        return ""
    msg = (
        f"明天{city}天气：{weather['description']}，"
        f"{weather['temp_min']}~{weather['temp_max']}°C"
        f"{weather['tips']}"
    )
    return msg


def format_weather_message(city: str = "北京") -> str:
    """
    生成天气提醒文字

    Args:
        city: 城市名称

    Returns:
        格式化的天气信息字符串，获取失败时返回空字符串
    """
    weather = get_weather(city)
    if not weather:
        return ""
    
    msg = (
        f"今天{city}天气：{weather['description']}，"
        f"{weather['temp_min']}~{weather['temp_max']}°C"
        f"{weather['wind_desc']}"
        f"{weather['tips']}"
    )
    return msg
