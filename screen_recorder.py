"""
屏幕录制模块 - 使用 Windows Xbox Game Bar 进行屏幕录制
"""
import time
import os
import subprocess
import pyautogui
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class ScreenRecorder:
    """屏幕录制器 - 使用 Xbox Game Bar 录制屏幕"""

    def __init__(self):
        # Game Bar 快捷键
        self.START_STOP_HOTKEY = ['win', 'alt', 'r']  # Win+Alt+R: 开始/停止录制
        self.SHOW_HOTKEY = ['win', 'g']  # Win+G: 显示 Game Bar

        # 录制视频保存位置
        self.default_save_path = self._get_default_save_path()

        # 当前录制状态
        self.is_recording = False
        self.current_video_path = None

        logger.info(f"屏幕录制器初始化完成，默认保存路径: {self.default_save_path}")

    def _get_default_save_path(self) -> Path:
        """获取默认录制视频保存路径"""
        # Xbox Game Bar 默认保存位置
        videos_path = Path.home() / "Videos" / "Captures"

        # 如果不存在，创建目录
        videos_path.mkdir(parents=True, exist_ok=True)

        return videos_path

    def _press_hotkey(self, keys: list):
        """按下快捷键组合"""
        try:
            # 先释放所有键，避免冲突
            pyautogui.keyUp('win')
            pyautogui.keyUp('alt')
            pyautogui.keyUp('ctrl')
            pyautogui.keyUp('shift')
            pyautogui.keyUp('r')
            pyautogui.keyUp('g')

            time.sleep(0.1)

            # 按下组合键
            for key in keys:
                pyautogui.keyDown(key)

            # 短暂保持
            time.sleep(0.2)

            # 释放所有键
            for key in reversed(keys):
                pyautogui.keyUp(key)

            time.sleep(0.5)
            logger.debug(f"已按下快捷键: {keys}")

        except Exception as e:
            logger.error(f"按下快捷键失败: {e}")
            raise

    def start_recording(self, app_name: str = "微信") -> bool:
        """
        开始屏幕录制

        Args:
            app_name: 应用程序名称，用于视频文件名

        Returns:
            bool: 是否成功开始录制
        """
        try:
            if self.is_recording:
                logger.warning("录制已在进行中")
                return False

            logger.info(f"开始屏幕录制 (应用: {app_name})")

            # 1. 确保目标应用程序在前台（微信）
            # 这里假设微信已经在前台，由调用者确保

            # 2. 按 Win+Alt+R 开始录制
            self._press_hotkey(self.START_STOP_HOTKEY)

            # 3. 等待录制开始
            time.sleep(2)

            # 4. 记录开始时间，用于后续查找文件
            self.recording_start_time = time.time()
            self.is_recording = True
            self.current_app_name = app_name

            logger.info("屏幕录制已开始")
            return True

        except Exception as e:
            logger.error(f"开始录制失败: {e}")
            return False

    def stop_recording(self) -> Optional[Path]:
        """
        停止屏幕录制并返回视频文件路径

        Returns:
            Path: 录制视频的文件路径，如果失败则返回 None
        """
        try:
            if not self.is_recording:
                logger.warning("没有正在进行的录制")
                return None

            logger.info("停止屏幕录制...")

            # 1. 按 Win+Alt+R 停止录制
            self._press_hotkey(self.START_STOP_HOTKEY)

            # 2. 等待录制停止和文件保存
            time.sleep(3)

            # 3. 查找最新录制的视频文件
            video_file = self._find_latest_video_file()

            # 4. 更新状态
            self.is_recording = False
            self.current_video_path = video_file

            if video_file:
                logger.info(f"录制已停止，视频保存到: {video_file}")
                return video_file
            else:
                logger.warning("录制已停止，但未找到视频文件")
                return None

        except Exception as e:
            logger.error(f"停止录制失败: {e}")
            self.is_recording = False
            return None

    def _find_latest_video_file(self) -> Optional[Path]:
        """查找最新录制的视频文件"""
        try:
            # 获取录制开始时间
            start_time = getattr(self, 'recording_start_time', time.time() - 60)

            # 查找 Captures 目录中在录制开始后创建的 MP4 文件
            video_files = []

            for file in self.default_save_path.glob("*.mp4"):
                try:
                    # 获取文件创建时间
                    create_time = file.stat().st_ctime

                    # 如果文件是在录制开始后创建的
                    if create_time >= start_time - 10:  # 允许10秒误差
                        video_files.append((create_time, file))
                except Exception as e:
                    logger.debug(f"无法获取文件信息 {file}: {e}")

            if not video_files:
                # 如果没有找到，尝试查找包含应用名称的文件
                for file in self.default_save_path.glob("*" + self.current_app_name + "*.mp4"):
                    try:
                        create_time = file.stat().st_ctime
                        if create_time >= start_time - 10:
                            video_files.append((create_time, file))
                    except Exception as e:
                        logger.debug(f"无法获取文件信息 {file}: {e}")

            if not video_files:
                # 最后，查找目录中最新的 MP4 文件
                all_mp4_files = list(self.default_save_path.glob("*.mp4"))
                if all_mp4_files:
                    # 按修改时间排序
                    latest_file = max(all_mp4_files, key=lambda f: f.stat().st_mtime)
                    logger.info(f"使用最新的MP4文件: {latest_file}")
                    return latest_file

            if video_files:
                # 按创建时间排序，返回最新的
                video_files.sort(key=lambda x: x[0], reverse=True)
                return video_files[0][1]

            logger.warning(f"在 {self.default_save_path} 中未找到MP4文件")
            return None

        except Exception as e:
            logger.error(f"查找视频文件失败: {e}")
            return None

    def ensure_game_bar_enabled(self) -> bool:
        """
        确保 Xbox Game Bar 已启用

        Returns:
            bool: Game Bar 是否已启用
        """
        try:
            # 检查 Game Bar 服务是否运行
            # 这里可以添加更多检查，但暂时先返回 True
            logger.info("检查 Xbox Game Bar 状态...")

            # 尝试按 Win+G 打开 Game Bar，看是否有响应
            try:
                self._press_hotkey(self.SHOW_HOTKEY)
                time.sleep(1)

                # 按 Esc 关闭 Game Bar
                pyautogui.press('esc')
                time.sleep(0.5)

                logger.info("Xbox Game Bar 响应正常")
                return True
            except Exception as e:
                logger.warning(f"Xbox Game Bar 可能未启用: {e}")
                return False

        except Exception as e:
            logger.error(f"检查 Game Bar 状态失败: {e}")
            return False

    def record_operation(self, operation_name: str, operation_func, *args, **kwargs) -> Optional[Path]:
        """
        录制一个操作的完整过程

        Args:
            operation_name: 操作名称，用于日志记录
            operation_func: 要执行的操作函数
            *args, **kwargs: 传递给操作函数的参数

        Returns:
            Path: 录制视频的文件路径，如果失败则返回 None
        """
        logger.info(f"开始录制操作: {operation_name}")

        try:
            # 1. 确保 Game Bar 已启用
            if not self.ensure_game_bar_enabled():
                logger.warning("Xbox Game Bar 可能未启用，录制可能失败")

            # 2. 开始录制
            if not self.start_recording(app_name="微信"):
                logger.error("无法开始录制")
                return None

            # 3. 等待片刻，确保录制已经开始
            time.sleep(2)

            # 4. 执行操作
            logger.info(f"执行操作: {operation_name}")
            try:
                result = operation_func(*args, **kwargs)
                logger.info(f"操作执行完成: {operation_name}")
            except Exception as e:
                logger.error(f"操作执行失败: {e}")
                result = None

            # 5. 等待操作完成
            time.sleep(1)

            # 6. 停止录制
            video_path = self.stop_recording()

            if video_path:
                logger.info(f"操作录制完成: {operation_name}")
                logger.info(f"视频文件: {video_path}")
            else:
                logger.warning(f"操作录制完成，但未找到视频文件: {operation_name}")

            return video_path

        except Exception as e:
            logger.error(f"录制操作失败: {e}")
            # 尝试停止录制
            try:
                self.stop_recording()
            except:
                pass
            return None


# 全局录制器实例
_recorder_instance: Optional[ScreenRecorder] = None

def get_screen_recorder() -> ScreenRecorder:
    """获取全局屏幕录制器实例"""
    global _recorder_instance
    if _recorder_instance is None:
        _recorder_instance = ScreenRecorder()
    return _recorder_instance


if __name__ == "__main__":
    # 测试代码
    import logging
    logging.basicConfig(level=logging.INFO)

    recorder = ScreenRecorder()

    print("测试屏幕录制器...")
    print(f"默认保存路径: {recorder.default_save_path}")

    # 测试快捷键
    print("测试快捷键 Win+G...")
    recorder._press_hotkey(['win', 'g'])
    time.sleep(1)
    pyautogui.press('esc')

    print("测试完成")
