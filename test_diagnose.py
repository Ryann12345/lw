"""诊断脚本 - 详细分析所有问题"""
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.document_parser import DocumentParser
from utils.content_checker import ContentChecker
from utils.ai_analyzer import AIAnalyzer


def diagnose_document_display():
    """诊断文档内容显示问题"""
    print("=" * 80)
    print("诊断1: 文档内容显示问题")
    print("=" * 80)
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在：{test_file}")
        return None
        
    print(f"\n测试文件: {test_file}")
    
    parser = DocumentParser()
    content = parser.parse(test_file)
    
    print("\n【1.1 解析结果概览】")
    print(f"   标题: {content.get('title', '空')}")
    print(f"   摘要长度: {len(content.get('abstract', ''))} 字符")
    print(f"   关键词: {content.get('keywords', [])}")
    print(f"   研究内容长度: {len(content.get('research_content', ''))} 字符")
    print(f"   进度安排长度: {len(content.get('schedule', ''))} 字符")
    print(f"   参考文献数量: {len(content.get('references', []))} 篇")
    
    print("\n【1.2 检查各章节内容是否为空】")
    
    sections = {
        "title": "标题",
        "abstract": "摘要",
        "keywords": "关键词",
        "research_content": "研究内容",
        "research_goal": "研究目标",
        "research_method": "研究方法",
        "schedule": "进度安排",
        "references": "参考文献"
    }
    
    all_valid = True
    for key, name in sections.items():
        value = content.get(key)
        
        if isinstance(value, str):
            if value.strip():
                print(f"   ✅ {name}: 有内容 ({len(value)} 字符)")
            else:
                print(f"   ❌ {name}: 空字符串")
                all_valid = False
        elif isinstance(value, list):
            if len(value) > 0:
                print(f"   ✅ {name}: 有内容 ({len(value)} 项)")
                for i, item in enumerate(value[:3], 1):
                    print(f"      [{i}] {item[:60]}...")
            else:
                print(f"   ❌ {name}: 空列表")
                all_valid = False
        elif value is None:
            print(f"   ❌ {name}: None")
            all_valid = False
        else:
            print(f"   ⚠️ {name}: 未知类型 ({type(value)})")
            
    print("\n【1.3 检查has_structured_content逻辑】")
    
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
    
    print(f"   has_structured_content = {has_structured_content}")
    
    print("\n【1.4 模拟显示逻辑】")
    print("   按当前逻辑，应该显示结构化内容还是原始文本？")
    
    if has_structured_content:
        print("   ✅ 应该显示结构化内容")
    else:
        print("   ⚠️ 应该显示原始文本")
        
    print("\n【1.5 检查原始文本备份】")
    
    raw_lines = content.get('raw_lines', [])
    full_text = content.get('full_text', '')
    
    print(f"   raw_lines数量: {len(raw_lines)}")
    print(f"   full_text长度: {len(full_text)} 字符")
    
    if full_text:
        print(f"   full_text预览（前200字符）:")
        print(f"   {full_text[:200]}...")
    else:
        print("   ⚠️ full_text为空")
        
    if raw_lines:
        print(f"\n   raw_lines预览（前5行）:")
        for i, line in enumerate(raw_lines[:5], 1):
            print(f"   行 {i}: '{line[:80]}'")
    else:
        print("   ⚠️ raw_lines为空")
    
    return content


def diagnose_reference_detection(content):
    """诊断参考文献检测问题"""
    print("\n" + "=" * 80)
    print("诊断2: 参考文献检测问题")
    print("=" * 80)
    
    if content is None:
        print("❌ 没有内容可检测")
        return
        
    checker = ContentChecker()
    
    print("\n【2.1 检查check_missing_sections逻辑】")
    
    required = checker.required_sections.get("论文", [])
    print(f"   论文类型必需的章节: {required}")
    
    print("\n【2.2 详细检查参考文献字段】")
    
    references = content.get('references', [])
    
    print(f"   references = {references}")
    print(f"   类型: {type(references)}")
    print(f"   长度: {len(references) if isinstance(references, (list, str)) else 'N/A'}")
    
    if isinstance(references, list):
        print(f"   列表长度: {len(references)}")
        print(f"   是否为空列表: {len(references) == 0}")
        print(f"   布尔值: {bool(references)}")
    elif isinstance(references, str):
        print(f"   字符串长度: {len(references)}")
        print(f"   strip后是否为空: {not references.strip()}")
        print(f"   布尔值: {bool(references)}")
        
    print("\n【2.3 模拟check_missing_sections中的检测】")
    
    section = "references"
    section_name = checker.section_names.get(section, section)
    section_content = content.get(section, "")
    
    print(f"   section_content = {section_content}")
    print(f"   类型: {type(section_content)}")
    
    if isinstance(section_content, str):
        is_empty = not section_content.strip()
        print(f"   字符串检查: is_empty = {is_empty}")
        print(f"   section_content.strip() = '{section_content.strip()}'")
    elif isinstance(section_content, list):
        is_empty = len(section_content) == 0
        print(f"   列表检查: is_empty = {is_empty}")
        print(f"   len(section_content) = {len(section_content)}")
    else:
        print(f"   未知类型，无法判断")
        
    print("\n【2.4 实际运行check_missing_sections】")
    
    issues = checker.check_missing_sections(content, "论文")
    
    print(f"   检测到 {len(issues)} 个问题")
    
    ref_issues = [i for i in issues if '参考文献' in i.get('description', '')]
    
    if ref_issues:
        print(f"\n   ❌ 检测到参考文献相关问题:")
        for i, issue in enumerate(ref_issues, 1):
            print(f"      问题 {i}:")
            print(f"         类型: {issue.get('type')}")
            print(f"         严重程度: {issue.get('severity')}")
            print(f"         描述: {issue.get('description')}")
    else:
        print(f"\n   ✅ 没有检测到参考文献相关问题")
        
    print("\n【2.5 检查所有检测到的问题】")
    if issues:
        for i, issue in enumerate(issues, 1):
            print(f"\n   问题 {i}:")
            print(f"      类型: {issue.get('type')}")
            print(f"      严重程度: {issue.get('severity')}")
            print(f"      描述: {issue.get('description')}")
            print(f"      位置: {issue.get('location')}")
    else:
        print("   ✅ 没有检测到任何问题")


def diagnose_ai_analyzer():
    """诊断AI分析器问题"""
    print("\n" + "=" * 80)
    print("诊断3: AI分析器问题")
    print("=" * 80)
    
    analyzer = AIAnalyzer()
    
    print("\n【3.1 获取后端信息】")
    backend_info = analyzer.get_backend_info()
    print(f"   当前后端: {backend_info.get('backend', 'unknown')}")
    print(f"   是否可用: {backend_info.get('available', False)}")
    print(f"   模型: {backend_info.get('model', 'unknown')}")
    print(f"   描述: {backend_info.get('description', 'unknown')}")
    
    print("\n【3.2 检查backend_status】")
    print(f"   backend_status = {analyzer.backend_status}")
    
    print("\n【3.3 测试本地规则库分析】")
    
    result = analyzer.analyze_issue(
        issue_type="缺项",
        description="缺少必需部分：摘要",
        severity="高",
        location="论文 - 摘要",
        doc_type="论文"
    )
    
    print(f"   分析结果来源: {result.get('source', 'unknown')}")
    
    explanation = result.get('explanation', '')
    risk = result.get('risk', '')
    suggestion = result.get('suggestion', '')
    
    print(f"   解释长度: {len(explanation)} 字符")
    print(f"   风险说明长度: {len(risk)} 字符")
    print(f"   建议长度: {len(suggestion)} 字符")
    
    if len(explanation) > 100:
        print(f"   ✅ 解释内容正常")
    else:
        print(f"   ⚠️ 解释内容可能不完整")
        
    print("\n【3.4 检查配置文件】")
    config_path = os.path.join(os.path.dirname(__file__), 'config', 'ai_config.json')
    
    if os.path.exists(config_path):
        print(f"   配置文件已存在: {config_path}")
        try:
            import json
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                print(f"   配置内容: {json.dumps(config, ensure_ascii=False, indent=2)}")
        except Exception as e:
            print(f"   读取配置文件出错: {e}")
    else:
        print(f"   配置文件不存在: {config_path}")
        print(f"   将使用默认配置")
        
    print("\n【3.5 检查当前配置】")
    print(f"   current_backend = {analyzer.current_backend}")
    print(f"   config = {analyzer.config}")


def diagnose_full_flow():
    """诊断完整流程"""
    print("\n" + "=" * 80)
    print("诊断4: 完整流程测试")
    print("=" * 80)
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在：{test_file}")
        return
        
    print(f"\n测试文件: {test_file}")
    
    parser = DocumentParser()
    checker = ContentChecker()
    analyzer = AIAnalyzer()
    
    print("\n【4.1 解析文档】")
    content = parser.parse(test_file)
    print(f"   ✅ 解析完成，标题: {content.get('title')}")
    
    print("\n【4.2 检测问题】")
    issues = checker.check_missing_sections(content, "论文")
    print(f"   检测到 {len(issues)} 个问题")
    
    if issues:
        for i, issue in enumerate(issues, 1):
            print(f"\n   问题 {i}: {issue.get('description')}")
            
            print(f"      运行AI分析...")
            result = analyzer.analyze_issue(
                issue_type=issue.get("type", ""),
                description=issue.get("description", ""),
                severity=issue.get("severity", "中"),
                location=issue.get("location", ""),
                doc_type="论文"
            )
            print(f"      AI分析结果来源: {result.get('source')}")
            print(f"      建议长度: {len(result.get('suggestion', ''))} 字符")
    else:
        print("   ✅ 没有检测到问题")
        
    print("\n【4.3 验证参考文献数量】")
    references = content.get('references', [])
    print(f"   参考文献数量: {len(references)}")
    
    if len(references) >= 1:
        print(f"   ✅ 有参考文献，不应被误判为缺失")
    else:
        print(f"   ⚠️ 没有参考文献")
        
    print("\n【4.4 验证章节完整性】")
    required = checker.required_sections.get("论文", [])
    print(f"   论文必需章节: {required}")
    
    all_present = True
    for section in required:
        section_content = content.get(section, "")
        
        if isinstance(section_content, str):
            if section_content.strip():
                print(f"   ✅ {checker.section_names.get(section, section)}: 有内容")
            else:
                print(f"   ❌ {checker.section_names.get(section, section)}: 缺失")
                all_present = False
        elif isinstance(section_content, list):
            if len(section_content) > 0:
                print(f"   ✅ {checker.section_names.get(section, section)}: 有内容 ({len(section_content)} 项)")
            else:
                print(f"   ❌ {checker.section_names.get(section, section)}: 缺失")
                all_present = False
                
    if all_present:
        print(f"\n   ✅ 所有必需章节都有内容，不应被检测为缺项")
    else:
        print(f"\n   ⚠️ 有章节缺失")


def run_all_diagnoses():
    """运行所有诊断"""
    print("\n" + "=" * 80)
    print("开始运行所有诊断")
    print("=" * 80)
    
    content = diagnose_document_display()
    
    if content:
        diagnose_reference_detection(content)
        
    diagnose_ai_analyzer()
    
    diagnose_full_flow()
    
    print("\n" + "=" * 80)
    print("诊断完成！")
    print("=" * 80)


if __name__ == "__main__":
    run_all_diagnoses()
