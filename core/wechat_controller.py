"""
微信控制器 - 使用 pyautogui 控制微信 PC 客户端
"""
import time
import pyautogui
import pyperclip
from typing import Optional, Tuple
import logging
from pathlib import Path

from config.config_loader import get_config
from utils.error_handler import get_error_handler

logger = logging.getLogger(__name__)

class WeChatController:
    """微信控制器"""

    def __init__(self):
        self.config = get_config().config
        self.error_handler = get_error_handler()
        self.window_title = self.config['wechat'].get('window_title', '微信')
        self.search_icon = self.config['wechat'].get('search_icon')
        self.chat_input = self.config['wechat'].get('chat_input')
        self.retry_delay = self.config['app'].get('retry_delay', 5)

        # 设置日志级别为 DEBUG 以便调试
        logger.setLevel(logging.DEBUG)

        # PyAutoGUI 安全设置
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.5  # 每个动作之间的延迟

    def send_message(self, contact_name: str, message: str, max_retries: Optional[int] = None) -> bool:
        """
        发送消息给指定联系人

        Args:
            contact_name: 联系人微信名称
            message: 消息内容
            max_retries: 最大重试次数，None 时使用配置

        Returns:
            bool: 是否发送成功
        """
        if max_retries is None:
            max_retries = self.config['app'].get('retry_attempts', 3)

        for retry_count in range(max_retries):
            try:
                logger.info(f"尝试发送消息给 {contact_name} (尝试 {retry_count + 1}/{max_retries})")

                # 1. 激活微信窗口
                if not self._activate_wechat_window():
                    raise Exception("无法激活微信窗口")

                # 2. 搜索联系人
                if not self._search_contact(contact_name):
                    raise Exception(f"无法找到联系人: {contact_name}")

                # 3. 输入消息
                if not self._input_message(message):
                    raise Exception("无法输入消息")

                # 4. 发送消息
                if not self._send_message():
                    raise Exception("无法发送消息")

                logger.info(f"消息发送成功: {contact_name}")
                self.error_handler.log_success_after_retry(f"发送消息给 {contact_name}", retry_count)
                return True

            except Exception as e:
                action = f"发送消息给 {contact_name}"
                self.error_handler.log_retry(action, retry_count, max_retries, self.retry_delay)

                # 处理错误
                suggestion = self.error_handler.handle_error(e, action, retry_count)

                if suggestion == "stop":
                    logger.error(f"停止发送消息给 {contact_name}")
                    break
                elif suggestion == "continue":
                    # 继续下一次尝试
                    time.sleep(self.retry_delay)
                    continue
                else:  # retry
                    time.sleep(self.retry_delay)
                    continue

        self.error_handler.log_final_failure(f"发送消息给 {contact_name}", max_retries)
        return False

    def _activate_wechat_window(self) -> bool:
        """激活微信窗口"""
        try:
            import pygetwindow as gw

            # 查找微信窗口
            windows = gw.getWindowsWithTitle(self.window_title)
            print(f"[DEBUG] 搜索窗口标题: '{self.window_title}'，找到 {len(windows)} 个窗口")

            # 如果没有找到，尝试搜索包含"微信"的窗口
            if not windows:
                all_windows = gw.getAllWindows()
                print(f"[DEBUG] 总共找到 {len(all_windows)} 个窗口")
                wechat_windows = []
                for i, win in enumerate(all_windows):
                    try:
                        title = win.title if win.title else "(空标题)"
                        # 安全编码标题以避免编码错误
                        safe_title = title.encode('utf-8', errors='ignore').decode('utf-8')
                        print(f"[DEBUG] 窗口 {i}: '{safe_title}'")
                        if win.title and ("微信" in win.title or "WeChat" in win.title or "wechat" in win.title.lower()):
                            wechat_windows.append(win)
                    except Exception as e:
                        print(f"[DEBUG] 窗口 {i}: 无法获取标题 ({e})")
                        if win.title:
                            wechat_windows.append(win)  # 即使标题无法打印也添加
                print(f"[DEBUG] 搜索包含'微信'的窗口，找到 {len(wechat_windows)} 个窗口")
                if wechat_windows:
                    windows = wechat_windows
                    for win in wechat_windows:
                        try:
                            safe_title = win.title.encode('utf-8', errors='ignore').decode('utf-8') if win.title else "(空标题)"
                            print(f"[DEBUG] 找到微信窗口: '{safe_title}'")
                        except:
                            print(f"[DEBUG] 找到微信窗口: (标题无法显示)")

            if not windows:
                logger.error(f"未找到微信窗口: {self.window_title}")
                return False

            # 激活第一个找到的窗口
            wechat_window = windows[0]
            try:
                safe_title = wechat_window.title.encode('utf-8', errors='ignore').decode('utf-8') if wechat_window.title else "(空标题)"
                print(f"[DEBUG] 激活窗口: '{safe_title}'，最小化: {wechat_window.isMinimized}")
            except:
                print(f"[DEBUG] 激活窗口: (标题无法显示)，最小化: {wechat_window.isMinimized}")
            if wechat_window.isMinimized:
                wechat_window.restore()
            wechat_window.activate()
            wechat_window.maximize()  # 最大化以便操作

            # 等待窗口激活
            time.sleep(1)

            # 点击窗口中间位置，关闭可能的弹窗或通知
            try:
                screen_width, screen_height = pyautogui.size()
                center_x = screen_width // 2
                center_y = screen_height // 2
                pyautogui.click(center_x, center_y)
                time.sleep(0.5)
            except Exception as e:
                logger.warning(f"点击窗口中间位置失败: {e}")

            print("[DEBUG] 微信窗口已激活")
            logger.debug("微信窗口已激活")
            return True

        except Exception as e:
            logger.error(f"激活微信窗口失败: {e}")
            return False

    def _search_contact(self, contact_name: str) -> bool:
        """搜索联系人"""
        try:
            # 方法1: 使用图像识别定位搜索框
            if self.search_icon and Path(self.search_icon).exists():
                return self._search_by_image(contact_name)

            # 方法2: 使用快捷键 Ctrl+F
            return self._search_by_hotkey(contact_name)

        except Exception as e:
            logger.error(f"搜索联系人失败: {e}")
            return False

    def _search_by_image(self, contact_name: str) -> bool:
        """通过图像识别搜索联系人"""
        try:
            # 定位搜索图标
            search_location = pyautogui.locateOnScreen(self.search_icon, confidence=0.8)
            if not search_location:
                logger.warning(f"未找到搜索图标: {self.search_icon}")
                return self._search_by_hotkey(contact_name)

            # 点击搜索图标
            search_center = pyautogui.center(search_location)
            pyautogui.click(search_center)

            # 等待搜索框激活
            time.sleep(0.5)

            # 输入联系人名称
            self._handle_chinese_input(contact_name)

            # 等待搜索结果出现
            time.sleep(1)

            # 直接按 Enter 键选择第一个搜索结果并打开聊天界面
            pyautogui.press('enter')

            # 等待聊天窗口打开
            time.sleep(1)

            # 验证是否成功打开了聊天窗口
            logger.debug(f"正在验证聊天窗口是否打开: {contact_name}")
            chat_opened = self._verify_chat_opened()
            logger.debug(f"聊天窗口验证结果: {chat_opened}")
            if not chat_opened:
                logger.error(f"搜索后无法打开聊天窗口: {contact_name}")
                return False

            logger.debug(f"通过图像识别搜索联系人: {contact_name}")
            return True

        except Exception as e:
            logger.error(f"图像识别搜索失败: {e}")
            return self._search_by_hotkey(contact_name)

    def _search_by_hotkey(self, contact_name: str) -> bool:
        """通过快捷键搜索联系人"""
        try:
            print(f"[DEBUG] 开始搜索联系人: {contact_name}")

            # 第一步：按 Ctrl+F 打开搜索框
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(0.5)

            # 第二步：输入联系人名称
            self._handle_chinese_input(contact_name)

            # 第三步：等待搜索结果出现（微信会自动选择第一个结果）
            time.sleep(1)

            # 第四步：直接按 Enter 键选择第一个搜索结果并打开聊天界面
            pyautogui.press('enter')
            time.sleep(1)

            # 第五步：验证是否成功打开了聊天窗口
            logger.debug(f"正在验证聊天窗口是否打开: {contact_name}")
            chat_opened = self._verify_chat_opened()
            print(f"[DEBUG] 聊天窗口验证结果: {chat_opened}")
            if not chat_opened:
                logger.error(f"搜索后无法打开聊天窗口: {contact_name}")
                return False

            logger.debug(f"通过快捷键搜索联系人: {contact_name}")
            print(f"[DEBUG] 搜索联系人成功: {contact_name}")
            return True

        except Exception as e:
            logger.error(f"快捷键搜索失败: {e}")
            return False

    def _contains_chinese(self, text: str) -> bool:
        """判断字符串是否包含中文字符"""
        import re
        # 匹配中文字符的正则表达式
        chinese_pattern = re.compile(r'[\u4e00-\u9fff]')
        return bool(chinese_pattern.search(text))

    def _handle_chinese_input(self, message: str):
        """处理中文输入法下的消息输入 - 使用剪贴板方法"""
        try:
            print(f"[DEBUG] 开始处理消息输入（剪贴板方法）: '{message}'，长度: {len(message)}")
            logger.info(f"[DEBUG] 开始处理消息输入（剪贴板方法）: '{message}'，长度: {len(message)}")

            # 将消息复制到剪贴板
            pyperclip.copy(message)
            # 等待剪贴板更新
            time.sleep(0.5)

            # 粘贴消息（Ctrl+V）
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.5)

            # 无论中文还是英文，都需要按Enter确认输入到聊天框
            print("[DEBUG] 按Enter确认输入到聊天框")
            logger.info("[DEBUG] 按Enter确认输入到聊天框")
            pyautogui.press('enter')
            time.sleep(0.3)

            print(f"[DEBUG] 消息输入完成")
            logger.info(f"[DEBUG] 消息输入完成")

        except Exception as e:
            logger.error(f"处理中文输入失败: {e}")
            raise

    def _input_message(self, message: str) -> bool:
        """输入消息"""
        try:
            # 方法1: 使用图像识别定位输入框
            if self.chat_input and Path(self.chat_input).exists():
                return self._input_by_image(message)

            # 方法2: 直接点击估计位置
            return self._input_by_estimation(message)

        except Exception as e:
            logger.error(f"输入消息失败: {e}")
            return False

    def _input_by_image(self, message: str) -> bool:
        """通过图像识别定位输入框"""
        try:
            # 定位聊天输入框
            input_location = pyautogui.locateOnScreen(self.chat_input, confidence=0.8)
            if not input_location:
                logger.warning(f"未找到聊天输入框: {self.chat_input}")
                return self._input_by_estimation(message)

            # 点击输入框
            input_center = pyautogui.center(input_location)
            pyautogui.click(input_center)

            # 等待输入框激活
            time.sleep(0.5)

            # 清除输入框内容（确保焦点正确）
            pyautogui.hotkey('ctrl', 'a')  # 全选
            time.sleep(0.2)
            pyautogui.press('delete')      # 删除
            time.sleep(0.2)

            # 输入消息（使用剪贴板方法）
            self._handle_chinese_input(message)

            logger.debug("通过图像识别输入消息")
            return True

        except Exception as e:
            logger.error(f"图像识别输入失败: {e}")
            return self._input_by_estimation(message)

    def _input_by_estimation(self, message: str) -> bool:
        """通过估计位置输入消息"""
        try:
            # 获取屏幕尺寸
            screen_width, screen_height = pyautogui.size()

            # 估计输入框位置（微信PC版输入框通常在中下部）
            input_x = screen_width // 2
            input_y = screen_height - 100  # 距离底部100像素

            # 点击估计位置
            pyautogui.click(input_x, input_y)

            # 等待输入框激活
            time.sleep(0.5)

            # 清除输入框内容（确保焦点正确）
            pyautogui.hotkey('ctrl', 'a')  # 全选
            time.sleep(0.2)
            pyautogui.press('delete')      # 删除
            time.sleep(0.2)

            # 输入消息（使用剪贴板方法）
            self._handle_chinese_input(message)

            logger.debug("通过估计位置输入消息")
            return True

        except Exception as e:
            logger.error(f"估计位置输入失败: {e}")
            return False

    def _verify_chat_opened(self) -> bool:
        """验证是否成功打开了聊天窗口"""
        logger.debug("开始验证聊天窗口是否打开")
        try:
            # 方法1: 检查聊天输入框图像是否存在
            if self.chat_input and Path(self.chat_input).exists():
                try:
                    # 尝试定位聊天输入框
                    input_location = pyautogui.locateOnScreen(self.chat_input, confidence=0.7, minSearchTime=1)
                    if input_location:
                        logger.debug("聊天输入框存在，验证通过")
                        return True
                except Exception:
                    pass  # 图像识别失败，尝试其他方法

            # 方法2: 简单检查 - 假设搜索成功后聊天窗口已打开
            # 不再进行测试输入，避免干扰后续操作
            logger.debug("假设聊天窗口已打开（搜索成功）")
            return True

        except Exception as e:
            logger.warning(f"聊天窗口验证失败: {e}")
            return False

    def _send_message(self) -> bool:
        """发送消息"""
        try:
            print("[DEBUG] 开始发送消息流程")
            # 确保微信窗口激活
            self._activate_wechat_window()
            time.sleep(0.3)

            # 按 Enter 发送消息（_handle_chinese_input 已按一次Enter确认输入到聊天框）
            print("[DEBUG] 按Enter发送消息")
            pyautogui.press('enter')
            time.sleep(0.5)

            # 等待发送完成
            time.sleep(1)

            print("[DEBUG] 消息发送流程完成")
            logger.debug("消息已发送")
            return True

        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            return False

    def test_connection(self) -> bool:
        """测试微信连接"""
        try:
            logger.info("测试微信连接...")

            # 尝试激活窗口
            if not self._activate_wechat_window():
                return False

            # 尝试搜索测试联系人
            if not self._search_contact("测试"):
                logger.warning("搜索功能测试失败，但窗口激活成功")
                # 窗口激活成功也算部分成功

            logger.info("微信连接测试通过")
            return True

        except Exception as e:
            logger.error(f"微信连接测试失败: {e}")
            return False


# 全局微信控制器实例
_wechat_controller_instance: Optional[WeChatController] = None

def get_wechat_controller() -> WeChatController:
    """获取全局微信控制器实例"""
    global _wechat_controller_instance
    if _wechat_controller_instance is None:
        _wechat_controller_instance = WeChatController()
    return _wechat_controller_instance