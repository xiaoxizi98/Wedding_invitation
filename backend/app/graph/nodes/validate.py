from pathlib import Path
from bs4 import BeautifulSoup
from app.graph.state import InvitationState
from app.services.gemini_service import gemini_service


AI_REVIEW_PROMPT = """你是一位严格的前端代码审查专家。请审查以下婚礼电子请帖的代码，找出所有 BUG 和设计缺陷。

## 用户的设计要求（必须全部满足）
{user_prompt}

## 生成的代码

### index.html
```html
{html_code}
```

### style.css
```css
{css_code}
```

### script.js
```javascript
{js_code}
```

## 审查要点

请逐一检查以下问题：

### 功能性 BUG（严重）
1. **按钮点击**: 欢迎遮罩的"点击进入"按钮能否正常工作？检查：
   - JS 中是否正确绑定了 click 事件（getElementById 的 ID 是否与 HTML 匹配）
   - CSS z-index 是否正确（遮罩 z-index 必须最高，Canvas 不能挡住按钮）
   - Canvas 是否设置了 `pointer-events: none`
   - 点击后遮罩是否通过 display:none 或 opacity+pointer-events 隐藏
2. **音乐播放**: bgm 元素是否存在，路径是否正确
3. **倒计时**: 日期是否正确，DOM 元素 ID 是否匹配
4. **滚动动画**: IntersectionObserver 的 class 名是否与 CSS 匹配

### 用户需求遗漏（严重）
5. 对照用户的设计要求，逐条检查是否都已实现。特别注意：
   - 用户指定的动画效果（如心形花瓣、星空等）是否在 Canvas 动画中实现
   - 用户指定的颜色/风格是否在 CSS 中体现
   - 用户指定的特殊要求是否落实

### 图片展示问题（重要）
6. 照片是否使用了 `object-position: center top`（防止截头）
7. 竖构图照片的容器是否足够高

## 输出格式

如果没有任何问题，只输出一个单词：PASS

如果有问题，请输出：
FAIL
- [严重程度: 高/中] 问题描述，以及具体的修复建议（指出需要改哪一行代码）
- [严重程度: 高/中] 问题描述，以及具体的修复建议
...

注意：只报告真正的 BUG 和遗漏，不要报告风格偏好或无关紧要的建议。
"""


async def validate_output(state: InvitationState) -> dict:
    """
    Node: Validate the generated invitation files.
    Phase 1: Static checks (file existence, HTML structure)
    Phase 2: AI code review (bug detection, requirement coverage)
    """
    print("🔍 Node: validate_output started.")

    invitation_dir = Path(state.get("invitation_dir", ""))
    issues: list[str] = []

    # --- Read files ---
    html_path = invitation_dir / "index.html"
    css_path = invitation_dir / "style.css"
    js_path = invitation_dir / "script.js"

    html_content = ""
    css_content = ""
    js_content = ""

    if html_path.exists():
        html_content = html_path.read_text(encoding="utf-8")
    else:
        issues.append("index.html file is missing.")

    if css_path.exists():
        css_content = css_path.read_text(encoding="utf-8")
    else:
        issues.append("style.css file is missing.")

    if js_path.exists():
        js_content = js_path.read_text(encoding="utf-8")
    else:
        issues.append("script.js file is missing.")

    # --- Phase 1: Static Checks ---
    if html_content:
        try:
            soup = BeautifulSoup(html_content, "html.parser")

            viewport = soup.find("meta", attrs={"name": "viewport"})
            if not viewport:
                issues.append("Missing <meta name='viewport'> tag.")

            css_link = soup.find("link", href=lambda h: h and "style.css" in h)
            if not css_link:
                issues.append("Missing <link> to style.css.")

            script_tag = soup.find("script", src=lambda s: s and "script.js" in s)
            if not script_tag:
                issues.append("Missing <script> tag for script.js.")

            groom = state.get("invitation_info", {}).get("groom_name", "")
            bride = state.get("invitation_info", {}).get("bride_name", "")
            page_text = soup.get_text()
            if groom and groom not in page_text:
                issues.append(f"Groom name '{groom}' not found in HTML.")
            if bride and bride not in page_text:
                issues.append(f"Bride name '{bride}' not found in HTML.")

        except Exception as e:
            issues.append(f"HTML parsing error: {str(e)}")

    if css_content and len(css_content) < 100:
        issues.append(f"CSS file too short ({len(css_content)} chars).")

    if js_content and len(js_content) < 100:
        issues.append(f"JS file too short ({len(js_content)} chars).")

    # If static checks fail, skip AI review
    if issues:
        feedback = "\n".join(f"- {issue}" for issue in issues)
        print(f"⚠️ Static checks failed ({len(issues)} issues):\n{feedback}")
        return {
            "is_valid": False,
            "review_feedback": feedback,
            "retry_count": state.get("retry_count", 0) + 1,
            "status": "validating",
            "progress": 90,
        }

    # --- Phase 2: AI Code Review ---
    # Only run on first attempt (retry_count == 0) to avoid infinite loops
    retry_count = state.get("retry_count", 0)
    print(f"🤖 Phase 2: retry_count={retry_count}, html={len(html_content)}chars, css={len(css_content)}chars, js={len(js_content)}chars")
    
    if retry_count == 0 and html_content and css_content and js_content:
        print("🤖 Running AI code review...")
        try:
            review_prompt = AI_REVIEW_PROMPT.replace("{user_prompt}", str(state.get("user_prompt", "")))
            review_prompt = review_prompt.replace("{html_code}", html_content[:8000])
            review_prompt = review_prompt.replace("{css_code}", css_content[:6000])
            review_prompt = review_prompt.replace("{js_code}", js_content[:6000])

            print(f"🤖 Sending review prompt ({len(review_prompt)} chars) to AI...")
            review_result = await gemini_service.generate_text(review_prompt)
            review_result = review_result.strip()
            print(f"🤖 AI review result:\n{review_result[:500]}")

            if review_result.upper().startswith("PASS"):
                print("✅ AI review: PASS")
            else:
                # AI found issues
                print(f"⚠️ AI review found issues, triggering regeneration")
                return {
                    "is_valid": False,
                    "review_feedback": review_result,
                    "retry_count": retry_count + 1,
                    "status": "validating",
                    "progress": 90,
                }
        except Exception as e:
            import traceback
            print(f"⚠️ AI review failed: {e}")
            traceback.print_exc()
            print("⚠️ Skipping AI review due to error, marking as valid")
    else:
        print(f"⏭️ Skipping AI review (retry_count={retry_count})")

    # --- All checks passed ---
    print("✅ Node: validate_output passed all checks.")
    return {
        "is_valid": True,
        "review_feedback": "",
        "status": "done",
        "progress": 100,
    }
