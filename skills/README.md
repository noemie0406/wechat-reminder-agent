# 微信自动化技能包

基于微信提醒项目的自动化技能包，为腾讯QCLAW平台提供标准化的技能接口。

## 技能包概述

本技能包将微信提醒项目的核心功能包装成标准化的技能，适用于腾讯QCLAW平台或其他自动化平台。每个技能提供统一的输入输出接口、错误处理和详细文档。

### 主要特性

- **标准化接口**: 所有技能遵循统一的输入输出格式
- **详细文档**: 每个技能都有完整的YAML描述文件
- **错误处理**: 统一的错误码和错误信息
- **易于集成**: 提供Python包装器和示例代码
- **可扩展**: 支持添加新的技能

## 技能列表

技能包包含24个技能，分为7个类别：

### 1. 微信控制技能 (`wechat_control`)
- `wechat.send_message` - 发送消息给微信联系人
- `wechat.test_connection` - 测试微信客户端连接状态
- `wechat.search_contact` - 搜索并打开微信联系人聊天窗口

### 2. 定时调度技能 (`scheduling`)
- `scheduler.start` - 启动定时任务调度器
- `scheduler.stop` - 停止定时任务调度器
- `scheduler.add_medicine_job` - 添加吃药提醒定时任务
- `scheduler.add_birthday_job` - 添加生日检查定时任务
- `scheduler.get_next_runs` - 获取定时任务的下次执行时间

### 3. 消息生成技能 (`message_generation`)
- `message.generate_medicine` - 根据配置生成吃药提醒消息
- `message.generate_birthday` - 根据配置生成生日祝福消息
- `message.get_all_medicine` - 获取所有联系人的吃药提醒消息

### 4. 药物管理技能 (`medication_management`)
- `medication.get_info` - 获取联系人的药物配置信息
- `medication.check_enabled` - 检查药物提醒是否启用
- `medication.get_today_birthdays` - 获取今天过生日的联系人列表

### 5. 配置管理技能 (`configuration`)
- `config.load` - 加载和验证配置文件
- `config.save` - 保存当前配置到文件
- `config.get_contact` - 获取指定联系人的配置信息
- `config.update_section` - 更新配置文件的特定部分

### 6. 服务控制技能 (`service_control`)
- `service.start` - 启动微信提醒后台服务
- `service.stop` - 停止微信提醒后台服务
- `service.status` - 获取微信提醒服务的运行状态

### 7. 文件监控技能 (`file_monitoring`)
- `file.monitor_commands` - 监控命令文件变化并执行命令
- `file.process_commands` - 处理命令文件中的命令

## 安装和部署

### 前提条件

1. **操作系统**: Windows 10/11
2. **Python**: 3.8或更高版本
3. **微信**: PC客户端已安装并登录
4. **依赖包**: 见 `requirements.txt`

### 安装步骤

1. 克隆或下载项目到本地
   ```bash
   git clone <项目地址>
   cd wechat_reminder_pyautogui
   ```

2. 安装Python依赖
   ```bash
   pip install -r requirements.txt
   ```

3. 配置技能包
   ```bash
   # 复制配置文件
   cp config/default_config.yaml config/config.yaml

   # 编辑配置文件
   # 修改contacts、schedule等部分
   ```

4. 测试安装
   ```bash
   # 运行技能包装器示例
   python skills/skills_wrapper.py
   ```

## 快速开始

### 使用技能包装器

```python
from skills.skills_wrapper import SkillManager

# 创建技能管理器
manager = SkillManager()

# 列出所有可用技能
skills = manager.list_skills()
print(f"可用技能数量: {len(skills)}")

# 执行微信连接测试
result = manager.execute_skill("wechat.test_connection", {})
if result["success"]:
    print("微信连接测试成功")
else:
    print(f"测试失败: {result['error']['message']}")

# 发送消息给爸爸
result = manager.execute_skill("wechat.send_message", {
    "contact_name": "爸爸",
    "message": "测试消息，来自技能包装器",
    "max_retries": 3
})
print(f"消息发送结果: {result['success']}")

# 生成吃药提醒消息
result = manager.execute_skill("message.generate_medicine", {
    "contact_name": "爸爸",
    "schedule_name": "morning"
})
if result["success"] and result["data"]["has_message"]:
    print(f"生成的消息: {result['data']['message']}")
```

### 直接调用技能类

```python
from skills.skills_wrapper import WeChatSendMessageSkill

# 创建技能实例
skill = WeChatSendMessageSkill()

# 执行技能
result = skill.execute({
    "contact_name": "妈妈",
    "message": "亲爱的妈妈，该吃药了！",
    "max_retries": 2
})

# 处理结果
if result["success"]:
    print(f"消息发送成功，实际重试次数: {result['data']['actual_retries']}")
else:
    print(f"发送失败: {result['error']['code']} - {result['error']['message']}")
```

## 技能描述文件格式

每个技能都有一个YAML描述文件，位于 `skills/` 目录下。文件格式如下：

```yaml
skill:
  # 基础信息
  name: "技能名称"
  id: "技能唯一标识符"
  version: "版本号"
  description: "技能描述"
  category: "技能类别"

  # 输入参数
  input_parameters:
    - name: "参数名"
      type: "参数类型"
      description: "参数描述"
      required: true/false
      default: "默认值"
      example: "示例值"

  # 输出定义
  output:
    type: "输出类型"
    description: "输出描述"
    structure:
      # 输出数据结构定义

  # 使用示例
  examples:
    - name: "示例名称"
      description: "示例描述"
      input: {参数示例}
      output: {输出示例}
```

## 技能输出格式

所有技能返回统一的JSON格式：

```json
{
  "success": true/false,
  "data": {
    // 技能执行结果数据
  },
  "error": {
    "code": "错误码",
    "message": "错误信息",
    "details": {}
  },
  "metadata": {
    "skill_id": "技能ID",
    "skill_name": "技能名称",
    "skill_version": "技能版本",
    "execution_time": 1.234,
    "timestamp": "2026-03-30 14:30:45"
  }
}
```

## 错误处理

技能包装器提供统一的错误处理机制：

### 常见错误码

| 错误码 | 描述 | 解决方案 |
|--------|------|----------|
| `WINDOW_NOT_FOUND` | 未找到微信窗口 | 确保微信已打开 |
| `CONTACT_NOT_FOUND` | 未找到联系人 | 检查联系人名称 |
| `CONFIG_INVALID` | 配置无效 | 验证配置文件格式 |
| `SKILL_NOT_FOUND` | 技能未找到 | 检查技能ID |
| `VALIDATION_ERROR` | 参数验证失败 | 检查输入参数 |

### 错误处理示例

```python
result = manager.execute_skill("wechat.send_message", {
    "contact_name": "不存在的联系人",
    "message": "测试"
})

if not result["success"]:
    error = result["error"]
    print(f"错误码: {error['code']}")
    print(f"错误信息: {error['message']}")

    if error["code"] == "CONTACT_NOT_FOUND":
        print("建议: 检查联系人名称是否正确")
```

## 配置技能包

### 配置文件结构

技能包使用项目原有的配置文件 `config/config.yaml`：

```yaml
app:
  log_level: DEBUG
  retry_attempts: 3
  retry_delay: 5

contacts:
  爸爸:
    birthday: "05-14"
    medicines:
      morning:
        name: "二甲双胍"
        dosage: "一粒"
        enabled: true
    wechat_name: "爸爸"

messages:
  medicine_template: "亲爱的{name}，该吃药了～记得吃{medicine} {dosage}哦！"
  birthday_template: "亲爱的{name}，生日快乐，永远爱你的女儿～"

schedule:
  medicine:
    enabled: true
    reminders:
      - name: morning
        time: "08:00"

wechat:
  window_title: "微信"
```

### 环境配置

可以设置环境变量来自定义行为：

```bash
# 设置日志级别
export WECHAT_LOG_LEVEL=INFO

# 设置配置文件路径
export WECHAT_CONFIG_PATH=custom_config.yaml
```

## 扩展技能包

### 添加新技能

1. 创建技能类，继承 `SkillBase`
2. 实现 `_execute_skill` 方法
3. 可选：实现 `validate_input` 方法

```python
from skills.skills_wrapper import SkillBase

class MyCustomSkill(SkillBase):
    def __init__(self):
        super().__init__("custom.skill_id", "自定义技能", "1.0.0")

    def _execute_skill(self, input_params):
        # 实现技能逻辑
        return {"result": "success"}
```

2. 注册技能到管理器

```python
from skills.skills_wrapper import SkillManager

manager = SkillManager()
manager.register_skill("custom.skill_id", MyCustomSkill)
```

3. 创建技能描述文件 `skills/custom_skill.yaml`

### 修改现有技能

可以通过继承和重写来修改现有技能：

```python
from skills.skills_wrapper import WeChatSendMessageSkill

class EnhancedWeChatSendMessageSkill(WeChatSendMessageSkill):
    def __init__(self):
        super().__init__()
        self.skill_name = "增强版微信发送消息"

    def _execute_skill(self, input_params):
        # 添加额外逻辑
        print("正在发送消息...")
        return super()._execute_skill(input_params)
```

## 集成到腾讯QCLAW平台

### 技能包适配

1. **技能描述文件**: 所有技能都有详细的YAML描述，QCLAW可以解析这些文件来了解技能功能

2. **标准化接口**: 技能包装器提供统一的调用接口，QCLAW可以通过 `SkillManager` 类来管理和执行技能

3. **错误处理**: 统一的错误码和错误信息格式，便于QCLAW平台处理异常

### 集成步骤

1. 将技能包目录复制到QCLAW平台的项目中
2. 安装Python依赖包
3. 导入技能管理器：
   ```python
   from wechat_reminder_pyautogui.skills.skills_wrapper import SkillManager
   ```
4. 在QCLAW工作流中调用技能

### 示例工作流

```python
# QCLAW工作流示例
def wechat_reminder_workflow():
    # 初始化技能管理器
    skill_manager = SkillManager()

    # 步骤1: 检查微信连接
    connection_result = skill_manager.execute_skill("wechat.test_connection", {})
    if not connection_result["success"]:
        return {"status": "failed", "reason": "微信连接失败"}

    # 步骤2: 发送测试消息
    test_result = skill_manager.execute_skill("wechat.send_message", {
        "contact_name": "爸爸",
        "message": "系统测试消息",
        "max_retries": 2
    })

    # 步骤3: 启动定时服务
    service_result = skill_manager.execute_skill("service.start", {})

    return {
        "status": "success",
        "connection": connection_result["success"],
        "test_message": test_result["success"],
        "service": service_result["success"]
    }
```

## 故障排除

### 常见问题

1. **导入错误**: `ModuleNotFoundError: No module named 'pyautogui'`
   - 解决方案: 运行 `pip install -r requirements.txt`

2. **微信窗口找不到**: 错误码 `WINDOW_NOT_FOUND`
   - 解决方案: 确保微信PC客户端已打开并登录

3. **消息发送失败**: 错误码 `SEND_FAILED`
   - 解决方案: 检查网络连接，重启微信客户端

4. **配置加载失败**: 错误码 `CONFIG_INVALID`
   - 解决方案: 检查 `config/config.yaml` 文件的YAML语法

### 调试技能

启用调试模式：

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 执行技能
result = manager.execute_skill("wechat.send_message", {...})
```

查看详细日志：

```bash
# 查看技能执行日志
tail -f logs/wechat_reminder.log
```

## 性能优化

### 技能执行时间

| 技能 | 平均执行时间 | 备注 |
|------|-------------|------|
| `wechat.send_message` | 8-15秒 | 包含窗口激活、搜索、输入、发送 |
| `wechat.test_connection` | 3-8秒 | 窗口查找和激活 |
| `message.generate_medicine` | < 100毫秒 | 纯内存操作 |
| `config.load` | < 500毫秒 | 文件读取和解析 |

### 优化建议

1. **批量操作**: 避免频繁调用 `wechat.send_message`，可以批量发送
2. **连接池**: 保持微信窗口激活状态，减少窗口查找时间
3. **缓存配置**: 配置加载后缓存，避免重复读取文件
4. **异步执行**: 耗时的技能可以异步执行

## 安全注意事项

1. **微信账号安全**: 确保微信账号安全，不要泄露登录信息
2. **配置文件保护**: 配置文件可能包含联系人信息，妥善保管
3. **自动化限制**: 微信可能限制自动化操作频率，避免过于频繁
4. **权限控制**: 在生产环境中限制技能执行权限

## 更新日志

### v1.0.0 (2026-03-30)
- 初始版本发布
- 包含24个核心技能
- 提供技能包装器和标准接口
- 完整的技能描述文档

## 联系方式

如有问题或建议，请通过以下方式联系：

- 项目仓库: [项目地址]
- 邮箱: [联系邮箱]
- 文档: [文档地址]

## 许可证

本项目基于MIT许可证开源。详情见 `LICENSE` 文件。

---

*注意: 本技能包依赖于微信PC客户端，使用前请确保遵守微信的用户协议和相关法律法规。*