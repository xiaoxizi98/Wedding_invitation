from app.graph.state import InvitationState
from app.services.gemini_service import gemini_service
import re
from pathlib import Path


async def generate_page(state: InvitationState) -> dict:
    """
    Node: Generate Page Code (HTML/CSS/JS) using Gemini.
    Expects AI to return code delimited by ===HTML_START=== / ===CSS_START=== / ===JS_START=== markers.
    """
    print("🎨 Node: generate_page started.")
    
    # 1. Prepare Prompt Data

    # Load prompt template
    prompt_path = Path("app/prompts/generate_page.md")
    try:
        with open(prompt_path, "r", encoding="utf-8") as f:
            template = f.read()
    except FileNotFoundError:
        print("❌ Error: Prompt template not found")
        return {"status": "error", "error_message": "Prompt template missing"}

    # Format prompt
    full_prompt = template.replace("{photo_analysis}", str(state.get("photo_analysis", "No analysis provided")))
    full_prompt = full_prompt.replace("{user_prompt}", str(state.get("user_prompt", "Romantic Wedding")))
    full_prompt = full_prompt.replace("{groom_name}", str(state["invitation_info"].get("groom_name", "Groom")))
    full_prompt = full_prompt.replace("{bride_name}", str(state["invitation_info"].get("bride_name", "Bride")))
    full_prompt = full_prompt.replace("{date}", str(state["invitation_info"].get("date", "2026-05-20")))
    full_prompt = full_prompt.replace("{time}", str(state["invitation_info"].get("time", "12:00")))
    full_prompt = full_prompt.replace("{venue}", str(state["invitation_info"].get("venue", "My Wedding Venue")))
    full_prompt = full_prompt.replace("{message}", str(state["invitation_info"].get("message", "Welcome to our wedding!")))
    
    # Build photo references with pre-computed CSS instructions
    photo_refs_lines = []
    photo_analysis_data = _parse_photo_analysis(state.get("photo_analysis", ""))
    
    for i, p in enumerate(state["user_photos"]):
        ref = f"./photos/photo{i+1}.{Path(p).suffix.strip('.')}"
        photo_id = f"photo{i+1}"
        
        # Find this photo's analysis data
        photo_info = next((pa for pa in photo_analysis_data if pa.get("id") == photo_id), {})
        has_person = photo_info.get("has_person", False)
        face_positions = photo_info.get("face_positions", [])
        
        if has_person and face_positions:
            # Calculate avg_x and min_y from face_positions
            avg_x = round(sum(fp.get("x", 50) for fp in face_positions) / len(face_positions))
            min_y = min(fp.get("y", 50) for fp in face_positions)
            css_hint = (
                f"⚠️有人物！"
                f"独立展示: object-fit:contain; "
                f"全屏背景: object-fit:cover; object-position:{avg_x}% {min_y}%; "
                f"容器min-height:80vh"
            )
        elif has_person:
            css_hint = "⚠️有人物！独立展示: object-fit:contain; 全屏背景: object-fit:cover; object-position:50% 20%; 容器min-height:80vh"
        else:
            css_hint = "无人物，可自由裁切: object-fit:cover; object-position:center 50%"
        
        photo_refs_lines.append(f"- {photo_id}: {ref} | {css_hint}")
    
    photo_refs_str = "\n".join(photo_refs_lines)
    
    # Add childhood photo if exists
    if state.get("childhood_photo_path"):
        photo_refs_str += "\n- childhood_photo: ./photos/childhood.png | ⚠️这是AI生成的童年合照，请务必在“我们的故事”或单独的板块中展示，增加温馨感。"
    
    full_prompt = full_prompt.replace("{photo_references}", photo_refs_str)


    # 2. Call Gemini
    from app.config import settings
    try:
        raw_response = await gemini_service.generate_text(full_prompt, model=settings.AI_MODEL_GENERATE)
        
        # 3. Parse response
        html, css, js = _parse_marker_response(raw_response)
        
        if not html or len(html) < 50:
            print("⚠️ Warning: HTML is empty or too short.")
        if not js or len(js) < 50:
            print("⚠️ Warning: JS is empty or too short — Canvas animation may be missing!")

        print("✅ Node: generate_page completed.")
        
        return {
            "generated_html": html,
            "generated_css": css,
            "generated_js": js,
            "status": "generating",
            "progress": 70,
        }

    except Exception as e:
        print(f"❌ Node: generate_page failed: {e}")
        return {
            "error_message": str(e),
            "status": "error"
        }


def _parse_photo_analysis(analysis_str: str) -> list[dict]:
    """Extract photos array from the photo analysis JSON string."""
    import json
    if not analysis_str:
        return []
    try:
        data = json.loads(analysis_str)
        if isinstance(data, dict):
            return data.get("photos", [])
        if isinstance(data, list):
            return data
    except (json.JSONDecodeError, TypeError):
        # Try to find JSON in the string
        import re
        match = re.search(r'\{[\s\S]*"photos"\s*:\s*\[[\s\S]*\][\s\S]*\}', analysis_str)
        if match:
            try:
                data = json.loads(match.group())
                return data.get("photos", [])
            except json.JSONDecodeError:
                pass
    return []


def _parse_marker_response(response: str) -> tuple[str, str, str]:
    """
    Parse AI response using ===XXX_START=== / ===XXX_END=== markers.
    Falls back to markdown code blocks if markers not found.
    """
    html = _extract_between_markers(response, "===HTML_START===", "===HTML_END===")
    css = _extract_between_markers(response, "===CSS_START===", "===CSS_END===")
    js = _extract_between_markers(response, "===JS_START===", "===JS_END===")
    
    # If markers not found, fallback to markdown code blocks
    if not html:
        html = _extract_code_block(response, ["html"])
    if not css:
        css = _extract_code_block(response, ["css"])
    if not js:
        js = _extract_code_block(response, ["javascript", "js"])
    
    # Last resort: raw <html> tag
    if not html and "<html" in response:
        start = response.find("<html")
        end = response.rfind("</html>")
        if end > start:
            html = response[start:end + 7]
        else:
            html = response[start:]
    
    print(f"📄 Parsed: HTML={len(html)} chars, CSS={len(css)} chars, JS={len(js)} chars")
    
    if not js:
        print("⚠️ JS is EMPTY! AI may have truncated output before Canvas animation.")
    
    return html, css, js


def _extract_between_markers(response: str, start_marker: str, end_marker: str) -> str:
    """Extract content between two markers."""
    start_idx = response.find(start_marker)
    if start_idx == -1:
        return ""
    
    content_start = start_idx + len(start_marker)
    end_idx = response.find(end_marker, content_start)
    
    if end_idx == -1:
        # End marker not found — AI may have been truncated, take everything after start
        content = response[content_start:].strip()
        print(f"⚠️ End marker '{end_marker}' not found, extracted {len(content)} chars (possibly truncated)")
        return content
    
    return response[content_start:end_idx].strip()


def _extract_code_block(response: str, lang_labels: list[str]) -> str:
    """Fallback: extract code block by language label."""
    for lang in lang_labels:
        pattern = rf'```{lang}\s*\n(.*?)```'
        match = re.search(pattern, response, re.DOTALL)
        if match:
            return match.group(1).strip()
    
    for lang in lang_labels:
        pattern = rf'```{lang}\s*\n(.*)'
        match = re.search(pattern, response, re.DOTALL)
        if match:
            content = match.group(1).strip()
            next_block = re.search(r'\n```\w+', content)
            if next_block:
                content = content[:next_block.start()].strip()
            return content
    
    return ""
