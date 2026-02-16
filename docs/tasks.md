# 📋 任务执行手册 — AI 电子请帖生成器

> **使用说明**: 本文档是给 AI 编码助手（如 Gemini）的施工蓝图。  
> **执行顺序**: 严格按 Task ID 顺序执行，每个任务包含完整的上下文和代码模板。  
> **前置阅读**: 执行任何任务前，请先阅读 `docs/architecture.md` 了解整体架构。  
> **核心理念**: 本项目生成的"请帖"是**带浪漫动画和音乐的网页**，不是图片。

---

## 任务总览

| Phase | 任务范围 | 任务数 |
|-------|---------|--------|
| **0** | 项目初始化 | 3 |
| **1** | 后端基础设施（配置、服务层、数据模型） | 4 |
| **2** | LangGraph 工作流（核心） | 5 |
| **3** | 后端 API 层 | 4 |
| **4** | 前端设计系统 + 页面 | 6 |
| **5** | 前后端联调 + 打磨 | 3 |

---

## Phase 0: 项目初始化

### Task 0.1: 初始化前端项目

**目标**: 用 Vite 创建 React 前端项目骨架。

**操作步骤**:

1. 在项目根目录下执行：
```bash
cd e:\GithubProjects\Wedding_invitation
npx -y create-vite@latest frontend -- --template react
cd frontend
npm install
npm install react-router-dom
```

2. 清理 Vite 默认模板的多余文件：
   - 删除 `src/App.css` 中的默认样式（保留空文件）
   - 删除 `src/index.css` 中的默认样式（保留空文件）
   - 清空 `src/App.jsx` 为基本骨架

3. 创建目录结构：
```
frontend/src/
├── assets/music/          # 空目录，后续放预设音乐
├── components/            # 空目录
├── pages/                 # 空目录
├── hooks/                 # 空目录
└── services/              # 空目录
```

**验收标准**:
- [ ] `npm run dev` 能启动，浏览器显示空白或基本 React 页面
- [ ] 目录结构与上述一致
- [ ] `react-router-dom` 已安装

---

### Task 0.2: 初始化后端项目

**目标**: 创建 FastAPI 后端项目的目录结构和依赖文件。

**操作步骤**:

1. 创建目录结构：
```
backend/
├── app/
│   ├── __init__.py          # 空文件
│   ├── main.py              # 暂为最小 FastAPI 应用
│   ├── config.py            # 暂为空
│   ├── api/
│   │   └── __init__.py
│   ├── graph/
│   │   ├── __init__.py
│   │   └── nodes/
│   │       └── __init__.py
│   ├── services/
│   │   └── __init__.py
│   ├── models/
│   │   └── __init__.py
│   └── prompts/             # 普通目录，放 .md 文件
│       └── .gitkeep
├── uploads/                 # 空目录 + .gitkeep
├── invitations/             # 空目录 + .gitkeep
└── requirements.txt
```

2. `backend/requirements.txt` 内容：
```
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

3. `backend/app/main.py` 最小内容：
```python
from fastapi import FastAPI

app = FastAPI(title="Wedding Invitation Generator")

@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

4. 安装依赖：
```bash
cd backend
pip install -r requirements.txt
```

**验收标准**:
- [ ] `uvicorn app.main:app --reload` 能启动 (在 backend 目录下)
- [ ] 访问 `http://localhost:8000/health` 返回 `{"status": "ok"}`
- [ ] 所有 `__init__.py` 已创建

---

### Task 0.3: 环境配置文件

**目标**: 创建 `.env`、`.gitignore`、`README.md` 等项目配置文件。

**操作步骤**:

1. 创建 `backend/.env.example`:
```env
GOOGLE_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.5-pro-preview-06-05
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
UPLOAD_DIR=./uploads
INVITATION_DIR=./invitations
BASE_URL=http://localhost:8000
```

2. 创建 `backend/.env`（复制 .env.example，填入真实 key）

3. 创建根目录 `.gitignore`:
```gitignore
# Dependencies
node_modules/
__pycache__/
*.pyc
.venv/
venv/

# Environment
.env
.env.local

# Uploads & Generated
backend/uploads/*
!backend/uploads/.gitkeep
backend/invitations/*
!backend/invitations/.gitkeep

# IDE
.vscode/
.idea/

# Build
frontend/dist/
```

4. 创建根目录 `README.md`（简单项目说明）

**验收标准**:
- [ ] `.env.example` 存在且包含所有必要变量
- [ ] `.gitignore` 正确忽略 node_modules、__pycache__、.env、uploads/*

---

## Phase 1: 后端基础设施

### Task 1.1: 配置管理模块

**目标**: 实现 `config.py`，统一管理所有配置项，从 `.env` 读取。

**文件**: `backend/app/config.py`

**实现要求**:

```python
"""
用 pydantic-settings 或简单的 dotenv 方式加载配置。
需要包含以下配置项:

class Settings:
    GOOGLE_API_KEY: str          # Gemini API Key
    GEMINI_MODEL: str            # 默认 "gemini-2.5-pro-preview-06-05"
    BACKEND_HOST: str            # 默认 "0.0.0.0"
    BACKEND_PORT: int            # 默认 8000
    UPLOAD_DIR: str              # 默认 "./uploads"
    INVITATION_DIR: str          # 默认 "./invitations"
    BASE_URL: str                # 默认 "http://localhost:8000"

提供一个全局单例: settings = Settings()
"""
```

**要点**:
- 使用 `python-dotenv` 的 `load_dotenv()` 加载 `.env`
- 启动时检查 `GOOGLE_API_KEY` 是否存在，不存在则 warning
- 确保 `UPLOAD_DIR` 和 `INVITATION_DIR` 目录存在（不存在则自动创建）

**验收标准**:
- [ ] `from app.config import settings` 可正常导入
- [ ] `settings.GOOGLE_API_KEY` 能读到 .env 中的值
- [ ] 启动时自动创建 uploads/ 和 invitations/ 目录

---

### Task 1.2: Pydantic 数据模型

**目标**: 定义所有 API 请求/响应的 Pydantic 模型。

**文件**: `backend/app/models/schemas.py`

**需要定义的模型**:

```python
"""
1. UploadResponse — 照片上传响应
   - photo_ids: list[str]
   - photo_urls: list[str]

2. InvitationInfo — 请帖信息 (嵌套在请求中)
   - groom_name: str          # 新郎姓名
   - bride_name: str          # 新娘姓名  
   - date: str                # 婚礼日期 "2026-05-20"
   - time: str                # 婚礼时间 "12:00"
   - venue: str               # 婚礼地点
   - message: str = "诚邀您参加我们的婚礼"  # 邀请语

3. GenerateRequest — 生成请求
   - photo_ids: list[str]     # 1~3 个
   - style_prompt: str        # 风格提示词
   - invitation_info: InvitationInfo
   - music_id: str = "romantic-piano"  # 预设音乐ID 或上传的音乐ID

4. GenerateResponse — 生成响应
   - task_id: str
   - status: str

5. SSEMessage — SSE 推送消息
   - status: str              # analyzing | generating | assembling | validating | done | error
   - progress: int            # 0-100
   - message: str             # 用户友好的进度描述
   - invitation_url: str | None  # 完成时提供

6. InvitationMeta — 请帖元信息
   - invitation_id: str
   - invitation_url: str
   - created_at: str
   - groom_name: str
   - bride_name: str
"""
```

**验收标准**:
- [ ] 所有模型可正常 import
- [ ] Pydantic 校验生效（如 photo_ids 为空列表时报错）

---

### Task 1.3: Gemini 服务封装

**目标**: 封装 Gemini API 调用，提供文本生成和多模态（图片+文本）两种方法。

**文件**: `backend/app/services/gemini_service.py`

**接口设计**:

```python
"""
class GeminiService:
    def __init__(self):
        # 初始化 Gemini 客户端
        # 使用 google-generativeai 库
        # 从 config.settings 读取 API Key 和 Model

    async def analyze_image(self, image_paths: list[str], prompt: str) -> str:
        '''
        多模态调用: 发送图片 + 文本提示词给 Gemini
        用于照片分析节点
        
        参数:
            image_paths: 图片文件路径列表
            prompt: 分析提示词
        返回:
            Gemini 的文本响应
        '''

    async def generate_text(self, prompt: str) -> str:
        '''
        纯文本调用: 发送文本提示词给 Gemini
        用于代码生成节点
        
        参数:
            prompt: 提示词（包含生成网页的指令）
        返回:
            Gemini 的文本响应（包含生成的代码）
        '''

# 全局单例
gemini_service = GeminiService()
"""
```

**实现要点**:
- 使用 `google.generativeai` 库
- `analyze_image`: 用 `PIL.Image.open()` 加载图片，传入 `model.generate_content([prompt, img1, img2, ...])`
- `generate_text`: 直接传文本 `model.generate_content(prompt)`
- 异常处理: 捕获 API 错误，抛出自定义异常或返回错误信息
- 注意: `google-generativeai` 目前主要是同步API，需要用 `asyncio.to_thread()` 包装为异步

**验收标准**:
- [ ] 能成功调用 Gemini API 进行文本生成
- [ ] 能成功发送图片进行多模态分析
- [ ] API Key 无效时有清晰的错误提示

---

### Task 1.4: 文件存储服务

**目标**: 封装文件存储操作（保存上传文件、创建请帖目录、复制文件）。

**文件**: `backend/app/services/storage_service.py`

**接口设计**:

```python
"""
class StorageService:
    async def save_upload(self, file: UploadFile) -> tuple[str, str]:
        '''
        保存上传的文件到 uploads/ 目录
        返回: (file_id, file_path)
        - file_id: uuid 格式
        - file_path: 实际存储路径
        '''

    async def create_invitation_dir(self, invitation_id: str) -> str:
        '''
        创建请帖目录: invitations/{invitation_id}/
        同时创建子目录: photos/, music/
        返回: 目录的绝对路径
        '''

    async def copy_photos_to_invitation(
        self, photo_paths: list[str], invitation_dir: str
    ) -> list[str]:
        '''
        将照片复制到请帖的 photos/ 子目录
        返回: 新的相对路径列表 ["photos/photo1.jpg", ...]
        '''

    async def copy_music_to_invitation(
        self, music_path: str, invitation_dir: str
    ) -> str:
        '''
        将音乐文件复制到请帖的 music/ 子目录
        返回: 新的相对路径 "music/bgm.mp3"
        '''

    async def write_invitation_files(
        self, invitation_dir: str, html: str, css: str, js: str
    ):
        '''
        将 HTML/CSS/JS 代码写入请帖目录
        写入: index.html, style.css, script.js
        '''

    def get_upload_path(self, file_id: str) -> str:
        '''根据 file_id 获取上传文件的实际路径'''

    def get_invitation_url(self, invitation_id: str) -> str:
        '''生成请帖的访问 URL: {BASE_URL}/i/{invitation_id}'''

storage_service = StorageService()
"""
```

**实现要点**:
- 上传文件用 UUID 命名，保留原始扩展名
- 图片复制时改名为 photo1.jpg, photo2.jpg, photo3.jpg（简化引用）
- 使用 `aiofiles` 进行异步文件写入
- 使用 `shutil.copy2` 复制文件（可用 asyncio.to_thread 包装）

**验收标准**:
- [ ] 上传文件能正确保存到 uploads/ 目录
- [ ] 能创建请帖目录并写入 HTML/CSS/JS
- [ ] 照片复制后按 photo1, photo2 编号

---

## Phase 2: LangGraph 工作流（核心）

### Task 2.1: 定义工作流状态

**目标**: 定义 LangGraph 工作流的 State TypedDict。

**文件**: `backend/app/graph/state.py`

**完整代码**（直接使用）:

```python
from typing import TypedDict, Optional


class InvitationState(TypedDict):
    """请帖生成工作流的完整状态"""

    # ── 用户输入（由 API 层初始化）──
    user_photos: list[str]          # 用户照片路径列表
    user_prompt: str                 # 用户风格提示词
    invitation_info: dict            # 婚礼信息字典
    music_path: str                  # 背景音乐文件路径

    # ── AI 中间产物 ──
    photo_analysis: str              # 照片分析结果
    generated_html: str              # 生成的 HTML
    generated_css: str               # 生成的 CSS
    generated_js: str                # 生成的 JS

    # ── 最终输出 ──
    invitation_id: str               # 请帖 ID
    invitation_dir: str              # 请帖目录路径
    invitation_url: str              # 请帖访问 URL

    # ── 流程控制 ──
    status: str                      # 当前步骤状态
    progress: int                    # 进度 0-100
    error_message: Optional[str]     # 错误信息
    is_valid: bool                   # 校验是否通过
    retry_count: int                 # 重试计数
    review_feedback: str             # 校验反馈（重试时使用）
```

**验收标准**:
- [ ] 可正常 import: `from app.graph.state import InvitationState`

---

### Task 2.2: 照片分析节点

**目标**: 实现 `analyze_photos` 节点，用 Gemini Vision 分析用户照片。

**文件**: `backend/app/graph/nodes/analyze.py`

**实现要求**:

```python
"""
async def analyze_photos(state: InvitationState) -> dict:
    1. 从 state 取出 user_photos（照片路径列表）
    2. 调用 gemini_service.analyze_image()，传入照片和分析 prompt
    3. 返回更新:
       {
           "photo_analysis": "...(分析结果)...",
           "status": "analyzing",
           "progress": 20
       }
"""
```

**分析 Prompt 模板** (保存到 `backend/app/prompts/analyze_photo.md`):

```markdown
你是一位专业的视觉设计分析师。请仔细分析以下照片，为网页版电子请帖的设计提供指导。

请输出以下 JSON 格式的分析结果：

{
  "color_palette": {
    "primary": "#hex值",
    "secondary": "#hex值",
    "accent": "#hex值",
    "background": "#hex值",
    "text": "#hex值"
  },
  "mood": "浪漫/庄重/活泼/复古/清新/...",
  "scene": "室内/室外/..., 简要描述",
  "style_suggestions": {
    "animation_type": "petal/heart/star/sparkle",
    "font_style": "衬线体/无衬线体/手写体",
    "layout_tone": "简要描述推荐的设计方向"
  }
}

注意：色值必须基于照片的真实色彩提取，mood 要准确反映照片氛围。
```

**验收标准**:
- [ ] 传入照片路径，能返回结构化的分析结果
- [ ] 返回的 dict 包含 `photo_analysis`, `status`, `progress` 三个字段
- [ ] 照片不存在时有错误处理

---

### Task 2.3: 网页代码生成节点（核心中的核心）

**目标**: 实现 `generate_page` 节点，用 Gemini 生成完整的请帖网页代码。

**文件**: `backend/app/graph/nodes/generate_page.py`

**实现要求**:

```python
"""
async def generate_page(state: InvitationState) -> dict:
    1. 构建 prompt，包含:
       - 照片分析结果 (state["photo_analysis"])
       - 用户风格提示词 (state["user_prompt"])
       - 婚礼信息 (state["invitation_info"])
       - 照片文件名列表 (用于代码中引用)
       - 重试反馈 (state["review_feedback"]，首次为空)
       - 详细的代码生成要求（见下方 prompt 模板）
    2. 调用 gemini_service.generate_text(prompt)
    3. 从响应中解析出 HTML、CSS、JS 三段代码
       - 期望 Gemini 用 ```html ```, ```css ```, ```js ``` 标记分隔
       - 需要写一个 parse 函数从响应中提取这三段
    4. 返回更新:
       {
           "generated_html": "...",
           "generated_css": "...",
           "generated_js": "...",
           "status": "generating",
           "progress": 50,
           "retry_count": state["retry_count"] + (1 if state.get("review_feedback") else 0)
       }
"""
```

**代码生成 Prompt 模板** (保存到 `backend/app/prompts/generate_page.md`):

这是本项目最重要的 prompt，需要非常详细：

````markdown
你是一位顶尖的前端开发工程师，专精于制作精美的婚礼电子请帖网页。

## 任务

根据以下信息，生成一个完整的婚礼电子请帖网页。输出三个文件的完整代码：HTML、CSS、JS。

## 输入信息

### 照片分析
{photo_analysis}

### 用户风格偏好
{user_prompt}

### 婚礼信息
- 新郎: {groom_name}
- 新娘: {bride_name}
- 日期: {date}
- 时间: {time}
- 地点: {venue}
- 邀请语: {message}

### 照片文件
照片路径（在 HTML/CSS 中使用以下相对路径引用）:
{photo_references}

### 音乐文件
音乐路径: ./music/bgm.mp3

{retry_section}

## 输出要求

### 页面结构 (index.html)
1. **欢迎遮罩**: 全屏遮罩层，显示"点击进入"按钮，点击后播放音乐并淡出遮罩
2. **Hero 区**: 全屏背景（使用第一张照片），居中显示新人姓名，底部有向下滚动动画箭头
3. **邀请语区**: 展示邀请文案，带淡入动画
4. **婚礼信息区**: 日期、时间、地点，带倒计时（天/时/分/秒）
5. **照片画廊**: 展示所有照片，带滚动触发的展现动画
6. **结尾祝福**: 结尾祝福语句
7. **音乐控制按钮**: 右上角固定悬浮的音乐播放/暂停按钮
8. **花瓣/粒子动画 Canvas**: 全屏覆盖的 Canvas，绘制飘落动画

### 样式要求 (style.css)
- 使用 CSS 变量定义主题色（从照片分析的配色方案中取值）
- Google Fonts: Noto Serif SC (标题) + Noto Sans SC (正文)
- 移动端优先响应式布局 (375px 基准, 768px/1024px 断点)
- 所有动画使用 CSS keyframes 或 transition
- 滚动触发动画用 `.visible` class 控制

### 交互逻辑 (script.js)
- **音乐控制**: 点击欢迎遮罩 → 播放音乐 + 隐藏遮罩；右上角按钮切换播放/暂停
- **花瓣/粒子动画**: 使用 Canvas + requestAnimationFrame 实现全屏飘落效果
  - 粒子类型根据风格选择: 花瓣(petal)/爱心(heart)/星星(star)
  - 粒子数量: 移动端 30个, 桌面端 60个
- **滚动动画**: 使用 IntersectionObserver 监听各 section，进入视口时添加 `.visible` class
- **倒计时**: setInterval 每秒更新，计算距离婚礼日期的剩余天/时/分/秒
- **视差效果**: Hero 区背景图随滚动缓慢移动

### 技术约束
- 纯 HTML + CSS + JS，不依赖任何框架或库
- 不使用 ES Module import，所有 JS 在一个文件中
- CSS 和 JS 通过 `<link>` 和 `<script>` 引入（不内联）
- HTML 中引用: `<link rel="stylesheet" href="./style.css">` 和 `<script src="./script.js"></script>`
- 必须包含 `<meta name="viewport" content="width=device-width, initial-scale=1.0">`
- 字体通过 `<link>` 引入 Google Fonts

## 输出格式

请严格按以下格式输出三段代码，我会通过标记来解析：

```html
(完整的 index.html 代码)
```

```css
(完整的 style.css 代码)
```

```js
(完整的 script.js 代码)
```
````

**代码解析函数**:
```python
import re

def parse_generated_code(response: str) -> tuple[str, str, str]:
    """
    从 Gemini 响应中解析出 HTML, CSS, JS 三段代码。
    匹配 ```html ... ```, ```css ... ```, ```js ... ``` 代码块。
    """
    html = re.search(r'```html\s*\n(.*?)```', response, re.DOTALL)
    css = re.search(r'```css\s*\n(.*?)```', response, re.DOTALL)
    js = re.search(r'```(?:js|javascript)\s*\n(.*?)```', response, re.DOTALL)
    
    return (
        html.group(1).strip() if html else "",
        css.group(1).strip() if css else "",
        js.group(1).strip() if js else "",
    )
```

**验收标准**:
- [ ] 能正确构建 prompt 并调用 Gemini
- [ ] 能从响应中解析出 HTML、CSS、JS 三段代码
- [ ] 解析失败时有降级处理（如将整个响应作为 HTML）
- [ ] 重试时 prompt 中包含上次的 review_feedback

---

### Task 2.4: 页面组装节点 + 输出校验节点

**目标**: 实现 `assemble_files`（文件组装）和 `validate_output`（校验）两个节点。

**文件**:
- `backend/app/graph/nodes/assemble.py`
- `backend/app/graph/nodes/validate.py`

**assemble_files 实现**:

```python
"""
async def assemble_files(state: InvitationState) -> dict:
    1. 生成 invitation_id (uuid)
    2. 调用 storage_service.create_invitation_dir(invitation_id)
    3. 调用 storage_service.write_invitation_files(invitation_dir, html, css, js)
    4. 调用 storage_service.copy_photos_to_invitation(user_photos, invitation_dir)
    5. 调用 storage_service.copy_music_to_invitation(music_path, invitation_dir)
    6. 返回:
       {
           "invitation_id": invitation_id,
           "invitation_dir": invitation_dir,
           "invitation_url": storage_service.get_invitation_url(invitation_id),
           "status": "assembling",
           "progress": 75
       }
"""
```

**validate_output 实现**:

```python
"""
async def validate_output(state: InvitationState) -> dict:
    用 BeautifulSoup 解析 HTML，检查:
    1. HTML 能成功解析（不是乱码）
    2. 包含 <meta name="viewport"> 标签
    3. 包含到 style.css 的 <link> 引用
    4. 包含到 script.js 的 <script> 引用
    5. CSS 文件非空（> 100 字符）
    6. JS 文件非空（> 100 字符）
    7. HTML 中包含新人姓名文本
    
    任何检查失败 → is_valid=False, review_feedback 描述具体问题
    全部通过 → is_valid=True
    
    返回:
    {
        "is_valid": True/False,
        "review_feedback": "具体问题描述..." or "",
        "status": "validating" if not valid else "done",
        "progress": 90 if not valid else 100
    }
"""
```

**验收标准**:
- [ ] assemble_files 能正确创建目录和写入所有文件
- [ ] validate_output 能检测出缺少 viewport meta 的 HTML
- [ ] 校验失败时 review_feedback 包含有用的改进信息

---

### Task 2.5: 组装工作流图

**目标**: 将所有节点串联为完整的 LangGraph 工作流。

**文件**: `backend/app/graph/workflow.py`

**完整实现模板**:

```python
from langgraph.graph import StateGraph, END
from app.graph.state import InvitationState
from app.graph.nodes.analyze import analyze_photos
from app.graph.nodes.generate_page import generate_page
from app.graph.nodes.assemble import assemble_files
from app.graph.nodes.validate import validate_output


def should_retry(state: InvitationState) -> str:
    """条件路由: 校验失败且重试次数 < 2 则重新生成"""
    if state.get("is_valid", False):
        return "end"
    elif state.get("retry_count", 0) < 2:
        return "generate_page"
    else:
        return "end"


def build_workflow():
    """构建并编译 LangGraph 工作流"""
    workflow = StateGraph(InvitationState)

    # 添加节点
    workflow.add_node("analyze_photos", analyze_photos)
    workflow.add_node("generate_page", generate_page)
    workflow.add_node("assemble_files", assemble_files)
    workflow.add_node("validate_output", validate_output)

    # 定义边: 线性流程
    workflow.set_entry_point("analyze_photos")
    workflow.add_edge("analyze_photos", "generate_page")
    workflow.add_edge("generate_page", "assemble_files")
    workflow.add_edge("assemble_files", "validate_output")

    # 条件路由: 校验后决定结束还是重试
    workflow.add_conditional_edges(
        "validate_output",
        should_retry,
        {
            "end": END,
            "generate_page": "generate_page",
        },
    )

    return workflow.compile()


# 编译好的工作流实例
invitation_workflow = build_workflow()
```

**验收标准**:
- [ ] `from app.graph.workflow import invitation_workflow` 可正常导入
- [ ] 工作流的图结构正确: analyze → generate → assemble → validate → (end 或 retry)
- [ ] 可以用 mock 数据跑通整个流程（不调真实 API 时用假数据测试流程）

---

## Phase 3: 后端 API 层

### Task 3.1: 文件上传接口

**目标**: 实现照片和音乐的上传 API。

**文件**: `backend/app/api/upload.py`

**接口**:

```python
"""
POST /api/upload
- 接收 multipart/form-data, field name = "photos"
- 支持 1~3 个文件，每个 < 10MB
- 只接受 image/jpeg, image/png, image/webp
- 调用 storage_service.save_upload() 保存
- 返回 UploadResponse (photo_ids + photo_urls)

POST /api/upload/music (可选)
- 接收单个音乐文件
- 只接受 audio/mpeg, audio/wav, audio/ogg
- < 15MB
- 返回 {"music_id": "...", "music_url": "..."}
"""
```

**验收标准**:
- [ ] 能上传 JPG/PNG 照片并返回 photo_id
- [ ] 超过 3 张或超过 10MB 时返回 400 错误
- [ ] 非图片文件被拒绝

---

### Task 3.2: 生成任务接口 + SSE 进度推送

**目标**: 实现启动生成任务和 SSE 进度流的 API。

**文件**: `backend/app/api/generate.py`

**接口**:

```python
"""
POST /api/generate
- 接收 GenerateRequest
- 生成 task_id
- 在后台启动 LangGraph 工作流 (asyncio.create_task 或 BackgroundTasks)
- 立即返回 GenerateResponse {task_id, status: "started"}

GET /api/status/{task_id}
- SSE (Server-Sent Events) 端点
- 工作流每个节点执行完后，发送一条 SSE 消息
- 实现方式: 
  - 用一个全局 dict 存储每个 task_id 的状态
  - 工作流节点执行时更新这个 dict
  - SSE endpoint 轮询这个 dict 并推送变化
  - 或者使用 asyncio.Queue 在工作流和 SSE 间传递消息

GET /api/invitation/{invitation_id}
- 返回 InvitationMeta (请帖元信息)
"""
```

**SSE 实现关键代码**:

```python
from fastapi.responses import StreamingResponse
import asyncio, json

# 全局任务状态存储
task_queues: dict[str, asyncio.Queue] = {}

async def sse_endpoint(task_id: str):
    queue = task_queues.get(task_id)
    if not queue:
        return {"error": "task not found"}
    
    async def event_stream():
        while True:
            message = await queue.get()
            yield f"data: {json.dumps(message, ensure_ascii=False)}\n\n"
            if message.get("status") in ("done", "error"):
                break
    
    return StreamingResponse(event_stream(), media_type="text/event-stream")
```

**验收标准**:
- [ ] POST /api/generate 立即返回 task_id（不阻塞）
- [ ] GET /api/status/{task_id} 返回 SSE 流
- [ ] 工作流执行过程中，SSE 能收到多条进度消息
- [ ] 工作流完成时，SSE 最后一条消息包含 invitation_url

---

### Task 3.3: 静态文件服务 + 路由汇总

**目标**: 配置 FastAPI 服务生成的请帖页面，并汇总所有路由。

**文件**:
- `backend/app/api/router.py` — 路由汇总
- `backend/app/main.py` — 更新入口

**实现要求**:

```python
# router.py
"""
将 upload.py 和 generate.py 的路由用 APIRouter 组织:
api_router = APIRouter(prefix="/api")
api_router.include_router(upload_router)
api_router.include_router(generate_router)
"""

# main.py 更新
"""
1. 引入 api_router 并注册
2. 配置 CORS 中间件 (allow_origins=["*"] 开发阶段)
3. 挂载静态文件:
   - /uploads → backend/uploads/ (上传文件访问)
   - /i → backend/invitations/ (请帖页面访问)
   
   关键: /i/{invitation_id} 需要映射到 invitations/{invitation_id}/index.html
   使用 StaticFiles 挂载:
   app.mount("/i", StaticFiles(directory="invitations", html=True))
   
4. 保留 /health 接口
"""
```

**验收标准**:
- [ ] 访问 `/i/{invitation_id}/` 能正确展示生成的请帖网页
- [ ] 请帖页面中的 CSS/JS/图片引用路径正确
- [ ] CORS 已配置，前端可以跨域调用 API
- [ ] `/docs` 能看到 FastAPI Swagger 文档

---

### Task 3.4: 预设风格模板接口

**目标**: 提供预设的风格模板数据，前端展示为可选风格卡片。

**文件**: `backend/app/api/generate.py` (追加到现有文件)

**数据定义**:

```python
"""
GET /api/templates
返回预设风格列表:

STYLE_TEMPLATES = [
    {
        "id": "chinese-classic",
        "name": "中式古典",
        "description": "红色金色为主，牡丹纹样，端庄大气",
        "prompt": "中式古典婚礼风格，以中国红和金色为主色调，融入牡丹、祥云等传统纹样，端庄大气，喜庆祥和",
        "preview_color": "#C9363E"
    },
    {
        "id": "romantic-garden",
        "name": "浪漫花园",
        "description": "粉色花卉，清新浪漫，花瓣飘落",
        "prompt": "浪漫花园婚礼风格，柔和粉色和淡绿色，充满鲜花和自然元素，清新浪漫，如置身花园之中",
        "preview_color": "#E8B4B8"
    },
    {
        "id": "minimalist-modern",
        "name": "极简现代",
        "description": "黑白灰金，简约高级，几何线条",
        "prompt": "极简现代风格，黑白灰为基调搭配金色点缀，简约大气的几何线条，高级感与现代感并存",
        "preview_color": "#2C2C2C"
    },
    {
        "id": "vintage-film",
        "name": "复古胶片",
        "description": "暖色调，胶片质感，怀旧温馨",
        "prompt": "复古胶片风格，暖色调滤镜质感，带有微妙的颗粒感和褪色效果，怀旧而温馨",
        "preview_color": "#C4956A"
    },
    {
        "id": "starry-night",
        "name": "星空之夜",
        "description": "深蓝星空，闪烁星光，梦幻浪漫",
        "prompt": "星空之夜主题，深蓝色和紫色的夜空背景，点缀闪烁的星星和月光，梦幻浪漫",
        "preview_color": "#1B1464"
    }
]
"""
```

**验收标准**:
- [ ] GET /api/templates 返回 5 个预设风格
- [ ] 每个风格包含 id, name, description, prompt, preview_color

---

## Phase 4: 前端页面

### Task 4.1: 全局样式 + 设计系统

**目标**: 建立前端设计系统（CSS 变量、字体、基础样式）。

**文件**: `frontend/src/index.css`

**设计 Token**:
```css
:root {
  /* 主色: 渐变金色 + 深酒红 */
  --color-primary: #C9363E;       /* 酒红 */
  --color-primary-light: #E8686F;
  --color-secondary: #D4AF37;     /* 金色 */
  --color-secondary-light: #F5E6CC;
  --color-bg: #0D0D0D;            /* 深色背景 */
  --color-bg-card: rgba(255,255,255,0.05); /* 玻璃拟态卡片 */
  --color-text: #F5F0EB;
  --color-text-muted: #A09888;
  --color-border: rgba(212,175,55,0.2);
  
  /* 字体 */
  --font-display: 'Playfair Display', 'Noto Serif SC', serif;
  --font-body: 'Inter', 'Noto Sans SC', sans-serif;
  
  /* 间距 */
  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 16px;
  --space-lg: 24px;
  --space-xl: 40px;
  --space-2xl: 64px;
  
  /* 圆角 */
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 20px;
  
  /* 过渡 */
  --transition-fast: 0.2s ease;
  --transition-normal: 0.3s ease;
  --transition-slow: 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}
```

**Google Fonts**: 在 `frontend/index.html` 的 `<head>` 中添加:
```html
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Noto+Sans+SC:wght@300;400;500;700&family=Noto+Serif+SC:wght@400;600;700&family=Playfair+Display:wght@400;600;700&display=swap" rel="stylesheet">
```

**整体风格**: 深色 + 玻璃拟态卡片 + 金色描边 + 高端婚礼品牌感

**验收标准**:
- [ ] CSS 变量已定义
- [ ] Google Fonts 已引入
- [ ] `body` 设置深色背景、正确字体
- [ ] 页面整体基调是深色、优雅的

---

### Task 4.2: API 服务层 + 自定义 Hooks

**目标**: 前端 API 调用封装和核心 Hooks。

**文件**:
- `frontend/src/services/api.js`
- `frontend/src/hooks/useImageUpload.js`
- `frontend/src/hooks/useGeneration.js`

**api.js**:
```javascript
/**
 * const API_BASE = "http://localhost:8000";
 * 
 * uploadPhotos(files: File[]) → POST /api/upload → { photo_ids, photo_urls }
 * generateInvitation(data) → POST /api/generate → { task_id }
 * getTemplates() → GET /api/templates → [...]
 * subscribeToStatus(taskId, onMessage) → SSE /api/status/{taskId}
 *   - 创建 EventSource 连接
 *   - 每收到消息调用 onMessage(data)
 *   - 返回一个 close 函数用于清理
 */
```

**useGeneration Hook**:
```javascript
/**
 * function useGeneration() {
 *   const [status, setStatus] = useState("idle");   // idle | analyzing | generating | ... | done | error
 *   const [progress, setProgress] = useState(0);     // 0-100
 *   const [message, setMessage] = useState("");       // 进度文案
 *   const [invitationUrl, setInvitationUrl] = useState(null);
 * 
 *   async function startGeneration(data) {
 *     const { task_id } = await api.generateInvitation(data);
 *     api.subscribeToStatus(task_id, (msg) => {
 *       setStatus(msg.status);
 *       setProgress(msg.progress);
 *       setMessage(msg.message);
 *       if (msg.invitation_url) setInvitationUrl(msg.invitation_url);
 *     });
 *   }
 * 
 *   return { status, progress, message, invitationUrl, startGeneration };
 * }
 */
```

**验收标准**:
- [ ] api.js 中所有函数可正常调用（需后端运行）
- [ ] SSE 订阅能正确接收消息

---

### Task 4.3: 首页 (HomePage)

**目标**: 产品 Landing Page，展示产品价值，引导用户创建请帖。

**文件**: `frontend/src/pages/HomePage/HomePage.jsx` + `.css`

**页面结构**:
1. **Hero 区**: 大标题"AI 生成你的专属电子请帖"，副标题，CTA 按钮"开始创建"
2. **特性展示**: 3 个特性卡片（AI 智能生成 / 浪漫动画效果 / 一键分享）
3. **示例展示**: 展示几种风格的请帖截图预览（可用占位色块替代）
4. **底部 CTA**: 再次引导"立即创建"

**设计要点**:
- 深色背景 + 金色渐变文字大标题
- 玻璃拟态特性卡片
- 微妙的悬浮动画
- CTA 按钮: 金色渐变背景 + hover 发光效果

**验收标准**:
- [ ] 页面有高端婚礼品牌感，不能像普通 SaaS 页面
- [ ] CTA 按钮点击跳转到 /create
- [ ] 响应式：手机端正常显示

---

### Task 4.4: 创建页 (CreatePage)

**目标**: 核心操作页面，包含照片上传、风格选择、信息填写、提交生成。

**文件**: `frontend/src/pages/CreatePage/CreatePage.jsx` + `.css`

**页面结构（步骤流程）**:

可以做成单页多区域或者步骤引导（Step 1/2/3），推荐**单页长滚动**：

1. **照片上传区** (ImageUploader 组件)
   - 拖拽上传区域，虚线边框
   - 支持点击或拖拽上传
   - 上传后显示缩略图预览，可删除
   - 限制 1~3 张

2. **风格选择区** (StyleSelector 组件)
   - 5 个预设风格卡片（从 /api/templates 获取）
   - 每个卡片: 色块 + 名称 + 描述
   - 选中态: 金色边框高亮
   - 底部"自定义"输入框: 用户可输入自由文本描述

3. **婚礼信息表单** (InvitationForm 组件)
   - 新郎姓名、新娘姓名
   - 婚礼日期（date picker 或文本输入）
   - 婚礼时间
   - 婚礼地点
   - 邀请语（textarea，有默认值）

4. **提交按钮**
   - "✨ 生成我的请帖"
   - 点击后校验表单 → 调用上传 API → 调用生成 API → 跳转到预览页

**验收标准**:
- [ ] 能正常上传照片并预览
- [ ] 能选择预设风格或输入自定义风格
- [ ] 表单校验：姓名和日期为必填
- [ ] 提交后跳转到 /preview/:taskId

---

### Task 4.5: 预览页 (PreviewPage)

**目标**: 展示生成进度和最终结果。

**文件**: `frontend/src/pages/PreviewPage/PreviewPage.jsx` + `.css`

**页面状态**:

1. **生成中状态**:
   - 大型进度条（带流光动画）
   - 当前步骤文字（"正在分析照片..." 等）
   - 进度百分比
   - 可选: 每个步骤的图标打勾

2. **生成完成状态**:
   - iframe 嵌入生成的请帖页面，全宽预览
   - 底部操作栏:
     - "🔗 复制分享链接" 按钮
     - "🔄 重新生成" 按钮（回到 /create）
     - "📱 手机预览" 切换 iframe 宽度为 375px

**实现要点**:
- URL: `/preview/:taskId`
- 进入页面后用 `useGeneration` hook 订阅 SSE
- 生成完成后 iframe src 设为 `invitationUrl`

**验收标准**:
- [ ] 进度条动画流畅
- [ ] 生成完成后 iframe 正确展示请帖
- [ ] 复制链接功能正常
- [ ] 手机预览模式切换正常

---

### Task 4.6: 路由配置 + App 骨架

**目标**: 配置 React Router，组装所有页面。

**文件**: `frontend/src/App.jsx`

**路由表**:
```jsx
/**
 * /          → HomePage
 * /create    → CreatePage
 * /preview/:taskId → PreviewPage
 */
```

**App 结构**:
```jsx
/**
 * <BrowserRouter>
 *   <Header />   ← 所有页面共享的顶部导航
 *   <Routes>
 *     <Route path="/" element={<HomePage />} />
 *     <Route path="/create" element={<CreatePage />} />
 *     <Route path="/preview/:taskId" element={<PreviewPage />} />
 *   </Routes>
 * </BrowserRouter>
 */
```

**Header 组件**: Logo（文字 logo "InvitAI"） + 导航链接（首页 / 创建请帖）

**验收标准**:
- [ ] 三个路由都能正确渲染
- [ ] Header 在所有页面显示
- [ ] 页面切换动画平滑

---

## Phase 5: 联调与打磨

### Task 5.1: 前后端联调

**目标**: 将前端与后端完整对接，走通全流程。

**操作步骤**:
1. 启动后端: `cd backend && uvicorn app.main:app --reload --port 8000`
2. 启动前端: `cd frontend && npm run dev`
3. 配置 Vite proxy（`vite.config.js`）将 `/api` 代理到后端
4. 走通完整流程: 上传照片 → 选风格 → 填信息 → 生成 → 预览

**验收标准**:
- [ ] 全流程无报错走通
- [ ] SSE 进度推送实时显示
- [ ] 生成的请帖能在 iframe 中正确显示
- [ ] 请帖页面有动画和音乐播放功能

---

### Task 5.2: 请帖参考模板

**目标**: 创建一个手写的高质量请帖 HTML 示例，既作为 prompt 中的 few-shot 参考，也用于验证静态文件服务。

**文件**: `backend/app/templates/example_invitation.html`

**要求**:
- 一个完整的、可独立运行的婚礼请帖网页（HTML/CSS/JS 写在一个文件中）
- 包含: 花瓣飘落动画、音乐播放器、倒计时、滚动动画
- 用假数据: "张三 & 李四, 2026-05-20"
- 这个模板可以作为 generate_page prompt 中的 few-shot 示例参考
- 也可以复制到 `invitations/example/` 目录用于测试静态服务

**验收标准**:
- [ ] 在浏览器中直接打开 HTML 文件能看到完整的、有动画的请帖
- [ ] 花瓣飘落动画流畅
- [ ] 音乐播放/暂停功能正常（需要有一个测试音频文件）

---

### Task 5.3: 全局优化与 Bug 修复

**目标**: 检查所有页面和功能的完整性，修复问题。

**检查清单**:
- [ ] 前端所有页面响应式适配（手机/平板/桌面）
- [ ] 错误处理: 生成失败时前端显示友好提示
- [ ] Loading 状态: 所有异步操作有加载指示
- [ ] 页面过渡动画
- [ ] 请帖页面在手机浏览器中正常显示
- [ ] 音乐在手机上通过交互触发后能正常播放
- [ ] SEO: 首页有 title、meta description

---

## 附录: 执行顺序依赖图

```
Phase 0 (全部并行)
  0.1 前端初始化
  0.2 后端初始化
  0.3 环境配置

Phase 1 (0.2 完成后)
  1.1 config.py        ← 0.2
  1.2 schemas.py       ← 0.2
  1.3 gemini_service   ← 1.1
  1.4 storage_service  ← 1.1

Phase 2 (1.x 完成后)
  2.1 state.py         ← 1.2
  2.2 analyze node     ← 1.3, 2.1
  2.3 generate node    ← 1.3, 2.1
  2.4 assemble+validate← 1.4, 2.1
  2.5 workflow.py      ← 2.2, 2.3, 2.4

Phase 3 (2.5 完成后)
  3.1 upload API       ← 1.4
  3.2 generate API     ← 2.5
  3.3 static + router  ← 3.1, 3.2
  3.4 templates API    ← 3.3

Phase 4 (0.1 完成后, 可与 Phase 1-3 并行)
  4.1 设计系统         ← 0.1
  4.2 API + Hooks      ← 4.1
  4.3 首页             ← 4.1
  4.4 创建页           ← 4.2
  4.5 预览页           ← 4.2
  4.6 路由 + App       ← 4.3, 4.4, 4.5

Phase 5 (Phase 3 + Phase 4 完成后)
  5.1 联调             ← 3.4, 4.6
  5.2 参考模板         ← 3.3
  5.3 全局优化         ← 5.1
```
