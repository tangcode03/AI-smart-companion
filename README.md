# AI智能伴侣

这是一个基于 Streamlit 的聊天应用，使用 DeepSeek API 模拟“伴侣”对话。支持自定义昵称与性格特征，并自动保存/加载会话历史。

## 功能特性

- 伴侣角色对话（系统提示词约束）
- 可编辑昵称与性格特征
- 会话自动保存与加载
- 侧边栏管理历史会话
- 流式输出回复

## 项目结构

- ai_parter.py: 主应用入口
- sessions/: 会话历史 JSON 文件
- source/: 静态资源（如 logo）

## 环境要求

- Python 3.10+
- 已配置 DeepSeek API Key（环境变量 `DEEPSEEK_API_KEY`）

## 安装与运行

1. 创建并激活虚拟环境（可选）
2. 安装依赖

```bash
pip install streamlit openai
```

3. 设置环境变量（Windows PowerShell）

```powershell
$env:DEEPSEEK_API_KEY="your_api_key"
```

4. 启动应用

```bash
streamlit run ai_parter.py
```

## 使用说明

- 左侧“AI控制面板”可新建/切换/删除会话
- 在“伴侣信息”中修改昵称与性格特征
- 主界面输入框发送消息，回复会实时流式更新

## 说明

- 会话会保存到 sessions/ 目录，文件名为时间戳
- 需要确保 `source/logo.png` 存在以显示 Logo
