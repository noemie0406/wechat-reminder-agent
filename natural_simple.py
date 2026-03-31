#!/usr/bin/env python3
"""
自然语言命令执行器（简化版）
直接调用内部函数，避免 subprocess 编码问题
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from natural_commands import process_natural_command
from utils.logger import setup_logger
from config.config_loader import get_config
from core.wechat_controller import get_wechat_controller

logger = setup_logger("natural_commands")

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("请输入命令")
        print("使用方法: python natural_simple.py <自然语言命令>")
        print("\n支持的命令示例:")
        print("  启动服务")
        print("  停止服务")
        print("  开启吃药提醒")
        print("  关闭吃药提醒")
        print("  开启生日提醒")
        print("  查看状态")
        print("  测试连接")
        print("  给爸爸说记得吃药")
        print("  给妈妈说明天回家")
        return 1

    # 获取自然语言命令
    command_text = " ".join(sys.argv[1:])

    logger.info(f"接收到自然语言命令: {command_text}")

    # 解析命令
    parsed = process_natural_command(command_text)

    if not parsed or "error" in parsed:
        logger.error(f"无法理解命令: {command_text}")
        print(f"[错误] 无法理解命令: {command_text}")
        return 1

    # 执行命令
    action = parsed.get("action")

    if action == "start_service":
        print("[提示] 服务需要在独立窗口中启动")
        print("[提示] 请双击 '启动服务.bat' 或在新的 CMD 中运行")
        print("[提示] 自然语言启动服务功能需要更复杂的实现")
        return 1

    elif action == "stop_service":
        print("[提示] 停止服务需要服务在运行")
        print("[提示] 直接关闭服务窗口即可停止")
        return 1

    elif action in ["enable medicine", "disable medicine"]:
        config = get_config()
        if action == "enable medicine":
            config.set_medicine_enabled(True)
            print("[成功] 吃药提醒已启用")
        else:
            config.set_medicine_enabled(False)
            print("[成功] 吃药提醒已禁用")
        return 0

    elif action in ["enable birthday", "disable birthday"]:
        config = get_config()
        if action == "enable birthday":
            config.set_birthday_enabled(True)
            print("[成功] 生日提醒已启用")
        else:
            config.set_birthday_enabled(False)
            print("[成功] 生日提醒已禁用")
        return 0

    elif action == "status":
        print("[状态] 当前服务状态:")
        print("-" * 50)
        config = get_config()

        print(f"吃药提醒: {'[启用]' if config.is_medicine_enabled() else '[禁用]'}")
        print(f"生日提醒: {'[启用]' if config.is_birthday_enabled() else '[禁用]'}")
        print()
        print("联系人:")
        for name in ["爸爸", "妈妈"]:
            contact = config.get_contact(name)
            if contact:
                print(f"  {name}: {contact}")
        print()
        print("吃药提醒时间:")
        schedule = config.get_medicine_schedule()
        if schedule:
            for key, value in schedule.items():
                print(f"  {key}: {value}")
        print()
        print("注意: 启动服务需要双击 '启动服务.bat'")
        return 0

    elif action == "test_connection":
        print("[测试] 测试微信连接...")
        wechat = get_wechat_controller()
        if wechat.test_connection():
            print("[成功] 微信连接测试通过")
            return 0
        else:
            print("[失败] 微信连接测试失败")
            return 1

    elif action == "send_message":
        contact = parsed.get("contact")
        message = parsed.get("message")

        if contact and message:
            print(f"[发送] 发送消息给 {contact}...")
            logger.info(f"发送消息: 联系人={contact}, 消息={message}")

            wechat = get_wechat_controller()

            if wechat.send_message(contact, message):
                print(f"[成功] 消息已发送给 {contact}")
                return 0
            else:
                print(f"[失败] 发送消息失败")
                return 1
        else:
            print(f"[错误] 消息格式错误: {parsed}")
            return 1

    else:
        print(f"[错误] 未知操作: {action}")
        return 1

if __name__ == "__main__":
    sys.exit(main())