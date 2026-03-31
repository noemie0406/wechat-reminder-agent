#!/usr/bin/env python3
"""
自然语言命令处理器
将中文自然语言转换为控制命令
"""

class NaturalCommandProcessor:
    """自然语言命令处理器"""

    def __init__(self):
        self.command_mappings = {
            # 启动相关
            "启动服务": "start_service",
            "开始服务": "start_service",
            "打开服务": "start_service",
            "运行服务": "start_service",
            "启动": "start_service",

            # 停止相关
            "停止服务": "stop_service",
            "关闭服务": "stop_service",
            "结束服务": "stop_service",
            "停止": "stop_service",

            # 吃药提醒
            "开启吃药提醒": "enable medicine",
            "打开吃药提醒": "enable medicine",
            "启用吃药提醒": "enable medicine",
            "吃药提醒开": "enable medicine",
            "开启吃药": "enable medicine",

            "关闭吃药提醒": "disable medicine",
            "禁用吃药提醒": "disable medicine",
            "吃药提醒关": "disable medicine",
            "关闭吃药": "disable medicine",

            # 生日提醒
            "开启生日提醒": "enable birthday",
            "打开生日提醒": "enable birthday",
            "启用生日提醒": "enable birthday",
            "生日提醒开": "enable birthday",
            "开启生日": "enable birthday",

            "关闭生日提醒": "disable birthday",
            "禁用生日提醒": "disable birthday",
            "生日提醒关": "disable birthday",
            "关闭生日": "disable birthday",

            # 状态查询
            "状态查询": "status",
            "查看状态": "status",
            "当前状态": "status",
            "服务状态": "status",
            "状态": "status",

            # 测试连接
            "测试连接": "test_connection",
            "测试微信": "test_connection",
            "检查连接": "test_connection",
            "测试": "test_connection",

            # 发送消息
            "发消息": "send_message",
            "发送": "send_message",
            "告诉": "send_message",
        }

    def parse(self, text):
        """解析自然语言命令"""
        text = text.strip()

        # 检查是否是启动/停止命令（需要特殊处理）
        for pattern, command in self.command_mappings.items():
            if command in ["start_service", "stop_service"]:
                if pattern in text:
                    return {"action": command, "original": text}

        # 检查其他命令
        for pattern, command in self.command_mappings.items():
            if text.startswith(pattern) or text == pattern:
                # 处理发送消息命令
                if command == "send_message":
                    return self._parse_send_message(text, pattern)
                # 其他命令直接返回
                return {"action": command, "original": text}

        # 没有匹配的命令
        return None

    def _parse_send_message(self, text, pattern):
        """解析发送消息命令"""
        # 移除命令前缀
        content = text.replace(pattern, "", 1).strip()

        # 尝试解析 "给[联系人]说[消息]" 格式
        if "给" in content and "说" in content:
            parts = content.split("说", 1)
            if len(parts) == 2:
                contact = parts[0].replace("给", "").strip()
                message = parts[1].strip()
                if contact and message:
                    return {
                        "action": "send_message",
                        "contact": contact,
                        "message": message,
                        "original": text
                    }

        # 尝试解析 "[联系人]:[消息]" 格式
        if ":" in content:
            parts = content.split(":", 1)
            if len(parts) == 2:
                contact = parts[0].strip()
                message = parts[1].strip()
                if contact and message:
                    return {
                        "action": "send_message",
                        "contact": contact,
                        "message": message,
                        "original": text
                    }

        # 如果无法解析，返回原样
        return {
            "action": "send_message",
            "raw_content": content,
            "original": text
        }

def process_natural_command(text):
    """处理自然语言命令的便捷函数"""
    processor = NaturalCommandProcessor()
    parsed = processor.parse(text)

    if parsed:
        return parsed
    else:
        return {"error": "无法理解命令", "original": text}

if __name__ == "__main__":
    # 测试用例
    test_commands = [
        "启动服务",
        "停止服务",
        "开启吃药提醒",
        "关闭吃药提醒",
        "开启生日提醒",
        "查看状态",
        "给爸爸说记得吃药",
        "发消息给妈妈:明天回家",
        "测试连接",
    ]

    processor = NaturalCommandProcessor()
    for cmd in test_commands:
        result = processor.parse(cmd)
        print(f"输入: {cmd}")
        print(f"解析: {result}")
        print("-" * 50)