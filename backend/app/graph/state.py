from typing import TypedDict, Optional, List, Dict, Any

class InvitationState(TypedDict):
    """
    State for the Wedding Invitation Generation Workflow.
    This TypedDict tracks data flow between LangGraph nodes.
    """

    # ── User Input (Initialized by API) ──
    user_photos: List[str]          # List of absolute file paths to uploaded photos
    user_prompt: str                # User's style hint (e.g., "Classic Red & Gold")
    invitation_info: Dict[str, Any] # Wedding details {groom_name, bride_name, date, etc.}
    music_path: str                 # Absolute file path to background music

    # ── AI Intermediate Artifacts ──
    photo_analysis: str             # Text/JSON analysis from Gemini Vision
    generated_html: str             # Generated HTML code
    generated_css: str              # Generated CSS code
    generated_js: str               # Generated JS code

    # ── Final Output ──
    invitation_id: str              # UUID for the generated invitation
    invitation_dir: str             # Absolute path to the generated folder
    invitation_url: str             # Access URL (e.g., /i/uuid)
    
    # ── Optional Features ──
    enable_childhood_photo: bool    # Whether to generate childhood photo
    childhood_photo_path: Optional[str] # Path to generated childhood photo

    # ── Flow Control & Status ──
    status: str                     # Current step: analyzing | generating | assembling | validating | done | error
    progress: int                   # Progress percentage (0-100)
    error_message: Optional[str]    # Error details if any
    is_valid: bool                  # Result of validation step
    retry_count: int                # Number of regeneration retries (max 2)
    review_feedback: str            # Feedback from validation step for regeneration
