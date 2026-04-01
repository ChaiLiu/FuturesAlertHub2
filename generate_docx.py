# -*- coding: utf-8 -*-
"""
生成项目文档 Word 文件
"""
import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


def get_all_files(root_dir):
    """获取所有文件及其内容"""
    files_content = []

    for root, dirs, files in os.walk(root_dir):
        # 跳过 data 目录
        if 'data' in root.split(os.sep):
            continue

        for file in files:
            # 包含所有 .py 文件（除了生成脚本本身）
            if file == 'generate_docx.py':
                continue
            file_path = os.path.join(root, file)
            rel_path = os.path.relpath(file_path, root_dir)

            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                files_content.append((rel_path, content))
            except Exception as e:
                print(f"读取失败 {file_path}: {e}")

    return files_content


def create_docx(files_content, output_path):
    """创建 Word 文档"""
    doc = Document()

    # 设置标题
    title = doc.add_heading('期货智能提醒系统 FuturesAlertHub2', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 添加简介
    doc.add_paragraph('项目代码文件列表')
    doc.add_paragraph('')

    # 按文件顺序添加内容
    for i, (filename, content) in enumerate(files_content, 1):
        # 文件名标题
        heading = doc.add_heading(f'{i}. {filename}', level=1)

        # 代码内容
        code_para = doc.add_paragraph()
        code_para.add_run(content).font.name = 'Consolas'
        code_para.add_run('').font.size = Pt(9)

        doc.add_paragraph('')

    # 保存文档
    doc.save(output_path)
    print(f"文档已保存到: {output_path}")


def main():
    root_dir = r"D:\Code\MyPython\FuturesAlertHub2"
    output_path = r"C:\Users\刘茝\Desktop\期货监控智能提醒\FuturesAlertHub2代码.docx"

    print("开始收集文件...")
    files_content = get_all_files(root_dir)

    print(f"共找到 {len(files_content)} 个 Python 文件")

    print("正在生成 Word 文档...")
    create_docx(files_content, output_path)


if __name__ == "__main__":
    main()