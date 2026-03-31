"""
微信提醒服务包装器
"""
import time
import threading
import logging
import json
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from utils.logger import setup_logger
from config.config_loader import get_config
from core.scheduler import get_scheduler

logger = setup_logger("wechat_reminder_service")

class CommandHandler(FileSystemEventHandler):
    """命令文件处理器"""

    def __init__(self, service):
        self.service = service
        self.command_file = Path("control/commands.txt")
        self.command_file.parent.mkdir(exist_ok=True)

        # 创建命令文件如果不存在
        if not self.command_file.exists():
            self.command_file.write_text("# 命令文件 - 每行一个命令\n", encoding='utf-8')

    def on_modified(self, event):
        """文件修改事件"""
        if event.src_path == str(self.command_file):
            self.process_commands()

    def process_commands(self):
        """处理命令文件中的命令"""
        try:
            if not self.command_file.exists():
                return

            # 读取命令文件
            with open(self.command_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # 处理每个命令
            commands_processed = []
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                if self._process_command(line):
                    commands_processed.append(line)

            # 清空已处理的命令
            if commands_processed:
                # 保留未处理的命令（注释等）
                remaining_lines = []
                for line in lines:
                    if line.strip() not in commands_processed or line.startswith('#'):
                        remaining_lines.append(line)

                with open(self.command_file, 'w', encoding='utf-8') as f:
                    f.writelines(remaining_lines)

                logger.info(f"已处理命令: {', '.join(commands_processed)}")

        except Exception as e:
            logger.error(f"处理命令失败: {e}")

    def _process_command(self, command: str) -> bool:
        """处理单个命令"""
        try:
            config = get_config()

            if command == "enable medicine":
                config.set_medicine_enabled(True)
                logger.info("吃药提醒已启用")
                return True

            elif command == "disable medicine":
                config.set_medicine_enabled(False)
                logger.info("吃药提醒已禁用")
                return True

            elif command == "enable birthday":
                config.set_birthday_enabled(True)
                logger.info("生日提醒已启用")
                return True

            elif command == "disable birthday":
                config.set_birthday_enabled(False)
                logger.info("生日提醒已禁用")
                return True

            elif command == "status":
                self._update_status()
                return True

            elif command.startswith("test "):
                # 测试命令格式: test 爸爸 "测试消息"
                parts = command.split(' ', 2)
                if len(parts) >= 3:
                    contact = parts[1]
                    message = parts[2].strip('"\'')
                    self._send_test_message(contact, message)
                return True

            else:
                logger.warning(f"未知命令: {command}")
                return False

        except Exception as e:
            logger.error(f"处理命令 '{command}' 失败: {e}")
            return False

    def _update_status(self):
        """更新状态文件"""
        try:
            config = get_config()
            status = {
                "medicine_enabled": config.is_medicine_enabled(),
                "birthday_enabled": config.is_birthday_enabled(),
                "last_updated": time.strftime("%Y-%m-%d %H:%M:%S")
            }

            status_file = Path("control/status.json")
            status_file.parent.mkdir(exist_ok=True)

            with open(status_file, 'w', encoding='utf-8') as f:
                json.dump(status, f, indent=2, ensure_ascii=False)

            logger.debug("状态文件已更新")

        except Exception as e:
            logger.error(f"更新状态文件失败: {e}")

    def _send_test_message(self, contact: str, message: str):
        """发送测试消息"""
        try:
            from core.wechat_controller import get_wechat_controller
            wechat_controller = get_wechat_controller()

            if wechat_controller.send_message(contact, message):
                logger.info(f"测试消息发送成功: {contact}")
            else:
                logger.error(f"测试消息发送失败: {contact}")

        except Exception as e:
            logger.error(f"发送测试消息失败: {e}")


class WeChatReminderService:
    """微信提醒服务"""

    def __init__(self):
        self.running = False
        self.command_handler = None
        self.observer = None
        self.scheduler = None

    def run(self):
        """运行服务"""
        if self.running:
            logger.warning("服务已经在运行")
            return

        self.running = True

        try:
            # 初始化组件
            self._init_service()

            # 启动调度器
            self.scheduler = get_scheduler()
            self.scheduler.start()

            # 启动命令监控
            self._start_command_monitor()

            logger.info("微信提醒服务已启动")

            # 主循环
            while self.running:
                time.sleep(1)

        except KeyboardInterrupt:
            logger.info("收到停止信号")
        except Exception as e:
            logger.error(f"服务运行错误: {e}")
        finally:
            self.stop()

    def stop(self):
        """停止服务"""
        if not self.running:
            return

        self.running = False

        # 停止命令监控
        self._stop_command_monitor()

        # 停止调度器
        if self.scheduler:
            self.scheduler.stop()

        logger.info("微信提醒服务已停止")

    def _init_service(self):
        """初始化服务"""
        # 确保必要的目录存在
        for directory in ['logs', 'screenshots', 'assets', 'control']:
            Path(directory).mkdir(exist_ok=True)

        # 初始化配置
        config = get_config()
        logger.info(f"配置文件加载: {config.config.get('app', {}).get('log_level', 'INFO')}")

        # 更新状态文件
        self.command_handler = CommandHandler(self)
        self.command_handler._update_status()

    def _start_command_monitor(self):
        """启动命令监控"""
        try:
            self.observer = Observer()
            self.observer.schedule(
                self.command_handler,
                path="control",
                recursive=False
            )
            self.observer.start()

            # 立即处理一次现有命令
            self.command_handler.process_commands()

            logger.info("命令监控已启动")

        except Exception as e:
            logger.error(f"启动命令监控失败: {e}")

    def _stop_command_monitor(self):
        """停止命令监控"""
        if self.observer:
            self.observer.stop()
            self.observer.join()
            logger.info("命令监控已停止")


def run_as_service():
    """作为服务运行"""
    service = WeChatReminderService()
    service.run()


if __name__ == '__main__':
    run_as_service()