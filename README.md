# AI 智能简历诊断系统

基于大语言模型的简历分析工具，上传简历（或粘贴内容）和目标岗位，自动给出评分、优势/不足分析和改进建议。

## 功能特点

- 📝 手动输入或粘贴简历内容
- 📁 支持上传 `.txt`、`.docx`、`.pdf`、`.pptx` 文件，自动提取文本
- 🤖 调用 DeepSeek API 进行智能分析
- 💾 历史诊断记录（浏览器本地存储）
- 📑 导出诊断报告为 PDF
- 🎨 简洁美观的现代化界面

## 技术栈

- 后端：Python + FastAPI + LangChain
- 前端：HTML/CSS/JS (原生)
- 文件解析：pypdf, python-docx, python-pptx
- AI 模型：DeepSeek API (OpenAI 兼容)
- 环境：WSL2 / Ubuntu / Windows

## 快速开始

### 1. 克隆项目
```bash
git clone https://github.com/你的用户名/resume-ai-diagnosis.git
cd resume-ai-diagnosis