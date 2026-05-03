import os
import json
from typing import Dict, Any, Optional
from pathlib import Path


class AIAnalyzer:
    """AI分析器 - 负责生成问题解释、修改建议和风险说明
    
    支持多种AI后端：
    1. Ollama 本地模型（免费，需要本地安装）
    2. 本地规则兜底（免费，无需网络）
    """
    
    def __init__(self):
        self.ai_available = False
        self.backend = "local"
        
        self._check_ollama_available()
        
        self.local_rules = self._init_local_rules()
        
    def _check_ollama_available(self) -> bool:
        """检查Ollama是否可用"""
        try:
            import requests
            
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                models = data.get("models", [])
                if len(models) > 0:
                    self.ai_available = True
                    self.backend = "ollama"
                    self.ollama_model = models[0]["name"]
                    return True
        except Exception:
            pass
            
        self.ai_available = False
        self.backend = "local"
        return False
        
    def is_available(self) -> bool:
        """检查AI是否可用"""
        return self.ai_available
        
    def _init_local_rules(self) -> Dict[str, Any]:
        """初始化本地规则库"""
        return {
            "缺项": {
                "explanation": """这是一个结构性缺项问题，指论文材料中缺少了必要的章节或部分。

在学术论文撰写规范中，不同类型的文档有其固定的结构要求。缺少必需的部分会导致文档不完整，影响评审人员对研究工作的全面了解。

常见的缺项问题包括：
- 缺少摘要：无法快速了解研究全貌
- 缺少关键词：不利于文献检索和分类
- 缺少研究内容：无法了解具体研究工作
- 缺少参考文献：缺乏学术依据支撑""",
                "risk": """【高风险影响】
1. 学术不规范：缺项会被认为是学术态度不严谨的表现
2. 评审受阻：评审人员可能因信息不完整而延缓或否决评审
3. 逻辑缺失：缺少必要部分会导致论文逻辑链条断裂
4. 查重影响：某些缺项可能影响学术不端检测系统的判断

【具体风险】
- 开题报告缺项：可能导致开题不通过，延误研究进度
- 论文缺项：可能影响答辩成绩，甚至导致延期毕业
- 任务书缺项：可能导致指导老师无法准确把握研究方向""",
                "suggestion": """【立即修复建议】

1. 确认文档类型对应的必需章节：
   - 开题报告：标题、摘要、研究内容、进度安排、参考文献
   - 任务书：标题、研究内容、进度安排、研究目标
   - 论文：标题、摘要、关键词、研究内容、参考文献

2. 补充缺失内容的具体要求：
   - 摘要：200-500字，包含研究目的、方法、结果、结论
   - 关键词：3-5个，使用规范学术术语
   - 研究内容：分点列出，每点明确具体研究任务
   - 参考文献：至少10篇，包含近年（近3年）文献

3. 格式规范建议：
   - 使用学校或期刊规定的格式模板
   - 章节标题使用统一的编号格式
   - 字体、行距、页边距符合规范要求

【检查清单】
□ 确认所有必需章节已存在
□ 每章节内容完整、符合字数要求
□ 格式符合学校/期刊规范
□ 参考文献格式统一（建议使用GB/T 7714标准）"""
            },
            "格式问题": {
                "explanation": """这是一个格式规范问题，指论文材料在排版、字数、格式等方面不符合学术规范要求。

学术论文有严格的格式规范，包括：
- 标题长度和格式
- 摘要字数要求
- 关键词数量规范
- 参考文献格式
- 字体、字号、行距等排版要求

格式问题虽然不影响内容本身，但会影响：
1. 学术印象：格式不规范会给评审人员留下不好的第一印象
2. 阅读体验：不规范的格式会增加阅读难度
3. 合规审查：某些格式问题可能被视为学术不规范""",
                "risk": """【中低风险影响】
1. 印象分扣分：评审人员可能因格式问题降低对论文的整体评价
2. 退修风险：某些学术期刊可能因格式问题直接退修
3. 时间成本：格式问题需要反复修改，浪费宝贵时间
4. 合规风险：严重格式问题可能被认为不符合学术规范

【具体风险】
- 标题过短：可能无法准确表达研究主题
- 摘要过短：无法完整传达研究核心信息
- 关键词过多/过少：影响文献检索和分类
- 参考文献过少：缺乏足够的学术支撑""",
                "suggestion": """【格式优化建议】

1. 标题规范：
   - 建议长度：10-30字
   - 应包含：研究对象、研究方法、研究主题
   - 避免使用：过于笼统的词汇（如"研究"、"分析"）、缩略语

2. 摘要规范：
   - 建议长度：200-500字
   - 必备要素：研究目的、研究方法、主要结果、核心结论
   - 语言要求：简洁、准确、客观

3. 关键词规范：
   - 建议数量：3-5个
   - 选择原则：从论文标题、摘要、正文核心内容中提取
   - 规范要求：使用规范的学术术语，避免自造词汇

4. 参考文献规范：
   - 建议数量：本科论文10篇以上，硕士30篇以上
   - 时效要求：近3年文献应占30%以上
   - 格式标准：建议使用GB/T 7714-2015格式
   - 类型平衡：包含期刊论文、专著、会议论文等多种类型

【检查清单】
□ 标题长度适中（10-30字）
□ 摘要字数达标（200-500字）
□ 关键词数量规范（3-5个）
□ 参考文献数量充足且格式统一
□ 整体排版符合学校/期刊要求"""
            },
            "标题不一致": {
                "explanation": """这是一个跨文档一致性问题，指不同文档（如开题报告、任务书、论文）之间的标题存在显著差异。

在学术研究过程中，开题报告、任务书、论文等文档应该保持标题的一致性，因为它们描述的是同一个研究项目。标题不一致可能表示：
1. 研究方向发生了重大变更但未及时更新所有文档
2. 文档撰写时的疏忽或复制粘贴错误
3. 研究过程中偏离了原始研究计划

标题不一致是一个需要重视的问题，因为它可能影响评审人员对研究连贯性的判断。""",
                "risk": """【高风险影响】
1. 研究连贯性质疑：评审人员可能怀疑研究过程是否连贯
2. 研究变更疑问：可能被认为研究方向发生了未经批准的变更
3. 学术诚信风险：严重不一致可能被认为是学术不端的表现
4. 审批受阻：可能导致开题、答辩等环节审批不通过

【具体风险】
- 开题报告与论文标题不一致：可能被认为偏离了开题计划
- 任务书与论文标题不一致：可能被认为未完成任务书要求
- 多文档标题差异过大：可能影响最终答辩成绩""",
                "suggestion": """【标题一致性修复建议】

1. 立即核对所有相关文档的标题：
   - 开题报告标题
   - 任务书标题
   - 论文（初稿/终稿）标题
   - 其他相关材料（如中期报告）标题

2. 确定标准标题：
   - 选择最新版本的标题作为标准（通常以论文标题为准）
   - 或选择开题报告批准的标题作为标准

3. 统一所有文档标题：
   - 将所有文档的标题修改为一致
   - 如确实需要变更标题，应准备书面说明

4. 如研究方向确有变更：
   - 准备《研究方向变更说明》
   - 说明变更原因、变更内容、对研究进度的影响
   - 征得指导老师同意并签字确认

【预防措施】
- 建立文档版本管理机制
- 每次修改标题后同步更新所有相关文档
- 使用文档模板，统一设置标题位置
- 提交前进行跨文档一致性检查

【检查清单】
□ 所有文档标题完全一致
□ 如标题有变更，已准备书面说明
□ 变更说明已获指导老师确认
□ 文档版本信息清晰可追溯"""
            },
            "研究内容冲突": {
                "explanation": """这是一个内容一致性问题，指不同文档中对研究内容的描述存在差异或冲突。

研究内容是学术研究的核心，应该在所有相关文档中保持一致。研究内容冲突可能表示：
1. 文档撰写时的疏忽
2. 研究计划在执行过程中发生了变化
3. 不同阶段对研究内容的理解不同
4. 复制粘贴时的错误

研究内容冲突会影响评审人员对研究完整性和连贯性的判断。""",
                "risk": """【中风险影响】
1. 研究完整性质疑：评审人员可能怀疑研究计划是否完整
2. 执行能力疑问：可能被认为无法有效执行研究计划
3. 逻辑混乱印象：不同描述会给人造成逻辑混乱的感觉
4. 答辩风险：可能在答辩时被质疑研究内容的一致性

【具体风险】
- 开题报告与论文研究内容不一致：可能被认为偏离了开题计划
- 任务书与论文研究内容不一致：可能被认为未完成任务书要求
- 前后描述矛盾：可能影响最终成绩评定""",
                "suggestion": """【研究内容一致性修复建议】

1. 收集所有相关文档的研究内容描述：
   - 开题报告中的研究内容
   - 任务书中的研究内容
   - 论文中的研究内容
   - 其他相关材料中的描述

2. 进行内容对比分析：
   - 列出各文档中描述的研究要点
   - 标记出存在差异的部分
   - 分析差异产生的原因

3. 统一研究内容描述：
   - 选择最准确、最完整的描述作为标准
   - 或整合各版本的优点形成统一描述
   - 将所有文档修改为一致的描述

4. 如研究内容确有变更：
   - 分析变更是否合理、必要
   - 准备《研究内容变更说明》
   - 说明变更原因、变更内容、对研究的影响
   - 征得指导老师同意

5. 规范研究内容的表述：
   - 使用统一的术语和概念
   - 保持逻辑结构一致
   - 采用相同的编号方式
   - 确保详细程度相当

【检查清单】
□ 所有文档研究内容描述一致
□ 关键词汇和术语统一
□ 逻辑结构和编号方式一致
□ 如确有变更，已准备书面说明
□ 变更说明已获指导老师确认"""
            },
            "进度安排不一致": {
                "explanation": """这是一个时间规划一致性问题，指不同文档中对研究进度安排的描述存在差异。

进度安排是研究计划的重要组成部分，应该在开题报告、任务书等文档中保持一致。进度安排不一致可能表示：
1. 研究计划在执行过程中进行了调整
2. 文档撰写时的疏忽
3. 对时间节点的理解不同
4. 实际进度与计划存在偏差

进度安排不一致会影响评审人员对研究可行性和时间管理能力的判断。""",
                "risk": """【中风险影响】
1. 时间管理能力质疑：评审人员可能怀疑研究者的时间规划能力
2. 可行性疑问：可能被认为研究计划不够严谨
3. 进度跟踪困难：不一致的进度安排无法有效跟踪实际进度
4. 延期风险：混乱的进度安排可能导致研究延期

【具体风险】
- 开题报告与任务书进度不一致：可能影响开题审批
- 计划进度与实际进度偏差过大：可能被认为研究失控
- 时间节点描述模糊：无法有效进行进度管理""",
                "suggestion": """【进度安排一致性修复建议】

1. 收集所有相关文档的进度安排：
   - 开题报告中的进度安排
   - 任务书中的进度安排
   - 研究计划中的时间节点
   - 实际执行的进度记录（如有）

2. 进行时间节点对比：
   - 列出各阶段的开始和结束时间
   - 标记出存在差异的时间节点
   - 分析差异产生的原因

3. 统一进度安排：
   - 选择最合理的时间规划作为标准
   - 确保各阶段时间分配合理
   - 考虑可能的延期风险，设置缓冲时间

4. 规范进度安排的表述：
   - 使用统一的时间格式（如"第1-2个月"或"2024年1月-2月"）
   - 明确各阶段的主要任务和交付物
   - 设置关键里程碑节点
   - 考虑节假日等因素

5. 建立进度跟踪机制：
   - 定期（建议每月）检查实际进度与计划的偏差
   - 如偏差超过10%，分析原因并采取纠正措施
   - 如需调整进度计划，应及时更新所有文档并说明原因

【检查清单】
□ 所有文档进度安排时间节点一致
□ 各阶段任务描述清晰明确
□ 时间分配合理，考虑缓冲时间
□ 建立了进度跟踪和调整机制
□ 如确有调整，已准备书面说明"""
            },
            "内容重复": {
                "explanation": """这是一个内容重复检测问题，指不同文档或同一文档不同部分之间存在过度相似的内容。

内容重复需要区分两种情况：
1. 合理重复：某些内容（如研究目标、核心概念）在不同文档中保持一致是正常的
2. 过度重复：完全复制粘贴、缺乏针对不同文档需求的调整

过度重复可能表示：
1. 文档撰写时的偷懒行为
2. 对不同文档的功能定位理解不清
3. 缺乏对内容的深度思考和加工

虽然内容重复本身不构成学术不端，但会影响文档质量和评审印象。""",
                "risk": """【低中风险影响】
1. 文档质量质疑：评审人员可能认为文档撰写不够认真
2. 缺乏思考印象：过度重复可能被认为缺乏独立思考
3. 功能定位模糊：不同文档应有不同的侧重点
4. 阅读体验差：重复内容会增加阅读负担

【具体风险】
- 摘要与研究内容过度重复：说明摘要没有提炼核心信息
- 开题报告与论文正文过度重复：说明没有根据不同阶段调整内容
- 同一文档内重复：说明逻辑结构存在问题""",
                "suggestion": """【内容重复问题优化建议】

1. 明确不同文档的功能定位：
   - 开题报告：阐述研究计划和可行性
   - 任务书：明确研究任务和要求
   - 论文正文：展示研究成果和过程
   - 摘要：提炼全文核心内容

2. 针对不同文档调整内容：
   - 同一主题在不同文档中应有不同的侧重点
   - 使用不同的表述方式，避免完全复制
   - 根据文档目的调整内容详略

3. 区分摘要与研究内容：
   - 摘要：简洁概括（200-500字），包含目的、方法、结果、结论
   - 研究内容：详细描述具体研究工作，分点列出，说明要解决的问题

4. 优化内容组织：
   - 同一文档内避免重复表述
   - 如确需提及已讨论的内容，使用引用或简要概括
   - 建立清晰的逻辑层次，每个部分有独特的贡献

5. 提升文档质量：
   - 每篇文档都应独立成篇，有其存在的价值
   - 针对不同读者（指导老师、评审专家）调整表述方式
   - 定期回顾和修订，确保内容的时效性和准确性

【检查清单】
□ 各文档功能定位清晰
□ 同一主题在不同文档中有不同侧重点
□ 摘要与研究内容区分明确
□ 同一文档内无不必要的重复
□ 内容表述方式多样，避免机械复制"""
            }
        }
        
    def analyze_issue(self, 
                      issue_type: str, 
                      description: str, 
                      severity: str, 
                      location: str, 
                      doc_type: str) -> Dict[str, Any]:
        """分析问题，生成解释、风险说明和修改建议
        
        Args:
            issue_type: 问题类型（如"缺项"、"格式问题"等）
            description: 问题描述
            severity: 严重程度（高/中/低）
            location: 问题位置
            doc_type: 文档类型
            
        Returns:
            包含explanation、risk、suggestion、source的字典
        """
        if self.ai_available and self.backend == "ollama":
            try:
                result = self._analyze_with_ollama(
                    issue_type=issue_type,
                    description=description,
                    severity=severity,
                    location=location,
                    doc_type=doc_type
                )
                if result:
                    return result
            except Exception:
                pass
                
        return self._analyze_with_local_rules(
            issue_type=issue_type,
            description=description,
            severity=severity
        )
        
    def _analyze_with_ollama(self,
                             issue_type: str,
                             description: str,
                             severity: str,
                             location: str,
                             doc_type: str) -> Optional[Dict[str, Any]]:
        """使用Ollama本地模型进行分析"""
        import requests
        
        prompt = f"""你是一位专业的学术论文评审专家。请分析以下论文材料合规检查中发现的问题，并提供专业的分析建议。

问题信息：
- 问题类型：{issue_type}
- 问题描述：{description}
- 严重程度：{severity}
- 问题位置：{location}
- 文档类型：{doc_type}

请以JSON格式输出，包含以下三个字段：
1. explanation: 对这个问题的深度解释，说明这个问题是什么、为什么会出现、在学术规范中的重要性
2. risk: 详细说明这个问题可能带来的风险和影响，包括学术评审、论文质量、时间成本等方面
3. suggestion: 提供具体、可操作的修改建议，包括立即修复步骤、长期预防措施、检查清单等

请确保输出是严格的JSON格式，不要包含其他内容。"""

        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": self.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get("response", "")
                
                result = self._parse_ai_response(response_text)
                if result:
                    result["source"] = "ollama"
                    return result
                    
        except Exception:
            pass
            
        return None
        
    def _parse_ai_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """解析AI响应，提取JSON内容"""
        try:
            json_match = response_text
            if "```json" in response_text:
                json_match = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                json_match = response_text.split("```")[1].split("```")[0].strip()
                
            result = json.loads(json_match)
            
            if isinstance(result, dict):
                explanation = result.get("explanation", result.get("解释", "暂无详细解释"))
                risk = result.get("risk", result.get("风险", "暂无风险说明"))
                suggestion = result.get("suggestion", result.get("建议", "暂无修改建议"))
                
                return {
                    "explanation": explanation,
                    "risk": risk,
                    "suggestion": suggestion
                }
        except Exception:
            pass
            
        return None
        
    def _analyze_with_local_rules(self,
                                   issue_type: str,
                                   description: str,
                                   severity: str) -> Dict[str, Any]:
        """使用本地规则库进行分析"""
        rules = self.local_rules.get(issue_type, self.local_rules.get("缺项", {}))
        
        severity_note = ""
        if severity == "高":
            severity_note = "\n\n⚠️ 【严重程度提示】此问题被标记为高风险，建议优先处理。"
        elif severity == "中":
            severity_note = "\n\n📋 【严重程度提示】此问题被标记为中风险，建议尽快处理。"
            
        return {
            "explanation": rules.get("explanation", "暂无详细解释。") + severity_note,
            "risk": rules.get("risk", "暂无风险说明。"),
            "suggestion": rules.get("suggestion", "暂无修改建议。"),
            "source": "local"
        }
        
    def get_backend_info(self) -> Dict[str, Any]:
        """获取当前使用的AI后端信息"""
        return {
            "available": self.ai_available,
            "backend": self.backend,
            "model": self.ollama_model if self.backend == "ollama" else "local_rules",
            "description": "Ollama本地模型" if self.ai_available else "本地规则库（免费兜底）"
        }
