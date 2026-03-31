#!/usr/bin/env python3
"""
自然语言命令执行器
支持中文自然语言控制微信提醒服务
"""
import sys
import subprocess
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from natural_commands import process_natural_command
from utils.logger import setup_logger

logger = setup_logger("natural_commands")

def execute_cli_command(args):
    """执行 CLI 命令"""
    python_cmd = "C:\\Python314\\python.exe"
    cli_script = str(project_root / "cli.py")

    try:
        result = subprocess.run(
            [python_cmd, cli_script] + args,
            capture_output=True,
            text=True,
            encoding='utf-8',
            cwd=str(project_root)
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("请输入命令")
        print("使用方法: python natural.py <自然语言命令>")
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
        print("[启动] 启动服务...")
        success, stdout, stderr = execute_cli_command(["start"])
        if success:
            print("[成功] 服务启动成功")
            print(stdout)
        else:
            print(f"[失败] 服务启动失败")
            print(stderr)
        return 0 if success else 1

    elif action == "stop_service":
        print("[停止] 停止服务...")
        success, stdout, stderr = execute_cli_command(["stop"])
        if success:
            print("[成功] 服务已停止")
            print(stdout)
        else:
            print(f"[失败] 停止服务失败")
            print(stderr)
        return 0 if success else 1

    elif action in ["enable medicine", "disable medicine"]:
        # 通过命令文件控制
        from core.wechat_controller import get_wechat_controller
        from config.config_loader import get_config

        config = get_config()
        if action == "enable medicine":
            config.set_medicine_enabled(True)
            print("[成功] 吃药提醒已启用")
        else:
            config.set_medicine_enabled(False)
            print("[成功] 吃药提醒已禁用")
        return 0

    elif action in ["enable birthday", "disable birthday"]:
        from config.config_loader import get_config
        config = get_config()
        if action == "enable birthday":
            config.set_birthday_enabled(True)
            print("[成功] 生日提醒已启用")
        else:
            config.set_birthday_enabled(False)
            print("[成功] 生日提醒已禁用")
        return 0

    elif action == "status":
        print("[状态] 查询服务状态...")
        success, stdout, stderr = execute_cli_command(["status"])
        print(stdout)
        return 0

    elif action == "test_connection":
        print("[测试] 测试微信连接...")
        success, stdout, stderr = execute_cli_command(["test"])
        print(stdout)
        return 0 if success else 1

    elif action == "send_message":
        contact = parsed.get("contact")
        message = parsed.get("message")

        if contact and message:
            print(f"[发送] 发送消息给 {contact}...")
            logger.info(f"发送消息: 联系人={contact}, 消息={message}")

            from core.wechat_controller import get_wechat_controller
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