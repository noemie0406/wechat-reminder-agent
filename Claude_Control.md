# Claude 控制指南

通过 Claude 对话控制微信定时消息提醒服务。

## 基本指令

### 启动服务
```
python cli.py start
```

### 停止服务
```
python cli.py stop
```

### 查看状态
```
python cli.py status
```

### 测试微信连接
```
python cli.py test
```

### 发送测试消息
```
python cli.py test-message --contact 爸爸 --message "测试消息"
```

## 文件控制指令（推荐）

将命令写入 `control/commands.txt` 文件，服务会自动读取并执行：

### 开启/关闭提醒
```bash
# 开启吃药提醒
echo "enable medicine" > control/commands.txt

# 关闭吃药提醒
echo "disable medicine" > control/commands.txt

# 开启生日提醒
echo "enable birthday" > control/commands.txt

# 关闭生日提醒
echo "disable birthday" > control/commands.txt
```

### 查看状态
```bash
echo "status" > control/commands.txt
# 状态保存在 control/status.json
```

### 发送测试消息
```bash
echo 'test 爸爸 "测试消息"' > control/commands.txt
```

## Claude 对话示例

### 场景1：开启吃药提醒
```
用户：开启吃药提醒
Claude：好的，正在开启吃药提醒服务...
Claude 执行：echo "enable medicine" > control/commands.txt
```

### 场景2：查看当前状态
```
用户：查看提醒状态
Claude：好的，正在查看服务状态...
Claude 执行：python cli.py status
```

### 场景3：发送测试消息
```
用户：给爸爸发送测试消息
Claude：好的，正在发送测试消息给爸爸...
Claude 执行：python cli.py test-message --contact 爸爸 --message "测试消息"
```

## 服务管理

### 首次设置
1. 安装依赖：`pip install -r requirements.txt`
2. 复制配置：`copy config\default_config.yaml config\config.yaml`
3. 测试连接：`python cli.py test`
4. 启动服务：`python cli.py start`

### 日常使用
1. 开启提醒：`echo "enable medicine" > control\commands.txt`
2. 查看状态：`python cli.py status`
3. 停止服务：`python cli.py stop`（需要时）

### 故障排查
1. 查看日志：`logs\wechat_reminder.log`
2. 错误截图：`screenshots\` 目录
3. 服务状态：`python cli.py status`

## 注意事项

1. 微信 PC 客户端必须保持运行
2. 服务启动后会在后台运行
3. 通过命令文件控制不会立即生效（约5秒检查间隔）
4. 状态文件 `control/status.json` 记录最新状态

## 快速参考

| 指令 | 命令 | 说明 |
|------|------|------|
| 开启吃药提醒 | `echo "enable medicine" > control/commands.txt` | 启用每天三次吃药提醒 |
| 关闭吃药提醒 | `echo "disable medicine" > control/commands.txt` | 禁用吃药提醒 |
| 开启生日提醒 | `echo "enable birthday" > control/commands.txt` | 启用生日祝福提醒 |
| 关闭生日提醒 | `echo "disable birthday" > control/commands.txt` | 禁用生日提醒 |
| 查看状态 | `echo "status" > control/commands.txt` | 更新状态文件 |
| 发送测试消息 | `echo 'test 爸爸 "消息"' > control/commands.txt` | 发送测试消息 |

## 高级功能

### 修改配置
编辑 `config/config.yaml` 文件：
- 修改联系人微信名称
- 调整提醒时间
- 更改消息模板

### 截图素材
```bash
python cli.py capture
```
按照提示截图保存搜索图标和输入框，提高操作可靠性。

### 定时任务测试
临时修改配置文件中的时间，将时间设置为当前时间后几分钟，然后启动服务观察触发情况。

## 自然语言控制（推荐）

现在可以通过自然语言指令直接控制服务，无需使用命令行或命令文件。

### 基本控制指令

| 你说的话 | Claude 执行的操作 | 说明 |
|----------|------------------|------|
| "开启吃药提醒" | `python cli.py enable --type medicine` | 启用每天三次吃药提醒 |
| "关闭吃药提醒" | `python cli.py disable --type medicine` | 禁用吃药提醒 |
| "开启生日提醒" | `python cli.py enable --type birthday` | 启用生日祝福提醒 |
| "关闭生日提醒" | `python cli.py disable --type birthday` | 禁用生日提醒 |
| "启动服务" | `python cli.py start` | 启动微信提醒服务 |
| "停止服务" | `python cli.py stop` | 停止运行中的服务 |
| "查看状态" | `python cli.py status` | 显示服务状态和下次运行时间 |
| "测试微信连接" | `python cli.py test` | 测试微信客户端连接 |
| "给爸爸发测试消息" | `python cli.py test-message --contact 爸爸 --message "测试消息"` | 向爸爸发送测试消息 |
| "给妈妈发测试消息" | `python cli.py test-message --contact 妈妈 --message "测试消息"` | 向妈妈发送测试消息 |
| "给[联系人]发微信说[消息]" | `python cli.py send --contact [联系人] --message "[消息]"` | 向指定联系人发送任意消息，例如："给妈妈发微信说我五分钟就要到家了" |
| "截图素材" | `python cli.py capture` | 截图保存微信界面素材 |

### 自然语言示例

```
你：开启吃药提醒
Claude：好的，正在为您开启吃药提醒...
Claude 执行：python cli.py enable --type medicine
Claude：吃药提醒已启用！请使用"启动服务"命令开始运行。

你：启动服务
Claude：好的，正在启动微信提醒服务...
Claude 执行：python cli.py start
Claude：服务已启动！服务将在前台运行，按 Ctrl+C 可停止。

你：查看状态
Claude：好的，正在查看服务状态...
Claude 执行：python cli.py status
Claude：服务状态显示...

你：给妈妈发微信说我五分钟就要到家了
Claude：好的，正在给妈妈发送微信消息...
Claude 执行：python cli.py send --contact 妈妈 --message "我五分钟就要到家了"
Claude：消息已发送给妈妈！
```

### 组合操作

你也可以一次性完成多个操作：
```
你：开启吃药提醒并启动服务
Claude：好的，将分两步执行：
1. 开启吃药提醒：python cli.py enable --type medicine
2. 启动服务：python cli.py start
```

### 注意事项

1. 确保微信 PC 客户端已登录并保持运行
2. 首次使用前请先测试微信连接
3. 服务启动后会在后台运行定时任务
4. 如需停止，请使用"停止服务"指令