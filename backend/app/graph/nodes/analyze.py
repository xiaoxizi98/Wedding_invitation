from app.graph.state import InvitationState
from app.services.gemini_service import gemini_service
from pathlib import Path

async def analyze_photos(state: InvitationState) -> dict:
    """
    Node: Analyze Photos using Gemini Vision.
    Input: state["user_photos"]
    Output: updates state["photo_analysis"], state["status"], state["progress"]
    """
    print(f"📸 Node: analyze_photos started. Photos: {len(state['user_photos'])}")
    
    # 1. Read Prompt Template
    prompt_path = Path("app/prompts/analyze_photo.md")
    try:
        with open(prompt_path, "r", encoding="utf-8") as f:
            base_prompt = f.read()
    except FileNotFoundError:
        # Fallback if file not found (though it should be there)
        base_prompt = "Analyze these photos for wedding invitation design. Return JSON with color_palette, mood, scene, style_suggestions."

    # 2. Get actual image dimensions
    dimensions_info = []
    try:
        from PIL import Image
        for i, photo_path in enumerate(state["user_photos"]):
            with Image.open(photo_path) as img:
                w, h = img.size
                orientation = "横构图" if w > h else ("竖构图" if h > w else "方形")
                dimensions_info.append(f"- photo{i+1}: {w}x{h}px ({orientation})")
    except Exception as e:
        print(f"⚠️ Failed to read image dimensions: {e}")

    if dimensions_info:
        dims_text = "\n".join(dimensions_info)
        base_prompt += f"\n\n## 照片实际尺寸（供参考）\n{dims_text}\n"

    # 3. Call Gemini Service
    from app.config import settings
    try:
        analysis_result = await gemini_service.analyze_image(
            image_paths=state["user_photos"],
            prompt=base_prompt,
            model=settings.AI_MODEL_ANALYZE
        )

        print("✅ Node: analyze_photos completed.")
        return {
            "photo_analysis": analysis_result,
            "status": "analyzing",
            "progress": 20
        }

    except Exception as e:
        print(f"❌ Node: analyze_photos failed: {e}")
        return {
            "error_message": str(e),
            "status": "error"
        }
