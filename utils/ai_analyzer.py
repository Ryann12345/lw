import os
import json
from typing import Dict, Any, Optional, List
from pathlib import Path
import re


class AIAnalyzer:
    """AI分析器 - 支持多种免费AI后端
    
    支持的AI后端：
    1. Ollama 本地模型（免费，需要本地安装）
    2. 本地规则库（免费兜底，无需网络）
    
    配置文件：config/ai_config.json
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "config",
            "ai_config.json"
        )
        
        self.config = self._load_config()
        self.current_backend = self.config.get("default_backend", "local")
        self.backend_status = {}
        
        self._init_backends()
        
        self.local_rules = self._init_local_rules()
        
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            "default_backend": "local",
            "backends": {
                "ollama": {
                    "enabled": True,
                    "base_url": "http://localhost:11434",
                    "model": "",
                    "timeout": 60
                },
                "local": {
                    "enabled": True
                }
            }
        }
        
        config_dir = os.path.dirname(self.config_path)
        if config_dir and not os.path.exists(config_dir):
            os.makedirs(config_dir, exist_ok=True)
            
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception:
                pass
                
        return default_config
        
    def _save_config(self):
        """保存配置文件"""
        try:
            config_dir = os.path.dirname(self.config_path)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)
                
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
            
    def _init_backends(self):
        """初始化所有后端"""
        self.backend_status = {
            "ollama": {"available": False, "model": None, "error": None},
            "local": {"available": True, "model": "local_rules", "error": None}
        }
        
        if self.config["backends"]["ollama"]["enabled"]:
            self._check_ollama_available()
            
    def _check_ollama_available(self) -> bool:
        """检查Ollama是否可用"""
        try:
            import requests
            
            base_url = self.config["backends"]["ollama"]["base_url"]
            timeout = self.config["backends"]["ollama"]["timeout"]
            
            response = requests.get(f"{base_url}/api/tags", timeout=timeout)
            if response.status_code == 200:
                data = response.json()
                models = data.get("models", [])
                
                if len(models) > 0:
                    model_name = self.config["backends"]["ollama"].get("model", "")
                    
                    if not model_name or model_name not in [m["name"] for m in models]:
                        model_name = models[0]["name"]
                        self.config["backends"]["ollama"]["model"] = model_name
                        
                    self.backend_status["ollama"] = {
                        "available": True,
                        "model": model_name,
                        "error": None
                    }
                    return True
                else:
                    self.backend_status["ollama"] = {
                        "available": False,
                        "model": None,
                        "error": "Ollama已安装但没有可用模型"
                    }
            else:
                self.backend_status["ollama"] = {
                    "available": False,
                    "model": None,
                    "error": f"Ollama服务返回错误状态码: {response.status_code}"
                }
        except Exception as e:
            self.backend_status["ollama"] = {
                "available": False,
                "model": None,
                "error": f"连接Ollama失败: {str(e)}"
            }
            
        return False
        
    def get_backend_info(self) -> Dict[str, Any]:
        """获取所有后端状态"""
        return {
            "current_backend": self.current_backend,
            "backends": self.backend_status,
            "config": self.config
        }
        
    def set_default_backend(self, backend: str):
        """设置默认后端"""
        if backend in self.backend_status:
            self.current_backend = backend
            self.config["default_backend"] = backend
            self._save_config()
            
    def test_backend(self, backend: str) -> Dict[str, Any]:
        """测试指定后端是否可用"""
        if backend == "ollama":
            available = self._check_ollama_available()
            return {
                "success": available,
                "message": "Ollama连接成功" if available else self.backend_status["ollama"]["error"],
                "model": self.backend_status["ollama"]["model"]
            }
        elif backend == "local":
            return {
                "success": True,
                "message": "本地规则库始终可用",
                "model": "local_rules"
            }
        else:
            return {
                "success": False,
                "message": f"未知的后端类型: {backend}",
                "model": None
            }
            
    def configure_ollama(self, base_url: str = None, model: str = None):
        """配置Ollama"""
        if base_url:
            self.config["backends"]["ollama"]["base_url"] = base_url
        if model:
            self.config["backends"]["ollama"]["model"] = model
            
        self._save_config()
        return self._check_ollama_available()
        
    def is_available(self) -> bool:
        """检查当前后端是否可用"""
        return self.backend_status.get(self.current_backend, {}).get("available", False)
        
    def _init_local_rules(self) -> Dict[str, Any]:
        """初始化本地规则库"""
        return {
            "缺项": {
                "explanation": """【问题解释】

这是一个**结构性缺项问题**，指论文材料中缺少了学术规范要求的必要章节或部分。

在学术论文撰写中，不同类型的文档有其固定的结构要求：

📋 开题报告通常需要：
- 标题（明确研究主题）
- 摘要（概括研究全貌）
- 研究内容（具体研究什么）
- 进度安排（时间规划）
- 参考文献（学术依据）

📋 任务书通常需要：
- 标题
- 研究内容
- 进度安排
- 研究目标

📋 论文通常需要：
- 标题
- 摘要
- 关键词
- 研究内容
- 参考文献

缺少必需的部分会导致文档不完整，影响评审人员对研究工作的全面了解。""",
                "risk": """【风险说明】

⚠️ 高风险影响：

1. **学术不规范风险**
   - 缺项会被认为是学术态度不严谨的表现
   - 可能被质疑研究者的专业素养

2. **评审受阻风险**
   - 评审人员可能因信息不完整而延缓评审
   - 严重缺项可能直接否决开题或答辩

3. **逻辑缺失风险**
   - 缺少必要部分会导致论文逻辑链条断裂
   - 读者无法理解研究的来龙去脉

4. **具体场景风险**
   - 开题报告缺项 → 开题不通过，延误研究进度
   - 论文缺项 → 影响答辩成绩，甚至延期毕业
   - 任务书缺项 → 指导老师无法准确把握研究方向""",
                "suggestion": """【修改建议】

✅ 立即修复步骤：

第一步：确认文档类型对应的必需章节

| 文档类型 | 必需章节 |
|---------|---------|
| 开题报告 | 标题、摘要、研究内容、进度安排、参考文献 |
| 任务书 | 标题、研究内容、进度安排、研究目标 |
| 论文 | 标题、摘要、关键词、研究内容、参考文献 |

第二步：补充缺失内容的具体要求

📝 摘要（200-500字）
- 研究目的（为什么做）
- 研究方法（怎么做）
- 主要结果（得到什么）
- 核心结论（意义何在）

🔑 关键词（3-5个）
- 从论文标题、摘要、正文核心内容提取
- 使用规范的学术术语
- 避免自造词汇

📚 研究内容
- 分点列出（建议3-5点）
- 每点明确具体研究任务
- 说明要解决的具体问题

📅 进度安排
- 列出各个阶段的时间节点
- 明确各阶段主要任务和交付物
- 设置关键里程碑

📖 参考文献
- 至少10篇（本科）或30篇（硕士）
- 近3年文献占30%以上
- 格式统一（建议GB/T 7714-2015）
- 类型平衡（期刊、专著、会议等）

第三步：格式规范检查

□ 使用学校或期刊规定的格式模板
□ 章节标题使用统一的编号格式
□ 字体、字号、行距、页边距符合要求
□ 参考文献格式统一规范

✅ 长期预防措施：

1. 使用文档模板
   - 从学校获取官方模板
   - 模板中预设所有必需章节

2. 建立检查清单
   - 提交前对照清单逐一检查
   - 建议使用自动化检查工具（如本软件）

3. 版本管理
   - 每次修改后同步所有相关文档
   - 保留历史版本以便追溯"""
            },
            "格式问题": {
                "explanation": """【问题解释】

这是一个**格式规范问题**，指论文材料在排版、字数、格式等方面不符合学术规范要求。

学术论文有严格的格式规范，包括：

📏 内容规范：
- 标题长度（建议10-30字）
- 摘要字数（建议200-500字）
- 关键词数量（建议3-5个）
- 参考文献数量（建议10篇以上）

📐 排版规范：
- 字体、字号要求
- 行距、段间距要求
- 页边距、页眉页脚
- 章节编号格式

格式问题虽然不影响内容本身，但会影响：
1. 学术印象 → 第一印象不佳
2. 阅读体验 → 增加阅读难度
3. 合规审查 → 可能被视为不规范""",
                "risk": """【风险说明】

⚠️ 中低风险影响：

1. **印象分扣分风险**
   - 评审人员可能因格式问题降低整体评价
   - 虽不影响实质内容，但影响主观印象

2. **退修风险**
   - 某些学术期刊可能因格式问题直接退修
   - 需要花费额外时间修改

3. **时间成本风险**
   - 格式问题需要反复修改
   - 浪费宝贵的时间资源

4. **具体场景风险**
   - 摘要过短 → 无法完整传达研究核心信息
   - 关键词过多/过少 → 影响文献检索和分类
   - 参考文献过少 → 缺乏足够的学术支撑""",
                "suggestion": """【修改建议】

✅ 立即修复步骤：

📌 标题规范优化

建议长度：10-30字

标题应包含：
- 研究对象（研究什么）
- 研究方法（用什么方法）
- 研究主题（核心内容）

避免使用：
- 过于笼统的词汇（如"研究"、"分析"单独使用）
- 不必要的缩略语
- 过长的修饰语

示例：
❌ 不好："关于深度学习的研究"
✅ 好："基于改进卷积神经网络的图像识别技术研究"

📌 摘要规范优化

建议长度：200-500字

必备四要素：
1. 研究目的 → 为什么做这个研究
2. 研究方法 → 用什么方法做
3. 主要结果 → 得到了什么发现
4. 核心结论 → 有什么意义

语言要求：
- 简洁、准确、客观
- 避免使用第一人称
- 不引用参考文献

📌 关键词规范优化

建议数量：3-5个

选择原则：
1. 从论文标题中提取
2. 从摘要核心内容提取
3. 从正文关键主题提取

规范要求：
- 使用规范的学术术语
- 避免自造词汇
- 中英文关键词对应

📌 参考文献规范优化

建议数量：
- 本科论文：10篇以上
- 硕士论文：30篇以上
- 博士论文：50篇以上

时效要求：
- 近3年文献占30%以上
- 包含经典文献和最新研究

格式标准（GB/T 7714-2015）：

期刊论文：
[序号] 作者. 题名[J]. 刊名, 年, 卷(期): 起止页码.

专著：
[序号] 作者. 书名[M]. 出版地: 出版者, 年.

会议论文：
[序号] 作者. 题名[C]//会议名称, 会议地点, 会议日期. 出版地: 出版者, 年: 起止页码.

✅ 长期预防措施：

1. 使用参考文献管理工具
   - Zotero（免费开源）
   - EndNote
   - NoteExpress

2. 建立格式检查清单
   □ 标题长度适中
   □ 摘要字数达标
   □ 关键词数量规范
   □ 参考文献格式统一
   □ 整体排版符合要求

3. 使用学校模板
   - 直接使用学校提供的Word模板
   - 模板已预设格式要求"""
            },
            "标题不一致": {
                "explanation": """【问题解释】

这是一个**跨文档一致性问题**，指不同文档（开题报告、任务书、论文等）之间的标题存在显著差异。

在学术研究过程中，以下文档应该保持标题一致性：

📄 开题报告 → 研究计划的正式启动
📄 任务书 → 研究任务的正式下达
📄 论文 → 研究成果的最终呈现
📄 中期报告 → 研究进展的中期汇报

这些文档描述的是**同一个研究项目**，标题不一致可能表示：

🔴 研究方向发生了重大变更但未及时更新
🔴 文档撰写时的疏忽或复制粘贴错误
🔴 研究过程中偏离了原始研究计划
🔴 不同阶段对研究内容的理解不同

标题不一致是一个需要重视的问题，因为它可能影响评审人员对研究连贯性的判断。""",
                "risk": """【风险说明】

⚠️ 高风险影响：

1. **研究连贯性质疑
   - 评审人员可能怀疑研究过程是否连贯
   - 认为研究者是否按照原始计划执行

2. **研究变更疑问
   - 可能被认为研究方向发生了未经批准的变更
   - 需要提供变更说明和审批手续

3. **学术诚信风险
   - 严重不一致可能被认为是学术不端的表现
   - 质疑研究者的学术态度

4. **审批受阻风险
   - 可能导致开题、答辩等环节审批不通过
   - 需要额外的解释和说明

5. **具体场景风险**
   - 开题报告与论文标题不一致 → 被认为偏离了开题计划
   - 任务书与论文标题不一致 → 被认为未完成任务书要求
   - 多文档标题差异过大 → 影响最终答辩成绩""",
                "suggestion": """【修改建议】

✅ 立即修复步骤：

第一步：收集所有相关文档

列出需要检查的文档：
□ 开题报告
□ 任务书
□ 论文（初稿/终稿）
□ 中期报告（如有）
□ 其他相关材料

第二步：确定标准标题

选择原则：
1. 优先选择**最新版本**的标题（通常以论文标题为准）
2. 或选择**开题报告批准**的标题作为标准
3. 确保标题准确反映当前研究内容

第三步：统一所有文档标题

操作步骤：
1. 打开每个文档
2. 找到标题位置
3. 修改为一致的标题
4. 检查页眉、页脚、目录中的标题是否一致

第四步：如研究方向确有变更

如果研究方向确实发生了重大变更，需要：

📋 准备《研究方向变更说明》
说明应包含：
1. 变更原因 → 为什么要变更
2. 变更内容 → 具体变更了什么
3. 影响分析 → 对研究进度、内容的影响
4. 应对措施 → 如何调整计划
5. 指导老师意见 → 签字确认

✅ 预防措施：

📌 建立文档版本管理机制

建议：
1. 使用版本号命名（如"论文_v1.0.docx"）
2. 记录每次修改的内容
3. 保留历史版本以便追溯

📌 同步修改机制

每次修改标题后：
1. 检查所有相关文档
2. 同步更新所有文档的标题
3. 记录修改时间和原因

📌 使用文档模板

建议：
1. 使用学校提供的统一模板
2. 模板中预设标题位置
3. 减少手动复制粘贴的错误

📌 提交前一致性检查

检查清单：
□ 所有文档标题完全一致
□ 页眉、页脚中的标题一致
□ 目录中的标题一致
□ 如标题有变更，已准备书面说明
□ 变更说明已获指导老师确认"""
            },
            "研究内容冲突": {
                "explanation": """【问题解释】

这是一个**内容一致性问题**，指不同文档中对研究内容的描述存在差异或冲突。

研究内容是学术研究的**核心**，应该在所有相关文档中保持一致。

📋 研究内容应包含：
1. 具体研究问题 → 要解决什么问题
2. 研究方法 → 用什么方法解决
3. 技术路线 → 具体实施步骤
4. 预期成果 → 期望得到什么

研究内容冲突可能表示：

🔴 文档撰写时的疏忽
🔴 研究计划在执行过程中发生了变化
🔴 不同阶段对研究内容的理解不同
🔴 复制粘贴时的错误

研究内容冲突会影响评审人员对研究完整性和连贯性的判断。""",
                "risk": """【风险说明】

⚠️ 中风险影响：

1. **研究完整性质疑
   - 评审人员可能怀疑研究计划是否完整
   - 认为研究者对研究内容理解不清晰

2. **执行能力疑问
   - 可能被认为无法有效执行研究计划
   - 质疑研究者的规划能力

3. **逻辑混乱印象
   - 不同描述会给人造成逻辑混乱的感觉
   - 影响评审人员对研究的整体评价

4. **答辩风险
   - 可能在答辩时被质疑研究内容的一致性
   - 需要额外的解释和说明

5. **具体场景风险
   - 开题报告与论文研究内容不一致 → 被认为偏离了开题计划
   - 任务书与论文研究内容不一致 → 被认为未完成任务书要求
   - 前后描述矛盾 → 影响最终成绩评定""",
                "suggestion": """【修改建议】

✅ 立即修复步骤：

第一步：收集所有相关文档的研究内容描述

创建对比表格：

| 文档类型 | 研究内容描述 | 关键词 |
|---------|------------|--------|
| 开题报告 | | |
| 任务书 | | |
| 论文 | | |
| 其他 | | |

第二步：进行内容对比分析

分析要点：
1. 列出各文档中描述的研究要点
2. 标记出存在差异的部分
3. 分析差异产生的原因

第三步：统一研究内容描述

选择标准：
1. 选择最准确、最完整的描述作为标准
2. 或整合各版本的优点形成统一描述
3. 确保描述与实际研究内容一致

统一原则：
- 使用统一的术语和概念
- 保持逻辑结构一致
- 采用相同的编号方式
- 确保详细程度相当

第四步：如研究内容确有变更

准备《研究内容变更说明》：

📋 说明应包含：
1. 变更原因 → 为什么要变更
   - 发现了更有价值的研究方向？
   - 原研究内容不可行？
   - 有了新的研究思路？

2. 变更内容 → 具体变更了什么
   - 增加了什么内容？
   - 删除了什么内容？
   - 修改了什么内容？

3. 影响分析 → 对研究的影响
   - 对研究进度的影响？
   - 对研究内容的影响？
   - 对预期成果的影响？

4. 应对措施 → 如何调整
   - 如何调整研究计划？
   - 如何保证研究质量？
   - 如何与指导老师沟通？

5. 指导老师确认 → 签字同意

✅ 长期预防措施：

📌 建立研究内容文档

建议：
1. 创建一个"研究内容 master文档"
2. 所有文档引用这个master文档
3. 修改时只修改master文档

📌 统一表述规范

建议：
1. 使用统一的术语表
2. 定义核心概念
3. 避免使用模糊词汇

📌 定期内容审核

建议：
1. 每次修改研究内容后
2. 检查所有相关文档
3. 同步更新所有文档

📌 提交前检查清单

□ 所有文档研究内容描述一致
□ 关键词汇和术语统一
□ 逻辑结构和编号方式一致
□ 如确有变更，已准备书面说明
□ 变更说明已获指导老师确认"""
            },
            "进度安排不一致": {
                "explanation": """【问题解释】

这是一个**时间规划一致性问题**，指不同文档中对研究进度安排的描述存在差异。

进度安排是研究计划的**重要组成部分**，应该在开题报告、任务书等文档中保持一致。

📋 进度安排应包含：
1. 时间节点 → 各阶段开始和结束时间
2. 主要任务 → 各阶段要完成什么
3. 交付物 → 各阶段产出什么
4. 里程碑 → 关键检查点

进度安排不一致可能表示：

🔴 研究计划在执行过程中进行了调整
🔴 文档撰写时的疏忽
🔴 对时间节点的理解不同
🔴 实际进度与计划存在偏差

进度安排不一致会影响评审人员对研究可行性和时间管理能力的判断。""",
                "risk": """【风险说明】

⚠️ 中风险影响：

1. **时间管理能力质疑
   - 评审人员可能怀疑研究者的时间规划能力
   - 认为研究者对研究进度缺乏掌控

2. **可行性疑问
   - 可能被认为研究计划不够严谨
   - 质疑研究是否能按时完成

3. **进度跟踪困难
   - 不一致的进度安排无法有效跟踪实际进度
   - 难以判断是否按时完成

4. **延期风险
   - 混乱的进度安排可能导致研究延期
   - 无法及时发现进度偏差

5. **具体场景风险
   - 开题报告与任务书进度不一致 → 可能影响开题审批
   - 计划进度与实际进度偏差过大 → 可能被认为研究失控
   - 时间节点描述模糊 → 无法有效进行进度管理""",
                "suggestion": """【修改建议】

✅ 立即修复步骤：

第一步：收集所有相关文档的进度安排

创建对比表格：

| 文档类型 | 时间节点 | 主要任务 | 交付物 |
|---------|---------|---------|--------|
| 开题报告 | | | |
| 任务书 | | | |
| 其他 | | | |

第二步：进行时间节点对比

分析要点：
1. 列出各阶段的开始和结束时间
2. 标记出存在差异的时间节点
3. 分析差异产生的原因

第三步：统一进度安排

选择标准：
1. 选择最合理的时间规划作为标准
2. 确保各阶段时间分配合理
3. 考虑可能的延期风险，设置缓冲时间

时间分配建议（以10个月为例）：

| 阶段 | 时间 | 主要任务 |
|-----|------|---------|
| 第一阶段 | 第1-2个月 | 文献调研和理论学习 |
| 第二阶段 | 第3-4个月 | 理论研究和模型分析 |
| 第三阶段 | 第5-6个月 | 算法改进和实验设计 |
| 第四阶段 | 第7-8个月 | 实验验证和结果分析 |
| 第五阶段 | 第9-10个月 | 系统实现和论文撰写 |

第四步：规范进度安排的表述

表述原则：
- 使用统一的时间格式
  - 格式1："第1-2个月"
  - 格式2："2024年1月-2月"
- 明确各阶段的主要任务和交付物
- 设置关键里程碑节点
- 考虑节假日等因素

第五步：建立进度跟踪机制

建议：
1. 定期（建议每月）检查实际进度与计划的偏差
2. 如偏差超过10%，分析原因并采取纠正措施
3. 如需调整进度计划，应及时更新所有文档并说明原因

✅ 长期预防措施：

📌 使用项目管理工具

建议：
1. 使用甘特图展示进度
2. 使用项目管理软件（如Microsoft Project、免费的GanttProject）
3. 建立进度跟踪表

📌 定期进度评审

建议：
1. 每月进行进度评审
2. 记录实际进度与计划的对比
3. 及时调整计划

📌 缓冲时间设置

建议：
1. 每个阶段设置10-15%的缓冲时间
2. 考虑可能的延期因素
3. 避免时间安排过于紧张

📌 提交前检查清单

□ 所有文档进度安排时间节点一致
□ 各阶段任务描述清晰明确
□ 时间分配合理，考虑缓冲时间
□ 建立了进度跟踪和调整机制
□ 如确有调整，已准备书面说明"""
            },
            "内容重复": {
                "explanation": """【问题解释】

这是一个**内容重复检测问题**，指不同文档或同一文档不同部分之间存在过度相似的内容。

内容重复需要区分两种情况：

✅ **合理重复**（可以接受）：
- 研究目标在不同文档中保持一致
- 核心概念在不同文档中重复出现
- 研究背景在相关文档中提及

❌ **过度重复**（需要关注）：
- 完全复制粘贴
- 缺乏针对不同文档需求的调整
- 同一文档内的重复表述

过度重复可能表示：

🔴 文档撰写时的偷懒行为
🔴 对不同文档的功能定位理解不清
🔴 缺乏对内容的深度思考和加工

虽然内容重复本身不构成学术不端，但会影响文档质量和评审印象。""",
                "risk": """【风险说明】

⚠️ 低中风险影响：

1. **文档质量质疑
   - 评审人员可能认为文档撰写不够认真
   - 怀疑研究者的工作态度

2. **缺乏思考印象
   - 过度重复可能被认为缺乏独立思考
   - 只是机械地复制粘贴

3. **功能定位模糊
   - 不同文档应有不同的侧重点
   - 重复内容说明对文档功能理解不清

4. **阅读体验差
   - 重复内容会增加阅读负担
   - 影响评审人员的阅读体验

5. **具体场景风险
   - 摘要与研究内容过度重复 → 说明摘要没有提炼核心信息
   - 开题报告与论文正文过度重复 → 说明没有根据不同阶段调整内容
   - 同一文档内重复 → 说明逻辑结构存在问题""",
                "suggestion": """【修改建议】

✅ 立即修复步骤：

第一步：明确不同文档的功能定位

理解各文档的不同功能：

| 文档类型 | 主要功能 | 侧重点 |
|---------|---------|--------|
| 开题报告 | 阐述研究计划和可行性 | 为什么做、怎么做 |
| 任务书 | 明确研究任务和要求 | 要做什么、交付什么 |
| 论文正文 | 展示研究成果和过程 | 做了什么、得到什么 |
| 摘要 | 提炼全文核心内容 | 高度概括 |

第二步：针对不同文档调整内容

调整原则：

📝 开题报告 → 研究计划
- 强调研究背景和意义
- 详细阐述研究方法和技术路线
- 说明预期成果和创新点

📝 任务书 → 任务下达
- 明确具体研究任务
- 明确交付物要求
- 明确时间节点

📝 论文正文 → 成果展示
- 详细描述研究过程
- 展示实验结果和分析
- 讨论研究意义和展望

📝 摘要 vs 研究内容

| 维度 | 摘要 | 研究内容 |
|-----|------|---------|
| 长度 | 200-500字 | 详细描述 |
| 内容 | 目的、方法、结果、结论 | 具体研究任务 |
| 详略 | 高度概括 | 详细展开 |

第三步：优化内容组织

同一文档内避免重复：
1. 建立清晰的逻辑层次
2. 每个部分有独特的贡献
3. 如确需提及已讨论内容，使用引用或简要概括

第四步：提升文档质量

建议：
1. 每篇文档都应独立成篇
2. 针对不同读者调整表述方式
3. 定期回顾和修订，确保内容的时效性和准确性

✅ 长期预防措施：

📌 建立文档功能清单

每个文档回答不同的问题：

开题报告回答：
- 为什么要做这个研究？
- 打算怎么做？
- 预期得到什么？

论文正文回答：
- 实际做了什么？
- 怎么做的？
- 得到了什么结果？
- 有什么意义？

📌 内容原创性检查

建议：
1. 撰写时思考：这部分内容在其他地方是否已经说过？
2. 如果重复，思考：是否需要重复？还是可以简要概括？

📌 文档撰写前规划

建议：
1. 明确文档的目标读者
2. 明确文档的主要目的
3. 规划文档的结构框架
4. 确定各部分的核心内容

📌 提交前检查清单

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
            issue_type: 问题类型
            description: 问题描述
            severity: 严重程度
            location: 问题位置
            doc_type: 文档类型
            
        Returns:
            包含explanation、risk、suggestion、source的字典
        """
        backends_to_try = [self.current_backend]
        
        if self.current_backend != "local":
            backends_to_try.append("local")
            
        for backend in backends_to_try:
            if backend == "ollama" and self.backend_status["ollama"]["available"]:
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
                    continue
                    
            elif backend == "local":
                return self._analyze_with_local_rules(
                    issue_type=issue_type,
                    description=description,
                    severity=severity
                )
                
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
        
        base_url = self.config["backends"]["ollama"]["base_url"]
        model = self.backend_status["ollama"]["model"]
        timeout = self.config["backends"]["ollama"]["timeout"]
        
        severity_cn = {"高": "高风险", "中": "中风险", "低": "低风险"}.get(severity, severity)
        
        prompt = f"""你是一位专业的学术论文评审专家。请分析以下论文材料合规检查中发现的问题，并提供专业的分析建议。

【问题信息】
- 问题类型：{issue_type}
- 问题描述：{description}
- 严重程度：{severity_cn}
- 问题位置：{location}
- 文档类型：{doc_type}

【输出要求】

请以JSON格式输出，包含以下三个字段：

1. "explanation": 对这个问题的深度解释
   - 说明这个问题是什么
   - 为什么会出现这个问题
   - 在学术规范中的重要性
   - 使用简洁、易懂的语言

2. "risk": 详细说明这个问题可能带来的风险和影响
   - 学术评审方面的影响
   - 论文质量方面的影响
   - 时间成本方面的影响
   - 分点列出，清晰明了

3. "suggestion": 提供具体、可操作的修改建议
   - 立即修复的具体步骤
   - 长期预防的措施
   - 检查清单
   - 使用清晰的标题和分点

请确保输出是严格的JSON格式，不要包含其他内容。使用中文回答。"""

        try:
            response = requests.post(
                f"{base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "num_ctx": 4096
                    }
                },
                timeout=timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get("response", "")
                
                result = self._parse_ai_response(response_text)
                if result:
                    result["source"] = f"ollama:{model}"
                    return result
                    
        except Exception:
            pass
            
        return None
        
    def _parse_ai_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """解析AI响应，提取JSON内容"""
        try:
            json_match = response_text
            
            if "```json" in response_text:
                parts = response_text.split("```json")
                if len(parts) > 1:
                    json_part = parts[1].split("```")[0].strip()
                    json_match = json_part
            elif "```" in response_text:
                parts = response_text.split("```")
                if len(parts) > 1:
                    json_part = parts[1].split("```")[0].strip()
                    json_match = json_part
                    
            result = json.loads(json_match)
            
            if isinstance(result, dict):
                explanation = result.get("explanation", result.get("解释", "暂无详细解释"))
                risk = result.get("risk", result.get("风险", "暂无风险说明"))
                suggestion = result.get("suggestion", result.get("建议", "暂无修改建议"))
                
                return {
                    "explanation": str(explanation),
                    "risk": str(risk),
                    "suggestion": str(suggestion)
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
            "source": "local_rules"
        }
        
    def get_backend_info(self) -> Dict[str, Any]:
        """获取所有后端状态（兼容旧版API）"""
        is_available = self.backend_status.get(self.current_backend, {}).get("available", False)
        model = self.backend_status.get(self.current_backend, {}).get("model")
        
        if self.current_backend == "ollama" and is_available:
            description = f"Ollama本地模型 ({model})" if model else "Ollama本地模型"
        elif self.current_backend == "local":
            description = "本地规则库（免费兜底，始终可用）"
        else:
            description = "本地规则库（免费兜底）"
            
        return {
            "available": is_available,
            "backend": self.current_backend,
            "model": model,
            "description": description
        }
        
    def is_available(self) -> bool:
        """检查AI是否可用（兼容旧版API）"""
        return self.backend_status.get(self.current_backend, {}).get("available", False)
