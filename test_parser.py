"""测试文档解析器"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.document_parser import DocumentParser


def test_document_parser():
    """测试文档解析器"""
    parser = DocumentParser()
    
    test_file = os.path.join(os.path.dirname(__file__), 'test_data', 'test_paper.txt')
    
    if not os.path.exists(test_file):
        print(f"测试文件不存在：{test_file}")
        return
        
    print("=" * 60)
    print("测试文档解析器")
    print("=" * 60)
    
    result = parser.parse(test_file)
    
    print(f"\n1. 标题:")
    print(f"   {result['title']}")
    
    print(f"\n2. 摘要:")
    abstract = result['abstract']
    if abstract:
        print(f"   长度: {len(abstract)} 字符")
        print(f"   内容: {abstract[:200]}{'...' if len(abstract) > 200 else ''}")
    else:
        print("   [空]")
        
    print(f"\n3. 关键词:")
    keywords = result['keywords']
    if keywords:
        for i, kw in enumerate(keywords, 1):
            print(f"   {i}. {kw}")
    else:
        print("   [空]")
        
    print(f"\n4. 研究内容:")
    research_content = result['research_content']
    if research_content:
        print(f"   长度: {len(research_content)} 字符")
        print(f"   内容: {research_content[:200]}{'...' if len(research_content) > 200 else ''}")
    else:
        print("   [空]")
        
    print(f"\n5. 研究目标:")
    research_goal = result['research_goal']
    if research_goal:
        print(f"   长度: {len(research_goal)} 字符")
        print(f"   内容: {research_goal[:200]}{'...' if len(research_goal) > 200 else ''}")
    else:
        print("   [空]")
        
    print(f"\n6. 研究方法:")
    research_method = result['research_method']
    if research_method:
        print(f"   长度: {len(research_method)} 字符")
        print(f"   内容: {research_method[:200]}{'...' if len(research_method) > 200 else ''}")
    else:
        print("   [空]")
        
    print(f"\n7. 进度安排:")
    schedule = result['schedule']
    if schedule:
        print(f"   长度: {len(schedule)} 字符")
        print(f"   内容: {schedule[:200]}{'...' if len(schedule) > 200 else ''}")
    else:
        print("   [空]")
        
    print(f"\n8. 参考文献:")
    references = result['references']
    if references:
        print(f"   数量: {len(references)} 篇")
        for i, ref in enumerate(references[:3], 1):
            print(f"   {i}. {ref[:80]}{'...' if len(ref) > 80 else ''}")
        if len(references) > 3:
            print(f"   ... 还有 {len(references) - 3} 篇")
    else:
        print("   [空]")
        
    print("\n" + "=" * 60)
    print("解析结果统计:")
    print("=" * 60)
    
    issues = []
    if not result['title']:
        issues.append("标题未解析")
    if not result['abstract']:
        issues.append("摘要未解析")
    if not result['keywords']:
        issues.append("关键词未解析")
    if not result['research_content']:
        issues.append("研究内容未解析")
    if not result['schedule']:
        issues.append("进度安排未解析")
    if not result['references']:
        issues.append("参考文献未解析")
        
    if issues:
        print(f"❌ 存在问题: {', '.join(issues)}")
    else:
        print("✅ 所有主要部分都已成功解析!")
        
    return result


if __name__ == "__main__":
    test_document_parser()
