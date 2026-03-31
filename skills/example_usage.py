#!/usr/bin/env python3
"""
微信自动化技能包使用示例

本示例展示如何使用技能包装器执行常见任务。
运行前请确保:
1. 已安装依赖: pip install -r requirements.txt
2. 微信PC客户端已打开并登录
3. 配置文件 config/config.yaml 已正确配置
"""

import json
import sys
import time
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from skills.skills_wrapper import SkillManager


def print_header(title):
    """打印标题"""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)


def print_result(result, indent=2):
    """打印技能执行结果"""
    if result["success"]:
        print("✅ 执行成功")
        if result["data"]:
            print(f"结果数据:")
            print(json.dumps(result["data"], indent=indent, ensure_ascii=False))
    else:
        print("❌ 执行失败")
        error = result["error"]
        print(f"错误码: {error['code']}")
        print(f"错误信息: {error['message']}")

    metadata = result["metadata"]
    print(f"执行时间: {metadata['execution_time']:.3f}秒")
    print(f"时间戳: {metadata['timestamp']}")


def example_1_list_skills():
    """示例1: 列出所有可用技能"""
    print_header("示例1: 列出所有可用技能")

    manager = SkillManager()
    skills = manager.list_skills()

    print(f"技能总数: {len(skills)}")
    print("\n按类别分组:")

    categories = {}
    for skill in skills:
        category = skill["id"].split(".")[0]
        if category not in categories:
            categories[category] = []
        categories[category].append(skill)

    for category, skill_list in categories.items():
        print(f"\n{category}:")
        for skill in skill_list:
            print(f"  - {skill['id']}: {skill['name']} (v{skill['version']})")


def example_2_test_environment():
    """示例2: 测试环境配置"""
    print_header("示例2: 测试环境配置")

    manager = SkillManager()

    # 测试微信连接
    print("1. 测试微信连接...")
    result = manager.execute_skill("wechat.test_connection", {})
    print_result(result)

    if not result["success"]:
        print("\n⚠️ 微信连接测试失败，请确保:")
        print("  - 微信PC客户端已打开")
        print("  - 微信已登录")
        print("  - 窗口标题与配置一致")
        return False

    # 测试配置加载
    print("\n2. 测试配置加载...")
    result = manager.execute_skill("config.load", {
        "config_dir": "config",
        "config_file": "config.yaml",
        "create_default": False
    })
    print_result(result)

    if not result["success"]:
        print("\n⚠️ 配置加载失败，请检查配置文件")
        return False

    return True


def example_3_send_messages():
    """示例3: 发送消息"""
    print_header("示例3: 发送消息")

    manager = SkillManager()

    # 生成测试消息
    print("1. 生成测试消息...")
    result = manager.execute_skill("message.generate_medicine", {
        "contact_name": "爸爸",
        "schedule_name": "morning"
    })
    print_result(result)

    if not result["success"] or not result["data"]["has_message"]:
        print("⚠️ 消息生成失败，跳过发送测试")
        return

    test_message = result["data"]["message"]

    # 发送测试消息
    print("\n2. 发送测试消息...")
    result = manager.execute_skill("wechat.send_message", {
        "contact_name": "爸爸",
        "message": f"测试: {test_message}",
        "max_retries": 2
    })
    print_result(result)


def example_4_manage_service():
    """示例4: 管理服务"""
    print_header("示例4: 管理服务")

    manager = SkillManager()

    # 检查服务状态
    print("1. 检查服务状态...")
    result = manager.execute_skill("service.status", {})
    print_result(result)

    # 启动服务（如果需要）
    if result["success"] and result["data"]["running"]:
        print("\n✅ 服务已在运行")
    else:
        print("\n2. 启动服务...")
        result = manager.execute_skill("service.start", {})
        print_result(result)

        if result["success"]:
            print("\n等待服务初始化...")
            time.sleep(3)

            # 再次检查状态
            result = manager.execute_skill("service.status", {})
            print("\n3. 重新检查服务状态...")
            print_result(result)


def example_5_schedule_tasks():
    """示例5: 管理定时任务"""
    print_header("示例5: 管理定时任务")

    manager = SkillManager()

    # 启动调度器
    print("1. 启动定时调度器...")
    result = manager.execute_skill("scheduler.start", {
        "auto_reload_config": True
    })
    print_result(result)

    # 获取下次运行时间
    print("\n2. 获取定时任务信息...")
    result = manager.execute_skill("scheduler.get_next_runs", {})
    print_result(result)

    if result["success"] and result["data"]["next_runs"]:
        next_runs = result["data"]["next_runs"]
        print("\n定时任务详情:")

        if next_runs.get("medicine"):
            print("\n吃药提醒:")
            for task in next_runs["medicine"]:
                print(f"  - {task}")

        if next_runs.get("birthday"):
            print("\n生日检查:")
            for task in next_runs["birthday"]:
                print(f"  - {task}")


def example_6_batch_operations():
    """示例6: 批量操作"""
    print_header("示例6: 批量操作")

    manager = SkillManager()

    # 为所有联系人生成消息
    contacts = ["爸爸", "妈妈"]
    schedule_names = ["morning", "noon", "evening"]

    print("生成所有吃药提醒消息:")
    for contact in contacts:
        for schedule in schedule_names:
            result = manager.execute_skill("message.generate_medicine", {
                "contact_name": contact,
                "schedule_name": schedule
            })

            if result["success"] and result["data"]["has_message"]:
                message = result["data"]["message"]
                print(f"  ✅ {contact} - {schedule}: {message[:50]}...")
            else:
                print(f"  ⚠️ {contact} - {schedule}: 未配置或已禁用")


def example_7_error_handling():
    """示例7: 错误处理"""
    print_header("示例7: 错误处理演示")

    manager = SkillManager()

    # 测试无效输入
    test_cases = [
        {
            "name": "无效联系人",
            "skill_id": "wechat.send_message",
            "params": {
                "contact_name": "不存在的联系人",
                "message": "测试消息"
            }
        },
        {
            "name": "缺少必要参数",
            "skill_id": "wechat.send_message",
            "params": {
                "contact_name": "爸爸"
                # 缺少message参数
            }
        },
        {
            "name": "无效时间名称",
            "skill_id": "message.generate_medicine",
            "params": {
                "contact_name": "爸爸",
                "schedule_name": "invalid_time"
            }
        },
        {
            "name": "不存在的技能",
            "skill_id": "nonexistent.skill",
            "params": {}
        }
    ]

    for test_case in test_cases:
        print(f"\n测试: {test_case['name']}")
        print(f"技能: {test_case['skill_id']}")
        print(f"参数: {json.dumps(test_case['params'], ensure_ascii=False)}")

        result = manager.execute_skill(
            test_case["skill_id"],
            test_case["params"]
        )

        if result["success"]:
            print("结果: ✅ 意外成功")
        else:
            error = result["error"]
            print(f"结果: ❌ 预期失败")
            print(f"错误码: {error['code']}")
            print(f"错误信息: {error['message']}")


def main():
    """主函数"""
    print("微信自动化技能包使用示例")
    print("=" * 60)
    print("本示例将演示技能包的主要功能")
    print("开始前请确保微信PC客户端已打开并登录")
    print("=" * 60)

    try:
        # 列出所有技能
        example_1_list_skills()

        # 环境测试
        print_header("环境测试")
        if not example_2_test_environment():
            print("\n⚠️ 环境测试失败，后续示例可能无法正常工作")
            print("是否继续? (y/n): ", end="")
            choice = input().strip().lower()
            if choice != 'y':
                return

        # 执行其他示例
        print("\n\n开始执行功能示例...")

        # 发送消息
        example_3_send_messages()

        # 管理服务
        example_4_manage_service()

        # 定时任务
        example_5_schedule_tasks()

        # 批量操作
        example_6_batch_operations()

        # 错误处理
        example_7_error_handling()

        print_header("示例执行完成")
        print("所有示例已执行完毕!")
        print("\n下一步建议:")
        print("1. 查看技能描述文件: skills/*.yaml")
        print("2. 阅读技能包装器文档: skills/README.md")
        print("3. 修改配置文件: config/config.yaml")
        print("4. 集成到腾讯QCLAW平台")

    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"\n❌ 示例执行失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()