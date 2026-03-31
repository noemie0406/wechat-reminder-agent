# 微信自动化技能包部署指南

本指南详细介绍如何将微信自动化技能包部署到腾讯QCLAW平台。

## 部署架构

```
微信自动化技能包
├── 技能描述文件 (YAML)      # QCLAW解析技能定义
├── 技能包装器 (Python)      # 实际执行技能
├── 配置文件 (YAML)          # 技能运行配置
└── 依赖包                   # Python依赖和环境
```

## 部署前提条件

### 1. 目标环境要求

- **操作系统**: Windows 10/11 (必需)
- **Python**: 3.8或更高版本
- **内存**: 至少4GB RAM
- **磁盘空间**: 至少500MB可用空间
- **屏幕分辨率**: 至少1024x768

### 2. 软件依赖

- **微信PC客户端**: 已安装并登录
- **Python环境**: 已配置Python和pip
- **Git**: 可选，用于版本控制

## 部署步骤

### 步骤1: 获取技能包

#### 方式A: Git克隆
```bash
git clone <项目仓库地址>
cd wechat_reminder_pyautogui
```

#### 方式B: 直接下载
1. 下载技能包ZIP文件
2. 解压到目标目录
3. 进入解压后的目录

### 步骤2: 安装Python依赖

```bash
# 使用pip安装所有依赖
pip install -r requirements.txt

# 或者使用conda（如果使用Anaconda）
conda create -n wechat-automation python=3.8
conda activate wechat-automation
pip install -r requirements.txt
```

#### 依赖包清单
```
pyautogui>=0.9.53      # 自动化控制
schedule>=1.2.0        # 定时任务
pyyaml>=6.0           # YAML配置解析
python-dotenv>=1.0.0  # 环境变量
pillow>=10.0.0        # 图像处理
pynput>=1.7.6         # 键盘监听
pywin32>=306          # Windows API
watchdog>=3.0.0       # 文件监控
python-dateutil>=2.8.2 # 日期处理
pyperclip>=1.8.2      # 剪贴板操作
```

### 步骤3: 配置技能包

```bash
# 1. 复制配置模板
cp skills/config_template.yaml config/config.yaml

# 2. 编辑配置文件
# 使用文本编辑器打开 config/config.yaml
# 修改以下关键配置:
#   - contacts: 联系人信息
#   - wechat_name: 微信显示名称
#   - schedule: 定时计划
#   - messages: 消息模板
```

#### 最小配置示例
```yaml
app:
  log_level: INFO
  retry_attempts: 3

contacts:
  爸爸:
    wechat_name: "爸爸的实际微信名"
  妈妈:
    wechat_name: "妈妈的实际微信名"

wechat:
  window_title: "微信"
```

### 步骤4: 测试安装

```bash
# 运行技能包测试
python skills/example_usage.py

# 或直接测试微信连接
python -c "
from skills.skills_wrapper import SkillManager
manager = SkillManager()
result = manager.execute_skill('wechat.test_connection', {})
print('微信连接测试:', '成功' if result['success'] else '失败')
"
```

### 步骤5: 集成到QCLAW平台

#### 方式A: 作为Python模块集成

1. 将技能包目录复制到QCLAW项目目录
2. 在QCLAW工作流中导入技能管理器

```python
# QCLAW工作流示例
import sys
import os

# 添加技能包路径
skill_package_path = "/path/to/wechat_reminder_pyautogui"
sys.path.insert(0, skill_package_path)

from skills.skills_wrapper import SkillManager

def wechat_automation_workflow():
    """微信自动化工作流"""
    # 初始化技能管理器
    manager = SkillManager()

    # 执行技能
    result = manager.execute_skill("wechat.send_message", {
        "contact_name": "爸爸",
        "message": "来自QCLAW的测试消息"
    })

    return result
```

#### 方式B: 作为独立服务集成

1. 将技能包装器作为微服务运行
2. QCLAW通过HTTP API调用技能

```python
# 技能API服务示例 (Flask)
from flask import Flask, request, jsonify
from skills.skills_wrapper import SkillManager

app = Flask(__name__)
manager = SkillManager()

@app.route('/api/skills', methods=['GET'])
def list_skills():
    """列出所有可用技能"""
    return jsonify(manager.list_skills())

@app.route('/api/skills/<skill_id>/execute', methods=['POST'])
def execute_skill(skill_id):
    """执行指定技能"""
    params = request.json or {}
    result = manager.execute_skill(skill_id, params)
    return jsonify(result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

## 配置管理

### 环境变量配置

可以设置以下环境变量：

```bash
# 设置日志级别
set WECHAT_LOG_LEVEL=DEBUG

# 设置配置文件路径
set WECHAT_CONFIG_PATH=custom_config.yaml

# 设置工作目录
set WECHAT_WORKING_DIR=/path/to/workdir
```

### 配置文件热重载

技能包支持配置文件热重载：

```python
from skills.skills_wrapper import SkillManager

manager = SkillManager()

# 配置文件变化后，重新加载配置
result = manager.execute_skill("config.load", {
    "config_dir": "config",
    "config_file": "config.yaml",
    "create_default": False
})
```

## 监控和维护

### 日志配置

技能包自动创建日志文件：
- `logs/wechat_reminder.log` - 主日志文件
- `logs/` - 其他日志文件

配置日志级别：
```yaml
app:
  log_level: "INFO"  # DEBUG, INFO, WARNING, ERROR
```

### 健康检查

定期执行健康检查：

```python
from skills.skills_wrapper import SkillManager
import time

def health_check():
    """健康检查函数"""
    manager = SkillManager()

    checks = [
        ("微信连接", "wechat.test_connection", {}),
        ("配置加载", "config.load", {}),
        ("服务状态", "service.status", {})
    ]

    results = []
    for check_name, skill_id, params in checks:
        result = manager.execute_skill(skill_id, params)
        results.append({
            "check": check_name,
            "success": result["success"],
            "timestamp": time.time()
        })

    return results
```

### 性能监控

关键性能指标：
- 技能执行时间
- 微信消息发送成功率
- 资源使用情况（CPU、内存）

## 故障排除

### 常见问题

#### 1. 导入错误
```
ModuleNotFoundError: No module named 'pyautogui'
```
**解决方案**: 运行 `pip install -r requirements.txt`

#### 2. 微信窗口找不到
```
错误码: WINDOW_NOT_FOUND
```
**解决方案**:
1. 确保微信PC客户端已打开
2. 检查微信窗口标题是否正确
3. 尝试手动激活微信窗口

#### 3. 消息发送失败
```
错误码: SEND_FAILED
```
**解决方案**:
1. 检查网络连接
2. 重启微信客户端
3. 减少发送频率

#### 4. 权限问题
```
PermissionError: [Errno 13] Permission denied
```
**解决方案**:
1. 以管理员身份运行
2. 检查文件权限
3. 关闭杀毒软件或防火墙

### 调试模式

启用详细调试信息：

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 执行技能
result = manager.execute_skill("wechat.send_message", {...})
```

### 获取支持

1. 查看日志文件: `logs/wechat_reminder.log`
2. 检查错误截图: `screenshots/` 目录
3. 查看技能执行历史

## 安全考虑

### 安全最佳实践

1. **账号安全**
   - 使用专用微信账号
   - 定期更换密码
   - 启用微信安全保护

2. **数据安全**
   - 加密存储配置文件
   - 限制访问权限
   - 定期备份数据

3. **访问控制**
   - 限制技能执行权限
   - 监控异常操作
   - 记录操作日志

### 合规性考虑

1. **用户同意**
   - 确保联系人事先同意接收自动消息
   - 提供退出机制

2. **频率限制**
   - 遵守微信使用条款
   - 避免频繁发送消息
   - 设置合理的发送间隔

3. **数据隐私**
   - 不存储敏感信息
   - 遵守数据保护法规
   - 提供数据删除机制

## 扩展和定制

### 添加新技能

1. 创建技能类，继承 `SkillBase`
2. 实现 `_execute_skill` 方法
3. 注册技能到管理器

```python
from skills.skills_wrapper import SkillBase, SkillManager

class CustomSkill(SkillBase):
    def __init__(self):
        super().__init__("custom.skill_id", "自定义技能", "1.0.0")

    def _execute_skill(self, params):
        # 实现技能逻辑
        return {"result": "success"}

# 注册技能
manager = SkillManager()
manager.register_skill("custom.skill_id", CustomSkill)
```

### 修改现有技能

通过继承和重写来扩展功能：

```python
from skills.skills_wrapper import WeChatSendMessageSkill

class EnhancedSendMessageSkill(WeChatSendMessageSkill):
    def _execute_skill(self, params):
        # 添加前置处理
        print("开始发送消息...")

        # 调用父类方法
        result = super()._execute_skill(params)

        # 添加后置处理
        print(f"发送结果: {result['success']}")

        return result
```

### 创建技能组合

将多个技能组合成工作流：

```python
def medication_reminder_workflow():
    """吃药提醒工作流"""
    manager = SkillManager()

    # 1. 生成消息
    message_result = manager.execute_skill("message.generate_medicine", {
        "contact_name": "爸爸",
        "schedule_name": "morning"
    })

    if not message_result["success"]:
        return {"status": "failed", "step": "message_generation"}

    # 2. 发送消息
    send_result = manager.execute_skill("wechat.send_message", {
        "contact_name": "爸爸",
        "message": message_result["data"]["message"]
    })

    return {
        "status": "success" if send_result["success"] else "failed",
        "message_generation": message_result["success"],
        "message_sending": send_result["success"]
    }
```

## 版本升级

### 升级步骤

1. **备份当前配置**
   ```bash
   cp -r config config_backup
   cp -r skills skills_backup
   ```

2. **获取新版本**
   ```bash
   git pull origin main
   # 或下载新版ZIP文件
   ```

3. **更新依赖**
   ```bash
   pip install -r requirements.txt --upgrade
   ```

4. **测试升级**
   ```bash
   python skills/example_usage.py
   ```

### 版本兼容性

| 技能包版本 | Python版本 | 微信客户端版本 | 备注 |
|------------|------------|----------------|------|
| v1.0.0     | 3.8+       | 3.9.0+         | 初始版本 |

## 卸载

### 完全卸载

1. 停止所有相关服务
2. 删除项目目录
3. 卸载Python包
   ```bash
   pip uninstall -r requirements.txt -y
   ```

### 部分卸载

只移除技能包，保留配置：

```bash
# 备份配置
cp config/config.yaml config_backup.yaml

# 删除技能包目录
rm -rf skills/

# 删除相关Python包（可选）
pip uninstall pyautogui schedule pyyaml
```

## 联系和支持

### 获取帮助

- **文档**: 查看 `skills/README.md`
- **示例**: 运行 `python skills/example_usage.py`
- **问题跟踪**: [项目Issue页面]

### 报告问题

报告问题时请提供：

1. 错误信息或截图
2. 环境信息（Python版本、微信版本）
3. 复现步骤
4. 相关日志文件

### 贡献代码

欢迎贡献代码：

1. Fork项目仓库
2. 创建功能分支
3. 提交更改
4. 创建Pull Request

---

*最后更新: 2026-03-30*
*版本: 1.0.0*