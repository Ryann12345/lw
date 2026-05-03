import re
from typing import Dict, Any, List, Optional, Tuple
from collections import defaultdict
import difflib


class ContentChecker:
    """内容检查器 - 负责检测文档中的各种问题"""
    
    def __init__(self):
        # 定义不同文档类型必需的部分
        self.required_sections = {
            "开题报告": ["title", "abstract", "research_content", "schedule", "references"],
            "任务书": ["title", "research_content", "schedule", "research_goal"],
            "论文": ["title", "abstract", "keywords", "research_content", "references"]
        }
        
        # 定义各部分的中文名称
        self.section_names = {
            "title": "标题",
            "abstract": "摘要",
            "keywords": "关键词",
            "research_content": "研究内容",
            "schedule": "进度安排",
            "references": "参考文献",
            "research_goal": "研究目标",
            "research_method": "研究方法"
        }
        
        # 相似度阈值
        self.similarity_threshold = 0.6  # 标题相似度阈值
        self.duplicate_threshold = 0.8   # 内容重复检测阈值
        
    def check_missing_sections(self, content: Dict[str, Any], doc_type: str) -> List[Dict[str, Any]]:
        """检查单文档是否有缺项"""
        issues = []
        
        # 获取该文档类型必需的部分
        required = self.required_sections.get(doc_type, [])
        
        for section in required:
            section_content = content.get(section, "")
            
            # 检查是否为空
            if isinstance(section_content, str):
                if not section_content.strip():
                    issues.append({
                        "type": "缺项",
                        "severity": "高",
                        "description": f"缺少必需部分：{self.section_names.get(section, section)}",
                        "location": f"{doc_type} - {self.section_names.get(section, section)}",
                        "suggestion": self._get_missing_section_suggestion(section, doc_type)
                    })
            elif isinstance(section_content, list):
                if len(section_content) == 0:
                    issues.append({
                        "type": "缺项",
                        "severity": "高",
                        "description": f"缺少必需部分：{self.section_names.get(section, section)}",
                        "location": f"{doc_type} - {self.section_names.get(section, section)}",
                        "suggestion": self._get_missing_section_suggestion(section, doc_type)
                    })
                    
        # 检查格式问题
        format_issues = self._check_format(content, doc_type)
        issues.extend(format_issues)
        
        return issues
        
    def _check_format(self, content: Dict[str, Any], doc_type: str) -> List[Dict[str, Any]]:
        """检查格式问题"""
        issues = []
        
        # 检查标题格式
        title = content.get("title", "")
        if title:
            if len(title) < 5:
                issues.append({
                    "type": "格式问题",
                    "severity": "低",
                    "description": "标题过短，可能不规范",
                    "location": f"{doc_type} - 标题",
                    "suggestion": "建议标题长度在10-30字之间，能够准确反映研究内容"
                })
                
        # 检查摘要长度
        abstract = content.get("abstract", "")
        if abstract:
            if len(abstract) < 100:
                issues.append({
                    "type": "格式问题",
                    "severity": "中",
                    "description": "摘要内容过短，可能不够完整",
                    "location": f"{doc_type} - 摘要",
                    "suggestion": "建议摘要长度在200-500字之间，包含研究目的、方法、结果和结论"
                })
                
        # 检查关键词数量
        keywords = content.get("keywords", [])
        if keywords:
            if len(keywords) < 3:
                issues.append({
                    "type": "格式问题",
                    "severity": "低",
                    "description": "关键词数量过少",
                    "location": f"{doc_type} - 关键词",
                    "suggestion": "建议关键词数量在3-5个之间，能够准确反映论文的核心内容"
                })
            elif len(keywords) > 8:
                issues.append({
                    "type": "格式问题",
                    "severity": "低",
                    "description": "关键词数量过多",
                    "location": f"{doc_type} - 关键词",
                    "suggestion": "建议关键词数量在3-5个之间，选择最核心的关键词"
                })
                
        # 检查参考文献数量
        references = content.get("references", [])
        if references:
            if len(references) < 5:
                issues.append({
                    "type": "格式问题",
                    "severity": "中",
                    "description": "参考文献数量过少",
                    "location": f"{doc_type} - 参考文献",
                    "suggestion": "建议参考文献数量在10篇以上，包含近期的研究成果"
                })
                
        return issues
        
    def _get_missing_section_suggestion(self, section: str, doc_type: str) -> str:
        """获取缺项的修改建议"""
        suggestions = {
            "title": f"请在{doc_type}中添加明确的论文题目。题目应该简洁明了，准确反映研究内容。",
            "abstract": f"请在{doc_type}中添加摘要。摘要应包含研究目的、方法、结果和结论，长度建议200-500字。",
            "keywords": f"请在{doc_type}中添加关键词。建议选择3-5个能够准确反映论文核心内容的关键词。",
            "research_content": f"请在{doc_type}中明确列出研究内容。建议分点列出，详细说明具体的研究内容和要解决的问题。",
            "schedule": f"请在{doc_type}中添加进度安排。建议列出各个阶段的时间节点和主要任务。",
            "references": f"请在{doc_type}中添加参考文献。建议引用至少10篇相关文献，包含近期的研究成果。",
            "research_goal": f"请在{doc_type}中明确研究目标。说明通过本研究想要达到的具体目标。"
        }
        
        return suggestions.get(section, f"请补充{self.section_names.get(section, section)}部分的内容。")
        
    def check_title_consistency(self, analysis_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """检查多个文档标题的一致性"""
        issues = []
        
        if len(analysis_results) < 2:
            return issues
            
        # 收集所有标题
        titles = []
        for result in analysis_results:
            title = result.get("content", {}).get("title", "")
            doc_type = result.get("file_info", {}).get("doc_type", "未知")
            file_name = result.get("file_info", {}).get("name", "未知")
            
            if title:
                titles.append({
                    "title": title,
                    "doc_type": doc_type,
                    "file_name": file_name
                })
                
        if len(titles) < 2:
            return issues
            
        # 比较标题相似度
        base_title = titles[0]["title"]
        
        for i in range(1, len(titles)):
            other_title = titles[i]["title"]
            similarity = self._calculate_similarity(base_title, other_title)
            
            if similarity < self.similarity_threshold:
                issues.append({
                    "type": "标题不一致",
                    "severity": "高",
                    "description": f"\"{titles[0]['doc_type']}\"与\"{titles[i]['doc_type']}\"的标题不一致",
                    "location": f"{titles[0]['file_name']} 和 {titles[i]['file_name']}",
                    "suggestion": f"建议统一各文档的标题。\n\n{titles[0]['doc_type']}标题：{base_title}\n\n{titles[i]['doc_type']}标题：{other_title}\n\n建议保持标题一致，或明确说明标题变更的原因。"
                })
                
        return issues
        
    def check_research_content_consistency(self, analysis_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """检查研究内容的一致性"""
        issues = []
        
        if len(analysis_results) < 2:
            return issues
            
        # 收集所有研究内容
        research_contents = []
        for result in analysis_results:
            content = result.get("content", {}).get("research_content", "")
            doc_type = result.get("file_info", {}).get("doc_type", "未知")
            file_name = result.get("file_info", {}).get("name", "未知")
            
            if content:
                research_contents.append({
                    "content": content,
                    "doc_type": doc_type,
                    "file_name": file_name
                })
                
        if len(research_contents) < 2:
            return issues
            
        # 比较研究内容
        for i in range(len(research_contents)):
            for j in range(i + 1, len(research_contents)):
                content1 = research_contents[i]
                content2 = research_contents[j]
                
                # 提取关键内容进行比较
                keywords1 = self._extract_keywords_from_text(content1["content"])
                keywords2 = self._extract_keywords_from_text(content2["content"])
                
                # 计算关键词重叠度
                common_keywords = keywords1 & keywords2
                if len(common_keywords) == 0:
                    issues.append({
                        "type": "研究内容冲突",
                        "severity": "中",
                        "description": f"\"{content1['doc_type']}\"与\"{content2['doc_type']}\"的研究内容可能存在不一致",
                        "location": f"{content1['file_name']} 和 {content2['file_name']}",
                        "suggestion": f"建议检查两个文档的研究内容是否一致。\n\n{content1['doc_type']}研究内容关键词：{', '.join(list(keywords1)[:10])}\n\n{content2['doc_type']}研究内容关键词：{', '.join(list(keywords2)[:10])}\n\n建议确保各文档中研究内容的描述一致，避免出现矛盾。"
                    })
                    
        return issues
        
    def check_schedule_consistency(self, analysis_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """检查进度安排的一致性"""
        issues = []
        
        if len(analysis_results) < 2:
            return issues
            
        # 收集所有进度安排
        schedules = []
        for result in analysis_results:
            schedule = result.get("content", {}).get("schedule", "")
            doc_type = result.get("file_info", {}).get("doc_type", "未知")
            file_name = result.get("file_info", {}).get("name", "未知")
            
            if schedule:
                schedules.append({
                    "schedule": schedule,
                    "doc_type": doc_type,
                    "file_name": file_name
                })
                
        if len(schedules) < 2:
            return issues
            
        # 提取时间信息进行比较
        for i in range(len(schedules)):
            for j in range(i + 1, len(schedules)):
                schedule1 = schedules[i]
                schedule2 = schedules[j]
                
                # 提取时间节点
                dates1 = self._extract_dates(schedule1["schedule"])
                dates2 = self._extract_dates(schedule2["schedule"])
                
                if dates1 and dates2:
                    # 检查时间范围是否一致
                    min_date1 = min(dates1) if dates1 else None
                    max_date1 = max(dates1) if dates1 else None
                    min_date2 = min(dates2) if dates2 else None
                    max_date2 = max(dates2) if dates2 else None
                    
                    if min_date1 and min_date2 and abs(min_date1 - min_date2) > 30:  # 相差超过30天
                        issues.append({
                            "type": "进度安排不一致",
                            "severity": "中",
                            "description": f"\"{schedule1['doc_type']}\"与\"{schedule2['doc_type']}\"的进度安排时间不一致",
                            "location": f"{schedule1['file_name']} 和 {schedule2['file_name']}",
                            "suggestion": f"建议检查两个文档的进度安排时间是否一致。\n\n{schedule1['doc_type']}时间范围：{self._format_date(min_date1)} - {self._format_date(max_date1)}\n\n{schedule2['doc_type']}时间范围：{self._format_date(min_date2)} - {self._format_date(max_date2)}\n\n建议确保各文档中进度安排的时间节点一致。"
                        })
                        
        return issues
        
    def check_duplicates(self, analysis_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """检查重复内容"""
        issues = []
        
        if len(analysis_results) < 2:
            return issues
            
        # 检查所有文档对
        for i in range(len(analysis_results)):
            for j in range(i + 1, len(analysis_results)):
                result1 = analysis_results[i]
                result2 = analysis_results[j]
                
                content1 = result1.get("content", {})
                content2 = result2.get("content", {})
                
                file_name1 = result1.get("file_info", {}).get("name", "未知")
                file_name2 = result2.get("file_info", {}).get("name", "未知")
                
                doc_type1 = result1.get("file_info", {}).get("doc_type", "未知")
                doc_type2 = result2.get("file_info", {}).get("doc_type", "未知")
                
                # 检查各部分是否有过度重复
                sections_to_check = ["abstract", "research_content", "research_goal"]
                
                for section in sections_to_check:
                    section1 = content1.get(section, "")
                    section2 = content2.get(section, "")
                    
                    if section1 and section2:
                        similarity = self._calculate_similarity(section1, section2)
                        
                        if similarity > self.duplicate_threshold:
                            # 确定是否为合理重复
                            # 标题和关键词在不同文档中应该一致
                            if section in ["title", "keywords"]:
                                continue
                                
                            # 其他部分如果重复度过高，可能有问题
                            section_name = self.section_names.get(section, section)
                            
                            issues.append({
                                "type": "内容重复",
                                "severity": "中",
                                "description": f"\"{doc_type1}\"与\"{doc_type2}\"的{section_name}部分重复度过高（{similarity:.0%}）",
                                "location": f"{file_name1} 和 {file_name2} - {section_name}",
                                "suggestion": f"建议检查两个文档的{section_name}部分是否存在不必要的重复。\n\n相似度：{similarity:.0%}\n\n虽然不同文档间有些内容可以相似（如研究目标），但建议根据各文档的具体要求进行调整，避免完全复制粘贴。"
                            })
                            
        # 检查同一文档内的重复
        for result in analysis_results:
            content = result.get("content", {})
            file_name = result.get("file_info", {}).get("name", "未知")
            
            # 检查摘要和研究内容是否过度重复
            abstract = content.get("abstract", "")
            research_content = content.get("research_content", "")
            
            if abstract and research_content:
                similarity = self._calculate_similarity(abstract, research_content)
                
                if similarity > 0.5:  # 超过50%相似
                    issues.append({
                        "type": "内容重复",
                        "severity": "低",
                        "description": f"摘要与研究内容部分重复度过高（{similarity:.0%}）",
                        "location": f"{file_name} - 摘要和研究内容",
                        "suggestion": f"建议检查摘要与研究内容的区分度。\n\n相似度：{similarity:.0%}\n\n摘要应简洁概括全文，研究内容应详细描述具体研究工作。建议明确区分两部分的内容。"
                    })
                    
        return issues
        
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算两个文本的相似度"""
        if not text1 or not text2:
            return 0.0
            
        # 使用difflib计算相似度
        similarity = difflib.SequenceMatcher(None, text1, text2).ratio()
        
        return similarity
        
    def _extract_keywords_from_text(self, text: str) -> set:
        """从文本中提取关键词（简单方法）"""
        # 移除标点符号
        text = re.sub(r'[，。；：、！？《》【】（）()\s]', ' ', text)
        
        # 分词（简单的按空格分割，实际项目中可以使用jieba分词）
        words = text.split()
        
        # 过滤掉长度小于2的词
        words = [w for w in words if len(w) >= 2]
        
        # 统计词频
        word_freq = defaultdict(int)
        for word in words:
            word_freq[word] += 1
            
        # 返回出现次数最多的关键词
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        return set([w[0] for w in sorted_words[:20]])
        
    def _extract_dates(self, text: str) -> list:
        """从文本中提取日期信息"""
        # 匹配日期格式：YYYY年MM月DD日 或 YYYY.MM.DD 等
        date_patterns = [
            r'(\d{4})年(\d{1,2})月',
            r'(\d{4})\.(\d{1,2})',
            r'(\d{4})-(\d{1,2})'
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                try:
                    year = int(match[0])
                    month = int(match[1])
                    # 转换为天数（简化处理）
                    day_count = year * 365 + month * 30
                    dates.append(day_count)
                except:
                    pass
                    
        return dates
        
    def _format_date(self, day_count: int) -> str:
        """将天数转换为日期字符串"""
        year = day_count // 365
        month = (day_count % 365) // 30
        if month == 0:
            month = 1
        return f"{year}年{month}月"
