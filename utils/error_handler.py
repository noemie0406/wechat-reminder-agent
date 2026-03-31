"""
错误处理器
"""
import time
from pathlib import Path
from typing import Optional
import logging
from config.config_loader import get_config

logger = logging.getLogger(__name__)

class ErrorHandler:
    """错误处理器"""

    def __init__(self):
        self.config = get_config().config
        self.screenshot_dir = Path(self.config['app'].get('screenshot_dir', 'screenshots'))
        self.screenshot_dir.mkdir(exist_ok=True)

    def handle_error(self, error: Exception, context: str = "", retry_count: int = 0) -> str:
        """
        处理错误，返回操作建议

        Args:
            error: 异常对象
            context: 错误上下文描述
            retry_count: 当前重试次数

        Returns:
            "retry": 建议重试
            "stop": 建议停止
            "continue": 建议继续
        """
        error_msg = f"{context}: {str(error)}" if context else str(error)
        logger.error(error_msg)

        # 截图保存
        if self.config['app'].get('screenshot_on_error', False):
            self._take_screenshot(error_msg)

        # 根据错误类型决定是否重试
        if self._should_retry(error, retry_count):
            return "retry"
        elif self._should_stop(error):
            return "stop"
        else:
            return "continue"

    def _take_screenshot(self, error_msg: str):
        """截图保存"""
        try:
            import pyautogui
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"error_{timestamp}.png"
            filepath = self.screenshot_dir / filename

            screenshot = pyautogui.screenshot()
            screenshot.save(filepath)

            logger.info(f"错误截图已保存: {filepath}")

            # 保存错误信息
            error_file = filepath.with_suffix('.txt')
            error_file.write_text(error_msg, encoding='utf-8')

        except Exception as e:
            logger.error(f"截图保存失败: {e}")

    def _should_retry(self, error: Exception, retry_count: int) -> bool:
        """判断是否应该重试"""
        max_retries = self.config['app'].get('retry_attempts', 3)

        if retry_count >= max_retries:
            return False

        retry_errors = [
            "timeout", "找不到", "未找到", "连接", "网络", "无法定位",
            "不在线", "无响应", "繁忙"
        ]

        error_str = str(error).lower()
        return any(keyword in error_str for keyword in retry_errors)

    def _should_stop(self, error: Exception) -> bool:
        """判断是否应该停止"""
        fatal_errors = [
            "权限", "拒绝", "无法访问", "致命", "配置错误",
            "登录失败", "账号异常", "被限制"
        ]

        error_str = str(error).lower()
        return any(keyword in error_str for keyword in fatal_errors)

    def log_retry(self, operation: str, retry_count: int, max_retries: int, delay: int = None):
        """记录重试信息"""
        if delay:
            logger.warning(f"{operation} 失败，第 {retry_count + 1}/{max_retries} 次重试，等待 {delay} 秒...")
        else:
            logger.warning(f"{operation} 失败，第 {retry_count + 1}/{max_retries} 次重试...")

    def log_success_after_retry(self, operation: str, retry_count: int):
        """记录重试成功信息"""
        if retry_count > 0:
            logger.info(f"{operation} 在第 {retry_count + 1} 次尝试时成功")

    def log_final_failure(self, operation: str, max_retries: int):
        """记录最终失败信息"""
        logger.error(f"{operation} 在 {max_retries} 次尝试后仍然失败，停止操作")


# 全局错误处理器实例
_error_handler_instance: Optional[ErrorHandler] = None

def get_error_handler() -> ErrorHandler:
    """获取全局错误处理器实例"""
    global _error_handler_instance
    if _error_handler_instance is None:
        _error_handler_instance = ErrorHandler()
    return _error_handler_instance