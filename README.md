# 微信定时提醒 Agent 🤖

基于 PyAutoGUI 的微信 PC 客户端自动化工具，帮你定时给家人发送吃药提醒、生日祝福，并附带天气播报。完全本地运行，无需服务器，无需 API Key。

## ✨ 功能特性

- **💊 吃药提醒**：每天 3 次（可配置）自动发送用药提醒，药品名称和剂量完全自定义
- **🎂 生日提醒**：每年自动在家人生日当天发送祝福
- **📢 群发消息**：一条命令同时向多个联系人发送自定义内容，支持批量操作
- **🌤️ 天气播报**：早上吃药提醒自动附带当日天气，还支持单独查询今日/明日天气并发送给任意联系人；下雨/下雪天自动提示带伞
- **💬 自然语言控制**：通过 AI 助手直接发出指令，无需记忆命令（如："给李阳发送明天的天气"）
- **📊 状态监控**：随时查看服务运行状态和下次提醒时间
- **🔧 自动重试**：发送失败自动重试，异常自动截图留存

## 📋 系统要求

- **操作系统**：Windows 10 / 11
- **Python**：3.8+
- **微信**：PC 客户端已登录并保持运行
- **网络**：天气功能需联网（使用 wttr.in 免费 API）

## 🚀 快速开始

### 第一步：安装依赖

```bash
# 推荐使用虚拟环境
python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

### 第二步：配置联系人信息

```bash
# 复制配置模板
copy config\config.example.yaml config\config.yaml

# 用文本编辑器打开，填写你的联系人信息
notepad config\config.yaml
```

**必填项：**
- `contacts` 下每个人的 `wechat_name`：填写微信通讯录中的真实昵称/备注
- `medicines` 下各时段的药品名和剂量
- `weather.city`：填写你所在城市（如：上海、北京）

### 第三步：测试微信连接

```bash
python cli.py test
```

### 第四步：发送测试消息

```bash
# 把"家人昵称"替换为你配置的微信名称
python cli.py send --contact 家人昵称 --message "这是一条测试消息"
```

### 第五步：启动服务

```bash
python cli.py start
```

启动后服务会持续运行，在配置的时间点自动发送提醒。**保持窗口开启**即可，关闭窗口=停止服务。

---

## ⚙️ 配置文件说明

配置文件位于 `config/config.yaml`（首次使用请从 `config.example.yaml` 复制）。

### 联系人与药品

```yaml
contacts:
  父亲:                         # 可自定义的 key，仅作标识
    wechat_name: 爸爸            # 微信里搜索/显示的名称，需完全一致
    birthday: "05-14"           # 生日，MM-DD 格式
    medicines:
      morning:
        name: 药品名
        dosage: 用量（如：一粒、两片）
        enabled: true
      noon:
        name: 药品名
        dosage: 用量
        enabled: true
      evening:
        name: 药品名
        dosage: 用量
        enabled: true
```

### 天气城市

```yaml
weather:
  city: 上海    # 填写你所在城市
```

### 提醒时间

```yaml
schedule:
  medicine:
    reminders:
      - name: morning
        time: "08:00"
      - name: noon
        time: "11:30"
      - name: evening
        time: "17:30"
```

### 消息模板

```yaml
messages:
  # 可用变量：{name} 联系人名，{medicine} 药品名，{dosage} 剂量
  medicine_template: "亲爱的{name}，该吃药了～记得吃{medicine} {dosage}哦！"
  birthday_template: "亲爱的{name}，生日快乐！"
```


---

## 🎮 常用命令

```bash
# 启动服务
python cli.py start

# 停止服务
python cli.py stop

# 查看服务状态
python cli.py status

# 立即发送一条消息（测试用）
python cli.py send --contact 联系人名 --message "消息内容"

# 测试微信窗口连接
python cli.py test
```

## 📢 群发消息

通过 `cli.py send` 命令逐个发送，或结合脚本批量发给多个联系人：

```bash
# 方式一：逐条发送
python cli.py send --contact 张三 --message "今天聚餐，别忘了！"
python cli.py send --contact 李四 --message "今天聚餐，别忘了！"

# 方式二：编写批量脚本（batch_send.py）
contacts = ["张三", "李四", "王五"]
message = "今天聚餐，别忘了！"
for contact in contacts:
    os.system(f'python cli.py send --contact {contact} --message "{message}"')
```

也可以通过 AI 助手自然语言触发，例如：
> "帮我给张三、李四、王五同时发送：今天聚餐，别忘了"

## 🌤️ 天气功能说明

**自动天气播报（随吃药提醒）：**
- 早上 08:00 的提醒会**自动附加当日天气**，中午和晚上的提醒不附加
- 遇到雨雪天气自动附加"记得带伞！"等提示

**手动发送天气：**
- 支持查询今日天气或明日天气，发送给任意联系人
- 通过 AI 助手触发，例如：
  > "给李阳发送今天的天气信息"  
  > "给李阳发送明天上海的天气"

**天气来源：**
- [wttr.in](https://wttr.in) 免费 API，**无需注册，无需 Key**，联网即用

**示例输出：**
```
亲爱的爸爸，该吃药了～记得吃XX药 一粒哦！

今天上海天气：小雨，10~17°C，记得带伞！
```

---

## 🗂️ 项目结构

```
wechat_reminder_pyautogui/
├── cli.py                      # 命令行入口
├── service.py                  # 服务调度核心
├── requirements.txt            # 依赖列表
├── config/
│   ├── config.example.yaml     # 配置模板（安全，可提交）
│   ├── config.yaml             # 你的实际配置（已加入 .gitignore）
│   ├── default_config.yaml     # 系统默认值
│   └── config_loader.py        # 配置加载器
├── core/
│   ├── wechat_controller.py    # 微信窗口操作
│   ├── scheduler.py            # 定时任务调度
│   ├── message_generator.py    # 消息内容生成（含天气拼接）
│   ├── medication_manager.py   # 药品管理
│   └── weather.py              # 天气信息获取（wttr.in）
├── utils/
│   ├── logger.py               # 日志配置
│   └── error_handler.py        # 错误处理
├── control/                    # 运行时状态文件
├── assets/                     # 微信界面截图素材
├── logs/                       # 日志（.gitignore）
└── screenshots/                # 错误截图（.gitignore）
```

---

## 🔧 常见问题

**Q：找不到微信窗口？**  
A：确保微信 PC 客户端已登录，窗口未最小化到托盘。

**Q：消息发送到了错误的联系人？**  
A：检查 `config.yaml` 中的 `wechat_name` 是否与微信中的备注/昵称完全一致。

**Q：天气获取失败？**  
A：检查网络连接，或 wttr.in 临时不可用。服务会跳过天气，正常发送提醒。

**Q：定时任务没有触发？**  
A：检查系统时间是否准确；确认服务进程仍在运行；电脑休眠会导致错过提醒。

**Q：如何后台运行不显示窗口？**  
A：使用 Windows 任务计划程序设置开机自启，或使用 `pythonw cli.py start` 隐藏窗口。

---

## ⚠️ 注意事项

1. 微信 PC 客户端必须保持**登录并运行**状态
2. 服务运行期间避免手动操作微信窗口（可能干扰自动化）
3. 电脑**休眠/睡眠**会导致错过当次提醒
4. `config/config.yaml` 包含个人信息，已加入 `.gitignore`，**请勿手动提交**

---

## 📄 License

本项目仅供个人学习使用，请勿用于商业用途。

## 🤝 Contributing

欢迎提交 Issue 和 Pull Request！
