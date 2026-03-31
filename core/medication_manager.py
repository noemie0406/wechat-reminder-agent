"""
药物管理器
"""
import logging
from typing import Dict, Any, List
from config.config_loader import get_config

logger = logging.getLogger(__name__)

class MedicationManager:
    """药物管理器"""

    def __init__(self):
        self.config = get_config()

    def get_medications_for_contact(self, contact_name: str, schedule_name: str) -> Dict[str, Any]:
        """
        获取联系人在特定时间的药物信息

        Args:
            contact_name: 联系人名称
            schedule_name: 时间名称（morning/noon/evening）

        Returns:
            药物信息字典，包含 name 和 dosage
        """
        contact_config = self.config.get_contact(contact_name)
        if not contact_config:
            logger.error(f"未找到联系人配置: {contact_name}")
            return {}

        medicines_config = contact_config.get('medicines', {}).get(schedule_name)
        if not medicines_config:
            logger.error(f"未找到 {contact_name} 的 {schedule_name} 药物配置")
            return {}

        if not medicines_config.get('enabled', True):
            logger.debug(f"{contact_name} 的 {schedule_name} 药物提醒已禁用")
            return {}

        return {
            'name': medicines_config['name'],
            'dosage': medicines_config['dosage'],
            'enabled': medicines_config.get('enabled', True)
        }

    def get_all_medications(self, schedule_name: str) -> Dict[str, Dict[str, Any]]:
        """
        获取所有联系人在特定时间的药物信息

        Args:
            schedule_name: 时间名称（morning/noon/evening）

        Returns:
            字典：联系人名称 -> 药物信息
        """
        medications = {}
        for contact_name in ['爸爸', '妈妈']:
            med_info = self.get_medications_for_contact(contact_name, schedule_name)
            if med_info:
                medications[contact_name] = med_info

        return medications

    def is_medication_enabled(self, contact_name: str, schedule_name: str) -> bool:
        """检查药物提醒是否启用"""
        med_info = self.get_medications_for_contact(contact_name, schedule_name)
        return bool(med_info) and med_info.get('enabled', True)

    def get_contact_birthday(self, contact_name: str) -> str:
        """获取联系人生日"""
        contact_config = self.config.get_contact(contact_name)
        if not contact_config:
            return ""

        return contact_config.get('birthday', "")

    def get_today_birthdays(self) -> List[str]:
        """获取今天生日的联系人列表"""
        from datetime import datetime

        today = datetime.now().strftime("%m-%d")
        birthday_contacts = []

        for contact_name in ['爸爸', '妈妈']:
            birthday = self.get_contact_birthday(contact_name)
            if birthday == today:
                birthday_contacts.append(contact_name)

        return birthday_contacts


# 全局药物管理器实例
_medication_manager_instance = None

def get_medication_manager() -> MedicationManager:
    """获取全局药物管理器实例"""
    global _medication_manager_instance
    if _medication_manager_instance is None:
        _medication_manager_instance = MedicationManager()
    return _medication_manager_instance