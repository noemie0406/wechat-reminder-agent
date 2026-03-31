#!/usr/bin/env python3
"""
Markdown 转 Word 文档转换器
将 微信定时消息提醒Agent项目总结.md 转换为 Word 文档
"""

import re
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import os

class MarkdownToDocxConverter:
    def __init__(self, md_file_path, docx_file_path=None):
        """
        初始化转换器

        Args:
            md_file_path: Markdown 文件路径
            docx_file_path: 输出的 Word 文件路径（可选，默认同名 .docx）
        """
        self.md_file_path = md_file_path
        if docx_file_path is None:
            self.docx_file_path = os.path.splitext(md_file_path)[0] + '.docx'
        else:
            self.docx_file_path = docx_file_path

        self.doc = Document()
        self.setup_styles()

    def setup_styles(self):
        """设置文档样式"""
        # 标题1样式
        style = self.doc.styles.add_style('Heading1Custom', WD_STYLE_TYPE.PARAGRAPH)
        style.font.name = '微软雅黑'
        style.font.size = Pt(20)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)

        # 标题2样式
        style = self.doc.styles.add_style('Heading2Custom', WD_STYLE_TYPE.PARAGRAPH)
        style.font.name = '微软雅黑'
        style.font.size = Pt(16)
        style.font.bold = True
        style.font.color.rgb = RGBColor(30, 30, 30)

        # 标题3样式
        style = self.doc.styles.add_style('Heading3Custom', WD_STYLE_TYPE.PARAGRAPH)
        style.font.name = '微软雅黑'
        style.font.size = Pt(14)
        style.font.bold = True
        style.font.color.rgb = RGBColor(60, 60, 60)

        # 代码样式
        style = self.doc.styles.add_style('CodeCustom', WD_STYLE_TYPE.PARAGRAPH)
        style.font.name = 'Consolas'
        style.font.size = Pt(10)
        style.font.color.rgb = RGBColor(0, 100, 0)

        # 正常段落样式
        style = self.doc.styles.add_style('NormalCustom', WD_STYLE_TYPE.PARAGRAPH)
        style.font.name = '微软雅黑'
        style.font.size = Pt(11)

    def parse_markdown(self):
        """解析 Markdown 文件"""
        with open(self.md_file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        current_code_block = []
        in_code_block = False
        code_language = None

        for line in lines:
            line = line.rstrip('\n')

            # 检查是否是代码块开始
            if line.startswith('```'):
                if not in_code_block:
                    # 代码块开始
                    in_code_block = True
                    code_language = line[3:].strip() or 'text'
                    current_code_block = []
                else:
                    # 代码块结束
                    in_code_block = False
                    self.add_code_block(current_code_block, code_language)
                    current_code_block = []
                continue

            # 如果在代码块中
            if in_code_block:
                current_code_block.append(line)
                continue

            # 处理空行
            if not line.strip():
                self.doc.add_paragraph()
                continue

            # 处理标题
            if line.startswith('# '):
                self.add_heading(line[2:], level=1)
            elif line.startswith('## '):
                self.add_heading(line[3:], level=2)
            elif line.startswith('### '):
                self.add_heading(line[4:], level=3)
            elif line.startswith('#### '):
                self.add_heading(line[5:], level=4)

            # 处理列表项
            elif line.startswith('- ') or line.startswith('* ') or re.match(r'^\d+\. ', line):
                self.add_list_item(line)

            # 处理表格行（简化处理）
            elif '|' in line and not line.startswith('|--'):
                self.add_table_row(line)

            # 处理普通段落
            else:
                self.add_paragraph(line)

    def add_heading(self, text, level=1):
        """添加标题"""
        # 移除可能的表情符号和特殊格式
        clean_text = re.sub(r':[a-z_]+:', '', text)
        clean_text = re.sub(r'[🔧📋🎯🏗️🔥🚧🏆📈🔮💡📁🚀📎🎯]', '', clean_text)

        if level == 1:
            paragraph = self.doc.add_heading(clean_text, level=0)
            paragraph.style = 'Heading1Custom'
        elif level == 2:
            paragraph = self.doc.add_heading(clean_text, level=1)
            paragraph.style = 'Heading2Custom'
        elif level == 3:
            paragraph = self.doc.add_heading(clean_text, level=2)
            paragraph.style = 'Heading3Custom'
        else:
            paragraph = self.doc.add_heading(clean_text, level=3)

    def add_paragraph(self, text):
        """添加段落"""
        # 处理粗体和斜体
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # 移除粗体标记
        text = re.sub(r'\*(.*?)\*', r'\1', text)      # 移除斜体标记
        text = re.sub(r'`(.*?)`', r'\1', text)        # 移除代码标记
        text = re.sub(r'!\[.*?\]\(.*?\)', '', text)   # 移除图片
        text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text) # 移除链接，保留文本

        paragraph = self.doc.add_paragraph(text)
        paragraph.style = 'NormalCustom'

    def add_list_item(self, text):
        """添加列表项"""
        # 移除列表标记
        clean_text = re.sub(r'^[-*]\s+', '', text)
        clean_text = re.sub(r'^\d+\.\s+', '', clean_text)

        paragraph = self.doc.add_paragraph(clean_text, style='NormalCustom')
        paragraph.paragraph_format.left_indent = Inches(0.25)

    def add_table_row(self, text):
        """添加表格行（简化实现）"""
        # 这是一个简化的表格处理，实际需要更复杂的逻辑
        # 这里只是将表格行作为普通段落添加
        cells = [cell.strip() for cell in text.split('|') if cell.strip()]
        if cells and not all(cell.startswith('-') for cell in cells):
            row_text = ' | '.join(cells)
            self.add_paragraph(row_text)

    def add_code_block(self, code_lines, language='text'):
        """添加代码块"""
        code_text = '\n'.join(code_lines)
        paragraph = self.doc.add_paragraph(code_text, style='CodeCustom')
        paragraph.paragraph_format.left_indent = Inches(0.5)

        # 添加一个空行
        self.doc.add_paragraph()

    def convert(self):
        """执行转换"""
        print(f"正在转换: {self.md_file_path} -> {self.docx_file_path}")
        self.parse_markdown()
        self.doc.save(self.docx_file_path)
        print(f"转换完成: {self.docx_file_path}")
        print(f"文件大小: {os.path.getsize(self.docx_file_path)} 字节")

def main():
    """主函数"""
    md_file = "微信定时消息提醒Agent项目总结.md"

    if not os.path.exists(md_file):
        print(f"错误: 找不到文件 {md_file}")
        print("请确保在项目根目录运行此脚本")
        return

    try:
        converter = MarkdownToDocxConverter(md_file)
        converter.convert()

        # 验证转换结果
        if os.path.exists(converter.docx_file_path):
            print(f"\n[成功] 转换成功!")
            print(f"[文档] Word文档: {converter.docx_file_path}")
            print(f"[源文件] Markdown源文件: {md_file}")
        else:
            print("[失败] 转换失败: 未生成输出文件")

    except Exception as e:
        print(f"[错误] 转换过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()