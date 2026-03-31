"""
定时调度器
"""
import schedule
import time
import threading
import logging
from datetime import datetime, date
from typing import Dict, Any, List

from config.config_loader import get_config
from core.wechat_controller import get_wechat_controller
from core.message_generator import get_message_generator

logger = logging.getLogger(__name__)

class ReminderScheduler:
    """定时提醒调度器"""

    def __init__(self):
        self.config = get_config()
        self.wechat_controller = get_wechat_controller()
        self.message_generator = get_message_generator()
        self.scheduler_thread = None
        self.running = False

        # 初始化调度器
        self._init_scheduler()

    def _init_scheduler(self):
        """初始化调度器"""
        # 清除所有现有任务
        schedule.clear()

        # 添加吃药提醒任务（如果启用）
        if self.config.is_medicine_enabled():
            self._add_medicine_jobs()

        # 添加生日提醒任务（如果启用）
        if self.config.is_birthday_enabled():
            self._add_birthday_job()

        logger.info("调度器初始化完成")

    def _add_medicine_jobs(self):
        """添加吃药提醒任务"""
        medicine_schedule = self.config.get_medicine_schedule()

        for reminder in medicine_schedule.get('reminders', []):
            reminder_time = reminder['time']
            schedule_name = reminder['name']

            # 每天固定时间执行
            schedule.every().day.at(reminder_time).do(
                self._execute_medicine_reminder,
                schedule_name=schedule_name
            )

            logger.info(f"添加吃药提醒任务: {schedule_name} {reminder_time}")

    def _add_birthday_job(self):
        """添加生日提醒任务"""
        birthday_schedule = self.config.get_birthday_schedule()
        check_time = birthday_schedule.get('check_time', '02:00')

        # 每天固定时间检查生日
        schedule.every().day.at(check_time).do(self._check_birthdays)

        logger.info(f"添加生日检查任务: 每天 {check_time}")

    def _execute_medicine_reminder(self, schedule_name: str):
        """执行吃药提醒"""
        try:
            logger.info(f"执行吃药提醒: {schedule_name}")

            # 获取所有联系人的消息
            messages = self.message_generator.get_all_medicine_messages(schedule_name)

            if not messages:
                logger.warning(f"没有启用的吃药提醒: {schedule_name}")
                return

            # 发送消息给每个联系人
            success_count = 0
            for contact_name, message in messages.items():
                # 获取微信名称
                contact_config = self.config.get_contact(contact_name)
                if not contact_config:
                    logger.error(f"未找到联系人配置: {contact_name}")
                    continue

                wechat_name = contact_config.get('wechat_name', contact_name)

                # 发送消息
                if self.wechat_controller.send_message(wechat_name, message):
                    success_count += 1
                    logger.info(f"吃药提醒发送成功: {contact_name}")
                else:
                    logger.error(f"吃药提醒发送失败: {contact_name}")

            logger.info(f"吃药提醒执行完成: {success_count}/{len(messages)} 成功")

        except Exception as e:
            logger.error(f"执行吃药提醒失败: {e}")

    def _check_birthdays(self):
        """检查并发送生日祝福"""
        try:
            logger.info("检查生日...")

            # 获取今天日期（月-日格式）
            today = datetime.now().strftime("%m-%d")

            # 检查每个联系人
            birthday_contacts = []
            for contact_name in ['爸爸', '妈妈']:
                contact_config = self.config.get_contact(contact_name)
                if not contact_config:
                    continue

                birthday = contact_config.get('birthday')
                if birthday == today:
                    birthday_contacts.append(contact_name)

            if not birthday_contacts:
                logger.info(f"今天 {today} 没有生日")
                return

            logger.info(f"今天生日: {', '.join(birthday_contacts)}")

            # 获取生日消息
            messages = self.message_generator.get_all_birthday_messages(birthday_contacts)

            # 发送生日祝福
            success_count = 0
            for contact_name in birthday_contacts:
                contact_config = self.config.get_contact(contact_name)
                wechat_name = contact_config.get('wechat_name', contact_name)
                message = messages.get(contact_name)

                if message and self.wechat_controller.send_message(wechat_name, message):
                    success_count += 1
                    logger.info(f"生日祝福发送成功: {contact_name}")
                else:
                    logger.error(f"生日祝福发送失败: {contact_name}")

            logger.info(f"生日祝福发送完成: {success_count}/{len(birthday_contacts)} 成功")

        except Exception as e:
            logger.error(f"检查生日失败: {e}")

    def start(self):
        """启动调度器"""
        if self.running:
            logger.warning("调度器已经在运行")
            return

        self.running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()

        logger.info("调度器已启动")

    def stop(self):
        """停止调度器"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)

        schedule.clear()
        logger.info("调度器已停止")

    def _run_scheduler(self):
        """运行调度器主循环"""
        logger.info("调度器主循环开始")

        while self.running:
            try:
                # 运行待处理的任务
                schedule.run_pending()
                time.sleep(1)

                # 检查配置变化（热重载）
                self._check_config_changes()

            except Exception as e:
                logger.error(f"调度器主循环错误: {e}")
                time.sleep(5)

        logger.info("调度器主循环结束")

    def _check_config_changes(self):
        """检查配置变化"""
        try:
            # 重新加载配置
            old_medicine_enabled = self.config.is_medicine_enabled()
            old_birthday_enabled = self.config.is_birthday_enabled()

            # 重新加载配置（如果需要）
            self.config.load()

            new_medicine_enabled = self.config.is_medicine_enabled()
            new_birthday_enabled = self.config.is_birthday_enabled()

            # 如果启用状态变化，重新初始化调度器
            if (old_medicine_enabled != new_medicine_enabled or
                old_birthday_enabled != new_birthday_enabled):
                logger.info("检测到配置变化，重新初始化调度器")
                self._init_scheduler()

        except Exception as e:
            logger.error(f"检查配置变化失败: {e}")

    def get_next_run_times(self) -> Dict[str, List[str]]:
        """获取下一次运行时间"""
        next_runs = {
            'medicine': [],
            'birthday': []
        }

        # 获取吃药提醒的下次运行时间
        if self.config.is_medicine_enabled():
            medicine_schedule = self.config.get_medicine_schedule()
            for reminder in medicine_schedule.get('reminders', []):
                job_time = reminder['time']
                job_name = reminder['name']

                # 查找对应的任务
                for job in schedule.get_jobs():
                    if hasattr(job.job_func, '__name__') and job.job_func.__name__ == '_execute_medicine_reminder':
                        if job.job_func.args and job.job_func.args[0] == job_name:
                            next_run = job.next_run
                            if next_run:
                                next_runs['medicine'].append(
                                    f"{job_name} ({job_time}): {next_run.strftime('%Y-%m-%d %H:%M:%S')}"
                                )

        # 获取生日检查的下次运行时间
        if self.config.is_birthday_enabled():
            for job in schedule.get_jobs():
                if hasattr(job.job_func, '__name__') and job.job_func.__name__ == '_check_birthdays':
                    next_run = job.next_run
                    if next_run:
                        next_runs['birthday'].append(
                            f"生日检查: {next_run.strftime('%Y-%m-%d %H:%M:%S')}"
                        )

        return next_runs


# 全局调度器实例
_scheduler_instance = None

def get_scheduler() -> ReminderScheduler:
    """获取全局调度器实例"""
    global _scheduler_instance
    if _scheduler_instance is None:
        _scheduler_instance = ReminderScheduler()
    return _scheduler_instance