# OpenCode AI Project Collection | OpenCode AI 项目集合

[English](#english) | [中文](#chinese)

---

<a name="chinese"></a>
## 中文

这是一个包含多个实用工具和游戏的项目集合，主要包括AI智能助手、经典游戏和OpenCode安装指南。

### 项目结构

```
opencode-ai/
├── 智能体/              # AI全能办公助手
├── doudizhu-game/       # 经典游戏集合
├── opencode安装方法/    # OpenCode安装教程
└── README.md           # 项目说明文档
```

### 一、AI全能办公助手 (智能体/)

#### 功能特性

这是一个基于Python的智能AI办公助手，集成了多种实用功能：

**核心能力**
- 智能对话：基于OpenAI API的智能问答系统
- 意图识别：自动识别用户意图，智能路由到相应功能
- 永久记忆：对话历史持久化存储
- 语音播报：支持语音朗读回复内容

**信息查询**
- 天气查询：支持任意城市天气查询，提供温度、湿度、风力等详细信息
- 网络搜索：百度、必应、搜狗多引擎聚合搜索
- 热榜资讯：微博、B站、知乎、头条、抖音热榜实时获取
- 每日早报：获取最新新闻资讯
- 历史上的今天：查看历史事件

**实用工具**
- 翻译：多语言文本翻译
- 计算器：安全数学表达式计算
- 二维码：生成和解析二维码
- 加密解密：Base64文本加密解密
- 时间戳转换：Unix时间戳与日期转换
- 汇率换算：实时汇率查询
- 快递查询：物流信息追踪
- IP查询：IP地址信息查询
- 身份证解析：身份证信息提取

**办公自动化**
- Excel：读取和生成Excel文件
- Word：读取和生成Word文档
- PDF：读取和生成PDF文件
- PPT：自动生成演示文稿
- 图表：数据可视化（柱状图、折线图、饼图）

#### 技术架构

**思考-决策-行动框架**
```
用户输入 → 思考(意图分析) → 决策(规划步骤) → 行动(执行操作) → 返回结果
```

**依赖库**
- `customtkinter` - 现代化GUI界面
- `openai` - OpenAI API接口
- `requests` - HTTP请求库
- `beautifulsoup4` - HTML解析
- `pyttsx3` - 语音合成
- `matplotlib` - 数据可视化
- `openpyxl` - Excel操作
- `python-docx` - Word操作
- `PyPDF2` - PDF读取
- `reportlab` - PDF生成
- `python-pptx` - PPT生成
- `qrcode` - 二维码生成

#### 安装与运行

1. 安装依赖（首次运行自动安装）
```bash
cd 智能体
python 智能体.PY
```

2. 配置API密钥
编辑 `config.json` 文件：
```json
{
    "api_key": "your-api-key-here",
    "api_base": "https://api.openai.com/v1",
    "model_name": "gpt-3.5-turbo"
}
```

3. 运行程序
```bash
python 智能体.PY
```

#### 使用示例

```
👤 你：北京天气怎么样？
🤖 AI：📍 北京
      🌡️ 当前 15°C (体感 13°C)
      📊 今日 8~18°C
      ☁️ 多云
      💨 东北风 12km/h
      💧 湿度 45%

👤 你：微博热榜
🤖 AI：🔥 微博热榜
      1. [热搜内容1]
      2. [热搜内容2]
      3. [热搜内容3]

👤 你：生成一个Excel表格
🤖 AI：✅ Excel已生成：ai_outputs/generated_excel.xlsx
```

### 二、经典游戏集合 (doudizhu-game/)

包含多款经典游戏的HTML实现，无需安装，直接浏览器打开即可游玩。

**游戏列表**

| 游戏 | 文件 | 说明 |
|------|------|------|
| 斗地主 | `index.html` | 经典扑克牌游戏 |
| 麻将 | `mahjong.html` | 中国传统麻将游戏 |
| 象棋 | `xiangqi.html` | 中国象棋对战 |
| 俄罗斯方块 | `tetris.html` | 经典益智游戏 |

**运行方式**
双击HTML文件即可在浏览器中打开游戏。

### 三、OpenCode安装教程 (opencode安装方法/)

#### 安装步骤

**1. 安装 Node.js**
- 下载并安装 Node.js
- 验证安装：打开命令行输入 `node -v`
- 显示版本号（如 v22.14.0）表示安装成功

**2. 安装 OpenCode**
```bash
npm i -g opencode-ai@latest
```
看到 `changed 3 packages in 14s` 表示安装成功

**3. 启动 OpenCode**
- 打开空文件夹
- 在地址栏输入 `cmd` 并回车
- 输入 `opencode` 启动界面

**4. 配置使用**

选择大模型
```
/models
```
查看可用模型，标记 `free` 的为免费模型

配置第三方API
```
/connect
```
1. 选择平台
2. 输入API密钥
3. 选择模型

### 技术特点

**AI助手特点**
- 智能意图识别：基于关键词匹配和置信度评估
- 多源数据获取：支持多个API和搜索引擎
- 容错机制：主备方案切换，确保服务可用
- 异步处理：多线程处理耗时操作
- 用户友好：状态提示、语音播报、记忆保存

**游戏特点**
- 纯前端实现：无需后端服务器
- 即开即玩：双击HTML文件即可
- 轻量级：文件小，加载快

### 开发环境

- Python 3.8+
- Node.js 22.14.0+
- 现代浏览器（Chrome、Edge、Firefox等）

### 社区支持

- QQ群：1035396790

### 许可证

本项目仅供学习和个人使用。

### 贡献

欢迎提交Issue和Pull Request来改进项目。

---

<a name="english"></a>
## English

This is a project collection containing multiple practical tools and games, mainly including an AI assistant, classic games, and OpenCode installation guide.

### Project Structure

```
opencode-ai/
├── 智能体/              # AI Office Assistant
├── doudizhu-game/       # Classic Games Collection
├── opencode安装方法/    # OpenCode Installation Guide
└── README.md           # Project Documentation
```

### 1. AI Office Assistant (智能体/)

#### Features

This is a Python-based intelligent AI office assistant with multiple practical functions:

**Core Capabilities**
- Intelligent Dialogue: Smart Q&A system based on OpenAI API
- Intent Recognition: Automatically identify user intent and route to corresponding functions
- Permanent Memory: Persistent storage of conversation history
- Voice Broadcast: Support voice reading of reply content

**Information Query**
- Weather Query: Support weather query for any city with detailed temperature, humidity, wind information
- Web Search: Multi-engine aggregated search (Baidu, Bing, Sogou)
- Hot News: Real-time hot lists from Weibo, Bilibili, Zhihu, Toutiao, Douyin
- Daily News: Get latest news updates
- Today in History: View historical events

**Practical Tools**
- Translation: Multi-language text translation
- Calculator: Safe mathematical expression calculation
- QR Code: Generate and parse QR codes
- Encryption/Decryption: Base64 text encryption and decryption
- Timestamp Conversion: Unix timestamp to date conversion
- Exchange Rate: Real-time exchange rate query
- Express Query: Logistics information tracking
- IP Query: IP address information query
- ID Card Parsing: ID card information extraction

**Office Automation**
- Excel: Read and generate Excel files
- Word: Read and generate Word documents
- PDF: Read and generate PDF files
- PPT: Automatically generate presentations
- Charts: Data visualization (bar, line, pie charts)

#### Technical Architecture

**Think-Decide-Act Framework**
```
User Input → Think(Intent Analysis) → Decide(Plan Steps) → Act(Execute) → Return Result
```

**Dependencies**
- `customtkinter` - Modern GUI interface
- `openai` - OpenAI API interface
- `requests` - HTTP request library
- `beautifulsoup4` - HTML parsing
- `pyttsx3` - Speech synthesis
- `matplotlib` - Data visualization
- `openpyxl` - Excel operations
- `python-docx` - Word operations
- `PyPDF2` - PDF reading
- `reportlab` - PDF generation
- `python-pptx` - PPT generation
- `qrcode` - QR code generation

#### Installation and Running

1. Install dependencies (auto-installed on first run)
```bash
cd 智能体
python 智能体.PY
```

2. Configure API Key
Edit `config.json` file:
```json
{
    "api_key": "your-api-key-here",
    "api_base": "https://api.openai.com/v1",
    "model_name": "gpt-3.5-turbo"
}
```

3. Run the program
```bash
python 智能体.PY
```

#### Usage Examples

```
👤 You: What's the weather in Beijing?
🤖 AI: 📍 Beijing
      🌡️ Current 15°C (Feels like 13°C)
      📊 Today 8~18°C
      ☁️ Cloudy
      💨 Northeast wind 12km/h
      💧 Humidity 45%

👤 You: Weibo hot list
🤖 AI: 🔥 Weibo Hot List
      1. [Hot topic 1]
      2. [Hot topic 2]
      3. [Hot topic 3]

👤 You: Generate an Excel file
🤖 AI: ✅ Excel generated: ai_outputs/generated_excel.xlsx
```

### 2. Classic Games Collection (doudizhu-game/)

Contains multiple classic games implemented in HTML, no installation required, just open in browser to play.

**Game List**

| Game | File | Description |
|------|------|-------------|
| Dou Dizhu | `index.html` | Classic poker game |
| Mahjong | `mahjong.html` | Traditional Chinese mahjong |
| Chinese Chess | `xiangqi.html` | Chinese chess game |
| Tetris | `tetris.html` | Classic puzzle game |

**How to Run**
Double-click the HTML file to open the game in your browser.

### 3. OpenCode Installation Guide (opencode安装方法/)

#### Installation Steps

**1. Install Node.js**
- Download and install Node.js
- Verify installation: Open command line and enter `node -v`
- Version number displayed (e.g., v22.14.0) indicates successful installation

**2. Install OpenCode**
```bash
npm i -g opencode-ai@latest
```
Seeing `changed 3 packages in 14s` indicates successful installation

**3. Start OpenCode**
- Open an empty folder
- Type `cmd` in the address bar and press Enter
- Enter `opencode` to start the interface

**4. Configuration**

Select Model
```
/models
```
View available models, those marked with `free` are free models

Configure Third-party API
```
/connect
```
1. Select platform
2. Enter API key
3. Select model

### Technical Features

**AI Assistant Features**
- Intelligent Intent Recognition: Based on keyword matching and confidence evaluation
- Multi-source Data Acquisition: Support multiple APIs and search engines
- Fault Tolerance: Primary-backup switching to ensure service availability
- Asynchronous Processing: Multi-threaded processing for time-consuming operations
- User Friendly: Status prompts, voice broadcast, memory saving

**Game Features**
- Pure Frontend Implementation: No backend server required
- Instant Play: Just double-click HTML file
- Lightweight: Small file size, fast loading

### Development Environment

- Python 3.8+
- Node.js 22.14.0+
- Modern browsers (Chrome, Edge, Firefox, etc.)

### Community Support

- QQ Group: 1035396790

### License

This project is for learning and personal use only.

### Contributing

Issues and Pull Requests are welcome to improve the project.

---

### Update Log | 更新日志

#### v1.0.0
- Initial release | 初始版本发布
- AI assistant core features | AI助手核心功能
- Classic games collection | 经典游戏集合
- OpenCode installation guide | OpenCode安装教程
