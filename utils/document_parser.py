import os
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import re


class DocumentParser:
    """文档解析器 - 支持多种格式文档的解析和结构识别"""
    
    def __init__(self):
        self.section_definitions = {
            "title": {
                "keywords": ["题目", "论文题目", "标题", "论文标题", "课题名称", "设计题目"],
                "patterns": [
                    r'^[一二三四五六七八九十]+[、.．]\s*题目[：:：]?',
                    r'^\d+[、.．]\s*题目[：:：]?',
                    r'^题目[：:：]',
                    r'^论文题目[：:：]?',
                    r'^【题目】',
                ]
            },
            "abstract": {
                "keywords": ["摘要", "内容摘要", "论文摘要", "提要", "Abstract"],
                "patterns": [
                    r'^[一二三四五六七八九十]+[、.．]\s*摘要[：:：]?',
                    r'^\d+[、.．]\s*摘要[：:：]?',
                    r'^摘要[：:：]',
                    r'^【摘要】',
                    r'^Abstract[：:：]?',
                ],
                "inline_extract": True
            },
            "keywords": {
                "keywords": ["关键词", "关键字", "主题词", "Key words", "Keywords"],
                "patterns": [
                    r'^[一二三四五六七八九十]+[、.．]\s*关键词[：:：]?',
                    r'^\d+[、.．]\s*关键词[：:：]?',
                    r'^关键词[：:：]',
                    r'^关键字[：:：]',
                    r'^【关键词】',
                    r'^Keywords[：:：]?',
                ],
                "inline_extract": True
            },
            "research_content": {
                "keywords": ["研究内容", "主要研究内容", "研究的主要内容", "论文主要内容"],
                "patterns": [
                    r'^[一二三四五六七八九十]+[、.．]\s*研究内容[：:：]?',
                    r'^\d+[、.．]\s*研究内容[：:：]?',
                    r'^[（(]\d+[）)]\s*研究内容[：:：]?',
                    r'^研究内容[：:：]',
                    r'^【研究内容】',
                    r'^主要研究内容[：:：]?',
                ]
            },
            "schedule": {
                "keywords": ["进度安排", "研究进度", "时间安排", "进度计划", "研究计划"],
                "patterns": [
                    r'^[一二三四五六七八九十]+[、.．]\s*进度安排[：:：]?',
                    r'^\d+[、.．]\s*进度安排[：:：]?',
                    r'^[（(]\d+[）)]\s*进度安排[：:：]?',
                    r'^进度安排[：:：]',
                    r'^【进度安排】',
                    r'^研究进度[：:：]?',
                    r'^时间安排[：:：]?',
                ]
            },
            "references": {
                "keywords": ["参考文献", "参考资料", "引用文献", "Bibliography", "References"],
                "patterns": [
                    r'^[一二三四五六七八九十]+[、.．]\s*参考文献[：:：]?',
                    r'^\d+[、.．]\s*参考文献[：:：]?',
                    r'^参考文献[：:：]?\s*$',
                    r'^参考文献$',
                    r'^【参考文献】',
                    r'^References[：:：]?\s*$',
                    r'^Bibliography[：:：]?\s*$',
                ]
            },
            "research_goal": {
                "keywords": ["研究目标", "研究目的", "研究意义", "研究目的和意义", "预期目标"],
                "patterns": [
                    r'^[一二三四五六七八九十]+[、.．]\s*研究目标[：:：]?',
                    r'^\d+[、.．]\s*研究目标[：:：]?',
                    r'^[（(]\d+[）)]\s*研究目标[：:：]?',
                    r'^研究目标[：:：]',
                    r'^【研究目标】',
                    r'^研究目的[：:：]?',
                    r'^研究意义[：:：]?',
                ]
            },
            "research_method": {
                "keywords": ["研究方法", "研究思路", "技术路线", "研究方案", "技术方法"],
                "patterns": [
                    r'^[一二三四五六七八九十]+[、.．]\s*研究方法[：:：]?',
                    r'^\d+[、.．]\s*研究方法[：:：]?',
                    r'^[（(]\d+[）)]\s*研究方法[：:：]?',
                    r'^研究方法[：:：]',
                    r'^【研究方法】',
                    r'^技术路线[：:：]?',
                    r'^研究方案[：:：]?',
                ]
            }
        }
        
        self.section_names_chinese = {
            "title": "标题",
            "abstract": "摘要",
            "keywords": "关键词",
            "research_content": "研究内容",
            "schedule": "进度安排",
            "references": "参考文献",
            "research_goal": "研究目标",
            "research_method": "研究方法",
        }
        
    def parse(self, file_path: str) -> Dict[str, Any]:
        """解析文档，返回结构化内容"""
        path = Path(file_path)
        ext = path.suffix.lower()
        
        if ext == '.txt':
            content = self._parse_txt(file_path)
        elif ext == '.docx':
            content = self._parse_docx(file_path)
        elif ext == '.doc':
            content = self._parse_doc(file_path)
        elif ext == '.pdf':
            content = self._parse_pdf(file_path)
        else:
            raise ValueError(f"不支持的文件格式：{ext}")
            
        return content
        
    def _parse_txt(self, file_path: str) -> Dict[str, Any]:
        """解析文本文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='gbk') as f:
                    text = f.read()
            except:
                with open(file_path, 'r', encoding='latin-1') as f:
                    text = f.read()
                    
        return self._extract_sections(text)
        
    def _parse_docx(self, file_path: str) -> Dict[str, Any]:
        """解析Word文档（.docx）"""
        try:
            from docx import Document
            doc = Document(file_path)
            
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text.strip())
                    
            text = '\n'.join(paragraphs)
            
            return self._extract_sections(text)
        except ImportError:
            raise ImportError("请安装python-docx库：pip install python-docx")
            
    def _parse_doc(self, file_path: str) -> Dict[str, Any]:
        """解析旧版Word文档（.doc）"""
        try:
            return self._parse_docx(file_path)
        except:
            try:
                import win32com.client
                word = win32com.client.Dispatch("Word.Application")
                word.Visible = False
                
                doc = word.Documents.Open(os.path.abspath(file_path))
                text = doc.Content.Text
                doc.Close()
                word.Quit()
                
                return self._extract_sections(text)
            except:
                with open(file_path, 'rb') as f:
                    text = f.read().decode('latin-1', errors='ignore')
                    return self._extract_sections(text)
                    
    def _parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """解析PDF文档"""
        try:
            import PyPDF2
            
            text = ""
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                    except:
                        pass
                        
            return self._extract_sections(text)
        except ImportError:
            raise ImportError("请安装PyPDF2库：pip install PyPDF2")
            
    def _extract_sections(self, text: str) -> Dict[str, Any]:
        """从文本中提取各部分内容"""
        result = {
            "title": "",
            "abstract": "",
            "keywords": [],
            "research_content": "",
            "schedule": "",
            "references": [],
            "research_goal": "",
            "research_method": "",
            "full_text": text,
            "raw_lines": []
        }
        
        lines = text.split('\n')
        lines = [line.strip() for line in lines if line.strip()]
        result["raw_lines"] = lines
        
        if not lines:
            return result
            
        section_boundaries = self._find_section_boundaries(lines)
        
        result["title"] = self._extract_title(lines, section_boundaries)
        
        for section_key, boundaries in section_boundaries.items():
            if section_key == "title":
                continue
                
            start_idx = boundaries["start"]
            end_idx = boundaries["end"]
            
            definition = self.section_definitions.get(section_key, {})
            inline_extract = definition.get("inline_extract", False)
            
            if section_key == "keywords":
                result["keywords"] = self._extract_keywords_from_boundary(
                    lines, start_idx, end_idx, inline_extract
                )
            elif section_key == "references":
                result["references"] = self._extract_references_from_boundary(
                    lines, start_idx, end_idx
                )
            elif section_key == "abstract":
                result["abstract"] = self._extract_abstract_from_boundary(
                    lines, start_idx, end_idx, inline_extract
                )
            else:
                content = self._extract_content_from_boundary(lines, start_idx, end_idx)
                result[section_key] = content
                
        return result
        
    def _find_section_boundaries(self, lines: List[str]) -> Dict[str, Dict[str, int]]:
        """查找所有章节的边界位置"""
        boundaries = {}
        
        header_positions = []
        
        for i, line in enumerate(lines):
            for section_key, definition in self.section_definitions.items():
                if self._is_section_header(line, section_key, definition):
                    header_positions.append({
                        "line_idx": i,
                        "section_key": section_key,
                        "line": line
                    })
                    break
                    
        header_positions = self._deduplicate_headers(header_positions)
        
        header_positions.sort(key=lambda x: x["line_idx"])
        
        for i, header in enumerate(header_positions):
            section_key = header["section_key"]
            start_idx = header["line_idx"]
            
            if i < len(header_positions) - 1:
                end_idx = header_positions[i + 1]["line_idx"] - 1
            else:
                end_idx = len(lines) - 1
                
            boundaries[section_key] = {
                "start": start_idx,
                "end": end_idx
            }
            
        return boundaries
        
    def _deduplicate_headers(self, headers: List[Dict]) -> List[Dict]:
        """去除重复的章节标题识别"""
        if not headers:
            return headers
            
        unique_headers = []
        seen_sections = set()
        
        for header in headers:
            section_key = header["section_key"]
            if section_key not in seen_sections:
                seen_sections.add(section_key)
                unique_headers.append(header)
                
        return unique_headers
        
    def _is_section_header(self, line: str, section_key: str, definition: Dict) -> bool:
        """判断一行是否是某个章节的标题"""
        patterns = definition.get("patterns", [])
        
        line_stripped = line.strip()
        
        for pattern in patterns:
            try:
                if re.match(pattern, line_stripped, re.IGNORECASE):
                    return True
            except:
                pass
                
        if self._is_likely_section_header(line_stripped, definition.get("keywords", [])):
            return True
            
        return False
        
    def _is_likely_section_header(self, line: str, keywords: List[str]) -> bool:
        """判断一行是否可能是章节标题（模糊匹配）"""
        line_lower = line.lower()
        line_stripped = line.strip()
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            
            if keyword_lower not in line_lower:
                continue
                
            if len(line_stripped) <= len(keyword) + 15:
                if re.match(r'^[一二三四五六七八九十]+[、.．]', line_stripped):
                    return True
                if re.match(r'^\d+[、.．]', line_stripped):
                    return True
                if re.match(r'^[（(]\d+[）)]', line_stripped):
                    return True
                if re.match(r'^【[^】]+】', line_stripped):
                    return True
                        
        return False
        
    def _extract_title(self, lines: List[str], boundaries: Dict[str, Dict[str, int]]) -> str:
        """提取标题"""
        if "title" in boundaries:
            start_idx = boundaries["title"]["start"]
            line = lines[start_idx]
            
            title_patterns = [
                r'^[一二三四五六七八九十]+[、.．]\s*题目[：:：]?\s*(.+)$',
                r'^\d+[、.．]\s*题目[：:：]?\s*(.+)$',
                r'^题目[：:：]\s*(.+)$',
                r'^论文题目[：:：]\s*(.+)$',
                r'^【题目】\s*(.+)$',
            ]
            
            for pattern in title_patterns:
                match = re.search(pattern, line)
                if match:
                    if match.groups():
                        title = match.group(1).strip()
                        if title:
                            return title
                            
            next_idx = start_idx + 1
            if next_idx < len(lines) and not self._is_any_section_header(lines[next_idx]):
                return lines[next_idx].strip()
                
        for i, line in enumerate(lines[:10]):
            if len(line) > 5 and len(line) < 100:
                if not re.search(r'[。；：，、.!?]$', line):
                    if not self._is_any_section_header(line):
                        has_chinese = bool(re.search(r'[\u4e00-\u9fff]', line))
                        if has_chinese:
                            return line
                            
        if lines:
            return lines[0]
            
        return ""
        
    def _is_any_section_header(self, line: str) -> bool:
        """判断一行是否是任何章节的标题"""
        for section_key, definition in self.section_definitions.items():
            if self._is_section_header(line, section_key, definition):
                return True
        return False
        
    def _extract_abstract_from_boundary(self, lines: List[str], start_idx: int, 
                                        end_idx: int, inline_extract: bool = False) -> str:
        """从边界中提取摘要内容"""
        if start_idx >= len(lines):
            return ""
            
        header_line = lines[start_idx]
        content_lines = []
        
        if inline_extract:
            inline_patterns = [
                r'^摘要[：:：]\s*(.+)$',
                r'^【摘要】[：:：]?\s*(.+)$',
            ]
            
            for pattern in inline_patterns:
                match = re.match(pattern, header_line)
                if match:
                    inline_content = match.group(1).strip()
                    if inline_content and len(inline_content) > 10:
                        return inline_content
                    
        for i in range(start_idx + 1, min(end_idx + 1, len(lines))):
            line = lines[i]
            
            if not self._is_any_section_header(line):
                if not self._is_likely_next_section(line):
                    content_lines.append(line)
                else:
                    break
                    
        return '\n'.join(content_lines).strip()
        
    def _extract_keywords_from_boundary(self, lines: List[str], start_idx: int, 
                                         end_idx: int, inline_extract: bool = False) -> List[str]:
        """从边界中提取关键词"""
        keywords = []
        
        if start_idx >= len(lines):
            return keywords
            
        header_line = lines[start_idx]
        
        if inline_extract:
            inline_patterns = [
                r'^关键词[：:：]\s*(.+)$',
                r'^关键字[：:：]\s*(.+)$',
                r'^【关键词】[：:：]?\s*(.+)$',
            ]
            
            for pattern in inline_patterns:
                match = re.match(pattern, header_line)
                if match:
                    keyword_str = match.group(1).strip()
                    if keyword_str:
                        keywords = self._split_keywords(keyword_str)
                        if keywords:
                            return keywords
                        
        for i in range(start_idx + 1, min(end_idx + 1, len(lines))):
            line = lines[i]
            if not self._is_any_section_header(line):
                extracted = self._split_keywords(line)
                if extracted:
                    keywords.extend(extracted)
                    
        return list(set(keywords))
        
    def _split_keywords(self, text: str) -> List[str]:
        """分割关键词字符串"""
        separators = ['；', ';', '，', ',', ' ', '、']
        
        for sep in separators:
            if sep in text:
                keywords = [k.strip() for k in text.split(sep) if k.strip()]
                if len(keywords) >= 2:
                    return keywords
                    
        words = text.split()
        if len(words) >= 2:
            return [w.strip() for w in words if w.strip()]
            
        if text:
            return [text.strip()]
            
        return []
        
    def _extract_content_from_boundary(self, lines: List[str], start_idx: int, end_idx: int) -> str:
        """从边界中提取章节内容"""
        if start_idx >= len(lines):
            return ""
            
        content_lines = []
        
        for i in range(start_idx + 1, min(end_idx + 1, len(lines))):
            line = lines[i]
            
            if not self._is_any_section_header(line):
                content_lines.append(line)
                    
        return '\n'.join(content_lines).strip()
        
    def _is_likely_next_section(self, line: str) -> bool:
        """判断一行是否可能是下一个章节的标题"""
        if re.match(r'^[一二三四五六七八九十]+[、.．]', line):
            return True
        if re.match(r'^\d+[、.．]\s*\S', line):
            if not re.match(r'^\d+\.\d+', line):
                return True
        if re.match(r'^[（(]\d+[）)]', line):
            return True
        if re.match(r'^第[一二三四五六七八九十\d]+[章节]', line):
            return True
            
        return False
        
    def _extract_references_from_boundary(self, lines: List[str], start_idx: int, end_idx: int) -> List[str]:
        """从边界中提取参考文献"""
        references = []
        current_ref = ""
        
        for i in range(start_idx + 1, min(end_idx + 1, len(lines))):
            line = lines[i]
            
            ref_start_patterns = [
                r'^\[\d+\]',
                r'^\d+\.',
                r'^【\d+】',
            ]
            
            is_new_ref = False
            for pattern in ref_start_patterns:
                if re.match(pattern, line):
                    is_new_ref = True
                    break
                    
            if is_new_ref:
                if current_ref:
                    references.append(current_ref.strip())
                current_ref = line
            elif line.strip() and not self._is_any_section_header(line):
                if current_ref:
                    current_ref += " " + line
                else:
                    current_ref = line
                    
        if current_ref:
            references.append(current_ref.strip())
            
        return references
        
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """获取文件基本信息"""
        path = Path(file_path)
        
        return {
            "name": path.name,
            "size": path.stat().st_size if path.exists() else 0,
            "extension": path.suffix.lower(),
            "path": str(path.absolute())
        }
