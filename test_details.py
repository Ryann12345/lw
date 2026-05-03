"""详细测试解析结果"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.document_parser import DocumentParser


def test_details():
    """详细测试解析结果"""
    parser = DocumentParser()
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"测试文件不存在：{test_file}")
        return
        
    content = parser.parse(test_file)
    
    print("=" * 70)
    print("详细解析结果")
    print("=" * 70)
    
    sections = [
        ("title", "标题"),
        ("abstract", "摘要"),
        ("keywords", "关键词"),
        ("research_content", "研究内容"),
        ("research_goal", "研究目标"),
        ("research_method", "研究方法"),
        ("schedule", "进度安排"),
        ("references", "参考文献"),
    ]
    
    for key, name in sections:
        value = content.get(key, "")
        print(f"\n【{name}】")
        if value:
            if isinstance(value, list):
                print(f"   数量: {len(value)} 项")
                for i, item in enumerate(value, 1):
                    print(f"   {i}. {item}")
            else:
                print(f"   长度: {len(value)} 字符")
                lines = value.split('\n')
                for i, line in enumerate(lines[:10], 1):
                    print(f"   {i:2d}. {line}")
                if len(lines) > 10:
                    print(f"   ... 还有 {len(lines) - 10} 行")
        else:
            print("   [空]")
            
    print("\n" + "=" * 70)
    print("原始行数分析:")
    print("=" * 70)
    
    raw_lines = content.get("raw_lines", [])
    print(f"总行数: {len(raw_lines)}")
    
    print("\n前15行:")
    for i, line in enumerate(raw_lines[:15], 1):
        print(f"   {i:2d}. {line[:80]}{'...' if len(line) > 80 else ''}")
        
    print("\n\n章节边界检测:")
    lines = raw_lines
    for i, line in enumerate(lines):
        for section_key, definition in parser.section_definitions.items():
            if parser._is_section_header(line, section_key, definition):
                print(f"   行 {i:3d}: [{section_key}] {line[:50]}")
                break


if __name__ == "__main__":
    test_details()
