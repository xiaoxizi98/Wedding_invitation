from app.graph.state import InvitationState
from app.services.gemini_service import gemini_service
from app.config import settings
from pathlib import Path
import uuid
import json
import re


def _extract_childhood_refs(analysis_str: str) -> dict:
    """
    Extract childhood_photo_refs from photo analysis JSON.
    Returns: {"photos": [{"id": "photo1", "role": "groom"}, ...], "reason": "..."}
    """
    if not analysis_str:
        return {}
    try:
        data = json.loads(analysis_str)
    except json.JSONDecodeError:
        match = re.search(r'\{[\s\S]*"childhood_photo_refs"[\s\S]*\}', analysis_str)
        if match:
            try:
                data = json.loads(match.group())
            except json.JSONDecodeError:
                return {}
        else:
            return {}

    if isinstance(data, dict):
        overall = data.get("overall", data)
        return overall.get("childhood_photo_refs", {})
    return {}


def _get_photo_description(analysis_str: str, photo_id: str) -> str:
    """Extract description of a single photo from analysis."""
    if not analysis_str:
        return ""
    try:
        data = json.loads(analysis_str)
    except json.JSONDecodeError:
        return ""

    photos = data.get("photos", []) if isinstance(data, dict) else []
    for photo in photos:
        if photo.get("id") == photo_id:
            return photo.get("description", "")
    return ""


async def generate_childhood_photo(state: InvitationState) -> dict:
    """
    Node: Generate a childhood photo of the couple if requested.
    Uses AI-recommended reference photos (with role labels) from the analysis step.
    """
    if not state.get("enable_childhood_photo"):
        print("⏭️ Node: generate_childhood_photo skipped (not enabled).")
        return {"childhood_photo_path": None}

    print("🎨 Node: generate_childhood_photo started.")

    # 1. Extract AI-recommended reference photos with roles
    analysis_str = state.get("photo_analysis", "")
    refs = _extract_childhood_refs(analysis_str)
    ref_photos = refs.get("photos", [])  # [{"id": "photo1", "role": "groom"}, ...]
    ref_reason = refs.get("reason", "")

    if ref_photos:
        print(f"📸 AI recommended photos: {ref_photos} (reason: {ref_reason})")
    else:
        print("⚠️ No specific photo recommendation from analysis, using first photo.")
        if state.get("user_photos"):
            ref_photos = [{"id": "photo1", "role": "both"}]

    # 2. Map photo IDs to file paths and build role-tagged references
    user_photos = state.get("user_photos", [])
    ref_photo_paths = []
    role_descriptions = []

    info = state.get("invitation_info", {})
    groom = info.get("groom_name", "新郎")
    bride = info.get("bride_name", "新娘")

    for ref in ref_photos:
        pid = ref.get("id", "")
        role = ref.get("role", "both")

        # Extract index from "photoN" format
        match = re.match(r'photo(\d+)', pid)
        if not match:
            continue
        idx = int(match.group(1)) - 1
        if idx < 0 or idx >= len(user_photos):
            continue

        photo_path = user_photos[idx]
        ref_photo_paths.append(photo_path)

        # Build role description for each attached photo
        desc = _get_photo_description(analysis_str, pid)
        if role == "groom":
            role_descriptions.append(f"【第{len(ref_photo_paths)}张参考图 - 新郎{groom}】{desc}")
        elif role == "bride":
            role_descriptions.append(f"【第{len(ref_photo_paths)}张参考图 - 新娘{bride}】{desc}")
        else:  # both
            role_descriptions.append(f"【第{len(ref_photo_paths)}张参考图 - {groom}与{bride}合影】{desc}")

    # 3. Construct Prompt
    prompt = f"请根据以下参考照片中的人物外貌特征，生成【仅一张】温馨的童年合照。注意：只需要生成一张图片，不要分别生成。\n\n"

    if role_descriptions:
        prompt += "## 参考照片说明（仅用于提取外貌特征，不要复制这些照片）\n"
        prompt += "\n".join(role_descriptions)
        prompt += "\n\n"

    prompt += (
        f"## 生成要求\n"
        f"- ⚠️ 只生成【一张】图片，画面中同时包含一个小男孩和一个小女孩\n"
        f"- 小男孩和小女孩约5岁，代表{groom}和{bride}小时候\n"
        f"- 小男孩的外貌特征（肤色、脸型、五官轮廓）参考新郎{groom}的照片\n"
        f"- 小女孩的外貌特征（肤色、脸型、五官轮廓）参考新娘{bride}的照片\n"
        f"- 两个小朋友在同一个画面中手牵手或一起玩耍\n"
        f"- 风格：暖色调、复古胶片感、柔和光线、浅景深\n"
        f"- 高画质、细节丰富、自然真实\n"
        f"- ⚠️ 再次强调：只输出一张合照，不要输出两张单人照\n"
    )

    try:
        # 4. Call Image Generation API with reference photos
        if ref_photo_paths:
            print(f"📸 Using {len(ref_photo_paths)} reference photo(s) for generation.")
            image_bytes = await gemini_service.generate_image(prompt, ref_photo_paths=ref_photo_paths)
        else:
            image_bytes = await gemini_service.generate_image(prompt)

        if not image_bytes:
            print("⚠️ Image generation returned no data.")
            return {"childhood_photo_path": None}

        # 5. Save Image
        filename = f"childhood_{uuid.uuid4().hex[:8]}.png"
        save_path = Path(settings.UPLOAD_DIR) / filename

        with open(save_path, "wb") as f:
            f.write(image_bytes)

        print(f"✅ Generated childhood photo saved to: {save_path}")

        return {
            "childhood_photo_path": str(save_path.absolute()),
            "status": "generated_childhood",
            "progress": 25
        }

    except Exception as e:
        print(f"❌ Node: generate_childhood_photo failed: {e}")
        return {"childhood_photo_path": None}
