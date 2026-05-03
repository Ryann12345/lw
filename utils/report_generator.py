import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List


class ReportGenerator:
    """报告生成器 - 负责生成检测报告"""
    
    def __init__(self):
        self.report_template = """
================================================================================
                         论文材料合规检查报告
================================================================================

报告生成时间：{report_time}
检测文件数量：{file_count}
发现问题数量：{issue_count}

================================================================================
一、检测文件列表
================================================================================
{file_list}

================================================================================
二、检测问题汇总
================================================================================
{issue_summary}

================================================================================
三、详细问题列表
================================================================================
{issue_details}

================================================================================
四、修改建议汇总
================================================================================
{suggestions_summary}

================================================================================
                              报告结束
================================================================================
"""
        
    def generate_report(self, analysis_results: List[Dict[str, Any]], 
                       issues: List[Dict[str, Any]], 
                       save_path: str) -> str:
        """生成检测报告"""
        # 准备报告数据
        report_data = self._prepare_report_data(analysis_results, issues)
        
        # 生成报告内容
        report_content = self._format_report(report_data)
        
        # 保存报告
        self._save_report(report_content, save_path)
        
        return save_path
        
    def _prepare_report_data(self, analysis_results: List[Dict[str, Any]], 
                            issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """准备报告数据"""
        # 统计问题严重程度
        severity_count = {"高": 0, "中": 0, "低": 0}
        type_count = {}
        
        for issue in issues:
            severity = issue.get("severity", "中")
            issue_type = issue.get("type", "未知")
            
            if severity in severity_count:
                severity_count[severity] += 1
                
            if issue_type in type_count:
                type_count[issue_type] += 1
            else:
                type_count[issue_type] = 1
                
        # 准备文件列表
        file_list = []
        for i, result in enumerate(analysis_results, 1):
            file_info = result.get("file_info", {})
            name = file_info.get("name", "未知")
            doc_type = file_info.get("doc_type", "未知")
            
            # 统计该文件的问题数量
            file_issues = [issue for issue in issues if issue.get("file_name") == name]
            issue_count = len(file_issues)
            
            file_list.append({
                "index": i,
                "name": name,
                "type": doc_type,
                "issue_count": issue_count
            })
            
        return {
            "file_count": len(analysis_results),
            "issue_count": len(issues),
            "severity_count": severity_count,
            "type_count": type_count,
            "file_list": file_list,
            "issues": issues
        }
        
    def _format_report(self, report_data: Dict[str, Any]) -> str:
        """格式化报告"""
        # 格式化文件列表
        file_list_str = ""
        for file_info in report_data["file_list"]:
            file_list_str += f"  {file_info['index']}. {file_info['name']}\n"
            file_list_str += f"     类型：{file_info['type']}\n"
            file_list_str += f"     问题数：{file_info['issue_count']}\n\n"
            
        # 格式化问题汇总
        issue_summary = ""
        issue_summary += "  按严重程度统计：\n"
        for severity, count in report_data["severity_count"].items():
            icon = "🔴" if severity == "高" else ("🟡" if severity == "中" else "🔵")
            issue_summary += f"    {icon} {severity}风险：{count} 个\n"
            
        issue_summary += "\n  按问题类型统计：\n"
        for issue_type, count in report_data["type_count"].items():
            issue_summary += f"    • {issue_type}：{count} 个\n"
            
        # 格式化详细问题列表
        issue_details = ""
        
        # 按严重程度分组
        high_issues = [i for i in report_data["issues"] if i.get("severity") == "高"]
        medium_issues = [i for i in report_data["issues"] if i.get("severity") == "中"]
        low_issues = [i for i in report_data["issues"] if i.get("severity") == "低"]
        
        # 高风险问题
        if high_issues:
            issue_details += "\n【高风险问题】\n"
            issue_details += "-" * 60 + "\n\n"
            for i, issue in enumerate(high_issues, 1):
                issue_details += self._format_issue_detail(i, issue)
                
        # 中风险问题
        if medium_issues:
            issue_details += "\n【中风险问题】\n"
            issue_details += "-" * 60 + "\n\n"
            for i, issue in enumerate(medium_issues, 1):
                issue_details += self._format_issue_detail(i, issue)
                
        # 低风险问题
        if low_issues:
            issue_details += "\n【低风险问题】\n"
            issue_details += "-" * 60 + "\n\n"
            for i, issue in enumerate(low_issues, 1):
                issue_details += self._format_issue_detail(i, issue)
                
        # 格式化修改建议汇总
        suggestions_summary = ""
        
        # 收集所有建议
        all_suggestions = []
        for issue in report_data["issues"]:
            suggestion = issue.get("suggestion", "")
            if suggestion and suggestion not in all_suggestions:
                all_suggestions.append(suggestion)
                
        # 按类型分组
        suggestions_by_type = {}
        for issue in report_data["issues"]:
            issue_type = issue.get("type", "其他")
            suggestion = issue.get("suggestion", "")
            
            if suggestion:
                if issue_type not in suggestions_by_type:
                    suggestions_by_type[issue_type] = []
                if suggestion not in suggestions_by_type[issue_type]:
                    suggestions_by_type[issue_type].append(suggestion)
                    
        for issue_type, suggestions in suggestions_by_type.items():
            suggestions_summary += f"\n【{issue_type}】\n"
            for i, suggestion in enumerate(suggestions, 1):
                # 格式化建议文本
                formatted_suggestion = self._wrap_text(suggestion, 60)
                suggestions_summary += f"  {i}. {formatted_suggestion}\n"
                
        # 填充模板
        report_content = self.report_template.format(
            report_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            file_count=report_data["file_count"],
            issue_count=report_data["issue_count"],
            file_list=file_list_str if file_list_str else "  无检测文件\n",
            issue_summary=issue_summary if issue_summary else "  无问题统计\n",
            issue_details=issue_details if issue_details else "  无详细问题\n",
            suggestions_summary=suggestions_summary if suggestions_summary else "  无修改建议\n"
        )
        
        return report_content
        
    def _format_issue_detail(self, index: int, issue: Dict[str, Any]) -> str:
        """格式化单个问题详情"""
        result = ""
        
        issue_type = issue.get("type", "未知")
        description = issue.get("description", "")
        location = issue.get("location", "未知")
        suggestion = issue.get("suggestion", "")
        
        result += f"  {index}. 问题类型：{issue_type}\n"
        result += f"     问题描述：{description}\n"
        result += f"     问题位置：{location}\n"
        
        if suggestion:
            formatted_suggestion = self._wrap_text(suggestion, 60)
            result += f"     修改建议：{formatted_suggestion}\n"
            
        result += "\n"
        
        return result
        
    def _wrap_text(self, text: str, width: int) -> str:
        """将文本按指定宽度换行"""
        if len(text) <= width:
            return text
            
        # 简单的换行处理
        lines = []
        current_line = ""
        
        for char in text:
            if len(current_line) >= width:
                lines.append(current_line)
                current_line = "         "  # 缩进
            current_line += char
            
        if current_line:
            lines.append(current_line)
            
        return "\n".join(lines)
        
    def _save_report(self, content: str, save_path: str) -> None:
        """保存报告到文件"""
        path = Path(save_path)
        
        # 确保目录存在
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # 写入文件
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
            
    def generate_html_report(self, analysis_results: List[Dict[str, Any]], 
                            issues: List[Dict[str, Any]], 
                            save_path: str) -> str:
        """生成HTML格式报告（可选功能）"""
        # 准备数据
        report_data = self._prepare_report_data(analysis_results, issues)
        
        # 生成HTML内容
        html_content = self._format_html_report(report_data)
        
        # 保存
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        return save_path
        
    def _format_html_report(self, report_data: Dict[str, Any]) -> str:
        """格式化HTML报告"""
        html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>论文材料合规检查报告</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            text-align: center;
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 20px;
        }}
        .summary {{
            background-color: #ecf0f1;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 30px;
        }}
        .summary-item {{
            display: inline-block;
            margin-right: 30px;
            font-size: 16px;
        }}
        h2 {{
            color: #2980b9;
            border-left: 4px solid #3498db;
            padding-left: 15px;
            margin-top: 30px;
        }}
        .file-list {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }}
        .file-list th, .file-list td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        .file-list th {{
            background-color: #3498db;
            color: white;
        }}
        .file-list tr:nth-child(even) {{
            background-color: #f8f9fa;
        }}
        .issue-high {{ background-color: #ffebee; }}
        .issue-medium {{ background-color: #fff3e0; }}
        .issue-low {{ background-color: #e3f2fd; }}
        .severity-badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 4px;
            color: white;
            font-weight: bold;
        }}
        .severity-high {{ background-color: #f44336; }}
        .severity-medium {{ background-color: #ff9800; }}
        .severity-low {{ background-color: #2196f3; }}
        .issue-card {{
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 15px;
            margin-bottom: 15px;
        }}
        .issue-title {{
            font-weight: bold;
            font-size: 16px;
            margin-bottom: 10px;
        }}
        .issue-meta {{
            color: #666;
            font-size: 14px;
            margin-bottom: 10px;
        }}
        .suggestion {{
            background-color: #e8f5e9;
            border-left: 4px solid #4caf50;
            padding: 10px 15px;
            margin-top: 10px;
            border-radius: 0 4px 4px 0;
        }}
        .footer {{
            text-align: center;
            margin-top: 50px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>论文材料合规检查报告</h1>
        
        <div class="summary">
            <div class="summary-item">
                <strong>报告生成时间：</strong>{report_time}
            </div>
            <div class="summary-item">
                <strong>检测文件数量：</strong>{file_count}
            </div>
            <div class="summary-item">
                <strong>发现问题数量：</strong>{issue_count}
            </div>
        </div>
        
        <h2>一、检测文件列表</h2>
        {file_list_html}
        
        <h2>二、检测问题汇总</h2>
        {issue_summary_html}
        
        <h2>三、详细问题列表</h2>
        {issue_details_html}
        
        <h2>四、修改建议汇总</h2>
        {suggestions_html}
        
        <div class="footer">
            <p>报告由论文材料合规检查助手生成</p>
        </div>
    </div>
</body>
</html>
"""
        
        # 生成文件列表HTML
        file_list_html = '<table class="file-list"><tr><th>序号</th><th>文件名</th><th>文档类型</th><th>问题数量</th></tr>'
        for file_info in report_data["file_list"]:
            file_list_html += f"<tr><td>{file_info['index']}</td><td>{file_info['name']}</td><td>{file_info['type']}</td><td>{file_info['issue_count']}</td></tr>"
        file_list_html += '</table>'
        
        # 生成问题汇总HTML
        issue_summary_html = '<div class="summary">'
        issue_summary_html += '<p><strong>按严重程度统计：</strong></p><ul>'
        for severity, count in report_data["severity_count"].items():
            badge_class = 'severity-high' if severity == '高' else ('severity-medium' if severity == '中' else 'severity-low')
            issue_summary_html += f"<li><span class='severity-badge {badge_class}'>{severity}风险</span>：{count} 个</li>"
        issue_summary_html += '</ul>'
        
        issue_summary_html += '<p><strong>按问题类型统计：</strong></p><ul>'
        for issue_type, count in report_data["type_count"].items():
            issue_summary_html += f"<li>{issue_type}：{count} 个</li>"
        issue_summary_html += '</ul></div>'
        
        # 生成详细问题HTML
        issue_details_html = ''
        
        # 按严重程度分组
        high_issues = [i for i in report_data["issues"] if i.get("severity") == "高"]
        medium_issues = [i for i in report_data["issues"] if i.get("severity") == "中"]
        low_issues = [i for i in report_data["issues"] if i.get("severity") == "低"]
        
        all_issues = [("高风险问题", high_issues), ("中风险问题", medium_issues), ("低风险问题", low_issues)]
        
        for category_name, issues in all_issues:
            if issues:
                issue_details_html += f"<h3>{category_name}</h3>"
                for i, issue in enumerate(issues, 1):
                    severity_class = 'issue-high' if issue.get("severity") == "高" else ('issue-medium' if issue.get("severity") == "中" else 'issue-low')
                    badge_class = 'severity-high' if issue.get("severity") == "高" else ('severity-medium' if issue.get("severity") == "中" else 'severity-low')
                    
                    issue_details_html += f"""
                    <div class="issue-card {severity_class}">
                        <div class="issue-title">
                            {i}. <span class="severity-badge {badge_class}">{issue.get('type', '未知')}</span>
                        </div>
                        <div class="issue-meta">
                            <p><strong>问题描述：</strong>{issue.get('description', '')}</p>
                            <p><strong>问题位置：</strong>{issue.get('location', '未知')}</p>
                        </div>
                    """
                    
                    suggestion = issue.get('suggestion', '')
                    if suggestion:
                        issue_details_html += f"""
                        <div class="suggestion">
                            <strong>修改建议：</strong>{suggestion}
                        </div>
                        """
                        
                    issue_details_html += '</div>'
                    
        # 生成建议汇总HTML
        suggestions_html = '<div class="summary">'
        
        # 按类型分组
        suggestions_by_type = {}
        for issue in report_data["issues"]:
            issue_type = issue.get("type", "其他")
            suggestion = issue.get("suggestion", "")
            
            if suggestion:
                if issue_type not in suggestions_by_type:
                    suggestions_by_type[issue_type] = []
                if suggestion not in suggestions_by_type[issue_type]:
                    suggestions_by_type[issue_type].append(suggestion)
                    
        for issue_type, suggestions in suggestions_by_type.items():
            suggestions_html += f"<h4>{issue_type}</h4><ol>"
            for suggestion in suggestions:
                suggestions_html += f"<li>{suggestion}</li>"
            suggestions_html += '</ol>'
            
        suggestions_html += '</div>'
        
        # 填充模板
        html_content = html_template.format(
            report_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            file_count=report_data["file_count"],
            issue_count=report_data["issue_count"],
            file_list_html=file_list_html,
            issue_summary_html=issue_summary_html,
            issue_details_html=issue_details_html if issue_details_html else '<p>暂无问题</p>',
            suggestions_html=suggestions_html
        )
        
        return html_content
