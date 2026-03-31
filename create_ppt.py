#!/usr/bin/env python3
"""
将Markdown项目总结转换为美观的PPT演示文稿
用于面试展示和技术分享
"""

import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
import os
from datetime import datetime

class MarkdownToPPTConverter:
    def __init__(self, md_file_path, ppt_file_path=None):
        """
        初始化转换器

        Args:
            md_file_path: Markdown 文件路径
            ppt_file_path: 输出的PPT文件路径（可选，默认同名 .pptx）
        """
        self.md_file_path = md_file_path
        if ppt_file_path is None:
            self.ppt_file_path = os.path.splitext(md_file_path)[0] + '.pptx'
        else:
            self.ppt_file_path = ppt_file_path

        self.prs = Presentation()
        self.setup_template()
        self.slides_content = []

    def setup_template(self):
        """设置PPT模板样式"""
        # 使用空白布局
        blank_slide_layout = self.prs.slide_layouts[6]  # 空白布局

        # 定义颜色方案
        self.colors = {
            'primary': RGBColor(0, 102, 204),      # 深蓝色
            'secondary': RGBColor(51, 153, 255),    # 亮蓝色
            'accent': RGBColor(255, 102, 0),        # 橙色
            'dark': RGBColor(34, 34, 34),           # 深灰色
            'light': RGBColor(245, 245, 245),       # 浅灰色
            'success': RGBColor(76, 175, 80),       # 绿色
            'text': RGBColor(51, 51, 51),           # 正文深灰
            'subtext': RGBColor(119, 119, 119)      # 副文本浅灰
        }

        # 定义字体
        self.fonts = {
            'title': '微软雅黑',
            'heading': '微软雅黑',
            'body': '微软雅黑'
        }

    def parse_markdown(self):
        """解析Markdown文件，提取内容结构"""
        with open(self.md_file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        sections = []
        current_section = {'title': '', 'level': 0, 'content': []}
        current_code_block = []
        in_code_block = False

        for line in lines:
            line = line.rstrip('\n')

            # 处理代码块
            if line.startswith('```'):
                if not in_code_block:
                    in_code_block = True
                else:
                    in_code_block = False
                    if current_code_block:
                        current_section['content'].append(('code', '\n'.join(current_code_block)))
                        current_code_block = []
                continue

            if in_code_block:
                current_code_block.append(line)
                continue

            # 处理标题
            if line.startswith('# '):
                if current_section['title']:
                    sections.append(current_section.copy())
                current_section = {'title': line[2:], 'level': 1, 'content': []}
            elif line.startswith('## '):
                if current_section['title']:
                    sections.append(current_section.copy())
                current_section = {'title': line[3:], 'level': 2, 'content': []}
            elif line.startswith('### '):
                if current_section['title']:
                    sections.append(current_section.copy())
                current_section = {'title': line[4:], 'level': 3, 'content': []}
            elif line.startswith('#### '):
                if current_section['title']:
                    sections.append(current_section.copy())
                current_section = {'title': line[5:], 'level': 4, 'content': []}

            # 处理列表项
            elif line.startswith('- ') or line.startswith('* ') or re.match(r'^\d+\. ', line):
                current_section['content'].append(('list', line))

            # 处理表格行
            elif '|' in line and not line.startswith('|--'):
                current_section['content'].append(('table', line))

            # 处理普通段落（非空行）
            elif line.strip() and not line.startswith('---'):
                current_section['content'].append(('paragraph', line))

        # 添加最后一个section
        if current_section['title']:
            sections.append(current_section)

        self.sections = sections
        return sections

    def create_title_slide(self):
        """创建标题页"""
        slide_layout = self.prs.slide_layouts[0]  # 标题幻灯片布局
        slide = self.prs.slides.add_slide(slide_layout)

        title = slide.shapes.title
        subtitle = slide.placeholders[1]

        # 设置标题
        title.text = "微信定时消息提醒 Agent"
        title_frame = title.text_frame
        title_frame.paragraphs[0].font.size = Pt(44)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = self.colors['primary']
        title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

        # 设置副标题
        subtitle.text = "基于PyAutoGUI的智能家庭关怀自动化系统\n项目总结与展示"
        subtitle_frame = subtitle.text_frame
        subtitle_frame.paragraphs[0].font.size = Pt(24)
        subtitle_frame.paragraphs[0].font.color.rgb = self.colors['text']
        subtitle_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

        # 添加日期
        left = Inches(6.5)
        top = Inches(6.5)
        width = Inches(3)
        height = Inches(0.5)
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        p = tf.add_paragraph()
        p.text = datetime.now().strftime("%Y年%m月%d日")
        p.font.size = Pt(14)
        p.font.color.rgb = self.colors['subtext']
        p.alignment = PP_ALIGN.RIGHT

    def create_agenda_slide(self):
        """创建议程/目录页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])  # 标题和内容布局

        # 设置标题
        title = slide.shapes.title
        title.text = "议程"
        title.text_frame.paragraphs[0].font.size = Pt(32)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        # 创建议程内容
        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        agenda_items = [
            "项目概述与背景",
            "核心功能演示",
            "技术架构设计",
            "技术创新亮点",
            "关键问题与解决方案",
            "项目成果与优势",
            "应用场景与价值",
            "未来发展规划",
            "总结与Q&A"
        ]

        for i, item in enumerate(agenda_items):
            p = tf.add_paragraph()
            p.text = f"{i+1}. {item}"
            p.font.size = Pt(20)
            p.font.color.rgb = self.colors['text']
            p.level = 0
            p.space_after = Pt(8)

    def create_section_slide(self, title_text, content_items):
        """创建内容页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])

        # 设置标题
        title = slide.shapes.title
        title.text = title_text
        title.text_frame.paragraphs[0].font.size = Pt(32)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        # 添加内容
        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        for item_type, item_content in content_items:
            if item_type == 'list':
                # 处理列表项
                p = tf.add_paragraph()
                # 移除列表标记
                clean_text = re.sub(r'^[-*]\s+', '• ', item_content)
                clean_text = re.sub(r'^\d+\.\s+', '', clean_text)
                p.text = clean_text
                p.font.size = Pt(18)
                p.font.color.rgb = self.colors['text']
                p.level = 0
            elif item_type == 'paragraph':
                # 处理段落
                p = tf.add_paragraph()
                # 简化格式
                text = re.sub(r'\*\*(.*?)\*\*', r'\1', item_content)
                text = re.sub(r'\*(.*?)\*', r'\1', text)
                text = re.sub(r'`(.*?)`', r'\1', text)
                p.text = text
                p.font.size = Pt(18)
                p.font.color.rgb = self.colors['text']
                p.level = 0

    def create_architecture_slide(self):
        """创建技术架构图页（简化版）"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])

        title = slide.shapes.title
        title.text = "技术架构设计"
        title.text_frame.paragraphs[0].font.size = Pt(32)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        # 添加架构描述
        architecture_text = """模块化分层架构：

┌─────────────────────────────────┐
│        用户交互层              │
│  • 自然语言指令接口           │
│  • Claude对话控制             │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│        业务逻辑层              │
│  • 定时任务调度器             │
│  • 消息生成器                 │
│  • 配置管理器                 │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│        自动化控制层            │
│  • 微信窗口控制器             │
│  • 剪贴板输入法               │
│  • 图像识别辅助               │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│        基础设施层              │
│  • PyAutoGUI自动化库          │
│  • Schedule定时库             │
│  • PyYAML配置库               │
└─────────────────────────────────┘"""

        p = tf.add_paragraph()
        p.text = architecture_text
        p.font.size = Pt(14)
        p.font.color.rgb = self.colors['text']
        p.font.name = 'Consolas'

    def create_innovation_slide(self):
        """创建技术创新亮点页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])

        title = slide.shapes.title
        title.text = "核心技术创新"
        title.text_frame.paragraphs[0].font.size = Pt(32)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        innovations = [
            ("剪贴板输入法", "业界首创的微信自动化中文输入解决方案，100%成功率"),
            ("智能窗口定位", "多层搜索策略 + 编码安全处理，可靠定位微信窗口"),
            ("自然语言控制", "零学习成本，用户友好，通过对话即可完成所有操作"),
            ("模块化架构", "易于扩展新提醒类型，维护成本低"),
            ("完整监控体系", "详细日志 + 错误截图 + 状态反馈，运维友好")
        ]

        for name, desc in innovations:
            p = tf.add_paragraph()
            p.text = f"• {name}"
            p.font.size = Pt(20)
            p.font.color.rgb = self.colors['secondary']
            p.font.bold = True

            p = tf.add_paragraph()
            p.text = f"  {desc}"
            p.font.size = Pt(16)
            p.font.color.rgb = self.colors['text']
            p.level = 1
            p.space_after = Pt(12)

    def create_results_slide(self):
        """创建项目成果页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])

        title = slide.shapes.title
        title.text = "项目成果与优势"
        title.text_frame.paragraphs[0].font.size = Pt(32)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        results = [
            ("✅ 消息发送成功率", "100% 发送给爸爸、妈妈、测试联系人"),
            ("✅ 中文输入可靠性", "剪贴板方法彻底解决输入法问题"),
            ("✅ 自然语言控制", "通过对话即可完成所有操作"),
            ("✅ 配置动态管理", "实时启用/禁用提醒，无需重启"),
            ("✅ 错误处理", "自动重试、错误截图、详细日志"),
            ("📊 技术指标", "消息发送时间：平均15秒/条"),
            ("📊 技术指标", "中文输入成功率：100%"),
            ("📊 技术指标", "配置热更新：即时生效，无需重启")
        ]

        for label, value in results:
            p = tf.add_paragraph()
            p.text = f"{label}: {value}"
            p.font.size = Pt(18)
            p.font.color.rgb = self.colors['text']
            p.space_after = Pt(6)

    def create_future_slide(self):
        """创建未来规划页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])

        title = slide.shapes.title
        title.text = "未来发展规划"
        title.text_frame.paragraphs[0].font.size = Pt(32)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        future_plans = [
            "多平台支持：扩展至 Mac、Linux 版微信",
            "消息模板库：支持更多节日、关怀消息模板",
            "智能提醒：根据天气、健康数据动态调整提醒内容",
            "语音控制：增加语音指令支持",
            "数据分析：用药记录统计、提醒效果分析",
            "商业化应用：企业关怀、医疗提醒等场景"
        ]

        for plan in future_plans:
            p = tf.add_paragraph()
            p.text = f"• {plan}"
            p.font.size = Pt(18)
            p.font.color.rgb = self.colors['text']
            p.space_after = Pt(8)

    def create_summary_slide(self):
        """创建总结页"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])

        title = slide.shapes.title
        title.text = "总结与Q&A"
        title.text_frame.paragraphs[0].font.size = Pt(32)
        title.text_frame.paragraphs[0].font.color.rgb = self.colors['primary']

        content = slide.shapes.placeholders[1]
        tf = content.text_frame
        tf.clear()

        summary_points = [
            "技术创新：剪贴板输入法解决中文自动化难题",
            "用户体验：自然语言控制，零学习成本",
            "工程质量：完整的错误处理、日志、监控体系",
            "实用价值：真实解决家庭关怀需求",
            "可扩展性：模块化架构支持快速功能扩展"
        ]

        for point in summary_points:
            p = tf.add_paragraph()
            p.text = f"• {point}"
            p.font.size = Pt(20)
            p.font.color.rgb = self.colors['text']
            p.font.bold = True
            p.space_after = Pt(12)

        # 添加联系信息
        p = tf.add_paragraph()
        p.text = "\n\n感谢聆听！"
        p.font.size = Pt(24)
        p.font.color.rgb = self.colors['accent']
        p.font.bold = True
        p.alignment = PP_ALIGN.CENTER

    def convert(self):
        """执行转换"""
        print(f"正在转换: {self.md_file_path} -> {self.ppt_file_path}")

        # 解析Markdown
        self.parse_markdown()

        # 创建各幻灯片
        self.create_title_slide()
        self.create_agenda_slide()

        # 根据解析的内容创建对应幻灯片
        section_mapping = {
            '项目概述': self.create_section_slide,
            '技术架构': self.create_architecture_slide,
            '核心技术创新': self.create_innovation_slide,
            '关键问题及解决方案': lambda title, content: self.create_section_slide("关键问题与解决方案", content),
            '项目成果与优势': self.create_results_slide,
            '项目价值': lambda title, content: self.create_section_slide("项目价值与应用场景", content),
            '未来扩展方向': self.create_future_slide,
            '项目亮点总结': self.create_summary_slide
        }

        for section in self.sections:
            title = section['title']
            content = section['content']

            if title in section_mapping:
                section_mapping[title](title, content)
            elif title == '微信定时消息提醒 Agent 项目总结':
                # 跳过主标题，已处理
                continue
            else:
                # 其他小节
                self.create_section_slide(title, content)

        # 保存PPT
        self.prs.save(self.ppt_file_path)
        print(f"转换完成: {self.ppt_file_path}")
        print(f"文件大小: {os.path.getsize(self.ppt_file_path)} 字节")
        print(f"幻灯片数量: {len(self.prs.slides)}")

def main():
    """主函数"""
    md_file = "微信定时消息提醒Agent项目总结.md"

    if not os.path.exists(md_file):
        print(f"错误: 找不到文件 {md_file}")
        print("请确保在项目根目录运行此脚本")
        return

    try:
        converter = MarkdownToPPTConverter(md_file)
        converter.convert()

        # 验证转换结果
        if os.path.exists(converter.ppt_file_path):
            print(f"\n[成功] 转换成功!")
            print(f"[PPT文档] {converter.ppt_file_path}")
            print(f"[源文件] {md_file}")
            print(f"[幻灯片数] {len(converter.prs.slides)}")
        else:
            print("[失败] 转换失败: 未生成输出文件")

    except Exception as e:
        print(f"[错误] 转换过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()