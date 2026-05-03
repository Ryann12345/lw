"""调试脚本 - 详细分析当前问题"""
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.document_parser import DocumentParser
from utils.content_checker import ContentChecker


def debug_document_parsing():
    """调试文档解析"""
    print("=" * 80)
    print("调试文档解析")
    print("=" * 80)
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在：{test_file}")
        return None
        
    print(f"\n测试文件: {test_file}")
    
    parser = DocumentParser()
    content = parser.parse(test_file)
    
    print("\n【1. 解析结果概览】")
    print(f"   标题: {content.get('title', '空')}")
    print(f"   摘要长度: {len(content.get('abstract', ''))} 字符")
    print(f"   关键词: {content.get('keywords', [])}")
    print(f"   研究内容长度: {len(content.get('research_content', ''))} 字符")
    print(f"   进度安排长度: {len(content.get('schedule', ''))} 字符")
    print(f"   参考文献数量: {len(content.get('references', []))} 篇")
    print(f"   研究目标长度: {len(content.get('research_goal', ''))} 字符")
    print(f"   研究方法长度: {len(content.get('research_method', ''))} 字符")
    
    print("\n【2. 研究内容原始格式】")
    research_content = content.get('research_content', '')
    print(f"   内容:\n{research_content}")
    has_newline = '\n' in research_content
    has_numbering = bool(re.search(r'^\d+\.', research_content, re.MULTILINE))
    print(f"\n   是否包含换行: {has_newline}")
    print(f"   是否包含编号: {has_numbering}")
    
    print("\n【3. 进度安排原始格式】")
    schedule = content.get('schedule', '')
    print(f"   内容:\n{schedule}")
    has_newline_schedule = '\n' in schedule
    print(f"\n   是否包含换行: {has_newline_schedule}")
    
    print("\n【4. 参考文献详情】")
    references = content.get('references', [])
    print(f"   数量: {len(references)}")
    for i, ref in enumerate(references, 1):
        print(f"\n   参考文献 [{i}]:")
        print(f"   内容: {ref}")
        print(f"   长度: {len(ref)} 字符")
        
    print("\n【5. 原始行数据（最后10行）】")
    raw_lines = content.get('raw_lines', [])
    if raw_lines:
        for i, line in enumerate(raw_lines[-10:], len(raw_lines)-9):
            print(f"   行 {i}: '{line}'")
            
    print("\n【6. 章节边界】")
    print("   重新分析章节边界...")
    
    lines = content.get('raw_lines', [])
    boundaries = parser._find_section_boundaries(lines)
    
    print(f"\n   识别到的章节: {list(boundaries.keys())}")
    for section, bounds in boundaries.items():
        print(f"   - {section}: 行 {bounds['start']} 到 {bounds['end']}")
        
    if 'references' in boundaries:
        ref_start = boundaries['references']['start']
        ref_end = boundaries['references']['end']
        print(f"\n   参考文献区域内容（行 {ref_start} 到 {ref_end}）:")
        for i in range(ref_start, min(ref_end + 1, len(lines))):
            print(f"   行 {i}: '{lines[i]}'")
    
    return content


import re


def debug_content_checking(content):
    """调试内容检测"""
    print("\n" + "=" * 80)
    print("调试内容检测")
    print("=" * 80)
    
    checker = ContentChecker()
    
    print("\n【检测论文类型文档】")
    issues = checker.check_missing_sections(content, "论文")
    
    print(f"\n   检测到的问题数量: {len(issues)}")
    
    for i, issue in enumerate(issues, 1):
        print(f"\n   --- 问题 {i} ---")
        print(f"   类型: {issue.get('type')}")
        print(f"   严重程度: {issue.get('severity')}")
        print(f"   描述: {issue.get('description')}")
        print(f"   位置: {issue.get('location')}")
        
    print("\n【详细检查各必需章节】")
    required = ["title", "abstract", "keywords", "research_content", "references"]
    
    for section in required:
        section_content = content.get(section, "")
        section_name = checker.section_names.get(section, section)
        
        if isinstance(section_content, str):
            is_empty = not section_content.strip()
            print(f"   {section_name} ({section}): 空={is_empty}, 长度={len(section_content)}")
        elif isinstance(section_content, list):
            is_empty = len(section_content) == 0
            print(f"   {section_name} ({section}): 空={is_empty}, 数量={len(section_content)}")
            
    print("\n【特别检查参考文献】")
    references = content.get('references', [])
    print(f"   参考文献列表: {references}")
    print(f"   数量: {len(references)}")
    print(f"   是否为空列表: {len(references) == 0}")
    
    if len(references) == 0:
        print("\n   ❌ 参考文献列表为空！需要检查解析逻辑。")
    else:
        print("\n   ✅ 参考文献列表有内容。")
        
    return issues


def analyze_parsing_issues():
    """分析解析过程中的问题"""
    print("\n" + "=" * 80)
    print("分析解析过程中的问题")
    print("=" * 80)
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在：{test_file}")
        return
        
    with open(test_file, 'r', encoding='utf-8') as f:
        text = f.read()
        
    lines = text.split('\n')
    lines = [line.strip() for line in lines if line.strip()]
    
    print(f"\n【文件内容预览（全部行）】")
    for i, line in enumerate(lines):
        print(f"   行 {i}: '{line}'")
        
    parser = DocumentParser()
    
    print("\n【检查参考文献标题匹配】")
    ref_section = parser.section_definitions.get('references', {})
    ref_patterns = ref_section.get('patterns', [])
    
    print(f"\n   参考文献标题模式:")
    for i, pattern in enumerate(ref_patterns):
        print(f"   模式 {i}: {pattern}")
        
    print(f"\n   检查每行是否匹配参考文献标题:")
    for i, line in enumerate(lines):
        for pattern in ref_patterns:
            try:
                if re.match(pattern, line, re.IGNORECASE):
                    print(f"   ✅ 行 {i}: '{line}' 匹配模式 '{pattern}'")
            except Exception as e:
                print(f"   ⚠️ 行 {i}: 匹配模式时出错 - {e}")


if __name__ == "__main__":
    content = debug_document_parsing()
    if content:
        debug_content_checking(content)
    analyze_parsing_issues()
