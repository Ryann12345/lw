"""测试AI分析器功能"""
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.ai_analyzer import AIAnalyzer
from utils.document_parser import DocumentParser
from utils.content_checker import ContentChecker


def test_ai_analyzer_basic():
    """测试AI分析器基本功能"""
    print("=" * 70)
    print("测试AI分析器基本功能")
    print("=" * 70)
    
    analyzer = AIAnalyzer()
    
    print("\n【AI后端信息】")
    backend_info = analyzer.get_backend_info()
    print(f"   是否可用: {backend_info['available']}")
    print(f"   后端类型: {backend_info['backend']}")
    print(f"   模型: {backend_info['model']}")
    print(f"   描述: {backend_info['description']}")
    
    print("\n【测试本地规则分析】")
    
    test_cases = [
        {
            "type": "缺项",
            "description": "缺少必需部分：摘要",
            "severity": "高",
            "location": "论文 - 摘要"
        },
        {
            "type": "格式问题",
            "description": "摘要内容过短，可能不够完整",
            "severity": "中",
            "location": "论文 - 摘要"
        },
        {
            "type": "标题不一致",
            "description": "开题报告与论文的标题不一致",
            "severity": "高",
            "location": "开题报告和论文"
        },
        {
            "type": "内容重复",
            "description": "摘要与研究内容部分重复度过高（55%）",
            "severity": "低",
            "location": "论文 - 摘要和研究内容"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- 测试案例 {i}: {test_case['type']} ---")
        
        result = analyzer.analyze_issue(
            issue_type=test_case['type'],
            description=test_case['description'],
            severity=test_case['severity'],
            location=test_case['location'],
            doc_type="论文"
        )
        
        print(f"   来源: {result.get('source', 'unknown')}")
        
        explanation = result.get('explanation', '')
        if explanation:
            print(f"   解释长度: {len(explanation)} 字符")
            print(f"   解释预览: {explanation[:100]}...")
        else:
            print("   ❌ 解释为空")
            
        risk = result.get('risk', '')
        if risk:
            print(f"   风险说明长度: {len(risk)} 字符")
        else:
            print("   ❌ 风险说明为空")
            
        suggestion = result.get('suggestion', '')
        if suggestion:
            print(f"   建议长度: {len(suggestion)} 字符")
        else:
            print("   ❌ 建议为空")
            
    print("\n" + "=" * 70)
    print("AI分析器基本功能测试完成!")
    print("=" * 70)
    
    return True


def test_document_content_display():
    """测试文档内容解析和显示（验证bug修复）"""
    print("\n" + "=" * 70)
    print("测试文档内容解析和显示（验证bug修复）")
    print("=" * 70)
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在：{test_file}")
        return False
        
    parser = DocumentParser()
    
    print("\n【解析测试文件】")
    content = parser.parse(test_file)
    
    print(f"\n   标题: {content['title']}")
    print(f"   摘要长度: {len(content['abstract'])} 字符")
    print(f"   关键词数量: {len(content['keywords'])} 个")
    print(f"   研究内容长度: {len(content['research_content'])} 字符")
    print(f"   研究目标长度: {len(content['research_goal'])} 字符")
    print(f"   研究方法长度: {len(content['research_method'])} 字符")
    print(f"   进度安排长度: {len(content['schedule'])} 字符")
    print(f"   参考文献数量: {len(content['references'])} 篇")
    print(f"   全文长度: {len(content['full_text'])} 字符")
    print(f"   原始行数: {len(content['raw_lines'])} 行")
    
    print("\n【验证结构化内容完整性】")
    
    sections_to_check = [
        ("title", "标题"),
        ("abstract", "摘要"),
        ("keywords", "关键词"),
        ("research_content", "研究内容"),
        ("research_goal", "研究目标"),
        ("research_method", "研究方法"),
        ("schedule", "进度安排"),
        ("references", "参考文献")
    ]
    
    all_present = True
    for section_key, section_name in sections_to_check:
        section_content = content.get(section_key, "")
        
        if isinstance(section_content, str):
            if section_content.strip():
                print(f"   ✅ {section_name}: 存在 ({len(section_content)} 字符)")
            else:
                print(f"   ⚠️ {section_name}: 为空")
        elif isinstance(section_content, list):
            if len(section_content) > 0:
                print(f"   ✅ {section_name}: 存在 ({len(section_content)} 项)")
            else:
                print(f"   ⚠️ {section_name}: 为空列表")
                
    print("\n【验证完整文本备份】")
    if content.get('full_text') and content.get('full_text').strip():
        print(f"   ✅ 全文备份存在 ({len(content['full_text'])} 字符)")
    else:
        print(f"   ⚠️ 全文备份为空")
        
    if content.get('raw_lines') and len(content.get('raw_lines', [])) > 0:
        print(f"   ✅ 原始行备份存在 ({len(content['raw_lines'])} 行)")
    else:
        print(f"   ⚠️ 原始行备份为空")
        
    print("\n【模拟文档内容显示逻辑】")
    
    has_structured_content = any([
        content.get("title"),
        content.get("abstract"),
        content.get("keywords"),
        content.get("research_goal"),
        content.get("research_content"),
        content.get("research_method"),
        content.get("schedule"),
        content.get("references")
    ])
    
    if has_structured_content:
        print("   ✅ 有结构化内容，将显示结构化内容")
    else:
        print("   ⚠️ 无结构化内容，将显示原始文本")
        
    print("\n" + "=" * 70)
    print("文档内容解析测试完成!")
    print("=" * 70)
    
    return True


def test_full_analysis():
    """测试完整分析流程"""
    print("\n" + "=" * 70)
    print("测试完整分析流程（解析 -> 检测 -> AI分析）")
    print("=" * 70)
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在：{test_file}")
        return False
        
    parser = DocumentParser()
    checker = ContentChecker()
    analyzer = AIAnalyzer()
    
    print("\n【第1步】解析文档...")
    content = parser.parse(test_file)
    print(f"   ✅ 解析完成，标题: {content['title']}")
    
    print("\n【第2步】检测问题...")
    issues = checker.check_missing_sections(content, "论文")
    print(f"   检测到 {len(issues)} 个问题")
    
    for i, issue in enumerate(issues, 1):
        print(f"\n   --- 问题 {i} ---")
        print(f"      类型: {issue['type']}")
        print(f"      严重程度: {issue['severity']}")
        print(f"      描述: {issue['description']}")
        
    print("\n【第3步】AI分析问题...")
    if issues:
        for i, issue in enumerate(issues, 1):
            print(f"\n   --- AI分析问题 {i} ---")
            result = analyzer.analyze_issue(
                issue_type=issue['type'],
                description=issue['description'],
                severity=issue['severity'],
                location=issue.get('location', ''),
                doc_type="论文"
            )
            print(f"      来源: {result.get('source')}")
            print(f"      解释长度: {len(result.get('explanation', ''))} 字符")
            print(f"      风险长度: {len(result.get('risk', ''))} 字符")
            print(f"      建议长度: {len(result.get('suggestion', ''))} 字符")
    else:
        print("   无问题需要分析")
        
    print("\n" + "=" * 70)
    print("完整分析流程测试完成!")
    print("=" * 70)
    
    return True


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 70)
    print("开始运行所有自测验证")
    print("=" * 70)
    
    test_results = []
    
    try:
        result = test_ai_analyzer_basic()
        test_results.append(("AI分析器基本功能", result))
    except Exception as e:
        print(f"❌ AI分析器测试出错: {e}")
        test_results.append(("AI分析器基本功能", False))
        
    try:
        result = test_document_content_display()
        test_results.append(("文档内容解析", result))
    except Exception as e:
        print(f"❌ 文档内容解析测试出错: {e}")
        test_results.append(("文档内容解析", False))
        
    try:
        result = test_full_analysis()
        test_results.append(("完整分析流程", result))
    except Exception as e:
        print(f"❌ 完整分析流程测试出错: {e}")
        test_results.append(("完整分析流程", False))
        
    print("\n" + "=" * 70)
    print("测试结果汇总")
    print("=" * 70)
    
    all_passed = True
    for test_name, passed in test_results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"   {test_name}: {status}")
        if not passed:
            all_passed = False
            
    print("\n" + "=" * 70)
    if all_passed:
        print("🎉 所有测试通过！")
    else:
        print("⚠️ 部分测试失败，请检查上述错误信息")
    print("=" * 70)
    
    return all_passed


if __name__ == "__main__":
    run_all_tests()
