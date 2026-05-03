import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap import Style
from pathlib import Path
from typing import List, Dict, Any
import os

# 导入自定义模块
from utils.document_parser import DocumentParser
from utils.content_checker import ContentChecker
from utils.report_generator import ReportGenerator


class PaperCheckApp:
    def __init__(self, root):
        self.root = root
        self.root.title("论文材料合规检查助手")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 700)
        
        # 初始化工具类
        self.document_parser = DocumentParser()
        self.content_checker = ContentChecker()
        self.report_generator = ReportGenerator()
        
        # 存储上传的文件信息
        self.uploaded_files: List[Dict[str, Any]] = []
        self.analysis_results: List[Dict[str, Any]] = []
        self.issues: List[Dict[str, Any]] = []
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置界面布局（三栏布局）"""
        # 主容器
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        # 左侧：文件列表面板
        self.left_frame = ttk.LabelFrame(self.main_container, text="上传文件", padding=10)
        self.left_frame.pack(side=LEFT, fill=BOTH, expand=NO)
        self.left_frame.configure(width=300)
        
        # 中间：检测结果面板
        self.middle_frame = ttk.LabelFrame(self.main_container, text="检测结果", padding=10)
        self.middle_frame.pack(side=LEFT, fill=BOTH, expand=YES, padx=10)
        
        # 右侧：修改建议面板
        self.right_frame = ttk.LabelFrame(self.main_container, text="修改建议", padding=10)
        self.right_frame.pack(side=RIGHT, fill=BOTH, expand=NO)
        self.right_frame.configure(width=350)
        
        self.setup_left_panel()
        self.setup_middle_panel()
        self.setup_right_panel()
        
    def setup_left_panel(self):
        """设置左侧文件列表面板"""
        # 上传按钮
        btn_frame = ttk.Frame(self.left_frame)
        btn_frame.pack(fill=X, pady=(0, 10))
        
        self.upload_btn = ttk.Button(
            btn_frame, 
            text="添加文件", 
            command=self.upload_files,
            bootstyle=PRIMARY
        )
        self.upload_btn.pack(side=LEFT, fill=X, expand=YES, padx=(0, 5))
        
        self.clear_btn = ttk.Button(
            btn_frame, 
            text="清空", 
            command=self.clear_files,
            bootstyle=DANGER
        )
        self.clear_btn.pack(side=LEFT, fill=X, expand=YES)
        
        # 文件列表
        self.file_tree = ttk.Treeview(
            self.left_frame, 
            columns=("name", "type"), 
            show="headings",
            height=15
        )
        self.file_tree.heading("name", text="文件名")
        self.file_tree.heading("type", text="类型")
        self.file_tree.column("name", width=180)
        self.file_tree.column("type", width=80)
        self.file_tree.pack(fill=BOTH, expand=YES)
        
        # 绑定选中事件
        self.file_tree.bind("<<TreeviewSelect>>", self.on_file_select)
        
        # 开始检测按钮
        self.check_btn = ttk.Button(
            self.left_frame, 
            text="开始检测", 
            command=self.start_check,
            bootstyle=SUCCESS
        )
        self.check_btn.pack(fill=X, pady=(10, 0))
        
    def setup_middle_panel(self):
        """设置中间检测结果面板"""
        # 顶部工具栏
        toolbar = ttk.Frame(self.middle_frame)
        toolbar.pack(fill=X, pady=(0, 10))
        
        # 文档内容标签
        ttk.Label(toolbar, text="文档内容：", font=("Microsoft YaHei", 10, "bold")).pack(side=LEFT)
        
        # 内容展示区域（Notebook标签页）
        self.notebook = ttk.Notebook(self.middle_frame)
        self.notebook.pack(fill=BOTH, expand=YES)
        
        # 问题列表标签页
        self.issues_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.issues_frame, text="问题列表")
        
        # 问题列表表格
        self.issues_tree = ttk.Treeview(
            self.issues_frame,
            columns=("severity", "type", "description", "location"),
            show="headings",
            height=20
        )
        self.issues_tree.heading("severity", text="风险等级")
        self.issues_tree.heading("type", text="问题类型")
        self.issues_tree.heading("description", text="问题描述")
        self.issues_tree.heading("location", text="位置")
        
        self.issues_tree.column("severity", width=80)
        self.issues_tree.column("type", width=100)
        self.issues_tree.column("description", width=300)
        self.issues_tree.column("location", width=150)
        
        # 添加滚动条
        issues_scroll = ttk.Scrollbar(self.issues_frame, orient=VERTICAL, command=self.issues_tree.yview)
        self.issues_tree.configure(yscrollcommand=issues_scroll.set)
        
        self.issues_tree.pack(side=LEFT, fill=BOTH, expand=YES)
        issues_scroll.pack(side=RIGHT, fill=Y)
        
        # 绑定选中事件
        self.issues_tree.bind("<<TreeviewSelect>>", self.on_issue_select)
        
        # 文档内容详情标签页
        self.content_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.content_frame, text="文档内容")
        
        # 内容显示区域
        self.content_text = tk.Text(
            self.content_frame,
            wrap=WORD,
            font=("Microsoft YaHei", 10),
            padx=10,
            pady=10
        )
        content_scroll = ttk.Scrollbar(self.content_frame, orient=VERTICAL, command=self.content_text.yview)
        self.content_text.configure(yscrollcommand=content_scroll.set)
        
        self.content_text.pack(side=LEFT, fill=BOTH, expand=YES)
        content_scroll.pack(side=RIGHT, fill=Y)
        
    def setup_right_panel(self):
        """设置右侧修改建议面板"""
        # 问题详情显示
        self.detail_frame = ttk.LabelFrame(self.right_frame, text="问题详情", padding=10)
        self.detail_frame.pack(fill=BOTH, expand=YES, pady=(0, 10))
        
        # 风险等级显示
        self.severity_label = ttk.Label(
            self.detail_frame, 
            text="风险等级：",
            font=("Microsoft YaHei", 10, "bold")
        )
        self.severity_label.pack(anchor=W)
        
        self.severity_value = ttk.Label(
            self.detail_frame, 
            text="未选择问题",
            font=("Microsoft YaHei", 10)
        )
        self.severity_value.pack(anchor=W, pady=(0, 10))
        
        # 修改建议
        ttk.Label(
            self.detail_frame, 
            text="修改建议：",
            font=("Microsoft YaHei", 10, "bold")
        ).pack(anchor=W)
        
        self.suggestion_text = tk.Text(
            self.detail_frame,
            wrap=WORD,
            font=("Microsoft YaHei", 10),
            height=10,
            padx=5,
            pady=5
        )
        self.suggestion_text.pack(fill=BOTH, expand=YES, pady=(5, 0))
        
        # 导出报告按钮
        self.export_btn = ttk.Button(
            self.right_frame,
            text="导出检测报告",
            command=self.export_report,
            bootstyle=INFO
        )
        self.export_btn.pack(fill=X)
        
    def upload_files(self):
        """上传文件"""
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
                
    def add_file(self, file_path: str):
        """添加单个文件到列表"""
        path = Path(file_path)
        
        # 判断文件类型
        file_type = "未知"
        ext = path.suffix.lower()
        
        if ext in ['.docx', '.doc']:
            file_type = "Word文档"
        elif ext == '.pdf':
            file_type = "PDF文档"
        elif ext == '.txt':
            file_type = "文本文件"
            
        # 判断文档类型
        doc_type = self._detect_document_type(path.name)
        
        # 存储文件信息
        file_info = {
            "path": str(path),
            "name": path.name,
            "type": file_type,
            "doc_type": doc_type,
            "analyzed": False
        }
        
        self.uploaded_files.append(file_info)
        
        # 添加到Treeview
        self.file_tree.insert("", END, values=(path.name, doc_type))
        
    def _detect_document_type(self, filename: str) -> str:
        """检测文档类型"""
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
        """清空所有文件"""
        self.uploaded_files.clear()
        self.analysis_results.clear()
        self.issues.clear()
        
        # 清空Treeview
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
            
        # 清空问题列表
        for item in self.issues_tree.get_children():
            self.issues_tree.delete(item)
            
        # 清空内容显示
        self.content_text.delete(1.0, END)
        self.suggestion_text.delete(1.0, END)
        
    def on_file_select(self, event):
        """文件选中事件"""
        selection = self.file_tree.selection()
        if selection:
            item = selection[0]
            index = self.file_tree.index(item)
            
            if index < len(self.analysis_results):
                result = self.analysis_results[index]
                self._display_document_content(result)
                
    def _display_document_content(self, result: Dict[str, Any]):
        """显示文档内容"""
        self.content_text.delete(1.0, END)
        
        if "content" in result:
            content = result["content"]
            
            # 显示标题
            if content.get("title"):
                self.content_text.insert(END, f"【标题】\n{content['title']}\n\n", "title")
                
            # 显示摘要
            if content.get("abstract"):
                self.content_text.insert(END, f"【摘要】\n{content['abstract']}\n\n", "section")
                
            # 显示关键词
            if content.get("keywords"):
                self.content_text.insert(END, f"【关键词】\n{', '.join(content['keywords'])}\n\n", "section")
                
            # 显示研究内容
            if content.get("research_content"):
                self.content_text.insert(END, f"【研究内容】\n{content['research_content']}\n\n", "section")
                
            # 显示进度安排
            if content.get("schedule"):
                self.content_text.insert(END, f"【进度安排】\n{content['schedule']}\n\n", "section")
                
            # 显示参考文献
            if content.get("references"):
                self.content_text.insert(END, f"【参考文献】\n", "section")
                for i, ref in enumerate(content['references'], 1):
                    self.content_text.insert(END, f"{i}. {ref}\n")
                    
    def start_check(self):
        """开始检测"""
        if not self.uploaded_files:
            messagebox.showwarning("提示", "请先上传文件")
            return
            
        # 清空之前的检测结果
        self.analysis_results.clear()
        self.issues.clear()
        
        # 清空问题列表
        for item in self.issues_tree.get_children():
            self.issues_tree.delete(item)
            
        # 解析所有文件
        for file_info in self.uploaded_files:
            try:
                # 解析文档
                content = self.document_parser.parse(file_info["path"])
                
                # 存储解析结果
                result = {
                    "file_info": file_info,
                    "content": content
                }
                self.analysis_results.append(result)
                
                # 标记为已分析
                file_info["analyzed"] = True
                
            except Exception as e:
                messagebox.showerror("错误", f"解析文件 {file_info['name']} 时出错：{str(e)}")
                
        # 进行内容比对和问题检测
        if len(self.analysis_results) > 0:
            self._detect_issues()
            
        # 显示检测结果
        self._display_issues()
        
        messagebox.showinfo("完成", "检测完成！")
        
    def _detect_issues(self):
        """检测文档问题"""
        # 1. 检查单文档缺项
        for i, result in enumerate(self.analysis_results):
            issues = self.content_checker.check_missing_sections(
                result["content"], 
                result["file_info"]["doc_type"]
            )
            for issue in issues:
                issue["file_index"] = i
                issue["file_name"] = result["file_info"]["name"]
                self.issues.append(issue)
                
        # 2. 跨文档比对（如果有多个文档）
        if len(self.analysis_results) > 1:
            # 标题一致性检查
            title_issues = self.content_checker.check_title_consistency(self.analysis_results)
            self.issues.extend(title_issues)
            
            # 研究内容一致性检查
            content_issues = self.content_checker.check_research_content_consistency(self.analysis_results)
            self.issues.extend(content_issues)
            
            # 进度安排一致性检查
            schedule_issues = self.content_checker.check_schedule_consistency(self.analysis_results)
            self.issues.extend(schedule_issues)
            
            # 重复内容检测
            duplicate_issues = self.content_checker.check_duplicates(self.analysis_results)
            self.issues.extend(duplicate_issues)
            
    def _display_issues(self):
        """显示问题列表"""
        # 清空之前的问题
        for item in self.issues_tree.get_children():
            self.issues_tree.delete(item)
            
        # 添加问题到表格
        for i, issue in enumerate(self.issues):
            severity = issue.get("severity", "中")
            issue_type = issue.get("type", "未知")
            description = issue.get("description", "")
            location = issue.get("location", "未知")
            
            # 插入表格
            item = self.issues_tree.insert("", END, values=(severity, issue_type, description, location))
            
            # 根据严重程度设置颜色
            if severity == "高":
                self.issues_tree.tag_configure("high", foreground="red")
                self.issues_tree.item(item, tags=("high",))
            elif severity == "中":
                self.issues_tree.tag_configure("medium", foreground="orange")
                self.issues_tree.item(item, tags=("medium",))
            else:
                self.issues_tree.tag_configure("low", foreground="blue")
                self.issues_tree.item(item, tags=("low",))
                
    def on_issue_select(self, event):
        """问题选中事件"""
        selection = self.issues_tree.selection()
        if selection:
            item = selection[0]
            index = self.issues_tree.index(item)
            
            if index < len(self.issues):
                issue = self.issues[index]
                self._display_issue_detail(issue)
                
    def _display_issue_detail(self, issue: Dict[str, Any]):
        """显示问题详情"""
        # 清空之前的内容
        self.suggestion_text.delete(1.0, END)
        
        # 显示风险等级
        severity = issue.get("severity", "中")
        self.severity_value.config(text=severity)
        
        # 设置风险等级颜色
        if severity == "高":
            self.severity_value.config(foreground="red")
        elif severity == "中":
            self.severity_value.config(foreground="orange")
        else:
            self.severity_value.config(foreground="blue")
            
        # 显示修改建议
        suggestion = issue.get("suggestion", "暂无建议")
        self.suggestion_text.insert(END, suggestion)
        
    def export_report(self):
        """导出检测报告"""
        if not self.issues and not self.analysis_results:
            messagebox.showwarning("提示", "没有可导出的检测结果")
            return
            
        # 选择保存位置
        save_path = filedialog.asksaveasfilename(
            title="保存检测报告",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("Word文档", "*.docx")]
        )
        
        if save_path:
            try:
                # 生成报告
                self.report_generator.generate_report(
                    self.analysis_results,
                    self.issues,
                    save_path
                )
                messagebox.showinfo("成功", f"报告已保存到：{save_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出报告时出错：{str(e)}")


def main():
    # 创建主窗口
    root = ttk.Window(themename="flatly")
    
    # 设置字体
    style = ttk.Style()
    style.configure("TLabel", font=("Microsoft YaHei", 10))
    style.configure("TButton", font=("Microsoft YaHei", 10))
    style.configure("Treeview", font=("Microsoft YaHei", 9))
    style.configure("Treeview.Heading", font=("Microsoft YaHei", 10, "bold"))
    
    # 创建应用
    app = PaperCheckApp(root)
    
    # 启动主循环
    root.mainloop()


if __name__ == "__main__":
    main()
