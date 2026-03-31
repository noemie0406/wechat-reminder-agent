"""
配置加载和管理模块
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ConfigLoader:
    """配置加载器"""

    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_file = self.config_dir / "config.yaml"
        self.default_config_file = self.config_dir / "default_config.yaml"
        self.config: Dict[str, Any] = {}

    def load(self) -> Dict[str, Any]:
        """加载配置文件"""
        try:
            # 确保配置目录存在
            self.config_dir.mkdir(parents=True, exist_ok=True)

            # 如果用户配置文件不存在，复制默认配置
            if not self.config_file.exists():
                if self.default_config_file.exists():
                    import shutil
                    shutil.copy(self.default_config_file, self.config_file)
                    logger.info(f"已创建用户配置文件: {self.config_file}")
                else:
                    raise FileNotFoundError(f"默认配置文件不存在: {self.default_config_file}")

            # 加载配置文件
            with open(self.config_file, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)

            # 验证配置
            self._validate_config()

            logger.info(f"配置文件加载成功: {self.config_file}")
            return self.config

        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            raise

    def _validate_config(self):
        """验证配置结构"""
        required_sections = ['wechat', 'contacts', 'schedule', 'messages', 'app']
        for section in required_sections:
            if section not in self.config:
                raise ValueError(f"配置缺少必要部分: {section}")

        # 验证联系人配置
        if '爸爸' not in self.config['contacts'] or '妈妈' not in self.config['contacts']:
            raise ValueError("配置中必须包含爸爸和妈妈的联系人信息")

        # 验证微信配置
        if 'window_title' not in self.config['wechat']:
            self.config['wechat']['window_title'] = "微信"

        # 验证时间格式
        for reminder in self.config['schedule']['medicine']['reminders']:
            if 'time' not in reminder or 'name' not in reminder:
                raise ValueError(f"吃药提醒配置格式错误: {reminder}")

        logger.debug("配置验证通过")

    def save(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, allow_unicode=True, default_flow_style=False)
            logger.info(f"配置文件已保存: {self.config_file}")
        except Exception as e:
            logger.error(f"保存配置文件失败: {e}")
            raise

    def update_section(self, section: str, data: Dict[str, Any]):
        """更新配置部分"""
        if section not in self.config:
            self.config[section] = {}

        self.config[section].update(data)
        self.save()

    def get_contact(self, name: str) -> Optional[Dict[str, Any]]:
        """获取联系人配置"""
        return self.config['contacts'].get(name)

    def get_medicine_schedule(self) -> Dict[str, Any]:
        """获取吃药提醒配置"""
        return self.config['schedule']['medicine']

    def get_birthday_schedule(self) -> Dict[str, Any]:
        """获取生日提醒配置"""
        return self.config['schedule']['birthday']

    def get_message_template(self, template_type: str) -> str:
        """获取消息模板"""
        return self.config['messages'].get(f"{template_type}_template", "")

    def get_app_setting(self, key: str, default: Any = None) -> Any:
        """获取应用设置"""
        return self.config['app'].get(key, default)

    def is_medicine_enabled(self) -> bool:
        """检查吃药提醒是否启用"""
        return self.config['schedule']['medicine'].get('enabled', False)

    def is_birthday_enabled(self) -> bool:
        """检查生日提醒是否启用"""
        return self.config['schedule']['birthday'].get('enabled', False)

    def set_medicine_enabled(self, enabled: bool):
        """设置吃药提醒启用状态"""
        self.config['schedule']['medicine']['enabled'] = enabled
        self.save()

    def set_birthday_enabled(self, enabled: bool):
        """设置生日提醒启用状态"""
        self.config['schedule']['birthday']['enabled'] = enabled
        self.save()


# 全局配置实例
_config_instance: Optional[ConfigLoader] = None

def get_config() -> ConfigLoader:
    """获取全局配置实例"""
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader()
        _config_instance.load()
    return _config_instance