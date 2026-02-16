# 🎊 AI 电子请帖生成器 — 项目架构设计文档

> **项目名称**: Wedding Invitation Generator  
> **创建日期**: 2026-02-15  
> **技术栈**: React + Vite (创建工具) | FastAPI + LangGraph (后端) | Gemini API (AI 能力)  
> **产出物**: 带浪漫动画和背景音乐的独立网页请帖

---

## 一、项目概述

### 1.1 产品定位

一款 AI 驱动的**网页版电子请帖**生成工具。用户上传照片、输入风格提示词、填写婚礼信息，AI 自动生成一个**带浪漫动画和背景音乐的精美网页**。宾客通过链接打开即可浏览。

### 1.2 核心区别：这不是图片，是网页

| 维度 | ❌ 图片请帖 | ✅ 网页请帖（本项目） |
|------|-----------|-------------------|
| 输出格式 | PNG / JPG | HTML + CSS + JS 网页 |
| 交互性 | 无 | 滚动动画、点击交互 |
| 动画 | 无 | 花瓣飘落、视差滚动、淡入淡出 |
| 音乐 | 无 | 背景音乐播放/暂停 |
| 分享方式 | 发图片 | 发链接，浏览器打开 |
| 信息展示 | 固定布局 | 多段式滚动叙事 |

### 1.3 请帖页面特性

生成的请帖网页应包含以下元素：

- 🌸 **浪漫动画**: 花瓣/粒子飘落、滚动触发动画、视差效果
- 🎵 **背景音乐**: 带播放/暂停按钮的浪漫配乐
- 📸 **照片展示**: 全屏 Hero 照片 + 照片画廊
- 💍 **婚礼信息**: 新人姓名、日期时间、婚礼地点
- ⏳ **倒计时器**: 距离婚礼的实时倒数
- 💌 **邀请语**: 个性化邀请文案
- 📱 **响应式**: 完美适配手机和桌面

### 1.4 用户流程

```
用户访问创建工具 → 上传照片(1~3张) → 选择/输入风格提示词
    → 填写婚礼信息(姓名、日期、地点) → 可选: 上传背景音乐
    → 点击"生成请帖"
    → AI 分析照片 + 生成网页代码 → 实时预览(iframe)
    → 满意 → 获取分享链接
    → 不满意 → 修改提示词 → 重新生成
```

### 1.5 两个"前端"的区别

本项目有**两个独立的前端界面**：

| | 创建工具 (Creator App) | 请帖页面 (Invitation Page) |
|---|---|---|
| **使用者** | 新人（创建者） | 宾客（浏览者） |
| **技术栈** | React + Vite SPA | AI 生成的原生 HTML/CSS/JS |
| **功能** | 上传照片、选风格、预览、分享 | 展示动画、播放音乐、显示信息 |
| **访问方式** | 主站 `example.com` | `example.com/i/{id}` |

---

## 二、系统架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────┐
│          创建工具 Frontend (React + Vite)              │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │  首页    │  │ 创建页面  │  │  预览 (iframe)   │  │
│  │  Landing │  │ 上传+风格 │  │  请帖实时预览     │  │
│  └────┬─────┘  └────┬─────┘  └────────┬─────────┘  │
│       └──────────────┴────────────────┘              │
│                      │ REST API / SSE                │
└──────────────────────┼──────────────────────────────┘
                       │
┌──────────────────────┼──────────────────────────────┐
│           Backend (FastAPI + LangGraph)               │
│                      │                               │
│  ┌───────────────────▼─────────────────────────┐    │
│  │            API Router Layer                   │    │
│  │  POST /api/upload    POST /api/generate       │    │
│  │  GET  /api/status    GET  /api/invitation     │    │
│  └───────────────────┬─────────────────────────┘    │
│                      │                               │
│  ┌───────────────────▼─────────────────────────┐    │
│  │        LangGraph Workflow Engine              │    │
│  │                                               │    │
│  │  ┌────────────┐   ┌──────────────────┐       │    │
│  │  │ 照片分析    │──▶│ 生成请帖网页代码  │       │    │
│  │  │ Gemini     │   │ Gemini           │       │    │
│  │  │ Vision     │   │ Code Gen         │       │    │
│  │  └────────────┘   └────────┬─────────┘       │    │
│  │                            │                  │    │
│  │                   ┌────────▼─────────┐       │    │
│  │                   │ 组装页面文件      │       │    │
│  │                   │ (纯编程逻辑)      │       │    │
│  │                   └────────┬─────────┘       │    │
│  │                            │                  │    │
│  │                   ┌────────▼─────────┐       │    │
│  │                   │ 校验输出          │       │    │
│  │                   │ (HTML合法性检查)   │       │    │
│  │                   └─────────────────┘        │    │
│  └──────────────────────────────────────────────┘    │
│                      │                               │
│  ┌───────────────────▼─────────────────────────┐    │
│  │         Static File Server                    │    │
│  │   /invitations/{id}/index.html  ← 宾客访问    │    │
│  └──────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────┘
                       │
┌──────────────────────┼──────────────────────────────┐
│           External Services                          │
│  ┌──────────────┐  ┌──────────────┐                 │
│  │ Gemini 2.5   │  │ 文件存储      │                 │
│  │ Pro / Flash  │  │ Local / S3   │                 │
│  └──────────────┘  └──────────────┘                 │
└──────────────────────────────────────────────────────┘
```

### 2.2 技术选型

| 层次 | 技术 | 理由 |
|------|------|------|
| **创建工具前端** | React 19 + Vite | 快速开发，HMR 极速 |
| **前端样式** | Vanilla CSS | 灵活可控 |
| **前端路由** | React Router v7 | SPA 路由 |
| **后端框架** | FastAPI | 异步高性能，自动 OpenAPI 文档 |
| **AI 编排** | LangGraph | 有状态图工作流，支持条件路由和重试 |
| **LLM (多模态)** | Google Gemini 2.5 Pro | 视觉理解 + 代码生成，Gemini 生态 |
| **图像处理** | Pillow | 照片压缩、缩略图 |
| **实时通信** | SSE (Server-Sent Events) | 轻量级进度推送 |
| **请帖输出** | 原生 HTML + CSS + JS | 无框架依赖，独立运行 |

### 2.3 请帖页面输出结构

每个生成的请帖是一个独立的文件目录：

```
backend/invitations/{invitation_id}/
├── index.html              # 请帖网页主文件
├── style.css               # 样式（颜色、字体、布局、动画）
├── script.js               # 交互逻辑（音乐控制、倒计时、滚动动画）
├── photos/                 # 用户照片（从 uploads 复制过来）
│   ├── photo1.jpg
│   └── photo2.jpg
└── music/                  # 背景音乐
    └── bgm.mp3
```

---

## 三、目录结构

```
Wedding_invitation/
├── docs/                              # 项目文档
│   ├── architecture.md                # 本文件
│   └── tasks.md                       # 详细任务执行手册
│
├── frontend/                          # 创建工具 (React + Vite)
│   ├── public/
│   │   └── favicon.ico
│   ├── src/
│   │   ├── assets/                    # 静态资源
│   │   │   └── music/                 # 预设背景音乐
│   │   │       ├── romantic-piano.mp3
│   │   │       └── gentle-guitar.mp3
│   │   ├── components/                # 通用组件
│   │   │   ├── Header/
│   │   │   ├── ImageUploader/
│   │   │   ├── StyleSelector/
│   │   │   ├── InvitationForm/
│   │   │   ├── MusicSelector/
│   │   │   └── ProgressBar/
│   │   ├── pages/
│   │   │   ├── HomePage/
│   │   │   ├── CreatePage/
│   │   │   └── PreviewPage/
│   │   ├── hooks/
│   │   │   ├── useImageUpload.js
│   │   │   └── useGeneration.js
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
│
├── backend/                           # 后端 (FastAPI + LangGraph)
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI 入口 + 静态文件服务
│   │   ├── config.py                  # 配置管理
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── router.py
│   │   │   ├── upload.py              # 照片/音乐上传
│   │   │   └── generate.py            # 生成任务 + SSE
│   │   ├── graph/
│   │   │   ├── __init__.py
│   │   │   ├── state.py               # 工作流状态定义
│   │   │   ├── workflow.py            # 主工作流图
│   │   │   └── nodes/
│   │   │       ├── __init__.py
│   │   │       ├── analyze.py         # 照片分析节点
│   │   │       ├── generate_page.py   # 网页代码生成节点
│   │   │       ├── assemble.py        # 页面组装节点
│   │   │       └── validate.py        # 输出校验节点
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── gemini_service.py      # Gemini API 封装
│   │   │   └── storage_service.py     # 文件存储服务
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── schemas.py             # Pydantic 模型
│   │   ├── prompts/                   # LLM 提示词模板
│   │   │   ├── analyze_photo.md       # 照片分析 prompt
│   │   │   └── generate_page.md       # 网页生成 prompt
│   │   └── templates/                 # 参考模板（作为 few-shot 示例）
│   │       └── example_invitation.html
│   ├── uploads/                       # 上传文件暂存
│   ├── invitations/                   # 生成的请帖目录
│   ├── requirements.txt
│   └── .env.example
│
├── .gitignore
└── README.md
```

---

## 四、LangGraph 工作流设计（核心）

### 4.1 工作流状态

```python
# backend/app/graph/state.py
from typing import TypedDict, Optional

class InvitationState(TypedDict):
    """请帖生成工作流的状态"""

    # ── 用户输入 ──
    user_photos: list[str]         # 用户上传的照片路径列表 (1~3张)
    user_prompt: str                # 用户的风格提示词, e.g. "中式古典红金色"
    invitation_info: dict           # 请帖信息 {groom, bride, date, time, venue, message}
    music_path: str                 # 背景音乐文件路径

    # ── AI 中间产物 ──
    photo_analysis: str             # AI 对照片的分析 (色彩、氛围、风格建议)
    generated_html: str             # AI 生成的 HTML 代码
    generated_css: str              # AI 生成的 CSS 代码
    generated_js: str               # AI 生成的 JS 代码

    # ── 最终输出 ──
    invitation_id: str              # 请帖唯一 ID
    invitation_dir: str             # 请帖文件目录路径
    invitation_url: str             # 请帖访问 URL

    # ── 流程控制 ──
    status: str                     # analyzing | generating | assembling | validating | done | error
    progress: int                   # 进度 0-100
    error_message: Optional[str]    # 错误信息
    is_valid: bool                  # 校验是否通过
    retry_count: int                # 重试次数
    review_feedback: str            # 校验反馈 (用于重试时改进)
```

### 4.2 工作流图

```
              ┌─────────────┐
              │    START     │
              └──────┬──────┘
                     │
              ┌──────▼──────┐
              │  analyze     │  Gemini Vision 分析照片
              │  _photos     │  → 色彩, 氛围, 风格建议
              └──────┬──────┘
                     │
              ┌──────▼──────┐
              │  generate    │  Gemini 生成完整网页代码
              │  _page       │  → HTML + CSS + JS
              └──────┬──────┘
                     │
              ┌──────▼──────┐
              │  assemble    │  纯编程: 组装文件目录
              │  _files      │  → 写入文件 + 复制照片/音乐
              └──────┬──────┘
                     │
              ┌──────▼──────┐
              │  validate    │  校验 HTML 合法性
              │  _output     │  → 检查关键元素是否存在
              └──────┬──────┘
                     │
               ┌─────┴─────┐
               │  校验通过？  │
               └─────┬─────┘
                YES  │  NO (且 retry < 2)
              ┌──────┘──────┐
              │             │
       ┌──────▼──────┐  ┌──▼──────────┐
       │    END      │  │  generate   │
       │  返回URL    │  │  _page      │
       └─────────────┘  │  (带反馈)    │
                        └─────────────┘
```

### 4.3 节点详细设计

#### 节点 1: `analyze_photos` — 照片分析

- **输入**: `user_photos` — 照片路径列表
- **输出**: `photo_analysis` — 结构化分析文本
- **调用**: Gemini 2.5 Pro (多模态, 传入图片)
- **职责**:
  - 提取照片主色调和辅色调（输出 HEX 色值）
  - 分析照片氛围（浪漫/庄重/活泼/复古等）
  - 描述场景特征（室内/室外、光线、背景）
  - 为网页设计提出具体建议（配色方案、动画风格、字体方向）

#### 节点 2: `generate_page` — 网页代码生成（核心）

- **输入**: `photo_analysis` + `user_prompt` + `invitation_info` + `review_feedback`(重试时)
- **输出**: `generated_html`, `generated_css`, `generated_js`
- **调用**: Gemini 2.5 Pro
- **职责**:
  - 生成完整的请帖网页三件套（HTML + CSS + JS）
  - HTML 包含语义化结构：Hero 区、信息区、照片廊、倒计时、邀请语
  - CSS 包含主题色、字体、布局、关键帧动画
  - JS 包含：花瓣/粒子动画（Canvas）、滚动触发动画、音乐控制、倒计时
  - 照片引用路径: `./photos/photo1.jpg` 等（相对路径）
  - 音乐引用路径: `./music/bgm.mp3`
- **关键约束**:
  - 生成的代码必须是纯 HTML/CSS/JS，无任何框架依赖
  - 必须响应式适配（移动端优先）
  - 音乐不能自动播放（浏览器限制），需要用户点击触发

#### 节点 3: `assemble_files` — 页面组装

- **输入**: `generated_html/css/js` + `user_photos` + `music_path`
- **输出**: `invitation_dir`, `invitation_url`
- **调用**: 纯 Python（无 AI）
- **职责**:
  - 创建 `invitations/{id}/` 目录
  - 写入 `index.html`, `style.css`, `script.js`
  - 复制用户照片到 `photos/` 子目录
  - 复制音乐文件到 `music/` 子目录
  - 生成访问 URL

#### 节点 4: `validate_output` — 校验

- **输入**: `invitation_dir`
- **输出**: `is_valid`, `review_feedback`
- **调用**: 纯 Python（HTML 解析检查）
- **职责**:
  - 解析 HTML 是否语法正确
  - 检查是否包含必要元素（照片引用、婚礼信息、音乐播放器）
  - 检查 CSS/JS 文件是否非空
  - 检查照片文件引用是否正确
  - 如不通过，生成具体反馈信息供重试使用

### 4.4 条件路由

```python
def should_retry(state: InvitationState) -> str:
    """根据校验结果决定是否重试"""
    if state["is_valid"]:
        return "end"                # 校验通过，结束
    elif state["retry_count"] < 2:
        return "generate_page"      # 校验失败，重试（最多 2 次）
    else:
        return "end"                # 超过重试次数，输出当前结果
```

---

## 五、API 设计

### 5.1 接口列表

| 方法 | 路径 | 描述 |
|------|------|------|
| `POST` | `/api/upload` | 上传照片（支持多张） |
| `POST` | `/api/upload/music` | 上传自定义背景音乐 |
| `POST` | `/api/generate` | 启动请帖生成任务 |
| `GET` | `/api/status/{task_id}` | SSE 流式推送生成进度 |
| `GET` | `/api/invitation/{id}` | 获取请帖元信息 |
| `GET` | `/api/templates` | 获取预设风格列表 |
| `GET` | `/i/{id}` | **请帖页面访问** (静态文件服务) |

### 5.2 核心接口详情

#### POST `/api/upload`

```json
// Request: multipart/form-data
// Field: photos (多个文件, 1~3张, 每张 < 10MB)

// Response 200:
{
  "photo_ids": ["abc123", "def456"],
  "photo_urls": ["/uploads/abc123.jpg", "/uploads/def456.jpg"]
}
```

#### POST `/api/generate`

```json
// Request:
{
  "photo_ids": ["abc123", "def456"],
  "style_prompt": "浪漫中式风格，以红色和金色为主色调，花瓣飘落动画",
  "invitation_info": {
    "groom_name": "张三",
    "bride_name": "李四",
    "date": "2026-05-20",
    "time": "12:00",
    "venue": "北京某五星级酒店宴会厅",
    "message": "诚邀您参加我们的婚礼，共同见证这幸福的时刻"
  },
  "music_id": "romantic-piano"
}

// Response 202:
{
  "task_id": "task_xxx",
  "status": "started"
}
```

#### GET `/api/status/{task_id}` (SSE)

```
data: {"status":"analyzing","progress":15,"message":"正在分析照片风格..."}
data: {"status":"generating","progress":40,"message":"正在生成请帖网页..."}
data: {"status":"assembling","progress":75,"message":"正在组装页面文件..."}
data: {"status":"validating","progress":90,"message":"正在校验输出..."}
data: {"status":"done","progress":100,"invitation_url":"/i/inv_xxx"}
```

---

## 六、请帖网页设计规范

### 6.1 页面结构（生成的 index.html）

```
┌─────────────────────────────────┐
│  🎵 音乐按钮 (右上角悬浮)        │
├─────────────────────────────────┤
│                                 │
│  📸 Hero 全屏区                  │
│  大照片背景 + 新人姓名            │
│  ↓ 向下滚动箭头动画              │
│                                 │
├─────────────────────────────────┤
│                                 │
│  💌 邀请语区                     │
│  "我们结婚啦" / 自定义消息        │
│  淡入动画                        │
│                                 │
├─────────────────────────────────┤
│                                 │
│  📅 婚礼信息区                   │
│  日期 + 时间 + 地点              │
│  ⏳ 倒计时: XX天 XX时 XX分       │
│                                 │
├─────────────────────────────────┤
│                                 │
│  📸 照片画廊区                   │
│  多张照片轮播/排列               │
│  滚动触发展示动画                │
│                                 │
├─────────────────────────────────┤
│                                 │
│  💐 尾部祝福语                   │
│  期待您的到来                    │
│                                 │
└─────────────────────────────────┘
│                                 │
│  🌸 全屏花瓣/粒子飘落动画        │  ← Canvas 覆盖层
│  (贯穿整个页面)                  │
└─────────────────────────────────┘
```

### 6.2 必须包含的动画效果

| 动画 | 实现方式 | 描述 |
|------|---------|------|
| **花瓣/粒子飘落** | Canvas + requestAnimationFrame | 全屏飘落的花瓣或心形粒子 |
| **滚动淡入** | Intersection Observer + CSS transition | 各区域滚动到视口时淡入 |
| **Hero 视差** | scroll event + transform | 背景图片缓慢移动 |
| **倒计时跳动** | setInterval + CSS | 数字翻转/跳动效果 |
| **向下箭头** | CSS keyframes | 上下浮动的引导箭头 |
| **照片画廊** | CSS transition / JS | 照片切换或网格展示动画 |

### 6.3 音乐播放器规范

```javascript
// 浏览器限制: 不能自动播放音乐
// 方案: 打开页面时显示一个全屏"欢迎"遮罩, 用户点击后:
// 1. 开始播放音乐
// 2. 遮罩淡出
// 3. 显示请帖内容
```

### 6.4 设计风格 Token

| Token | 默认值（中式浪漫） | 说明 |
|-------|------------------|------|
| `--color-primary` | `#C9363E` (中国红) | 主色调 |
| `--color-secondary` | `#D4AF37` (金色) | 辅色调 |
| `--color-bg` | `#FDF5E6` (象牙白) | 背景色 |
| `--color-text` | `#2C1810` (深棕) | 文字色 |
| `--font-display` | `'Noto Serif SC'` | 标题字体 |
| `--font-body` | `'Noto Sans SC'` | 正文字体 |
| `--animation-particles` | `petal` | 粒子类型: petal/heart/star |

> 这些值由 AI 根据用户提示词和照片分析动态生成。

---

## 七、环境配置

### 7.1 环境变量

```env
# .env.example

# Gemini API
GOOGLE_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.5-pro-preview-06-05

# 服务配置
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
FRONTEND_PORT=5173

# 文件存储
UPLOAD_DIR=./uploads
INVITATION_DIR=./invitations

# 请帖访问基础 URL (生产环境改为实际域名)
BASE_URL=http://localhost:8000
```

### 7.2 后端依赖

```
# requirements.txt
fastapi>=0.115.0
uvicorn[standard]>=0.34.0
python-multipart>=0.0.18
langgraph>=0.2.0
langchain-google-genai>=2.1.0
google-generativeai>=0.8.0
pillow>=11.0.0
python-dotenv>=1.0.0
beautifulsoup4>=4.12.0
aiofiles>=24.1.0
```

---

## 八、风险与对策

| 风险 | 概率 | 影响 | 对策 |
|------|------|------|------|
| LLM 生成的 HTML/JS 有语法错误 | 高 | 高 | validate 节点检查 + 自动重试 |
| 动画在某些浏览器不兼容 | 中 | 中 | 使用标准 Web API，避免实验性特性 |
| 生成的页面手机显示异常 | 中 | 高 | prompt 中强调响应式，validate 检查 viewport meta |
| 音乐浏览器自动播放被阻止 | 确定 | 低 | 采用"点击进入"交互模式 |
| 单次 LLM 上下文放不下完整代码 | 低 | 高 | 分离 HTML/CSS/JS 生成或使用长上下文模型 |
| 花瓣动画性能差（低端手机） | 中 | 中 | Canvas 粒子数量限制 + 性能检测降级 |
