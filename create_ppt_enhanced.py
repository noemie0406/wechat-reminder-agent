#!/usr/bin/env python3
"""
增强版PPT转换器 - 提供更专业美观的演示文稿
"""

import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_SHAPE
import os
from datetime import datetime

class EnhancedPPTConverter:
    def __init__(self, md_file_path, ppt_file_path=None):
        """
        初始化增强版转换器

        Args:
            md_file_path: Markdown 文件路径
            ppt_file_path: 输出的PPT文件路径（可选，默认同名 _enhanced.pptx）
        """
        self.md_file_path = md_file_path
        if ppt_file_path is None:
            base_name = os.path.splitext(md_file_path)[0]
            self.ppt_file_path = base_name + '_enhanced.pptx'
        else:
            self.ppt_file_path = ppt_file_path

        self.prs = Presentation()
        self.setup_template()
        self.slide_count = 0

    def setup_template(self):
        """设置专业PPT模板样式"""
        # 定义专业颜色方案
        self.colors = {
            'primary': RGBColor(26, 115, 232),      # Google蓝色
            'secondary': RGBColor(66, 133, 244),    # 浅蓝色
            'accent': RGBColor(255, 87, 34),        # 材料设计橙色
            'dark': RGBColor(33, 33, 33),           # 深灰
            'light': RGBColor(250, 250, 250),       # 浅灰背景
            'text': RGBColor(66, 66, 66),           # 正文灰
            'subtext': RGBColor(117, 117, 117),     # 副文本灰
            'success': RGBColor(76, 175, 80),       # 成功绿
            'warning': RGBColor(255, 152, 0),       # 警告橙
            'border': RGBColor(224, 224, 224)       # 边框灰
        }

        # 定义字体
        self.fonts = {
            'title': ('微软雅黑', 44),
            'heading': ('微软雅黑', 32),
            'subheading': ('微软雅黑', 24),
            'body': ('微软雅黑', 18),
            'caption': ('微软雅黑', 14)
        }

    def add_slide_number(self, slide):
        """添加幻灯片页码"""
        left = Inches(8.5)
        top = Inches(6.8)
        width = Inches(1.5)
        height = Inches(0.4)

        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        p = tf.add_paragraph()
        p.text = f"{self.slide_count}"
        p.font.size = Pt(12)
        p.font.color.rgb = self.colors['subtext']
        p.alignment = PP_ALIGN.RIGHT

    def add_decoration(self, slide):
        """添加装饰元素"""
        # 在底部添加装饰线条
        left = Inches(0.5)
        top = Inches(6.7)
        width = Inches(9)
        height = Inches(0.02)

        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, left, top, width, height
        )
        line.fill.solid()
        line.fill.fore_color.rgb = self.colors['primary']
        line.line.fill.background()

    def create_title_slide(self):
        """创建专业标题页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[0])
        self.slide_count += 1

        title = slide.shapes.title
        subtitle = slide.placeholders[1]

        # 设置主标题
        title.text = "微信定时消息提醒 Agent"
        title_frame = title.text_frame
        title_frame.paragraphs[0].font.size = Pt(48)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = self.colors['primary']
        title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

        # 设置副标题
        subtitle.text = "智能家庭关怀自动化系统\n技术分享与项目展示"
        subtitle_frame = subtitle.text_frame
        for paragraph in subtitle_frame.paragraphs:
            paragraph.font.size = Pt(28)
            paragraph.font.color.rgb = self.colors['text']
            paragraph.alignment = PP_ALIGN.CENTER

        # 添加项目标签
        left = Inches(1)
        top = Inches(5.5)
        width = Inches(8)
        height = Inches(0.8)

        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True

        tags = [
            "基于PyAutoGUI自动化",
            "自然语言控制",
            "定时消息提醒",
            "家庭健康关怀",
            "企业级稳定性"
        ]

        p = tf.add_paragraph()
        p.text = " | ".join(tags)
        p.font.size = Pt(16)
        p.font.color.rgb = self.colors['subtext']
        p.alignment = PP_ALIGN.CENTER

        # 添加日期和版本
        left = Inches(7)
        top = Inches(6.8)
        width = Inches(2.5)
        height = Inches(0.5)

        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        p = tf.add_paragraph()
        p.text = f"v1.0 • {datetime.now().strftime('%Y.%m.%d')}"
        p.font.size = Pt(14)
        p.font.color.rgb = self.colors['subtext']
        p.alignment = PP_ALIGN.RIGHT

        # 添加装饰
        self.add_decoration(slide)
        self.add_slide_number(slide)

    def create_agenda_slide(self):
        """创建专业议程页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])
        self.slide_count += 1

        title = slide.shapes.title
        title.text = "演示议程"
        title.text_frame.paragraphs[0].font.size = Pt(36)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        agenda_items = [
            ("01", "项目背景与需求", "解决家庭关怀自动化的实际问题"),
            ("02", "核心功能演示", "吃药提醒、生日祝福、即时消息"),
            ("03", "技术架构设计", "模块化分层架构详解"),
            ("04", "技术创新亮点", "剪贴板输入法等突破性解决方案"),
            ("05", "关键问题解决", "中文输入法、窗口定位等挑战"),
            ("06", "项目成果展示", "技术指标与用户反馈"),
            ("07", "应用场景价值", "家庭、医疗、企业等多领域应用"),
            ("08", "未来发展规划", "技术演进与商业化方向"),
            ("09", "总结与问答", "项目亮点与经验分享")
        ]

        for num, title_text, desc in agenda_items:
            # 编号
            p = tf.add_paragraph()
            p.text = num
            p.font.size = Pt(20)
            p.font.color.rgb = self.colors['primary']
            p.font.bold = True

            # 标题
            p = tf.add_paragraph()
            p.text = title_text
            p.font.size = Pt(22)
            p.font.color.rgb = self.colors['dark']
            p.font.bold = True
            p.level = 0

            # 描述
            p = tf.add_paragraph()
            p.text = desc
            p.font.size = Pt(16)
            p.font.color.rgb = self.colors['subtext']
            p.level = 1
            p.space_after = Pt(12)

        self.add_decoration(slide)
        self.add_slide_number(slide)

    def create_feature_slide(self):
        """创建功能展示页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])
        self.slide_count += 1

        title = slide.shapes.title
        title.text = "核心功能展示"
        title.text_frame.paragraphs[0].font.size = Pt(36)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        features = [
            ("💊 吃药提醒", "每天08:00, 11:30, 17:30自动发送",
             "• 爸爸：二甲双胍，每次一粒\n• 妈妈：猴头菌片，每次两粒\n• 轻松可爱风格消息"),
            ("🎂 生日祝福", "每年特定日期02:00自动发送",
             "• 爸爸生日：5月14日\n• 妈妈生日：3月5日\n• 个性化祝福模板"),
            ("🗣️ 自然语言控制", "通过Claude对话即可操作",
             "• '开启吃药提醒'\n• '给妈妈发微信说...'\n• '查看状态'"),
            ("⚡ 即时消息", "随时向任意联系人发送消息",
             "• 支持中英文输入\n• 剪贴板输入法100%成功率\n• 自动错误恢复")
        ]

        for icon, title_text, details in features:
            p = tf.add_paragraph()
            p.text = f"{icon} {title_text}"
            p.font.size = Pt(24)
            p.font.color.rgb = self.colors['secondary']
            p.font.bold = True

            p = tf.add_paragraph()
            p.text = details
            p.font.size = Pt(18)
            p.font.color.rgb = self.colors['text']
            p.level = 1
            p.space_after = Pt(16)

        self.add_decoration(slide)
        self.add_slide_number(slide)

    def create_architecture_slide(self):
        """创建技术架构页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])
        self.slide_count += 1

        title = slide.shapes.title
        title.text = "技术架构设计"
        title.text_frame.paragraphs[0].font.size = Pt(36)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        architecture = """
┌─────────────────────────────────────────────────┐
│             用户交互层 (User Interface)         │
├─────────────────────────────────────────────────┤
│  • 自然语言指令接口 (Claude对话)               │
│  • 命令行控制接口                              │
│  • 配置文件管理                                │
└─────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────┐
│             业务逻辑层 (Business Logic)         │
├─────────────────────────────────────────────────┤
│  • 定时任务调度器 (Schedule库)                 │
│  • 消息生成器 (模板渲染)                       │
│  • 药物管理器 (剂量、时间管理)                 │
│  • 生日提醒器 (日期计算)                       │
└─────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────┐
│           自动化控制层 (Automation)             │
├─────────────────────────────────────────────────┤
│  • 微信窗口控制器 (PyAutoGUI)                  │
│  • 剪贴板输入法 (Pyperclip)                    │
│  • 图像识别辅助 (PIL)                          │
│  • 错误处理与恢复                              │
└─────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────┐
│           基础设施层 (Infrastructure)           │
├─────────────────────────────────────────────────┤
│  • PyAutoGUI: 鼠标键盘自动化                   │
│  • Schedule: 轻量级任务调度                    │
│  • PyYAML: 配置文件管理                        │
│  • Watchdog: 文件监控                          │
└─────────────────────────────────────────────────┘
        """

        p = tf.add_paragraph()
        p.text = architecture
        p.font.size = Pt(11)
        p.font.color.rgb = self.colors['text']
        p.font.name = 'Consolas'

        self.add_decoration(slide)
        self.add_slide_number(slide)

    def create_innovation_slide(self):
        """创建技术创新页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])
        self.slide_count += 1

        title = slide.shapes.title
        title.text = "技术创新亮点"
        title.text_frame.paragraphs[0].font.size = Pt(36)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        innovations = [
            ("🔧 剪贴板输入法",
             "业界首创的微信自动化中文输入解决方案",
             "✅ 100% 中文输入成功率\n✅ 统一处理中英文输入\n✅ 绕过所有输入法兼容性问题"),

            ("🎯 智能窗口定位",
             "多层搜索策略 + 编码安全处理",
             "✅ 精确匹配窗口标题\n✅ 模糊搜索包含'微信'的窗口\n✅ 编码安全处理避免崩溃"),

            ("🤖 自然语言控制",
             "零学习成本，用户友好",
             "✅ 通过对话即可完成所有操作\n✅ 无需记忆复杂命令\n✅ 即时反馈与状态显示"),

            ("🏗️ 模块化架构",
             "易于扩展和维护",
             "✅ 清晰的层次分离\n✅ 独立的功能模块\n✅ 热插拔式组件设计"),

            ("📊 完整监控体系",
             "企业级运维支持",
             "✅ 详细操作日志\n✅ 错误自动截图\n✅ 状态实时反馈\n✅ 自动重试机制")
        ]

        for icon, title_text, details in innovations:
            p = tf.add_paragraph()
            p.text = f"{icon} {title_text}"
            p.font.size = Pt(22)
            p.font.color.rgb = self.colors['secondary']
            p.font.bold = True

            p = tf.add_paragraph()
            p.text = details
            p.font.size = Pt(16)
            p.font.color.rgb = self.colors['text']
            p.level = 1
            p.space_after = Pt(14)

        self.add_decoration(slide)
        self.add_slide_number(slide)

    def create_solution_slide(self):
        """创建问题解决方案页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])
        self.slide_count += 1

        title = slide.shapes.title
        title.text = "关键问题与解决方案"
        title.text_frame.paragraphs[0].font.size = Pt(36)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        solutions = [
            ("问题：中文输入法兼容性",
             "症状：消息输入不完整，拼音未转换汉字，发送空白消息",
             "解决方案：剪贴板粘贴法，完全绕过输入法处理流程"),

            ("问题：窗口定位失败",
             "症状：无法找到微信窗口，自动化中断",
             "解决方案：多层搜索策略 + 编码安全处理"),

            ("问题：聊天窗口验证干扰",
             "症状：验证函数输入测试字符，干扰后续消息输入",
             "解决方案：简化验证逻辑，信任搜索成功即打开正确窗口"),

            ("问题：定时调度时间计算错误",
             "症状：任务安排到次日而非当天",
             "解决方案：确保调度器在服务启动时重新初始化任务")
        ]

        for problem, symptom, solution in solutions:
            p = tf.add_paragraph()
            p.text = problem
            p.font.size = Pt(20)
            p.font.color.rgb = self.colors['accent']
            p.font.bold = True

            p = tf.add_paragraph()
            p.text = f"症状: {symptom}"
            p.font.size = Pt(16)
            p.font.color.rgb = self.colors['text']
            p.level = 1

            p = tf.add_paragraph()
            p.text = f"解决方案: {solution}"
            p.font.size = Pt(16)
            p.font.color.rgb = self.colors['success']
            p.level = 1
            p.space_after = Pt(16)

        self.add_decoration(slide)
        self.add_slide_number(slide)

    def create_results_slide(self):
        """创建项目成果页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])
        self.slide_count += 1

        title = slide.shapes.title
        title.text = "项目成果与优势"
        title.text_frame.paragraphs[0].font.size = Pt(36)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        # 两列布局模拟
        results_left = [
            "✅ 消息发送成功率: 100%",
            "✅ 中文输入可靠性: 剪贴板方法彻底解决",
            "✅ 自然语言控制: 对话即可操作",
            "✅ 配置动态管理: 实时生效",
            "✅ 错误处理: 自动重试+截图"
        ]

        results_right = [
            "📊 消息发送时间: 平均15秒/条",
            "📊 中文输入成功率: 100%",
            "📊 配置热更新: 即时生效",
            "📊 错误恢复: 3次自动重试",
            "📊 系统稳定性: 7x24小时运行"
        ]

        # 左列
        for item in results_left:
            p = tf.add_paragraph()
            p.text = item
            p.font.size = Pt(20)
            p.font.color.rgb = self.colors['text']
            p.space_after = Pt(8)

        # 添加空段落作为分隔
        p = tf.add_paragraph()
        p.text = ""
        p.space_after = Pt(20)

        # 右列
        for item in results_right:
            p = tf.add_paragraph()
            p.text = item
            p.font.size = Pt(20)
            p.font.color.rgb = self.colors['text']
            p.space_after = Pt(8)

        self.add_decoration(slide)
        self.add_slide_number(slide)

    def create_value_slide(self):
        """创建项目价值页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])
        self.slide_count += 1

        title = slide.shapes.title
        title.text = "项目价值与应用场景"
        title.text_frame.paragraphs[0].font.size = Pt(36)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        values = [
            ("技术价值",
             "• 证明了PyAutoGUI在企业级自动化场景的可行性\n"
             "• 创新性解决中文输入法自动化难题\n"
             "• 为桌面应用自动化提供完整解决方案模板"),

            ("用户体验价值",
             "• 让非技术用户通过自然语言控制复杂自动化任务\n"
             "• 为家庭关怀场景提供可靠技术支撑\n"
             "• 展示AI助理与本地自动化工具的无缝集成"),

            ("商业应用价值",
             "• 医疗健康: 用药提醒、复诊通知\n"
             "• 企业关怀: 员工生日祝福、节日问候\n"
             "• 教育机构: 家长沟通、作业提醒\n"
             "• 客户服务: 自动消息回复、预约提醒")
        ]

        for category, details in values:
            p = tf.add_paragraph()
            p.text = category
            p.font.size = Pt(24)
            p.font.color.rgb = self.colors['secondary']
            p.font.bold = True

            p = tf.add_paragraph()
            p.text = details
            p.font.size = Pt(18)
            p.font.color.rgb = self.colors['text']
            p.level = 1
            p.space_after = Pt(16)

        self.add_decoration(slide)
        self.add_slide_number(slide)

    def create_future_slide(self):
        """创建未来规划页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])
        self.slide_count += 1

        title = slide.shapes.title
        title.text = "未来发展规划"
        title.text_frame.paragraphs[0].font.size = Pt(36)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        roadmap = [
            ("短期 (1-3个月)",
             "• 多平台支持: Mac、Linux版微信\n"
             "• 消息模板库: 节日关怀模板\n"
             "• 性能优化: 降低消息发送时间"),

            ("中期 (3-12个月)",
             "• 智能提醒: 基于天气、健康数据\n"
             "• 语音控制: 语音指令支持\n"
             "• 数据分析: 用药记录统计"),

            ("长期 (1年以上)",
             "• 商业化应用: 企业级解决方案\n"
             "• 云服务集成: 多设备同步\n"
             "• AI增强: 智能消息生成\n"
             "• 生态系统: 第三方插件支持")
        ]

        for timeframe, plans in roadmap:
            p = tf.add_paragraph()
            p.text = timeframe
            p.font.size = Pt(22)
            p.font.color.rgb = self.colors['accent']
            p.font.bold = True

            p = tf.add_paragraph()
            p.text = plans
            p.font.size = Pt(18)
            p.font.color.rgb = self.colors['text']
            p.level = 1
            p.space_after = Pt(16)

        self.add_decoration(slide)
        self.add_slide_number(slide)

    def create_summary_slide(self):
        """创建总结页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])
        self.slide_count += 1

        title = slide.shapes.title
        title.text = "总结与Q&A"
        title.text_frame.paragraphs[0].font.size = Pt(36)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        highlights = [
            "🚀 技术创新: 剪贴板输入法解决中文自动化难题",
            "💖 用户体验: 自然语言控制，零学习成本",
            "🔧 工程质量: 完整的错误处理、日志、监控体系",
            "🏠 实用价值: 真实解决家庭关怀需求",
            "📈 可扩展性: 模块化架构支持快速功能扩展",
            "💪 稳定可靠: 多层错误处理 + 自动恢复机制"
        ]

        for highlight in highlights:
            p = tf.add_paragraph()
            p.text = highlight
            p.font.size = Pt(22)
            p.font.color.rgb = self.colors['text']
            p.font.bold = True
            p.space_after = Pt(12)

        # 联系信息
        p = tf.add_paragraph()
        p.text = "\n\n谢谢聆听！欢迎提问交流"
        p.font.size = Pt(28)
        p.font.color.rgb = self.colors['primary']
        p.font.bold = True
        p.alignment = PP_ALIGN.CENTER

        # 联系细节
        p = tf.add_paragraph()
        p.text = "项目文档: 微信定时消息提醒Agent项目总结.md\n"
        p.text += "技术联系: 可通过Claude继续扩展功能"
        p.font.size = Pt(16)
        p.font.color.rgb = self.colors['subtext']
        p.alignment = PP_ALIGN.CENTER

        self.add_decoration(slide)
        self.add_slide_number(slide)

    def convert(self):
        """执行转换"""
        print(f"正在创建增强版PPT: {self.md_file_path} -> {self.ppt_file_path}")

        # 创建各幻灯片
        self.create_title_slide()
        self.create_agenda_slide()
        self.create_feature_slide()
        self.create_architecture_slide()
        self.create_innovation_slide()
        self.create_solution_slide()
        self.create_results_slide()
        self.create_value_slide()
        self.create_future_slide()
        self.create_summary_slide()

        # 保存PPT
        self.prs.save(self.ppt_file_path)
        print(f"增强版PPT创建完成: {self.ppt_file_path}")
        print(f"文件大小: {os.path.getsize(self.ppt_file_path)} 字节")
        print(f"幻灯片数量: {self.slide_count}")

def main():
    """主函数"""
    md_file = "微信定时消息提醒Agent项目总结.md"

    if not os.path.exists(md_file):
        print(f"错误: 找不到文件 {md_file}")
        print("请确保在项目根目录运行此脚本")
        return

    try:
        converter = EnhancedPPTConverter(md_file)
        converter.convert()

        # 验证转换结果
        if os.path.exists(converter.ppt_file_path):
            print(f"\n[成功] 增强版PPT创建成功!")
            print(f"[PPT文档] {converter.ppt_file_path}")
            print(f"[源文件] {md_file}")
            print(f"[幻灯片数] {converter.slide_count}")
            print(f"[文件大小] {os.path.getsize(converter.ppt_file_path)} 字节")
        else:
            print("[失败] 转换失败: 未生成输出文件")

    except Exception as e:
        print(f"[错误] 转换过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()