import os
from pathlib import Path
from typing import Dict, Any, List, Optional
import re


class DocumentParser:
    """文档解析器 - 支持多种格式文档的解析和结构识别"""
    
    def __init__(self):
        # 定义各部分的关键词模式
        self.section_patterns = {
            "title": [
                r"^[一二三四五六七八九十]+、\s*题目[:：]?\s*(.+)$",
                r"^题目[:：]?\s*(.+)$",
                r"^【题目】\s*(.+)$",
                r"^论文题目[:：]?\s*(.+)$",
                r"^课题名称[:：]?\s*(.+)$"
            ],
            "abstract": [
                r"^[一二三四五六七八九十]+、\s*摘要[:：]?\s*$",
                r"^摘要[:：]?\s*$",
                r"^【摘要】\s*$",
                r"^内容摘要[:：]?\s*$"
            ],
            "keywords": [
                r"^[一二三四五六七八九十]+、\s*关键词[:：]?\s*(.+)$",
                r"^关键词[:：]?\s*(.+)$",
                r"^【关键词】\s*(.+)$"
            ],
            "research_content": [
                r"^[一二三四五六七八九十]+、\s*研究内容[:：]?\s*$",
                r"^研究内容[:：]?\s*$",
                r"^【研究内容】\s*$",
                r"^主要研究内容[:：]?\s*$",
                r"^研究的主要内容[:：]?\s*$"
            ],
            "schedule": [
                r"^[一二三四五六七八九十]+、\s*进度安排[:：]?\s*$",
                r"^进度安排[:：]?\s*$",
                r"^【进度安排】\s*$",
                r"^研究进度[:：]?\s*$",
                r"^时间安排[:：]?\s*$"
            ],
            "references": [
                r"^[一二三四五六七八九十]+、\s*参考文献[:：]?\s*$",
                r"^参考文献[:：]?\s*$",
                r"^【参考文献】\s*$"
            ],
            "research_goal": [
                r"^[一二三四五六七八九十]+、\s*研究目标[:：]?\s*$",
                r"^研究目标[:：]?\s*$",
                r"^【研究目标】\s*$",
                r"^研究目的[:：]?\s*$"
            ],
            "research_method": [
                r"^[一二三四五六七八九十]+、\s*研究方法[:：]?\s*$",
                r"^研究方法[:：]?\s*$",
                r"^【研究方法】\s*$"
            ]
        }
        
        # 终止关键词（用于判断一个部分的结束）
        self.stop_keywords = [
            "一、", "二、", "三、", "四、", "五、", "六、", "七、", "八、", "九、", "十、",
            "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.", "10.",
            "（1）", "（2）", "（3）", "（4）", "（5）",
            "参考文献", "研究内容", "研究方法", "研究目标", "进度安排", "摘要", "关键词"
        ]
        
    def parse(self, file_path: str) -> Dict[str, Any]:
        """解析文档，返回结构化内容"""
        path = Path(file_path)
        ext = path.suffix.lower()
        
        # 根据文件类型选择解析方法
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
            
            # 提取所有段落文本
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text.strip())
                    
            # 合并为完整文本
            text = '\n'.join(paragraphs)
            
            return self._extract_sections(text)
        except ImportError:
            # 如果没有安装python-docx，尝试用文本方式读取
            raise ImportError("请安装python-docx库：pip install python-docx")
            
    def _parse_doc(self, file_path: str) -> Dict[str, Any]:
        """解析旧版Word文档（.doc）"""
        try:
            # 尝试使用textract或其他方法
            # 由于.doc解析比较复杂，这里先尝试用docx库（可能失败）
            return self._parse_docx(file_path)
        except:
            # 尝试其他方法
            try:
                # 使用win32com（仅Windows）
                import win32com.client
                word = win32com.client.Dispatch("Word.Application")
                word.Visible = False
                
                doc = word.Documents.Open(os.path.abspath(file_path))
                text = doc.Content.Text
                doc.Close()
                word.Quit()
                
                return self._extract_sections(text)
            except:
                # 最后尝试读取为文本
                with open(file_path, 'rb') as f:
                    # 简单的二进制转文本，可能有乱码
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
            "full_text": text
        }
        
        # 按行分割
        lines = text.split('\n')
        lines = [line.strip() for line in lines if line.strip()]
        
        # 提取标题
        result["title"] = self._extract_title(lines)
        
        # 提取摘要
        result["abstract"] = self._extract_section(lines, "abstract")
        
        # 提取关键词
        result["keywords"] = self._extract_keywords(lines)
        
        # 提取研究内容
        result["research_content"] = self._extract_section(lines, "research_content")
        
        # 提取进度安排
        result["schedule"] = self._extract_section(lines, "schedule")
        
        # 提取参考文献
        result["references"] = self._extract_references(lines)
        
        # 提取研究目标
        result["research_goal"] = self._extract_section(lines, "research_goal")
        
        # 提取研究方法
        result["research_method"] = self._extract_section(lines, "research_method")
        
        return result
        
    def _extract_title(self, lines: List[str]) -> str:
        """提取标题"""
        # 首先尝试匹配标题模式
        for pattern in self.section_patterns["title"]:
            for line in lines:
                match = re.match(pattern, line)
                if match:
                    return match.group(1).strip()
                    
        # 如果没有找到明确的标题，尝试用前几行推断
        # 标题通常在文档开头，比较短，不含标点符号
        for i, line in enumerate(lines[:10]):
            if len(line) > 5 and len(line) < 50:
                # 检查是否符合标题特征
                if not re.search(r'[。；：，、]$', line):  # 不以标点结尾
                    if '：' not in line and ':' not in line:  # 不含冒号
                        return line
                        
        return ""
        
    def _extract_section(self, lines: List[str], section_key: str) -> str:
        """提取指定部分的内容"""
        patterns = self.section_patterns.get(section_key, [])
        if not patterns:
            return ""
            
        # 找到该部分的起始行
        start_index = -1
        for pattern in patterns:
            for i, line in enumerate(lines):
                if re.match(pattern, line):
                    start_index = i
                    break
            if start_index != -1:
                break
                
        if start_index == -1:
            return ""
            
        # 提取内容，直到遇到终止关键词
        content_lines = []
        for i in range(start_index + 1, len(lines)):
            line = lines[i]
            
            # 检查是否遇到终止关键词
            should_stop = False
            for keyword in self.stop_keywords:
                if line.startswith(keyword):
                    should_stop = True
                    break
                    
            if should_stop:
                break
                
            content_lines.append(line)
            
        return '\n'.join(content_lines)
        
    def _extract_keywords(self, lines: List[str]) -> List[str]:
        """提取关键词"""
        patterns = self.section_patterns["keywords"]
        
        for pattern in patterns:
            for line in lines:
                match = re.match(pattern, line)
                if match:
                    keywords_str = match.group(1).strip()
                    # 按常见分隔符分割
                    keywords = re.split(r'[，；;, ]+', keywords_str)
                    keywords = [k.strip() for k in keywords if k.strip()]
                    return keywords
                    
        return []
        
    def _extract_references(self, lines: List[str]) -> List[str]:
        """提取参考文献"""
        patterns = self.section_patterns["references"]
        
        # 找到参考文献部分的起始行
        start_index = -1
        for pattern in patterns:
            for i, line in enumerate(lines):
                if re.match(pattern, line):
                    start_index = i
                    break
            if start_index != -1:
                break
                
        if start_index == -1:
            return []
            
        # 提取参考文献列表
        references = []
        current_ref = ""
        
        for i in range(start_index + 1, len(lines)):
            line = lines[i]
            
            # 检查是否是新的参考文献条目（通常以[数字]或数字开头）
            if re.match(r'^\[\d+\]', line) or re.match(r'^\d+\.', line):
                if current_ref:
                    references.append(current_ref.strip())
                current_ref = line
            elif line.strip():
                current_ref += " " + line
                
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
