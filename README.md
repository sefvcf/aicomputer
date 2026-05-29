# 🤖 AI Computer Control — 电脑控制助手

让 AI **像人一样看屏幕、操作电脑**。通过截图识别 UI 界面，自动执行点击、输入、拖拽等操作。

```
截图 → AI 视觉分析 → 决策操作 → 执行 → 截图验证 → 循环 → 任务完成
```

## ✨ 功能

| 功能 | 说明 |
|------|------|
| 🖼️ 屏幕截图 | 支持多显示器、Retina 缩放、区域截图 |
| 🤖 多模型支持 | OpenAI GPT-4o、Anthropic Claude、本地 Ollama |
| 🖱️ 鼠标控制 | 点击、双击、右键、拖拽、滚动 |
| ⌨️ 键盘控制 | 输入文字、快捷键、组合键 |
| 🔒 安全防护 | 坐标校验、快捷键拦截、左上角紧急停止 |
| 📝 交互/命令行 | 两种使用模式，灵活切换 |
| 🐳 支持本地部署 | 搭配 Ollama + Qwen-VL 完全离线运行 |

## 🚀 快速开始

### 安装

```bash
# 克隆后进入项目
cd aicomputer

# 安装依赖
pip install -r requirements.txt
```

### 配置 API 密钥

```bash
# OpenAI（推荐）
export OPENAI_API_KEY="sk-your-key-here"

# 或使用环境变量文件 .env（可选）
```

### 交互模式

```bash
python main.py
```

进入交互 Shell 后直接输入任务：

```
🎯 请输入任务 > 打开记事本，输入 "Hello World"
🎯 请输入任务 > 打开浏览器搜索今天的天气
🎯 请输入任务 > 帮我截个屏保存到桌面
```

### 命令行模式

```bash
# 单个任务
python main.py --task "打开计算器，计算 100+200"

# 使用特定模型
python main.py -t "帮我整理桌面文件" -p ollama

# 保存中间截图用于调试
python main.py -t "搜索 AI 新闻" -s
```

## 🔧 配置

所有配置在 `config.py` 中，支持通过环境变量覆盖：

| 环境变量 | 说明 | 默认值 |
|---------|------|--------|
| `AICC_LLM_PROVIDER` | AI 供应商 | `openai` |
| `OPENAI_API_KEY` | OpenAI API 密钥 | `""` |
| `OPENAI_MODEL` | 模型名称 | `gpt-4o` |
| `ANTHROPIC_API_KEY` | Anthropic API 密钥 | `""` |
| `OLLAMA_BASE_URL` | Ollama 地址 | `http://localhost:11434` |
| `OLLAMA_MODEL` | 本地视觉模型 | `qwen2.5-vl-7b` |
| `AICC_MAX_STEPS` | 最大执行步数 | `20` |
| `AICC_STEP_DELAY` | 操作间隔（秒） | `1.0` |
| `AICC_SCALE` | 截图缩放（Retina） | `1.0` |

## 🏗️ 项目结构

```
aicomputer/
├── main.py                 # 入口（交互/命令行）
├── config.py               # 配置中心
├── requirements.txt        # 依赖
├── README.md               # 说明文档
│
├── core/
│   ├── screen.py           # 截图模块
│   └── controller.py       # 鼠标键盘控制
│
├── llm/
│   ├── base.py             # 抽象基类
│   ├── factory.py          # Provider 工厂
│   ├── openai_client.py    # OpenAI/Anthropic
│   └── ollama_client.py    # 本地 Ollama
│
├── agents/
│   └── agent.py            # 主循环（截图→分析→操作）
│
└── utils/
    └── helpers.py          # 辅助工具
```

## 🛡️ 安全机制

- **FAILSAFE**：鼠标移到屏幕左上角 (0,0) 紧急停止
- **坐标校验**：防止点出屏幕范围
- **快捷键拦截**：禁止 Ctrl+Alt+Del 等系统快捷键
- **危险操作识别**：delete/format/shutdown 等操作需二次确认
- **坐标越界保护**：所有操作在安全范围内执行

## 🐳 完全离线运行（Ollama）

```bash
# 1. 安装 Ollama https://ollama.com
# 2. 拉取视觉模型
ollama pull qwen2.5-vl-7b
# 3. 运行 agent
python main.py -p ollama -m qwen2.5-vl-7b
```

## 📸 示例

```
🎯 请输入任务 > 打开 Chrome 浏览器

[Step 1/20] 🧠 在屏幕中找到 Chrome 图标位置
             🎯 {"action":"click","x":120,"y":450,"reason":"点击Chrome图标"}
[Step 2/20] 🧠 等待浏览器打开...
             🎯 {"action":"wait","seconds":2,"reason":"等待浏览器启动"}
[Step 3/20] 🧠 在地址栏输入网址
             🎯 {"action":"click","x":200,"y":60,"reason":"点击地址栏"}
[Step 4/20] 🧠 输入搜索内容
             🎯 {"action":"type","text":"github.com","reason":"输入网址"}
[Step 5/20] 🧠 确认访问
             🎯 {"action":"press","key":"enter","reason":"回车打开"}
✅ 任务完成! (共 5 步)
```

## 📄 License

MIT
