import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from ttkbootstrap import Style
from pathlib import Path
from typing import List, Dict, Any
import os
import threading

from utils.document_parser import DocumentParser
from utils.content_checker import ContentChecker
from utils.report_generator import ReportGenerator
from utils.ai_analyzer import AIAnalyzer


class PaperCheckApp:
    def __init__(self, root):
        self.root = root
        self.root.title("论文材料合规检查助手 v2.1")
        self.root.geometry("1600x950")
        self.root.minsize(1400, 800)
        
        self.document_parser = DocumentParser()
        self.content_checker = ContentChecker()
        self.report_generator = ReportGenerator()
        self.ai_analyzer = AIAnalyzer()
        
        self.uploaded_files: List[Dict[str, Any]] = []
        self.analysis_results: List[Dict[str, Any]] = []
        self.issues: List[Dict[str, Any]] = []
        self.ai_analysis_cache: Dict[int, Dict[str, Any]] = {}
        
        self.ai_config_window = None
        
        self.setup_ui()
        
    def setup_ui(self):
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=BOTH, expand=YES, padx=15, pady=15)
        
        self.top_toolbar = self._create_top_toolbar()
        self.top_toolbar.pack(fill=X, pady=(0, 15))
        
        self.content_paned = ttk.PanedWindow(self.main_container, orient=HORIZONTAL)
        self.content_paned.pack(fill=BOTH, expand=YES)
        
        self.left_frame = self._create_left_panel()
        self.content_paned.add(self.left_frame, weight=1)
        
        self.middle_frame = self._create_middle_panel()
        self.content_paned.add(self.middle_frame, weight=3)
        
        self.right_frame = self._create_right_panel()
        self.content_paned.add(self.right_frame, weight=2)
        
        self.status_bar = self._create_status_bar()
        self.status_bar.pack(fill=X, pady=(10, 0))
        
    def _create_top_toolbar(self) -> ttk.Frame:
        toolbar = ttk.Frame(self.main_container)
        
        title_frame = ttk.Frame(toolbar)
        title_frame.pack(side=LEFT, fill=Y)
        
        title_label = ttk.Label(
            title_frame, 
            text="论文材料合规检查助手", 
            font=("Microsoft YaHei", 18, "bold"),
            foreground="#2c3e50"
        )
        title_label.pack(anchor=W)
        
        subtitle_label = ttk.Label(
            title_frame, 
            text="智能检测 · AI分析 · 风险预警", 
            font=("Microsoft YaHei", 10),
            foreground="#7f8c8d"
        )
        subtitle_label.pack(anchor=W)
        
        btn_frame = ttk.Frame(toolbar)
        btn_frame.pack(side=RIGHT, fill=Y)
        
        self.upload_btn = tb.Button(
            btn_frame,
            text="📁 添加文件",
            command=self.upload_files,
            bootstyle=(PRIMARY, OUTLINE),
            width=12
        )
        self.upload_btn.pack(side=LEFT, padx=(0, 8))
        
        self.clear_btn = tb.Button(
            btn_frame,
            text="🗑️ 清空列表",
            command=self.clear_files,
            bootstyle=(DANGER, OUTLINE),
            width=12
        )
        self.clear_btn.pack(side=LEFT, padx=(0, 8))
        
        self.check_btn = tb.Button(
            btn_frame,
            text="🔍 开始检测",
            command=self.start_check_async,
            bootstyle=SUCCESS,
            width=12
        )
        self.check_btn.pack(side=LEFT, padx=(0, 8))
        
        self.export_btn = tb.Button(
            btn_frame,
            text="📄 导出报告",
            command=self.export_report,
            bootstyle=(INFO, OUTLINE),
            width=12
        )
        self.export_btn.pack(side=LEFT, padx=(0, 8))
        
        self.ai_config_btn = tb.Button(
            btn_frame,
            text="⚙️ AI配置",
            command=self.show_ai_config,
            bootstyle=(SECONDARY, OUTLINE),
            width=12
        )
        self.ai_config_btn.pack(side=LEFT)
        
        return toolbar
        
    def _create_left_panel(self) -> ttk.LabelFrame:
        frame = ttk.LabelFrame(
            self.content_paned, 
            text=" 📋 检测文件列表 ", 
            padding=10
        )
        
        list_frame = ttk.Frame(frame)
        list_frame.pack(fill=BOTH, expand=YES)
        
        columns = ("name", "type", "status")
        self.file_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            height=20
        )
        
        self.file_tree.heading("name", text="文件名")
        self.file_tree.heading("type", text="文档类型")
        self.file_tree.heading("status", text="状态")
        
        self.file_tree.column("name", width=180, minwidth=100)
        self.file_tree.column("type", width=80, minwidth=60)
        self.file_tree.column("status", width=60, minwidth=50)
        
        file_scroll_y = ttk.Scrollbar(list_frame, orient=VERTICAL, command=self.file_tree.yview)
        self.file_tree.configure(yscrollcommand=file_scroll_y.set)
        
        self.file_tree.pack(side=LEFT, fill=BOTH, expand=YES)
        file_scroll_y.pack(side=RIGHT, fill=Y)
        
        self.file_tree.bind("<<TreeviewSelect>>", self.on_file_select)
        
        self.file_tree.tag_configure("pending", foreground="#f39c12")
        self.file_tree.tag_configure("analyzed", foreground="#27ae60")
        self.file_tree.tag_configure("error", foreground="#e74c3c")
        
        return frame
        
    def _create_middle_panel(self) -> ttk.LabelFrame:
        frame = ttk.LabelFrame(
            self.content_paned, 
            text=" 📊 检测结果与文档内容 ", 
            padding=10
        )
        
        self.notebook = ttk.Notebook(frame)
        self.notebook.pack(fill=BOTH, expand=YES)
        
        self.issues_frame = self._create_issues_tab()
        self.notebook.add(self.issues_frame, text=" 🔴 问题列表 ")
        
        self.content_frame = self._create_content_tab()
        self.notebook.add(self.content_frame, text=" 📄 文档内容 ")
        
        return frame
        
    def _create_issues_tab(self) -> ttk.Frame:
        frame = ttk.Frame(self.notebook)
        
        toolbar = ttk.Frame(frame)
        toolbar.pack(fill=X, pady=(0, 10))
        
        ttk.Label(
            toolbar, 
            text="检测到的问题（按严重程度排序）",
            font=("Microsoft YaHei", 10, "bold")
        ).pack(side=LEFT)
        
        filter_frame = ttk.Frame(toolbar)
        filter_frame.pack(side=RIGHT)
        
        ttk.Label(filter_frame, text="筛选：").pack(side=LEFT, padx=(0, 5))
        
        self.filter_var = tk.StringVar(value="全部")
        filter_combo = ttk.Combobox(
            filter_frame, 
            textvariable=self.filter_var,
            values=["全部", "高风险", "中风险", "低风险"],
            width=10,
            state="readonly"
        )
        filter_combo.pack(side=LEFT)
        filter_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        columns = ("severity", "type", "description", "location", "file")
        self.issues_tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=15
        )
        
        self.issues_tree.heading("severity", text="风险等级")
        self.issues_tree.heading("type", text="问题类型")
        self.issues_tree.heading("description", text="问题描述")
        self.issues_tree.heading("location", text="位置")
        self.issues_tree.heading("file", text="所属文件")
        
        self.issues_tree.column("severity", width=80, minwidth=70, anchor=CENTER)
        self.issues_tree.column("type", width=100, minwidth=80)
        self.issues_tree.column("description", width=350, minwidth=200)
        self.issues_tree.column("location", width=120, minwidth=80)
        self.issues_tree.column("file", width=150, minwidth=100)
        
        issues_scroll_y = ttk.Scrollbar(frame, orient=VERTICAL, command=self.issues_tree.yview)
        self.issues_tree.configure(yscrollcommand=issues_scroll_y.set)
        
        self.issues_tree.pack(side=LEFT, fill=BOTH, expand=YES)
        issues_scroll_y.pack(side=RIGHT, fill=Y)
        
        self.issues_tree.tag_configure("high", foreground="#e74c3c")
        self.issues_tree.tag_configure("medium", foreground="#f39c12")
        self.issues_tree.tag_configure("low", foreground="#3498db")
        
        self.issues_tree.bind("<<TreeviewSelect>>", self.on_issue_select)
        
        return frame
        
    def _create_content_tab(self) -> ttk.Frame:
        frame = ttk.Frame(self.notebook)
        
        info_frame = ttk.Frame(frame)
        info_frame.pack(fill=X, pady=(0, 10))
        
        self.doc_info_label = ttk.Label(
            info_frame,
            text="选择左侧文件列表中的文件查看文档内容",
            font=("Microsoft YaHei", 10),
            foreground="#7f8c8d"
        )
        self.doc_info_label.pack(side=LEFT)
        
        text_frame = ttk.Frame(frame)
        text_frame.pack(fill=BOTH, expand=YES)
        
        self.content_text = tk.Text(
            text_frame,
            wrap=WORD,
            font=("Microsoft YaHei", 11),
            padx=15,
            pady=15,
            relief=FLAT,
            bg="#fafafa",
            selectbackground="#3498db",
            selectforeground="white"
        )
        
        content_scroll_y = ttk.Scrollbar(text_frame, orient=VERTICAL, command=self.content_text.yview)
        self.content_text.configure(yscrollcommand=content_scroll_y.set)
        
        content_scroll_x = ttk.Scrollbar(text_frame, orient=HORIZONTAL, command=self.content_text.xview)
        self.content_text.configure(xscrollcommand=content_scroll_x.set)
        
        self.content_text.pack(side=LEFT, fill=BOTH, expand=YES)
        content_scroll_y.pack(side=RIGHT, fill=Y)
        
        return frame
        
    def _create_right_panel(self) -> ttk.LabelFrame:
        frame = ttk.LabelFrame(
            self.content_paned, 
            text=" 💡 问题详情与修改建议 ", 
            padding=10
        )
        
        self.detail_notebook = ttk.Notebook(frame)
        self.detail_notebook.pack(fill=BOTH, expand=YES)
        
        self.issue_detail_frame = self._create_issue_detail_tab()
        self.detail_notebook.add(self.issue_detail_frame, text=" 📋 问题详情 ")
        
        self.ai_analysis_frame = self._create_ai_analysis_tab()
        self.detail_notebook.add(self.ai_analysis_frame, text=" 🤖 AI分析 ")
        
        return frame
        
    def _create_issue_detail_tab(self) -> ttk.Frame:
        frame = ttk.Frame(self.detail_notebook, padding=5)
        
        severity_frame = ttk.LabelFrame(frame, text=" 风险等级 ", padding=10)
        severity_frame.pack(fill=X, pady=(0, 10))
        
        self.severity_display = ttk.Label(
            severity_frame,
            text="未选择问题",
            font=("Microsoft YaHei", 14, "bold")
        )
        self.severity_display.pack()
        
        type_frame = ttk.LabelFrame(frame, text=" 问题类型 ", padding=10)
        type_frame.pack(fill=X, pady=(0, 10))
        
        self.issue_type_display = ttk.Label(
            type_frame,
            text="-",
            font=("Microsoft YaHei", 11)
        )
        self.issue_type_display.pack()
        
        desc_frame = ttk.LabelFrame(frame, text=" 问题描述 ", padding=10)
        desc_frame.pack(fill=X, pady=(0, 10))
        
        self.issue_desc_text = tk.Text(
            desc_frame,
            wrap=WORD,
            font=("Microsoft YaHei", 10),
            height=4,
            padx=5,
            pady=5,
            relief=FLAT,
            bg="#f8f9fa"
        )
        self.issue_desc_text.pack(fill=X)
        
        suggestion_frame = ttk.LabelFrame(frame, text=" 本地规则建议 ", padding=10)
        suggestion_frame.pack(fill=BOTH, expand=YES)
        
        self.suggestion_text = tk.Text(
            suggestion_frame,
            wrap=WORD,
            font=("Microsoft YaHei", 10),
            padx=5,
            pady=5,
            relief=FLAT,
            bg="#f8f9fa"
        )
        
        suggestion_scroll = ttk.Scrollbar(suggestion_frame, orient=VERTICAL, command=self.suggestion_text.yview)
        self.suggestion_text.configure(yscrollcommand=suggestion_scroll.set)
        
        self.suggestion_text.pack(side=LEFT, fill=BOTH, expand=YES)
        suggestion_scroll.pack(side=RIGHT, fill=Y)
        
        return frame
        
    def _create_ai_analysis_tab(self) -> ttk.Frame:
        frame = ttk.Frame(self.detail_notebook, padding=5)
        
        ai_status_frame = ttk.LabelFrame(frame, text=" AI后端状态 ", padding=10)
        ai_status_frame.pack(fill=X, pady=(0, 10))
        
        status_inner = ttk.Frame(ai_status_frame)
        status_inner.pack(fill=X)
        
        ttk.Label(status_inner, text="当前后端:", font=("Microsoft YaHei", 10, "bold")).pack(side=LEFT)
        
        self.ai_backend_label = ttk.Label(
            status_inner,
            text="检测中...",
            font=("Microsoft YaHei", 10)
        )
        self.ai_backend_label.pack(side=LEFT, padx=(10, 0))
        
        self.ai_status_indicator = ttk.Label(
            status_inner,
            text="",
            font=("Microsoft YaHei", 12)
        )
        self.ai_status_indicator.pack(side=LEFT, padx=(10, 0))
        
        self.ai_test_btn = tb.Button(
            status_inner,
            text="🔄 测试连接",
            command=self.test_ai_connection,
            bootstyle=(INFO, OUTLINE),
            width=10
        )
        self.ai_test_btn.pack(side=RIGHT, padx=(10, 0))
        
        self.update_ai_status_display()
        
        ai_toolbar = ttk.Frame(frame)
        ai_toolbar.pack(fill=X, pady=(0, 10))
        
        ttk.Label(
            ai_toolbar,
            text="AI智能分析结果",
            font=("Microsoft YaHei", 10, "bold")
        ).pack(side=LEFT)
        
        self.ai_analyze_btn = tb.Button(
            ai_toolbar,
            text="🤖 获取AI分析",
            command=self.analyze_with_ai,
            bootstyle=(PRIMARY, OUTLINE),
            width=12
        )
        self.ai_analyze_btn.pack(side=RIGHT)
        
        self.ai_status_label = ttk.Label(
            ai_toolbar,
            text="",
            font=("Microsoft YaHei", 9),
            foreground="#7f8c8d"
        )
        self.ai_status_label.pack(side=RIGHT, padx=(0, 10))
        
        explanation_frame = ttk.LabelFrame(frame, text=" 📝 问题深度解释 ", padding=10)
        explanation_frame.pack(fill=X, pady=(0, 10))
        
        self.ai_explanation_text = tk.Text(
            explanation_frame,
            wrap=WORD,
            font=("Microsoft YaHei", 10),
            height=6,
            padx=5,
            pady=5,
            relief=FLAT,
            bg="#f0f8ff"
        )
        
        explanation_scroll = ttk.Scrollbar(explanation_frame, orient=VERTICAL, command=self.ai_explanation_text.yview)
        self.ai_explanation_text.configure(yscrollcommand=explanation_scroll.set)
        
        self.ai_explanation_text.pack(side=LEFT, fill=BOTH, expand=YES)
        explanation_scroll.pack(side=RIGHT, fill=Y)
        
        risk_frame = ttk.LabelFrame(frame, text=" ⚠️ 风险说明 ", padding=10)
        risk_frame.pack(fill=X, pady=(0, 10))
        
        self.ai_risk_text = tk.Text(
            risk_frame,
            wrap=WORD,
            font=("Microsoft YaHei", 10),
            height=5,
            padx=5,
            pady=5,
            relief=FLAT,
            bg="#fff5e6"
        )
        
        risk_scroll = ttk.Scrollbar(risk_frame, orient=VERTICAL, command=self.ai_risk_text.yview)
        self.ai_risk_text.configure(yscrollcommand=risk_scroll.set)
        
        self.ai_risk_text.pack(side=LEFT, fill=BOTH, expand=YES)
        risk_scroll.pack(side=RIGHT, fill=Y)
        
        ai_suggestion_frame = ttk.LabelFrame(frame, text=" ✅ AI优化建议 ", padding=10)
        ai_suggestion_frame.pack(fill=BOTH, expand=YES)
        
        self.ai_suggestion_text = tk.Text(
            ai_suggestion_frame,
            wrap=WORD,
            font=("Microsoft YaHei", 10),
            padx=5,
            pady=5,
            relief=FLAT,
            bg="#e8f8e8"
        )
        
        ai_suggestion_scroll = ttk.Scrollbar(ai_suggestion_frame, orient=VERTICAL, command=self.ai_suggestion_text.yview)
        self.ai_suggestion_text.configure(yscrollcommand=ai_suggestion_scroll.set)
        
        self.ai_suggestion_text.pack(side=LEFT, fill=BOTH, expand=YES)
        ai_suggestion_scroll.pack(side=RIGHT, fill=Y)
        
        return frame
        
    def _create_status_bar(self) -> ttk.Frame:
        frame = ttk.Frame(self.main_container)
        
        self.status_label = ttk.Label(
            frame,
            text="就绪 - 请添加论文材料文件开始检测",
            font=("Microsoft YaHei", 9),
            foreground="#7f8c8d"
        )
        self.status_label.pack(side=LEFT)
        
        self.progress_bar = ttk.Progressbar(
            frame,
            mode='indeterminate',
            length=200
        )
        
        self.file_count_label = ttk.Label(
            frame,
            text="文件数: 0 | 问题数: 0",
            font=("Microsoft YaHei", 9),
            foreground="#7f8c8d"
        )
        self.file_count_label.pack(side=RIGHT)
        
        return frame
        
    def update_ai_status_display(self):
        """更新AI状态显示"""
        try:
            backend_info = self.ai_analyzer.get_backend_info()
            
            current_backend = backend_info.get("backend", "local")
            available = backend_info.get("available", False)
            description = backend_info.get("description", "本地规则库")
            
            if current_backend == "ollama":
                if available:
                    model = backend_info.get("model", "unknown")
                    self.ai_backend_label.config(
                        text=f"Ollama ({model}) - 智能分析", 
                        foreground="#27ae60"
                    )
                    self.ai_status_indicator.config(text="🟢")
                else:
                    self.ai_backend_label.config(
                        text="本地规则库 (Ollama不可用)", 
                        foreground="#f39c12"
                    )
                    self.ai_status_indicator.config(text="🟡")
            elif current_backend == "local":
                self.ai_backend_label.config(
                    text="本地规则库 (免费，始终可用)", 
                    foreground="#3498db"
                )
                self.ai_status_indicator.config(text="🔵")
            else:
                self.ai_backend_label.config(
                    text="本地规则库 (兜底模式)", 
                    foreground="#3498db"
                )
                self.ai_status_indicator.config(text="�")
        except Exception:
            self.ai_backend_label.config(
                text="本地规则库 (免费，始终可用)", 
                foreground="#3498db"
            )
            self.ai_status_indicator.config(text="🔵")
            
    def test_ai_connection(self):
        """测试AI连接"""
        self.ai_test_btn.config(state=DISABLED)
        self.ai_status_label.config(text="正在测试连接...", foreground="#3498db")
        
        def do_test():
            try:
                result = self.ai_analyzer.test_backend("ollama")
                
                if result.get("success"):
                    model = result.get("model", "unknown")
                    self.root.after(0, lambda: self._update_ai_test_success(f"Ollama连接成功: {model}"))
                else:
                    error = result.get("message", "未知错误")
                    self.root.after(0, lambda: self._update_ai_test_error(f"Ollama不可用: {error}\n将使用本地规则库"))
                    
            except Exception as e:
                self.root.after(0, lambda: self._update_ai_test_error(f"测试失败: {str(e)}"))
            finally:
                self.root.after(0, lambda: self.ai_test_btn.config(state=NORMAL))
                
        thread = threading.Thread(target=do_test)
        thread.daemon = True
        thread.start()
        
    def _update_ai_test_success(self, message: str):
        """更新AI测试成功状态"""
        self.ai_status_label.config(text=message, foreground="#27ae60")
        self.update_ai_status_display()
        
    def _update_ai_test_error(self, message: str):
        """更新AI测试失败状态"""
        self.ai_status_label.config(text=message, foreground="#e74c3c")
        self.update_ai_status_display()
        
    def show_ai_config(self):
        """显示AI配置窗口"""
        if self.ai_config_window and self.ai_config_window.winfo_exists():
            self.ai_config_window.lift()
            return
            
        self.ai_config_window = tk.Toplevel(self.root)
        self.ai_config_window.title("AI分析配置")
        self.ai_config_window.geometry("500x400")
        self.ai_config_window.resizable(False, False)
        self.ai_config_window.transient(self.root)
        self.ai_config_window.grab_set()
        
        main_frame = ttk.Frame(self.ai_config_window, padding=20)
        main_frame.pack(fill=BOTH, expand=YES)
        
        ttk.Label(
            main_frame,
            text="AI分析后端配置",
            font=("Microsoft YaHei", 14, "bold")
        ).pack(anchor=W, pady=(0, 15))
        
        backend_frame = ttk.LabelFrame(main_frame, text=" 选择AI后端 ", padding=10)
        backend_frame.pack(fill=X, pady=(0, 15))
        
        self.ai_backend_var = tk.StringVar(value=self.ai_analyzer.current_backend)
        
        ttk.Radiobutton(
            backend_frame,
            text="🔵 本地规则库（免费，无需网络，始终可用）",
            variable=self.ai_backend_var,
            value="local"
        ).pack(anchor=W, pady=5)
        
        ollama_frame = ttk.Frame(backend_frame)
        ollama_frame.pack(fill=X, pady=(5, 0))
        
        ttk.Radiobutton(
            ollama_frame,
            text="🟢 Ollama本地模型（免费，需要本地安装）",
            variable=self.ai_backend_var,
            value="ollama"
        ).pack(anchor=W, pady=5)
        
        ollama_config_frame = ttk.Frame(ollama_frame, padding=(20, 0, 0, 0))
        ollama_config_frame.pack(fill=X, pady=(5, 0))
        
        ttk.Label(ollama_config_frame, text="Ollama地址:").pack(side=LEFT)
        
        self.ollama_url_var = tk.StringVar(
            value=self.ai_analyzer.config["backends"]["ollama"]["base_url"]
        )
        ttk.Entry(
            ollama_config_frame,
            textvariable=self.ollama_url_var,
            width=30
        ).pack(side=LEFT, padx=(5, 10))
        
        self.ollama_test_btn = tb.Button(
            ollama_config_frame,
            text="测试连接",
            command=self._test_ollama_in_config,
            bootstyle=(INFO, OUTLINE),
            width=8
        )
        self.ollama_test_btn.pack(side=LEFT)
        
        info_frame = ttk.LabelFrame(main_frame, text=" 使用说明 ", padding=10)
        info_frame.pack(fill=BOTH, expand=YES, pady=(0, 15))
        
        info_text = """
📖 使用说明：

【本地规则库】
- 始终可用，无需网络
- 内置详细的问题分析模板
- 包含问题解释、风险说明、修改建议
- 完全免费，推荐使用

【Ollama本地模型】
- 需要先安装Ollama：https://ollama.com/download
- 安装后下载模型，例如：
  • ollama pull qwen2:7b  （中文模型，推荐）
  • ollama pull llama3     （英文模型）
- 完全免费，可离线使用
- 提供更智能的个性化分析

【配置步骤】
1. 选择AI后端类型
2. 如使用Ollama，配置地址并测试连接
3. 点击"保存配置"按钮
"""
        
        info_label = ttk.Label(
            info_frame,
            text=info_text,
            font=("Microsoft YaHei", 9),
            justify=LEFT
        )
        info_label.pack(anchor=W)
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=X)
        
        tb.Button(
            btn_frame,
            text="💾 保存配置",
            command=self._save_ai_config,
            bootstyle=SUCCESS,
            width=12
        ).pack(side=RIGHT, padx=(5, 0))
        
        tb.Button(
            btn_frame,
            text="❌ 取消",
            command=self.ai_config_window.destroy,
            bootstyle=(SECONDARY, OUTLINE),
            width=12
        ).pack(side=RIGHT)
        
    def _test_ollama_in_config(self):
        """在配置窗口中测试Ollama连接"""
        base_url = self.ollama_url_var.get().strip()
        
        self.ollama_test_btn.config(state=DISABLED)
        
        def do_test():
            try:
                import requests
                
                response = requests.get(f"{base_url}/api/tags", timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    models = data.get("models", [])
                    
                    if models:
                        model_names = [m["name"] for m in models]
                        self.root.after(0, lambda: messagebox.showinfo(
                            "连接成功", 
                            f"Ollama连接成功！\n\n可用模型：\n{', '.join(model_names)}"
                        ))
                    else:
                        self.root.after(0, lambda: messagebox.showwarning(
                            "连接警告", 
                            "Ollama已连接，但没有可用模型。\n请先下载模型，例如：\nollama pull qwen2:7b"
                        ))
                else:
                    self.root.after(0, lambda: messagebox.showerror(
                        "连接失败", 
                        f"Ollama返回错误状态码: {response.status_code}"
                    ))
                    
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror(
                    "连接失败", 
                    f"无法连接到Ollama：{str(e)}\n\n请确保：\n1. Ollama已安装并运行\n2. 地址配置正确"
                ))
            finally:
                self.root.after(0, lambda: self.ollama_test_btn.config(state=NORMAL))
                
        thread = threading.Thread(target=do_test)
        thread.daemon = True
        thread.start()
        
    def _save_ai_config(self):
        """保存AI配置"""
        try:
            backend = self.ai_backend_var.get()
            ollama_url = self.ollama_url_var.get().strip()
            
            self.ai_analyzer.set_default_backend(backend)
            
            if ollama_url:
                self.ai_analyzer.config["backends"]["ollama"]["base_url"] = ollama_url
                self.ai_analyzer._save_config()
                
            self.update_ai_status_display()
            
            messagebox.showinfo("保存成功", "AI配置已保存！")
            self.ai_config_window.destroy()
            
        except Exception as e:
            messagebox.showerror("保存失败", f"保存配置时出错：{str(e)}")
            
    def upload_files(self):
        filetypes = [
            ("所有支持的格式", "*.docx *.doc *.pdf *.txt"),
            ("Word文档", "*.docx *.doc"),
            ("PDF文档", "*.pdf"),
            ("文本文件", "*.txt")
        ]
        
        files = filedialog.askopenfilenames(
            title="选择论文材料",
            filetypes=filetypes
        )
        
        if files:
            for file_path in files:
                self.add_file(file_path)
            self.update_status(f"已添加 {len(files)} 个文件，点击\"开始检测\"进行分析")
            
    def add_file(self, file_path: str):
        path = Path(file_path)
        
        file_type = "未知"
        ext = path.suffix.lower()
        
        if ext in ['.docx', '.doc']:
            file_type = "Word文档"
        elif ext == '.pdf':
            file_type = "PDF文档"
        elif ext == '.txt':
            file_type = "文本文件"
            
        doc_type = self._detect_document_type(path.name)
        
        file_info = {
            "path": str(path),
            "name": path.name,
            "type": file_type,
            "doc_type": doc_type,
            "analyzed": False
        }
        
        self.uploaded_files.append(file_info)
        
        item = self.file_tree.insert("", END, values=(path.name, doc_type, "待检测"))
        self.file_tree.item(item, tags=("pending",))
        
        self.update_file_count()
        
    def _detect_document_type(self, filename: str) -> str:
        filename_lower = filename.lower()
        
        if "开题报告" in filename_lower or "开题" in filename_lower:
            return "开题报告"
        elif "任务书" in filename_lower:
            return "任务书"
        elif "论文" in filename_lower or "初稿" in filename_lower:
            return "论文"
        else:
            return "其他"
            
    def clear_files(self):
        self.uploaded_files.clear()
        self.analysis_results.clear()
        self.issues.clear()
        self.ai_analysis_cache.clear()
        
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
            
        for item in self.issues_tree.get_children():
            self.issues_tree.delete(item)
            
        self.content_text.delete(1.0, END)
        self.suggestion_text.delete(1.0, END)
        self.ai_explanation_text.delete(1.0, END)
        self.ai_risk_text.delete(1.0, END)
        self.ai_suggestion_text.delete(1.0, END)
        
        self.severity_display.config(text="未选择问题", foreground="black")
        self.issue_type_display.config(text="-")
        self.issue_desc_text.delete(1.0, END)
        
        self.update_status("已清空所有文件和检测结果")
        self.update_file_count()
        
    def _auto_select_first_file(self):
        """自动选择第一个文件并显示其内容"""
        items = self.file_tree.get_children()
        if items:
            first_item = items[0]
            self.file_tree.selection_set(first_item)
            self.file_tree.focus(first_item)
            
            index = self.file_tree.index(first_item)
            if index < len(self.analysis_results):
                result = self.analysis_results[index]
                self._display_document_content(result)
                self.doc_info_label.config(
                    text=f"当前查看: {result['file_info']['name']} ({result['file_info']['doc_type']})"
                )
                
    def on_file_select(self, event):
        selection = self.file_tree.selection()
        if selection:
            item = selection[0]
            index = self.file_tree.index(item)
            
            if index < len(self.analysis_results):
                result = self.analysis_results[index]
                self._display_document_content(result)
                self.doc_info_label.config(
                    text=f"当前查看: {result['file_info']['name']} ({result['file_info']['doc_type']})"
                )
                
    def _display_document_content(self, result: Dict[str, Any]):
        """显示文档内容 - 优化版本，保留段落、换行、编号"""
        self.content_text.delete(1.0, END)
        
        if "content" not in result:
            self.content_text.insert(END, "暂无文档内容显示。请确保文件已正确解析。")
            return
            
        content = result["content"]
        
        self.content_text.tag_configure("title", font=("Microsoft YaHei", 18, "bold"), foreground="#2c3e50", spacing3=20, justify=CENTER)
        self.content_text.tag_configure("section", font=("Microsoft YaHei", 13, "bold"), foreground="#3498db", spacing1=20, spacing3=8)
        self.content_text.tag_configure("subsection", font=("Microsoft YaHei", 11, "bold"), foreground="#2980b9", spacing1=10, spacing3=3)
        self.content_text.tag_configure("normal", font=("Microsoft YaHei", 11), foreground="#333333", spacing1=3, lmargin1=0, lmargin2=0)
        self.content_text.tag_configure("numbered", font=("Microsoft YaHei", 11), foreground="#333333", spacing1=2, lmargin1=30, lmargin2=30)
        self.content_text.tag_configure("bullet", font=("Microsoft YaHei", 11), foreground="#333333", spacing1=2, lmargin1=20, lmargin2=20)
        self.content_text.tag_configure("reference", font=("Consolas", "Microsoft YaHei", 10), foreground="#7f8c8d", spacing1=3, lmargin1=30, lmargin2=60, tabs=(30,))
        self.content_text.tag_configure("separator", foreground="#bdc3c7")
        
        if content.get("title"):
            self.content_text.insert(END, f"{content['title']}\n", "title")
            self.content_text.insert(END, "=" * 70 + "\n\n", "separator")
            
        if content.get("abstract"):
            self.content_text.insert(END, "【摘要】\n", "section")
            self._insert_formatted_text(content['abstract'], "normal")
            self.content_text.insert(END, "\n")
            
        if content.get("keywords"):
            self.content_text.insert(END, "【关键词】\n", "section")
            self.content_text.insert(END, f"{', '.join(content['keywords'])}\n\n", "normal")
            
        if content.get("research_goal"):
            self.content_text.insert(END, "【研究目标】\n", "section")
            self._insert_formatted_text(content['research_goal'], "normal")
            self.content_text.insert(END, "\n")
            
        if content.get("research_content"):
            self.content_text.insert(END, "【研究内容】\n", "section")
            self._insert_formatted_text(content['research_content'], "normal")
            self.content_text.insert(END, "\n")
            
        if content.get("research_method"):
            self.content_text.insert(END, "【研究方法】\n", "section")
            self._insert_formatted_text(content['research_method'], "normal")
            self.content_text.insert(END, "\n")
            
        if content.get("schedule"):
            self.content_text.insert(END, "【进度安排】\n", "section")
            self._insert_formatted_text(content['schedule'], "normal")
            self.content_text.insert(END, "\n")
            
        if content.get("references"):
            self.content_text.insert(END, "【参考文献】\n", "section")
            for i, ref in enumerate(content['references'], 1):
                ref_clean = self._clean_reference_text(ref)
                self.content_text.insert(END, f"[{i}]\t{ref_clean}\n", "reference")
                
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
        
        if not has_structured_content:
            raw_lines = content.get("raw_lines", [])
            full_text = content.get("full_text", "")
            
            if full_text:
                self.content_text.insert(END, "【文档原文】\n", "section")
                self._insert_formatted_text(full_text, "normal")
            elif raw_lines:
                self.content_text.insert(END, "【文档原文】\n", "section")
                for line in raw_lines:
                    self._insert_formatted_text(line + "\n", "normal")
                    
        if self.content_text.get(1.0, END).strip() == "":
            self.content_text.insert(END, "暂无文档内容显示。请确保文件已正确解析。", "normal")
            
    def _clean_reference_text(self, ref: str) -> str:
        """清理参考文献文本，移除多余的编号"""
        import re
        ref_clean = re.sub(r'^\[\d+\]\s*', '', ref)
        ref_clean = re.sub(r'^\d+\.\s*', '', ref_clean)
        return ref_clean.strip()
        
    def _insert_formatted_text(self, text: str, default_tag: str):
        """插入格式化文本，保留段落、换行、编号"""
        import re
        
        lines = text.split('\n')
        
        for line in lines:
            if not line.strip():
                self.content_text.insert(END, "\n")
                continue
                
            if re.match(r'^\d+\.\d+', line):
                self.content_text.insert(END, f"{line}\n", "subsection")
            elif re.match(r'^[一二三四五六七八九十]+[、.．]', line):
                self.content_text.insert(END, f"{line}\n", "subsection")
            elif re.match(r'^\d+\.', line):
                self.content_text.insert(END, f"{line}\n", "numbered")
            elif re.match(r'^[-•●○▸▹►▻]', line):
                self.content_text.insert(END, f"{line}\n", "bullet")
            elif re.match(r'^第[一二三四五六七八九十\d]+[章节阶段]', line):
                self.content_text.insert(END, f"{line}\n", "subsection")
            else:
                self.content_text.insert(END, f"{line}\n", default_tag)
                
    def start_check_async(self):
        if not self.uploaded_files:
            messagebox.showwarning("提示", "请先上传文件")
            return
            
        self.check_btn.config(state=DISABLED)
        self.progress_bar.pack(side=RIGHT, padx=10)
        self.progress_bar.start()
        self.update_status("正在检测文件，请稍候...")
        
        thread = threading.Thread(target=self.start_check)
        thread.daemon = True
        thread.start()
        
    def start_check(self):
        try:
            self.analysis_results.clear()
            self.issues.clear()
            self.ai_analysis_cache.clear()
            
            for i, file_info in enumerate(self.uploaded_files):
                try:
                    self.root.after(0, lambda f=file_info: self.update_status(f"正在解析: {f['name']}"))
                    
                    content = self.document_parser.parse(file_info["path"])
                    
                    result = {
                        "file_info": file_info,
                        "content": content
                    }
                    self.analysis_results.append(result)
                    
                    file_info["analyzed"] = True
                    
                    self.root.after(0, lambda idx=i: self._update_file_status(idx, "已分析"))
                    
                except Exception as e:
                    self.root.after(0, lambda err=str(e), idx=i: self._show_parse_error(err, idx))
                    
            if len(self.analysis_results) > 0:
                self.root.after(0, self._detect_and_display_issues)
                
        except Exception as e:
            self.root.after(0, lambda err=str(e): messagebox.showerror("错误", f"检测过程中出错：{err}"))
        finally:
            self.root.after(0, self._check_complete)
            
    def _update_file_status(self, index: int, status: str):
        items = self.file_tree.get_children()
        if index < len(items):
            item = items[index]
            current_values = list(self.file_tree.item(item, "values"))
            if len(current_values) >= 3:
                current_values[2] = status
                self.file_tree.item(item, values=current_values)
                if status == "已分析":
                    self.file_tree.item(item, tags=("analyzed",))
                elif status == "错误":
                    self.file_tree.item(item, tags=("error",))
                    
    def _show_parse_error(self, error_msg: str, index: int):
        self._update_file_status(index, "错误")
        messagebox.showerror("解析错误", f"解析文件时出错：{error_msg}")
        
    def _detect_and_display_issues(self):
        self._detect_issues()
        self._display_issues()
        self.update_file_count()
        
        if self.analysis_results:
            self._auto_select_first_file()
        
    def _detect_issues(self):
        for i, result in enumerate(self.analysis_results):
            issues = self.content_checker.check_missing_sections(
                result["content"], 
                result["file_info"]["doc_type"]
            )
            for issue in issues:
                issue["file_index"] = i
                issue["file_name"] = result["file_info"]["name"]
                self.issues.append(issue)
                
        if len(self.analysis_results) > 1:
            title_issues = self.content_checker.check_title_consistency(self.analysis_results)
            self.issues.extend(title_issues)
            
            content_issues = self.content_checker.check_research_content_consistency(self.analysis_results)
            self.issues.extend(content_issues)
            
            schedule_issues = self.content_checker.check_schedule_consistency(self.analysis_results)
            self.issues.extend(schedule_issues)
            
            duplicate_issues = self.content_checker.check_duplicates(self.analysis_results)
            self.issues.extend(duplicate_issues)
            
    def _display_issues(self, filter_type: str = "全部"):
        for item in self.issues_tree.get_children():
            self.issues_tree.delete(item)
            
        sorted_issues = sorted(
            self.issues, 
            key=lambda x: {"高": 0, "中": 1, "低": 2}.get(x.get("severity", "中"), 3)
        )
        
        for issue in sorted_issues:
            severity = issue.get("severity", "中")
            issue_type = issue.get("type", "未知")
            description = issue.get("description", "")
            location = issue.get("location", "未知")
            file_name = issue.get("file_name", "未知")
            
            if filter_type != "全部":
                filter_map = {"高风险": "高", "中风险": "中", "低风险": "低"}
                if severity != filter_map.get(filter_type, ""):
                    continue
            
            item = self.issues_tree.insert(
                "", END, 
                values=(severity, issue_type, description, location, file_name)
            )
            
            tag = "high" if severity == "高" else ("medium" if severity == "中" else "low")
            self.issues_tree.item(item, tags=(tag,))
            
    def _check_complete(self):
        self.progress_bar.stop()
        self.progress_bar.pack_forget()
        self.check_btn.config(state=NORMAL)
        
        issue_count = len(self.issues)
        high_count = len([i for i in self.issues if i.get("severity") == "高"])
        medium_count = len([i for i in self.issues if i.get("severity") == "中"])
        
        if issue_count > 0:
            self.update_status(f"检测完成！发现 {issue_count} 个问题（高风险: {high_count}, 中风险: {medium_count}）")
            messagebox.showinfo("完成", f"检测完成！\n共发现 {issue_count} 个问题\n高风险: {high_count}\n中风险: {medium_count}")
        else:
            self.update_status("检测完成！未发现问题")
            messagebox.showinfo("完成", "检测完成！未发现明显问题。")
            
    def on_filter_change(self, event):
        filter_type = self.filter_var.get()
        self._display_issues(filter_type)
        
    def on_issue_select(self, event):
        selection = self.issues_tree.selection()
        if selection:
            item = selection[0]
            index = self.issues_tree.index(item)
            
            if index < len(self.issues):
                issue = self.issues[index]
                self._display_issue_detail(issue)
                self._load_or_request_ai_analysis(index, issue)
                
    def _display_issue_detail(self, issue: Dict[str, Any]):
        self.issue_desc_text.delete(1.0, END)
        self.suggestion_text.delete(1.0, END)
        
        severity = issue.get("severity", "中")
        issue_type = issue.get("type", "未知")
        description = issue.get("description", "")
        suggestion = issue.get("suggestion", "暂无本地规则建议")
        
        self.severity_display.config(text=f"{severity}风险")
        
        if severity == "高":
            self.severity_display.config(foreground="#e74c3c")
        elif severity == "中":
            self.severity_display.config(foreground="#f39c12")
        else:
            self.severity_display.config(foreground="#3498db")
            
        self.issue_type_display.config(text=issue_type)
        self.issue_desc_text.insert(END, description)
        
        self._insert_formatted_suggestion(self.suggestion_text, suggestion)
        
    def _insert_formatted_suggestion(self, text_widget: tk.Text, text: str):
        """插入格式化的建议文本，优化排版"""
        import re
        
        text_widget.tag_configure("header", font=("Microsoft YaHei", 10, "bold"), foreground="#2c3e50", spacing1=8, spacing3=3)
        text_widget.tag_configure("bullet", font=("Microsoft YaHei", 10), foreground="#333333", spacing1=2, lmargin1=15, lmargin2=15)
        text_widget.tag_configure("numbered", font=("Microsoft YaHei", 10), foreground="#333333", spacing1=2, lmargin1=20, lmargin2=20)
        text_widget.tag_configure("normal", font=("Microsoft YaHei", 10), foreground="#333333", spacing1=3)
        text_widget.tag_configure("check", font=("Microsoft YaHei", 10), foreground="#27ae60", spacing1=2, lmargin1=15, lmargin2=15)
        text_widget.tag_configure("warning", font=("Microsoft YaHei", 10), foreground="#f39c12", spacing1=2, lmargin1=15, lmargin2=15)
        
        lines = text.split('\n')
        
        for line in lines:
            if not line.strip():
                text_widget.insert(END, "\n")
                continue
                
            if re.match(r'^【.*】', line):
                text_widget.insert(END, f"{line}\n", "header")
            elif re.match(r'^✅', line):
                text_widget.insert(END, f"{line}\n", "check")
            elif re.match(r'^⚠️', line):
                text_widget.insert(END, f"{line}\n", "warning")
            elif re.match(r'^[-•●○▸▹►▻]', line):
                text_widget.insert(END, f"{line}\n", "bullet")
            elif re.match(r'^\d+\.', line):
                text_widget.insert(END, f"{line}\n", "numbered")
            elif re.match(r'^[📝📋📚📅🔑]', line):
                text_widget.insert(END, f"{line}\n", "header")
            elif re.match(r'^\|.*\|$', line):
                text_widget.insert(END, f"{line}\n", "normal")
            elif re.match(r'^[□☑]', line):
                text_widget.insert(END, f"{line}\n", "check")
            else:
                text_widget.insert(END, f"{line}\n", "normal")
                
    def _load_or_request_ai_analysis(self, index: int, issue: Dict[str, Any]):
        self.ai_explanation_text.delete(1.0, END)
        self.ai_risk_text.delete(1.0, END)
        self.ai_suggestion_text.delete(1.0, END)
        
        if index in self.ai_analysis_cache:
            ai_result = self.ai_analysis_cache[index]
            self._display_ai_analysis(ai_result)
            self.ai_status_label.config(text="使用缓存结果", foreground="#27ae60")
        else:
            self.ai_status_label.config(text="点击\"获取AI分析\"按钮", foreground="#7f8c8d")
            self.ai_explanation_text.insert(END, "选择问题后，点击\"🤖 获取AI分析\"按钮获取详细分析结果。\n\n💡 提示：\n• 本地规则库始终可用\n• 如已安装Ollama，可获取更智能的个性化分析")
            
    def analyze_with_ai(self):
        selection = self.issues_tree.selection()
        if not selection:
            messagebox.showwarning("提示", "请先选择一个问题")
            return
            
        item = selection[0]
        index = self.issues_tree.index(item)
        
        if index >= len(self.issues):
            return
            
        issue = self.issues[index]
        
        self.ai_analyze_btn.config(state=DISABLED)
        self.ai_status_label.config(text="正在获取AI分析...", foreground="#3498db")
        
        thread = threading.Thread(target=self._do_ai_analysis, args=(index, issue))
        thread.daemon = True
        thread.start()
        
    def _do_ai_analysis(self, index: int, issue: Dict[str, Any]):
        try:
            result = self.ai_analyzer.analyze_issue(
                issue_type=issue.get("type", ""),
                description=issue.get("description", ""),
                severity=issue.get("severity", "中"),
                location=issue.get("location", ""),
                doc_type=issue.get("file_name", "文档")
            )
            
            self.ai_analysis_cache[index] = result
            
            self.root.after(0, lambda r=result: self._display_ai_analysis(r))
            self.root.after(0, lambda: self._update_ai_status_success(result))
            
        except Exception as e:
            self.root.after(0, lambda err=str(e): self._update_ai_status_error(err))
        finally:
            self.root.after(0, lambda: self.ai_analyze_btn.config(state=NORMAL))
            
    def _display_ai_analysis(self, result: Dict[str, Any]):
        self.ai_explanation_text.delete(1.0, END)
        self.ai_risk_text.delete(1.0, END)
        self.ai_suggestion_text.delete(1.0, END)
        
        explanation = result.get("explanation", "暂无AI分析结果")
        risk = result.get("risk", "暂无风险说明")
        suggestion = result.get("suggestion", "暂无AI建议")
        
        self._insert_formatted_suggestion(self.ai_explanation_text, explanation)
        self._insert_formatted_suggestion(self.ai_risk_text, risk)
        self._insert_formatted_suggestion(self.ai_suggestion_text, suggestion)
        
    def _update_ai_status_success(self, result: Dict[str, Any]):
        source = result.get("source", "local_rules")
        if source.startswith("ollama"):
            self.ai_status_label.config(text=f"AI分析完成 ({source})", foreground="#27ae60")
        else:
            self.ai_status_label.config(text="使用本地规则库", foreground="#3498db")
        self.update_ai_status_display()
        
    def _update_ai_status_error(self, error_msg: str):
        self.ai_status_label.config(text="分析失败，使用本地规则", foreground="#e74c3c")
        
    def export_report(self):
        if not self.issues and not self.analysis_results:
            messagebox.showwarning("提示", "没有可导出的检测结果")
            return
            
        save_path = filedialog.asksaveasfilename(
            title="保存检测报告",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("HTML报告", "*.html")]
        )
        
        if save_path:
            try:
                if save_path.endswith('.html'):
                    self.report_generator.generate_html_report(
                        self.analysis_results,
                        self.issues,
                        save_path
                    )
                else:
                    self.report_generator.generate_report(
                        self.analysis_results,
                        self.issues,
                        save_path
                    )
                self.update_status(f"报告已导出: {save_path}")
                messagebox.showinfo("成功", f"报告已保存到：\n{save_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出报告时出错：{str(e)}")
                
    def update_status(self, message: str):
        self.status_label.config(text=message)
        
    def update_file_count(self):
        file_count = len(self.uploaded_files)
        issue_count = len(self.issues)
        self.file_count_label.config(text=f"文件数: {file_count} | 问题数: {issue_count}")


def main():
    root = tb.Window(themename="cosmo")
    
    style = Style()
    style.configure("TLabel", font=("Microsoft YaHei", 10))
    style.configure("TButton", font=("Microsoft YaHei", 10))
    style.configure("Treeview", font=("Microsoft YaHei", 9), rowheight=25)
    style.configure("Treeview.Heading", font=("Microsoft YaHei", 10, "bold"))
    style.configure("TLabelframe.Label", font=("Microsoft YaHei", 10, "bold"))
    style.configure("TNotebook.Tab", font=("Microsoft YaHei", 10))
    
    app = PaperCheckApp(root)
    
    root.mainloop()


if __name__ == "__main__":
    main()
