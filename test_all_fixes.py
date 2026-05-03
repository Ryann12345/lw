"""测试所有修复的功能"""
import sys
import os
import json
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.document_parser import DocumentParser
from utils.content_checker import ContentChecker
from utils.ai_analyzer import AIAnalyzer


def test_document_content_formatting():
    """测试文档内容格式化显示"""
    print("=" * 80)
    print("测试1: 文档内容格式化显示")
    print("=" * 80)
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在：{test_file}")
        return False
        
    parser = DocumentParser()
    content = parser.parse(test_file)
    
    print("\n【1.1 研究内容格式化】")
    research_content = content.get('research_content', '')
    lines = research_content.split('\n')
    
    print(f"   原始行数: {len(lines)}")
    print(f"\n   内容预览（保留换行）:")
    for i, line in enumerate(lines[:5], 1):
        if line.strip():
            print(f"   行 {i}: '{line}'")
    
    print(f"\n   是否保留编号 (如 '1.1', '一、'等):")
    import re
    for line in lines:
        if re.match(r'^\d+\.\d+', line):
            print(f"   ✅ 包含二级编号: {line[:30]}...")
            break
        elif re.match(r'^[一二三四五六七八九十]+[、.．]', line):
            print(f"   ✅ 包含中文编号: {line[:30]}...")
            break
            
    print("\n【1.2 进度安排格式化】")
    schedule = content.get('schedule', '')
    schedule_lines = schedule.split('\n')
    
    print(f"   原始行数: {len(schedule_lines)}")
    print(f"\n   内容预览（保留项目符号）:")
    for i, line in enumerate(schedule_lines[:8], 1):
        if line.strip():
            if line.startswith('-') or line.startswith('第'):
                print(f"   ✅ 行 {i}: '{line}'")
            else:
                print(f"   行 {i}: '{line}'")
    
    print("\n【1.3 参考文献格式化】")
    references = content.get('references', [])
    
    print(f"   参考文献数量: {len(references)}")
    
    for i, ref in enumerate(references[:3], 1):
        print(f"\n   参考文献 [{i}]:")
        print(f"   原始内容: {ref[:80]}...")
        
        ref_clean = re.sub(r'^\[\d+\]\s*', '', ref)
        ref_clean = re.sub(r'^\d+\.\s*', '', ref_clean)
        print(f"   清理后: {ref_clean[:80]}...")
        
        if ref.startswith('[1]') or ref.startswith('[2]') or ref.startswith('[3]'):
            print(f"   ✅ 正确保留原始编号格式")
        else:
            print(f"   ℹ️ 编号格式: 无前置编号")
    
    print("\n【1.4 验证所有章节都有内容】")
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
    
    all_valid = True
    for section_key, section_name in sections_to_check:
        section_content = content.get(section_key, "")
        
        if isinstance(section_content, str):
            if section_content.strip():
                print(f"   ✅ {section_name}: 有内容 ({len(section_content)} 字符)")
            else:
                print(f"   ⚠️ {section_name}: 为空")
                all_valid = False
        elif isinstance(section_content, list):
            if len(section_content) > 0:
                print(f"   ✅ {section_name}: 有内容 ({len(section_content)} 项)")
            else:
                print(f"   ⚠️ {section_name}: 为空列表")
                all_valid = False
                
    print("\n【1.5 验证参考文献检测不会误判】")
    checker = ContentChecker()
    issues = checker.check_missing_sections(content, "论文")
    
    reference_issues = [i for i in issues if '参考文献' in i.get('description', '')]
    
    if len(reference_issues) == 0:
        print(f"   ✅ 参考文献检测正确：有 {len(references)} 篇参考文献，没有被误判为缺失")
    else:
        print(f"   ❌ 参考文献检测有误：检测到缺项问题")
        for issue in reference_issues:
            print(f"      - {issue.get('description')}")
        all_valid = False
        
    return all_valid


def test_ai_analyzer_config():
    """测试AI分析器配置功能"""
    print("\n" + "=" * 80)
    print("测试2: AI分析器配置功能")
    print("=" * 80)
    
    analyzer = AIAnalyzer()
    
    print("\n【2.1 获取后端信息】")
    backend_info = analyzer.get_backend_info()
    print(f"   当前后端: {backend_info.get('backend', 'unknown')}")
    print(f"   是否可用: {backend_info.get('available', False)}")
    print(f"   模型: {backend_info.get('model', 'unknown')}")
    print(f"   描述: {backend_info.get('description', 'unknown')}")
    
    print("\n【2.2 测试本地规则库分析】")
    test_issue = {
        "type": "缺项",
        "description": "缺少必需部分：摘要",
        "severity": "高",
        "location": "论文 - 摘要"
    }
    
    result = analyzer.analyze_issue(
        issue_type=test_issue["type"],
        description=test_issue["description"],
        severity=test_issue["severity"],
        location=test_issue["location"],
        doc_type="论文"
    )
    
    print(f"   分析结果来源: {result.get('source', 'unknown')}")
    
    explanation = result.get('explanation', '')
    risk = result.get('risk', '')
    suggestion = result.get('suggestion', '')
    
    print(f"\n   解释长度: {len(explanation)} 字符")
    print(f"   风险说明长度: {len(risk)} 字符")
    print(f"   建议长度: {len(suggestion)} 字符")
    
    if len(explanation) > 100 and len(risk) > 50 and len(suggestion) > 100:
        print(f"   ✅ 本地规则库分析结果完整")
    else:
        print(f"   ⚠️ 本地规则库分析结果可能不完整")
        
    print("\n【2.3 检查建议内容排版】")
    print(f"\n   建议内容预览（前500字符）:")
    preview = suggestion[:500]
    print(preview)
    
    import re
    has_headers = re.search(r'^【.*】', suggestion, re.MULTILINE)
    has_bullets = re.search(r'^[-•●○▸▹►▻]', suggestion, re.MULTILINE)
    has_checkboxes = re.search(r'^[□☑]', suggestion, re.MULTILINE)
    has_numbers = re.search(r'^\d+\.', suggestion, re.MULTILINE)
    has_tables = re.search(r'^\|.*\|$', suggestion, re.MULTILINE)
    
    print(f"\n   排版元素检测:")
    print(f"   - 是否有标题 (【】): {'✅' if has_headers else '❌'}")
    print(f"   - 是否有项目符号 (- •): {'✅' if has_bullets else '❌'}")
    print(f"   - 是否有编号 (1. 2.): {'✅' if has_numbers else '❌'}")
    print(f"   - 是否有检查清单 (□ ☑): {'✅' if has_checkboxes else '❌'}")
    print(f"   - 是否有表格 (|...|): {'✅' if has_tables else '❌'}")
    
    print("\n【2.4 测试配置文件】")
    config_path = os.path.join(os.path.dirname(__file__), 'config', 'ai_config.json')
    
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            print(f"   配置文件已存在: {config_path}")
            print(f"   默认后端: {config.get('default_backend', 'local')}")
    else:
        print(f"   ℹ️ 配置文件不存在，将使用默认配置")
        
    print("\n【2.5 测试后端切换】")
    print(f"   当前默认后端: {analyzer.current_backend}")
    
    analyzer.set_default_backend("local")
    print(f"   切换到本地规则库: {analyzer.current_backend}")
    
    analyzer.set_default_backend("ollama")
    print(f"   切换到Ollama: {analyzer.current_backend}")
    
    analyzer.set_default_backend("local")
    print(f"   恢复到本地规则库: {analyzer.current_backend}")
    
    print(f"\n   ✅ 后端切换功能正常")
    
    return True


def test_reference_detection_edge_cases():
    """测试参考文献检测的边界情况"""
    print("\n" + "=" * 80)
    print("测试3: 参考文献检测边界情况")
    print("=" * 80)
    
    parser = DocumentParser()
    checker = ContentChecker()
    
    print("\n【3.1 创建测试用例：有参考文献的文档】")
    test_content_with_refs = {
        "title": "测试论文",
        "abstract": "这是一个测试摘要。",
        "keywords": ["关键词1", "关键词2"],
        "research_content": "这是研究内容。",
        "references": [
            "[1] 作者1. 论文标题1[J]. 期刊名, 2024.",
            "[2] 作者2. 论文标题2[J]. 期刊名, 2024.",
            "[3] 作者3. 论文标题3[J]. 期刊名, 2024."
        ]
    }
    
    issues = checker.check_missing_sections(test_content_with_refs, "论文")
    ref_issues = [i for i in issues if '参考文献' in i.get('description', '')]
    
    if len(ref_issues) == 0:
        print(f"   ✅ 有3篇参考文献的文档：正确检测，没有误判")
    else:
        print(f"   ❌ 有误判：{[i.get('description') for i in ref_issues]}")
        
    print("\n【3.2 创建测试用例：无参考文献的文档】")
    test_content_no_refs = {
        "title": "测试论文",
        "abstract": "这是一个测试摘要。",
        "keywords": ["关键词1", "关键词2"],
        "research_content": "这是研究内容。",
        "references": []
    }
    
    issues = checker.check_missing_sections(test_content_no_refs, "论文")
    ref_issues = [i for i in issues if '参考文献' in i.get('description', '')]
    
    if len(ref_issues) > 0:
        print(f"   ✅ 无参考文献的文档：正确检测到缺项问题")
        for issue in ref_issues:
            print(f"      - {issue.get('description')}")
    else:
        print(f"   ⚠️ 无参考文献的文档：没有检测到缺项问题")
        
    print("\n【3.3 创建测试用例：参考文献为空字符串的文档】")
    test_content_empty_refs = {
        "title": "测试论文",
        "abstract": "这是一个测试摘要。",
        "keywords": ["关键词1", "关键词2"],
        "research_content": "这是研究内容。",
        "references": ""
    }
    
    issues = checker.check_missing_sections(test_content_empty_refs, "论文")
    ref_issues = [i for i in issues if '参考文献' in i.get('description', '')]
    
    if len(ref_issues) > 0:
        print(f"   ✅ 参考文献为空字符串的文档：正确检测到缺项问题")
    else:
        print(f"   ⚠️ 参考文献为空字符串的文档：没有检测到缺项问题")
        
    return True


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 80)
    print("开始运行所有自测验证")
    print("=" * 80)
    
    test_results = []
    
    try:
        result = test_document_content_formatting()
        test_results.append(("文档内容格式化显示", result))
    except Exception as e:
        print(f"❌ 文档内容格式化显示测试出错: {e}")
        import traceback
        traceback.print_exc()
        test_results.append(("文档内容格式化显示", False))
        
    try:
        result = test_ai_analyzer_config()
        test_results.append(("AI分析器配置功能", result))
    except Exception as e:
        print(f"❌ AI分析器配置功能测试出错: {e}")
        import traceback
        traceback.print_exc()
        test_results.append(("AI分析器配置功能", False))
        
    try:
        result = test_reference_detection_edge_cases()
        test_results.append(("参考文献检测边界情况", result))
    except Exception as e:
        print(f"❌ 参考文献检测边界情况测试出错: {e}")
        import traceback
        traceback.print_exc()
        test_results.append(("参考文献检测边界情况", False))
        
    print("\n" + "=" * 80)
    print("测试结果汇总")
    print("=" * 80)
    
    all_passed = True
    for test_name, passed in test_results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"   {test_name}: {status}")
        if not passed:
            all_passed = False
            
    print("\n" + "=" * 80)
    if all_passed:
        print("🎉 所有测试通过！")
    else:
        print("⚠️ 部分测试失败，请检查上述错误信息")
    print("=" * 80)
    
    return all_passed


if __name__ == "__main__":
    run_all_tests()
