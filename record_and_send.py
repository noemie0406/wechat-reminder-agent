#!/usr/bin/env python3
"""
录制并发送微信消息脚本

功能：
1. 使用 Xbox Game Bar 录制屏幕
2. 发送"你好"消息给曹先生和宋小姐
3. 生成 MP4 录制文件

用法：
python record_and_send.py
"""
import sys
import os
import time
import logging
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.logger import setup_logger
from core.wechat_controller import get_wechat_controller
from screen_recorder import get_screen_recorder

# 设置日志
logger = setup_logger("record_and_send")

def send_message_to_contact(contact_name: str, message: str) -> bool:
    """
    发送消息给指定联系人

    Args:
        contact_name: 联系人名称
        message: 消息内容

    Returns:
        bool: 是否发送成功
    """
    logger.info(f"准备发送消息给 {contact_name}: {message}")

    wechat_controller = get_wechat_controller()

    # 确保微信窗口在前台
    logger.info("激活微信窗口...")
    if not wechat_controller._activate_wechat_window():
        logger.error("无法激活微信窗口")
        return False

    # 发送消息
    success = wechat_controller.send_message(contact_name, message)

    if success:
        logger.info(f"✅ 消息发送成功: {contact_name}")
    else:
        logger.error(f"❌ 消息发送失败: {contact_name}")

    return success

def send_messages_to_both() -> bool:
    """
    发送消息给曹先生和宋小姐

    Returns:
        bool: 是否全部发送成功
    """
    logger.info("开始发送消息给曹先生和宋小姐...")

    # 发送给曹先生
    success_cao = send_message_to_contact("曹先生", "你好")

    # 等待片刻，避免操作太快
    time.sleep(3)

    # 发送给宋小姐
    success_song = send_message_to_contact("宋小姐", "你好")

    # 检查结果
    all_success = success_cao and success_song

    if all_success:
        logger.info("✅ 所有消息发送成功")
    else:
        logger.error("❌ 部分消息发送失败")
        if not success_cao:
            logger.error("  - 曹先生消息发送失败")
        if not success_song:
            logger.error("  - 宋小姐消息发送失败")

    return all_success

def record_message_sending() -> Path:
    """
    录制发送消息的过程

    Returns:
        Path: 录制视频的文件路径
    """
    logger.info("开始录制微信消息发送过程...")

    # 获取屏幕录制器
    recorder = get_screen_recorder()

    # 使用录制器录制操作
    video_path = recorder.record_operation(
        operation_name="发送微信消息给曹先生和宋小姐",
        operation_func=send_messages_to_both
    )

    return video_path

def setup_environment():
    """设置环境"""
    # 确保必要的目录存在
    for directory in ['logs', 'screenshots', 'assets', 'control']:
        Path(directory).mkdir(exist_ok=True)

def main():
    """主函数"""
    logger.info("=" * 60)
    logger.info("微信消息发送录制工具")
    logger.info("功能: 录制发送'你好'消息给曹先生和宋小姐的过程")
    logger.info("=" * 60)

    try:
        # 设置环境
        setup_environment()

        # 重要提示
        print("\n" + "=" * 60)
        print("重要提示:")
        print("1. 请确保微信PC客户端已登录并处于前台")
        print("2. 确保 Xbox Game Bar 已启用 (Windows 设置 -> 游戏 -> Xbox Game Bar)")
        print("3. 确保曹先生和宋小姐在微信联系人列表中")
        print("4. 录制过程中请不要操作鼠标键盘")
        print("=" * 60)

        # 确认继续
        input("\n按 Enter 键开始录制和发送消息...")

        # 录制并发送消息
        video_path = record_message_sending()

        if video_path:
            print("\n" + "=" * 60)
            print("✅ 录制完成!")
            print(f"视频文件: {video_path}")
            print(f"文件大小: {video_path.stat().st_size / 1024 / 1024:.2f} MB")
            print("=" * 60)

            # 尝试打开视频所在文件夹
            try:
                import subprocess
                folder_path = video_path.parent
                if os.name == 'nt':  # Windows
                    subprocess.run(['explorer', str(folder_path)], check=False)
                    logger.info(f"已打开文件夹: {folder_path}")
            except Exception as e:
                logger.debug(f"无法打开文件夹: {e}")

            return 0
        else:
            print("\n" + "=" * 60)
            print("❌ 录制失败!")
            print("请检查:")
            print("1. Xbox Game Bar 是否已启用")
            print("2. 微信是否在前台")
            print("3. 曹先生和宋小姐是否在微信联系人中")
            print("=" * 60)
            return 1

    except KeyboardInterrupt:
        logger.info("操作被用户中断")
        return 130
    except Exception as e:
        logger.error(f"执行失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())