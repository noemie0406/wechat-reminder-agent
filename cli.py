#!/usr/bin/env python3
"""
微信定时消息提醒 - 命令行接口
"""
import argparse
import sys
import os
import time
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.logger import setup_logger
from config.config_loader import get_config
from core.wechat_controller import get_wechat_controller
from core.scheduler import get_scheduler
from core.message_generator import get_message_generator

# 设置日志
logger = setup_logger("wechat_reminder")

def setup_environment():
    """设置环境"""
    # 确保必要的目录存在
    for directory in ['logs', 'screenshots', 'assets', 'control']:
        Path(directory).mkdir(exist_ok=True)

def test_connection(args):
    """测试微信连接"""
    logger.info("测试微信连接...")

    wechat_controller = get_wechat_controller()
    if wechat_controller.test_connection():
        logger.info("✅ 微信连接测试通过")
        return 0
    else:
        logger.error("❌ 微信连接测试失败")
        return 1

def send_test_message(args):
    """发送测试消息"""
    logger.info(f"发送测试消息给 {args.contact}...")

    wechat_controller = get_wechat_controller()

    if wechat_controller.send_message(args.contact, args.message):
        logger.info(f"✅ 测试消息发送成功: {args.contact}")
        return 0
    else:
        logger.error(f"❌ 测试消息发送失败: {args.contact}")
        return 1

def send_message(args):
    """发送消息给联系人"""
    logger.info(f"发送消息给 {args.contact}...")

    wechat_controller = get_wechat_controller()

    if wechat_controller.send_message(args.contact, args.message):
        logger.info(f"✅ 消息发送成功: {args.contact}")
        return 0
    else:
        logger.error(f"❌ 消息发送失败: {args.contact}")
        return 1

def start_service(args):
    """启动服务"""
    from service import WeChatReminderService

    logger.info("启动微信提醒服务...")

    setup_environment()

    # 加载配置
    config = get_config()

    # 检查至少一个提醒已启用
    if not config.is_medicine_enabled() and not config.is_birthday_enabled():
        logger.warning("没有启用任何提醒，请先通过指令启用")
        logger.info("使用示例: echo 'enable medicine' > control/commands.txt")

    # 测试微信连接
    wechat_controller = get_wechat_controller()
    if not wechat_controller.test_connection():
        logger.error("微信连接测试失败，服务可能无法正常工作")
        if not args.force:
            logger.info("使用 --force 参数强制启动")
            return 1

    # 启动服务
    service = WeChatReminderService()

    if args.daemon:
        logger.info("以守护进程模式启动...")
        # 在这里实现守护进程逻辑
        # 目前先在前台运行
        service.run()
    else:
        logger.info("以前台模式启动，按 Ctrl+C 停止")
        try:
            service.run()
        except KeyboardInterrupt:
            logger.info("收到停止信号，正在关闭...")
            service.stop()

    return 0

def stop_service(args):
    """停止服务"""
    logger.info("停止微信提醒服务...")

    # 查找并停止运行的服务
    pid_file = Path("wechat_reminder.pid")
    if pid_file.exists():
        import signal
        try:
            pid = int(pid_file.read_text().strip())
            os.kill(pid, signal.SIGTERM)
            logger.info(f"已发送停止信号给进程 {pid}")

            # 等待进程结束
            for _ in range(10):
                try:
                    os.kill(pid, 0)
                    time.sleep(0.5)
                except OSError:
                    break

            pid_file.unlink(missing_ok=True)
            logger.info("服务已停止")

        except Exception as e:
            logger.error(f"停止服务失败: {e}")
            return 1
    else:
        logger.warning("未找到运行的服务进程")

    return 0

def show_status(args):
    """显示状态"""
    logger.info("微信提醒服务状态")
    print("\n" + "="*50)

    # 配置状态
    config = get_config()

    print("[配置] 配置状态:")
    print(f"  吃药提醒: {'[ON] 已启用' if config.is_medicine_enabled() else '[OFF] 未启用'}")
    print(f"  生日提醒: {'[ON] 已启用' if config.is_birthday_enabled() else '[OFF] 未启用'}")

    # 联系人信息
    print("\n[联系人] 联系人信息:")
    for contact_name in ['爸爸', '妈妈']:
        contact = config.get_contact(contact_name)
        if contact:
            birthday = contact.get('birthday', '未设置')
            print(f"  {contact_name}: 微信名称='{contact.get('wechat_name', contact_name)}', 生日={birthday}")

    # 吃药提醒时间
    medicine_schedule = config.get_medicine_schedule()
    if medicine_schedule.get('enabled'):
        print("\n[吃药] 吃药提醒时间:")
        for reminder in medicine_schedule.get('reminders', []):
            print(f"  {reminder['name']}: {reminder['time']}")

    # 生日提醒时间
    birthday_schedule = config.get_birthday_schedule()
    if birthday_schedule.get('enabled'):
        print(f"\n[生日] 生日检查时间: {birthday_schedule.get('check_time', '02:00')}")

    # 下次运行时间
    try:
        scheduler = get_scheduler()
        next_runs = scheduler.get_next_run_times()

        if next_runs['medicine']:
            print("\n[时钟] 下次吃药提醒:")
            for run_info in next_runs['medicine']:
                print(f"  {run_info}")

        if next_runs['birthday']:
            print("\n[庆祝] 下次生日检查:")
            for run_info in next_runs['birthday']:
                print(f"  {run_info}")

    except Exception as e:
        print(f"\n[警告] 无法获取下次运行时间: {e}")

    # 服务进程状态
    pid_file = Path("wechat_reminder.pid")
    if pid_file.exists():
        try:
            pid = int(pid_file.read_text().strip())
            import psutil
            if psutil.pid_exists(pid):
                print(f"\n[运行] 服务运行中 (PID: {pid})")
            else:
                print(f"\n[停止] 服务进程不存在 (PID: {pid})")
                pid_file.unlink(missing_ok=True)
        except Exception:
            print(f"\n[警告] 服务状态未知")
    else:
        print("\n[停止] 服务未运行")

    print("="*50 + "\n")
    return 0

def enable_reminder(args):
    """启用提醒"""
    config = get_config()

    if args.type == 'medicine':
        config.set_medicine_enabled(True)
        logger.info("[OK] 吃药提醒已启用")
    elif args.type == 'birthday':
        config.set_birthday_enabled(True)
        logger.info("[OK] 生日提醒已启用")
    else:
        logger.error(f"未知的提醒类型: {args.type}")
        return 1

    return 0

def disable_reminder(args):
    """禁用提醒"""
    config = get_config()

    if args.type == 'medicine':
        config.set_medicine_enabled(False)
        logger.info("[OK] 吃药提醒已禁用")
    elif args.type == 'birthday':
        config.set_birthday_enabled(False)
        logger.info("[OK] 生日提醒已禁用")
    else:
        logger.error(f"未知的提醒类型: {args.type}")
        return 1

    return 0

def capture_screenshot(args):
    """截图保存素材"""
    logger.info("截图保存素材...")

    import pyautogui

    # 确保 assets 目录存在
    assets_dir = Path("assets")
    assets_dir.mkdir(exist_ok=True)

    print("\n请按以下步骤操作:")
    print("1. 确保微信窗口在前台")
    print("2. 将鼠标移动到要截图的位置")
    print("3. 按 Enter 开始截图（有3秒准备时间）")
    print("4. 截图后输入文件名")

    input("\n按 Enter 开始...")

    # 给用户准备时间
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)

    # 截图
    screenshot = pyautogui.screenshot()

    # 获取文件名
    filename = input("\n请输入文件名（不带扩展名）: ").strip()
    if not filename:
        filename = f"screenshot_{int(time.time())}"

    filepath = assets_dir / f"{filename}.png"
    screenshot.save(filepath)

    logger.info(f"[OK] 截图已保存: {filepath}")

    # 显示文件信息
    print(f"\n文件信息:")
    print(f"  路径: {filepath}")
    print(f"  尺寸: {screenshot.width} x {screenshot.height}")
    print(f"\n在配置文件中使用:")
    print(f"  search_icon: \"assets/{filename}.png\"")

    return 0

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="微信定时消息提醒工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 测试微信连接
  python cli.py test

  # 发送测试消息
  python cli.py test-message --contact 爸爸 --message "测试消息"

  # 启动服务
  python cli.py start

  # 查看状态
  python cli.py status

  # 启用提醒
  python cli.py enable --type medicine
  python cli.py enable --type birthday

  # 禁用提醒
  python cli.py disable --type medicine
  python cli.py disable --type birthday

  # 截图素材
  python cli.py capture

  # 发送消息
  python cli.py send --contact 爸爸 --message "我五分钟就要到家了"

Claude 控制示例:
  # 开启吃药提醒
  echo "enable medicine" > control/commands.txt

  # 关闭生日提醒
  echo "disable birthday" > control/commands.txt
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='命令')

    # test 命令
    test_parser = subparsers.add_parser('test', help='测试微信连接')

    # test-message 命令
    test_msg_parser = subparsers.add_parser('test-message', help='发送测试消息')
    test_msg_parser.add_argument('--contact', required=True, help='联系人微信名称')
    test_msg_parser.add_argument('--message', default='测试消息', help='消息内容')

    # send 命令
    send_parser = subparsers.add_parser('send', help='发送消息给联系人')
    send_parser.add_argument('--contact', required=True, help='联系人微信名称')
    send_parser.add_argument('--message', required=True, help='消息内容')

    # start 命令
    start_parser = subparsers.add_parser('start', help='启动服务')
    start_parser.add_argument('--daemon', '-d', action='store_true', help='守护进程模式')
    start_parser.add_argument('--force', '-f', action='store_true', help='强制启动（忽略连接测试失败）')

    # stop 命令
    subparsers.add_parser('stop', help='停止服务')

    # status 命令
    subparsers.add_parser('status', help='显示状态')

    # enable 命令
    enable_parser = subparsers.add_parser('enable', help='启用提醒')
    enable_parser.add_argument('--type', required=True, choices=['medicine', 'birthday'], help='提醒类型')

    # disable 命令
    disable_parser = subparsers.add_parser('disable', help='禁用提醒')
    disable_parser.add_argument('--type', required=True, choices=['medicine', 'birthday'], help='提醒类型')

    # capture 命令
    subparsers.add_parser('capture', help='截图保存素材')

    # 解析参数
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    # 执行命令
    try:
        if args.command == 'test':
            return test_connection(args)
        elif args.command == 'test-message':
            return send_test_message(args)
        elif args.command == 'send':
            return send_message(args)
        elif args.command == 'start':
            return start_service(args)
        elif args.command == 'stop':
            return stop_service(args)
        elif args.command == 'status':
            return show_status(args)
        elif args.command == 'enable':
            return enable_reminder(args)
        elif args.command == 'disable':
            return disable_reminder(args)
        elif args.command == 'capture':
            return capture_screenshot(args)
        else:
            parser.print_help()
            return 1

    except KeyboardInterrupt:
        logger.info("操作被用户中断")
        return 130
    except Exception as e:
        logger.error(f"执行命令失败: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())