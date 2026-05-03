"""测试完整流程：解析 -> 检测 -> 导出"""
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.document_parser import DocumentParser
from utils.content_checker import ContentChecker
from utils.report_generator import ReportGenerator


def test_full_flow():
    """测试完整流程"""
    print("=" * 70)
    print("测试完整流程：解析 -> 检测 -> 导出")
    print("=" * 70)
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在：{test_file}")
        return
        
    parser = DocumentParser()
    checker = ContentChecker()
    generator = ReportGenerator()
    
    print("\n【第1步】解析文档...")
    content = parser.parse(test_file)
    
    print(f"   标题: {content['title']}")
    print(f"   摘要长度: {len(content['abstract'])} 字符")
    print(f"   关键词: {content['keywords']}")
    print(f"   研究内容长度: {len(content['research_content'])} 字符")
    print(f"   进度安排长度: {len(content['schedule'])} 字符")
    print(f"   参考文献数量: {len(content['references'])} 篇")
    print(f"   研究目标长度: {len(content['research_goal'])} 字符")
    print(f"   研究方法长度: {len(content['research_method'])} 字符")
    
    print("\n【第2步】检测内容问题...")
    
    analysis_results = [{
        "file_info": {
            "name": os.path.basename(test_file),
            "doc_type": "论文"
        },
        "content": content
    }]
    
    issues = []
    
    doc_type = "论文"
    missing_issues = checker.check_missing_sections(content, doc_type)
    
    print(f"\n   缺项检测结果:")
    if missing_issues:
        for issue in missing_issues:
            print(f"      ❌ {issue['type']}: {issue['description']} (风险等级: {issue['severity']})")
    else:
        print(f"      ✅ 没有发现缺项问题")
        
    issues.extend(missing_issues)
    
    print(f"\n   总问题数: {len(issues)}")
    
    print("\n【第3步】生成报告...")
    
    output_dir = os.path.join(os.path.dirname(__file__), 'test_output')
    os.makedirs(output_dir, exist_ok=True)
    
    txt_path = os.path.join(output_dir, 'test_report.txt')
    html_path = os.path.join(output_dir, 'test_report.html')
    
    print(f"   生成文本报告: {txt_path}")
    generator.generate_report(analysis_results, issues, txt_path)
    
    print(f"   生成HTML报告: {html_path}")
    generator.generate_html_report(analysis_results, issues, html_path)
    
    print("\n【第4步】验证报告文件...")
    
    if os.path.exists(txt_path):
        size = os.path.getsize(txt_path)
        print(f"   ✅ 文本报告已生成 ({size} 字节)")
        
        with open(txt_path, 'r', encoding='utf-8') as f:
            content_preview = f.read()[:500]
            print(f"\n   报告内容预览:\n{content_preview}\n{'...' if len(content_preview) >= 500 else ''}")
    else:
        print(f"   ❌ 文本报告未生成")
        
    if os.path.exists(html_path):
        size = os.path.getsize(html_path)
        print(f"\n   ✅ HTML报告已生成 ({size} 字节)")
    else:
        print(f"\n   ❌ HTML报告未生成")
        
    print("\n" + "=" * 70)
    print("测试完成!")
    print("=" * 70)
    
    return {
        "content": content,
        "issues": issues,
        "txt_report": txt_path,
        "html_report": html_path
    }


if __name__ == "__main__":
    test_full_flow()
