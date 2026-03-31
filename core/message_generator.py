"""
消息生成器
"""
import logging
from typing import Dict, Any, List
from config.config_loader import get_config
from core.weather import format_weather_message

logger = logging.getLogger(__name__)

class MessageGenerator:
    """消息生成器"""

    def __init__(self):
        self.config = get_config().config

    def generate_medicine_message(self, contact_name: str, schedule_name: str) -> str:
        """
        生成吃药提醒消息

        Args:
            contact_name: 联系人名称（爸爸/妈妈）
            schedule_name: 时间名称（morning/noon/evening）

        Returns:
            格式化后的消息
        """
        contact_config = self.config['contacts'].get(contact_name)
        if not contact_config:
            logger.error(f"未找到联系人配置: {contact_name}")
            return ""

        # 获取药物信息
        medicines_config = contact_config['medicines'].get(schedule_name)
        if not medicines_config:
            logger.error(f"未找到 {contact_name} 的 {schedule_name} 药物配置")
            return ""

        if not medicines_config.get('enabled', True):
            logger.info(f"{contact_name} 的 {schedule_name} 药物提醒已禁用")
            return ""

        medicine_name = medicines_config['name']
        dosage = medicines_config['dosage']

        # 获取消息模板
        template = self.config['messages'].get('medicine_template',
                                             "亲爱的{name}，该吃药了～记得吃{medicine} {dosage}哦！")

        # 格式化消息
        message = template.format(
            name=contact_name,
            medicine=medicine_name,
            dosage=dosage
        )

        # 早上8点附加天气信息
        if schedule_name == "morning":
            try:
                config = get_config()
                city = config.config.get("weather", {}).get("city", "北京")
                weather_msg = format_weather_message(city)
                if weather_msg:
                    message = message + "\n\n" + weather_msg
            except Exception as e:
                logger.warning(f"获取天气信息失败，跳过天气提醒: {e}")

        logger.debug(f"生成吃药提醒消息: {contact_name} - {schedule_name}: {message}")
        return message

    def generate_birthday_message(self, contact_name: str) -> str:
        """
        生成生日祝福消息

        Args:
            contact_name: 联系人名称（爸爸/妈妈）

        Returns:
            格式化后的消息
        """
        # 获取消息模板
        template = self.config['messages'].get('birthday_template',
                                             "亲爱的{name}，生日快乐，永远爱你的女儿～")

        # 格式化消息
        message = template.format(name=contact_name)

        logger.debug(f"生成生日祝福消息: {contact_name}: {message}")
        return message

    def get_all_medicine_messages(self, schedule_name: str) -> Dict[str, str]:
        """
        获取所有联系人的吃药提醒消息

        Args:
            schedule_name: 时间名称（morning/noon/evening）

        Returns:
            字典：联系人名称 -> 消息内容
        """
        messages = {}
        for contact_name in ['爸爸', '妈妈']:
            message = self.generate_medicine_message(contact_name, schedule_name)
            if message:  # 只添加非空消息
                messages[contact_name] = message

        return messages

    def get_all_birthday_messages(self, birthday_contacts: List[str]) -> Dict[str, str]:
        """
        获取所有生日联系人的祝福消息

        Args:
            birthday_contacts: 生日联系人列表

        Returns:
            字典：联系人名称 -> 消息内容
        """
        messages = {}
        for contact_name in birthday_contacts:
            message = self.generate_birthday_message(contact_name)
            if message:
                messages[contact_name] = message

        return messages

    def get_schedule_display_name(self, schedule_name: str) -> str:
        """获取时间段的显示名称"""
        display_names = {
            'morning': '早上',
            'noon': '中午',
            'evening': '晚上'
        }
        return display_names.get(schedule_name, schedule_name)


# 全局消息生成器实例
_message_generator_instance = None

def get_message_generator() -> MessageGenerator:
    """获取全局消息生成器实例"""
    global _message_generator_instance
    if _message_generator_instance is None:
        _message_generator_instance = MessageGenerator()
    return _message_generator_instance