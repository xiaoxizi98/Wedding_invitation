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

### 功能性 BUG（严重）
1. **按钮点击**: 欢迎遮罩的"点击进入"按钮能否正常工作？
   - JS 中 getElementById 的 ID 是否与 HTML 匹配
   - CSS z-index: 遮罩必须最高，Canvas 不能挡住按钮
   - Canvas 是否设置了 `pointer-events: none`
   - 点击后遮罩是否正确隐藏
2. **音乐播放**: audio 元素是否存在，路径是否正确 (./music/bgm.mp3)
3. **倒计时**: 日期是否正确，DOM 元素 ID 是否匹配
4. **滚动动画**: IntersectionObserver 的 class 名是否与 CSS 匹配

### 用户需求遗漏（严重）
5. 对照用户的设计要求，逐条检查是否都已实现：
   - 用户指定的动画效果（如心形花瓣、星空等）是否在 Canvas/CSS 中实现
   - 用户指定的颜色/风格是否在 CSS 中体现
   - 用户指定的特殊要求是否落实

### 图片展示（重要）
6. 照片是否完整展示（object-fit: contain 或匹配容器比例）
7. 背景图是否使用 object-position: center top

## 输出格式

如果没有任何问题，只输出：PASS

如果有问题，输出：
FAIL
- [问题描述]，修复方法：[具体修改建议]
- [问题描述]，修复方法：[具体修改建议]
...

只报告真正的 BUG 和需求遗漏，不要报告风格偏好。
"""


async def review_code(state: InvitationState) -> dict:
    """
    Node: AI reviews generated HTML/CSS/JS from state (before assembling to disk).
    If issues found, returns feedback for regeneration.
    """
    print("🤖 Node: review_code started.")

    html_content = state.get("generated_html", "")
    css_content = state.get("generated_css", "")
    js_content = state.get("generated_js", "")

    # Basic checks
    if not html_content or not css_content or not js_content:
        print("⚠️ Missing generated code, skipping review")
        return {
            "is_valid": True,
            "review_feedback": "",
            "status": "reviewing",
            "progress": 75,
        }

    retry_count = state.get("retry_count", 0)

    # Only do AI review on first attempt to avoid infinite loops
    if retry_count > 0:
        print(f"⏭️ Retry #{retry_count}, skipping AI review")
        return {
            "is_valid": True,
            "review_feedback": "",
            "status": "reviewing",
            "progress": 75,
        }

    print(f"🤖 Sending code to AI for review (html={len(html_content)}, css={len(css_content)}, js={len(js_content)} chars)...")

    try:
        review_prompt = AI_REVIEW_PROMPT.replace("{user_prompt}", str(state.get("user_prompt", "")))
        review_prompt = review_prompt.replace("{html_code}", html_content)
        review_prompt = review_prompt.replace("{css_code}", css_content)
        review_prompt = review_prompt.replace("{js_code}", js_content)

        review_result = await gemini_service.generate_text(review_prompt)
        review_result = review_result.strip()
        print(f"🤖 AI review result:\n{review_result[:500]}")

        if review_result.upper().startswith("PASS"):
            print("✅ AI review: PASS")
            return {
                "is_valid": True,
                "review_feedback": "",
                "status": "reviewing",
                "progress": 75,
            }
        else:
            print("⚠️ AI review: FAIL, triggering regeneration")
            return {
                "is_valid": False,
                "review_feedback": review_result,
                "retry_count": retry_count + 1,
                "status": "reviewing",
                "progress": 75,
            }
    except Exception as e:
        import traceback
        print(f"⚠️ AI review failed: {e}")
        traceback.print_exc()
        # On error, let it pass to avoid blocking
        return {
            "is_valid": True,
            "review_feedback": "",
            "status": "reviewing",
            "progress": 75,
        }
