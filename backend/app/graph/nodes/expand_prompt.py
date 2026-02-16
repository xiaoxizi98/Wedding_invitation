from app.graph.state import InvitationState
from app.services.gemini_service import gemini_service
from pathlib import Path


async def expand_prompt(state: InvitationState) -> dict:
    """
    Node: Expand user's brief style prompt into a detailed design specification.
    Input: state["user_prompt"], state["photo_analysis"], state["invitation_info"]
    Output: updates state["user_prompt"] with the expanded version
    """
    original_prompt = state.get("user_prompt", "")
    print(f"💡 Node: expand_prompt started. Original: {original_prompt[:80]}...")

    # If user didn't provide any custom prompt, still expand based on photo analysis
    if not original_prompt.strip():
        original_prompt = "请根据照片风格自动设计"

    # Load prompt template
    prompt_path = Path("app/prompts/expand_prompt.md")
    try:
        with open(prompt_path, "r", encoding="utf-8") as f:
            template = f.read()
    except FileNotFoundError:
        print("⚠️ expand_prompt.md not found, skipping expansion")
        return {"status": "expanding", "progress": 30}

    # Fill template
    info = state.get("invitation_info", {})
    full_prompt = template.replace("{user_prompt}", original_prompt)
    full_prompt = full_prompt.replace("{photo_analysis}", str(state.get("photo_analysis", "")))
    full_prompt = full_prompt.replace("{groom_name}", str(info.get("groom_name", "")))
    full_prompt = full_prompt.replace("{bride_name}", str(info.get("bride_name", "")))
    full_prompt = full_prompt.replace("{date}", str(info.get("date", "")))
    full_prompt = full_prompt.replace("{venue}", str(info.get("venue", "")))

    try:
        from app.config import settings
        expanded = await gemini_service.generate_text(full_prompt, model=settings.AI_MODEL_EXPAND)
        print(f"✅ Node: expand_prompt completed. Expanded to {len(expanded)} chars.")
        
        # Prepend original user requirements to ensure nothing is lost
        final_prompt = f"【用户原始要求】\n{original_prompt}\n\n【扩展后的详细设计规范】\n{expanded}"
        
        return {
            "user_prompt": final_prompt,
            "status": "expanding",
            "progress": 30
        }
    except Exception as e:
        print(f"⚠️ Node: expand_prompt failed: {e}, using original prompt")
        return {"status": "expanding", "progress": 30}
