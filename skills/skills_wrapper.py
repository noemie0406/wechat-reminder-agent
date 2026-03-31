#!/usr/bin/env python3
"""
微信自动化技能包装器
为腾讯QCLAW平台提供标准化的技能接口

此模块将微信提醒项目的核心功能包装成统一的技能接口，
每个技能提供标准化的输入、输出和错误处理。
"""

import json
import logging
import time
from typing import Dict, Any, Optional, List
from pathlib import Path

# 导入项目模块
try:
    from config.config_loader import get_config, ConfigLoader
    from core.wechat_controller import get_wechat_controller, WeChatController
    from core.scheduler import get_scheduler, ReminderScheduler
    from core.message_generator import get_message_generator, MessageGenerator
    from core.medication_manager import get_medication_manager, MedicationManager
    from service import WeChatReminderService
except ImportError as e:
    print(f"导入项目模块失败: {e}")
    print("请确保在项目根目录运行，或已安装依赖")
    raise

logger = logging.getLogger(__name__)


class SkillBase:
    """技能基类，定义标准技能接口"""

    def __init__(self, skill_id: str, skill_name: str, skill_version: str = "1.0.0"):
        self.skill_id = skill_id
        self.skill_name = skill_name
        self.skill_version = skill_version
        self.config = get_config()

    def execute(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行技能的标准接口

        Args:
            input_params: 输入参数字典

        Returns:
            标准化的输出字典，包含：
            - success: 是否成功
            - data: 技能执行结果数据
            - error: 错误信息（如果失败）
            - metadata: 元数据（技能ID、时间戳等）
        """
        start_time = time.time()

        try:
            # 验证输入参数
            self.validate_input(input_params)

            # 执行具体技能逻辑
            result = self._execute_skill(input_params)

            # 构建成功响应
            return {
                "success": True,
                "data": result,
                "error": None,
                "metadata": {
                    "skill_id": self.skill_id,
                    "skill_name": self.skill_name,
                    "skill_version": self.skill_version,
                    "execution_time": time.time() - start_time,
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                }
            }

        except Exception as e:
            # 构建失败响应
            return {
                "success": False,
                "data": None,
                "error": {
                    "code": self.get_error_code(e),
                    "message": str(e),
                    "details": self.get_error_details(e)
                },
                "metadata": {
                    "skill_id": self.skill_id,
                    "skill_name": self.skill_name,
                    "skill_version": self.skill_version,
                    "execution_time": time.time() - start_time,
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                }
            }

    def validate_input(self, input_params: Dict[str, Any]):
        """验证输入参数，子类可重写"""
        pass

    def _execute_skill(self, input_params: Dict[str, Any]) -> Any:
        """执行具体技能逻辑，子类必须实现"""
        raise NotImplementedError("子类必须实现_execute_skill方法")

    def get_error_code(self, error: Exception) -> str:
        """根据异常类型获取错误码"""
        error_type = type(error).__name__
        error_codes = {
            "FileNotFoundError": "FILE_NOT_FOUND",
            "ValueError": "VALIDATION_ERROR",
            "KeyError": "CONFIG_MISSING",
            "Exception": "UNKNOWN_ERROR"
        }
        return error_codes.get(error_type, "UNKNOWN_ERROR")

    def get_error_details(self, error: Exception) -> Dict[str, Any]:
        """获取错误详细信息"""
        return {
            "error_type": type(error).__name__,
            "traceback": str(error)
        }


# ============================================================================
# 微信控制技能
# ============================================================================

class WeChatSendMessageSkill(SkillBase):
    """微信发送消息技能"""

    def __init__(self):
        super().__init__("wechat.send_message", "微信发送消息", "1.0.0")
        self.wechat_controller = get_wechat_controller()

    def validate_input(self, input_params: Dict[str, Any]):
        required_params = ["contact_name", "message"]
        for param in required_params:
            if param not in input_params:
                raise ValueError(f"缺少必要参数: {param}")

        if not isinstance(input_params["contact_name"], str):
            raise ValueError("contact_name必须是字符串")

        if not isinstance(input_params["message"], str):
            raise ValueError("message必须是字符串")

    def _execute_skill(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        contact_name = input_params["contact_name"]
        message = input_params["message"]
        max_retries = input_params.get("max_retries", 3)

        # 执行发送
        success = self.wechat_controller.send_message(
            contact_name=contact_name,
            message=message,
            max_retries=max_retries
        )

        return {
            "contact_name": contact_name,
            "message": message[:100] + "..." if len(message) > 100 else message,
            "success": success,
            "max_retries": max_retries,
            "actual_retries": getattr(self.wechat_controller, '_last_retry_count', 0)
        }


class WeChatTestConnectionSkill(SkillBase):
    """微信连接测试技能"""

    def __init__(self):
        super().__init__("wechat.test_connection", "微信连接测试", "1.0.0")
        self.wechat_controller = get_wechat_controller()

    def _execute_skill(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        test_contact = input_params.get("test_contact", "测试")

        # 执行测试
        connected = self.wechat_controller.test_connection()

        return {
            "connected": connected,
            "test_contact": test_contact,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }


# ============================================================================
# 定时调度技能
# ============================================================================

class SchedulerStartSkill(SkillBase):
    """启动定时调度器技能"""

    def __init__(self):
        super().__init__("scheduler.start", "启动定时调度器", "1.0.0")
        self.scheduler = get_scheduler()

    def _execute_skill(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        auto_reload = input_params.get("auto_reload_config", True)

        # 启动调度器
        self.scheduler.start()

        # 获取任务信息
        config = get_config()
        medicine_enabled = config.is_medicine_enabled()
        birthday_enabled = config.is_birthday_enabled()

        # 统计任务数量
        total_jobs = 0
        if medicine_enabled:
            medicine_schedule = config.get_medicine_schedule()
            total_jobs += len(medicine_schedule.get('reminders', []))
        if birthday_enabled:
            total_jobs += 1

        return {
            "started": True,
            "auto_reload": auto_reload,
            "total_jobs": total_jobs,
            "enabled_jobs": {
                "medicine": medicine_enabled,
                "birthday": birthday_enabled
            }
        }


class SchedulerGetNextRunsSkill(SkillBase):
    """获取下次运行时间技能"""

    def __init__(self):
        super().__init__("scheduler.get_next_runs", "获取下次运行时间", "1.0.0")
        self.scheduler = get_scheduler()

    def _execute_skill(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        next_runs = self.scheduler.get_next_run_times()

        return {
            "next_runs": next_runs,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }


# ============================================================================
# 消息生成技能
# ============================================================================

class MessageGenerateMedicineSkill(SkillBase):
    """生成吃药提醒消息技能"""

    def __init__(self):
        super().__init__("message.generate_medicine", "生成吃药提醒消息", "1.0.0")
        self.message_generator = get_message_generator()

    def validate_input(self, input_params: Dict[str, Any]):
        required_params = ["contact_name", "schedule_name"]
        for param in required_params:
            if param not in input_params:
                raise ValueError(f"缺少必要参数: {param}")

        # 验证联系人
        contact_name = input_params["contact_name"]
        if contact_name not in ["爸爸", "妈妈"]:
            raise ValueError("contact_name必须是'爸爸'或'妈妈'")

        # 验证时间名称
        schedule_name = input_params["schedule_name"]
        if schedule_name not in ["morning", "noon", "evening"]:
            raise ValueError("schedule_name必须是'morning'、'noon'或'evening'")

    def _execute_skill(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        contact_name = input_params["contact_name"]
        schedule_name = input_params["schedule_name"]

        # 生成消息
        message = self.message_generator.generate_medicine_message(
            contact_name=contact_name,
            schedule_name=schedule_name
        )

        # 获取显示名称
        display_name = self.message_generator.get_schedule_display_name(schedule_name)

        return {
            "contact_name": contact_name,
            "schedule_name": schedule_name,
            "display_name": display_name,
            "message": message,
            "has_message": bool(message)
        }


# ============================================================================
# 配置管理技能
# ============================================================================

class ConfigLoadSkill(SkillBase):
    """加载配置文件技能"""

    def __init__(self):
        super().__init__("config.load", "加载配置文件", "1.0.0")

    def validate_input(self, input_params: Dict[str, Any]):
        # 可选参数验证
        if "config_dir" in input_params and not isinstance(input_params["config_dir"], str):
            raise ValueError("config_dir必须是字符串")

        if "config_file" in input_params and not isinstance(input_params["config_file"], str):
            raise ValueError("config_file必须是字符串")

    def _execute_skill(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        config_dir = input_params.get("config_dir", "config")
        config_file = input_params.get("config_file", "config.yaml")
        create_default = input_params.get("create_default", True)

        # 创建配置加载器实例
        config_loader = ConfigLoader(config_dir=config_dir)
        config_loader.config_file = Path(config_dir) / config_file

        # 检查文件是否存在
        config_exists = config_loader.config_file.exists()

        # 加载配置
        config_data = config_loader.load()

        # 获取配置部分
        config_sections = list(config_data.keys())

        return {
            "config_file": str(config_loader.config_file),
            "config_exists_before": config_exists,
            "created_default": not config_exists and create_default,
            "config_sections": config_sections,
            "config_keys": list(config_data.keys())
        }


# ============================================================================
# 服务控制技能
# ============================================================================

class ServiceStartSkill(SkillBase):
    """启动微信提醒服务技能"""

    def __init__(self):
        super().__init__("service.start", "启动微信提醒服务", "1.0.0")
        self.service = None

    def _execute_skill(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        # 创建服务实例
        self.service = WeChatReminderService()

        # 在后台线程中启动服务
        import threading
        service_thread = threading.Thread(
            target=self.service.run,
            daemon=True
        )
        service_thread.start()

        # 等待服务初始化
        time.sleep(2)

        return {
            "started": True,
            "running": getattr(self.service, 'running', False),
            "service_thread": service_thread.is_alive(),
            "start_time": time.strftime("%Y-%m-%d %H:%M:%S")
        }


class ServiceStatusSkill(SkillBase):
    """获取服务状态技能"""

    def __init__(self):
        super().__init__("service.status", "获取服务状态", "1.0.0")

    def _execute_skill(self, input_params: Dict[str, Any]) -> Dict[str, Any]:
        # 读取状态文件
        status_file = Path("control/status.json")

        if not status_file.exists():
            return {
                "running": False,
                "status_file_exists": False,
                "message": "服务状态文件不存在"
            }

        try:
            with open(status_file, 'r', encoding='utf-8') as f:
                status_data = json.load(f)

            return {
                "running": True,
                "status_file_exists": True,
                **status_data
            }
        except Exception as e:
            return {
                "running": False,
                "status_file_exists": True,
                "error": str(e)
            }


# ============================================================================
# 技能管理器
# ============================================================================

class SkillManager:
    """技能管理器，负责注册、查找和执行技能"""

    def __init__(self):
        self.skills = {}
        self._register_default_skills()

    def _register_default_skills(self):
        """注册默认技能"""
        default_skills = [
            # 微信控制技能
            ("wechat.send_message", WeChatSendMessageSkill),
            ("wechat.test_connection", WeChatTestConnectionSkill),

            # 定时调度技能
            ("scheduler.start", SchedulerStartSkill),
            ("scheduler.get_next_runs", SchedulerGetNextRunsSkill),

            # 消息生成技能
            ("message.generate_medicine", MessageGenerateMedicineSkill),

            # 配置管理技能
            ("config.load", ConfigLoadSkill),

            # 服务控制技能
            ("service.start", ServiceStartSkill),
            ("service.status", ServiceStatusSkill),
        ]

        for skill_id, skill_class in default_skills:
            self.register_skill(skill_id, skill_class)

    def register_skill(self, skill_id: str, skill_class):
        """注册技能类"""
        self.skills[skill_id] = skill_class

    def get_skill(self, skill_id: str) -> Optional[SkillBase]:
        """获取技能实例"""
        if skill_id not in self.skills:
            return None

        skill_class = self.skills[skill_id]
        return skill_class()

    def execute_skill(self, skill_id: str, input_params: Dict[str, Any]) -> Dict[str, Any]:
        """执行指定技能"""
        skill = self.get_skill(skill_id)
        if not skill:
            return {
                "success": False,
                "error": {
                    "code": "SKILL_NOT_FOUND",
                    "message": f"未找到技能: {skill_id}"
                }
            }

        return skill.execute(input_params)

    def list_skills(self) -> List[Dict[str, Any]]:
        """列出所有可用技能"""
        skills_list = []

        for skill_id, skill_class in self.skills.items():
            skill_instance = skill_class()
            skills_list.append({
                "id": skill_id,
                "name": skill_instance.skill_name,
                "version": skill_instance.skill_version,
                "class": skill_class.__name__
            })

        return skills_list

    def get_skill_info(self, skill_id: str) -> Optional[Dict[str, Any]]:
        """获取技能详细信息"""
        skill = self.get_skill(skill_id)
        if not skill:
            return None

        return {
            "id": skill_id,
            "name": skill.skill_name,
            "version": skill.skill_version,
            "description": skill.__doc__ or "无描述"
        }


# ============================================================================
# 工具函数
# ============================================================================

def load_skill_definitions(skills_dir: str = "skills") -> Dict[str, Any]:
    """加载技能定义文件"""
    skills_dir_path = Path(skills_dir)

    if not skills_dir_path.exists():
        return {}

    skill_definitions = {}

    # 加载技能索引
    index_file = skills_dir_path / "skills_index.yaml"
    if index_file.exists():
        import yaml
        with open(index_file, 'r', encoding='utf-8') as f:
            skill_definitions = yaml.safe_load(f)

    return skill_definitions


def create_skill_from_definition(skill_definition: Dict[str, Any]) -> Optional[SkillBase]:
    """根据技能定义创建技能实例"""
    # 这是一个简化的实现，实际可能需要更复杂的逻辑
    skill_type = skill_definition.get("type")

    # 这里可以根据skill_type创建不同的技能实例
    # 由于时间关系，这里只返回None，实际使用时需要完善
    return None


# ============================================================================
# 主函数和示例
# ============================================================================

def main():
    """示例使用"""
    print("微信自动化技能包装器示例")
    print("=" * 50)

    # 创建技能管理器
    manager = SkillManager()

    # 列出所有技能
    print("可用技能:")
    for skill_info in manager.list_skills():
        print(f"  - {skill_info['id']}: {skill_info['name']} (v{skill_info['version']})")

    print("\n示例1: 测试微信连接")
    print("-" * 30)

    result = manager.execute_skill("wechat.test_connection", {})
    print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")

    print("\n示例2: 生成吃药提醒消息")
    print("-" * 30)

    result = manager.execute_skill("message.generate_medicine", {
        "contact_name": "爸爸",
        "schedule_name": "morning"
    })
    print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")

    print("\n示例3: 获取服务状态")
    print("-" * 30)

    result = manager.execute_skill("service.status", {})
    print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")


if __name__ == "__main__":
    main()