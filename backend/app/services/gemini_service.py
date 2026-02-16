import asyncio
import base64
import os
from typing import List
from openai import OpenAI
from app.config import settings


class GeminiService:
    """AI Service using OpenAI-compatible API (supports proxies like SiliconFlow, OpenRouter, etc.)"""

    def __init__(self):
        if not settings.API_KEY:
            print("⚠️ WARNING: API_KEY is not set. GeminiService will fail on usage.")
            self.client = None
        else:
            try:
                self.client = OpenAI(
                    api_key=settings.API_KEY,
                    base_url=settings.API_BASE_URL,
                    timeout=settings.AI_TIMEOUT,
                )
                print(f"✅ AI Service initialized. Model: {settings.AI_MODEL}, Base URL: {settings.API_BASE_URL}")
            except Exception as e:
                print(f"⚠️ Error configuring AI client: {e}")
                self.client = None

    def _encode_image_to_base64(self, image_path: str) -> str:
        """Read image file and return base64 encoded string."""
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def _get_image_mime_type(self, image_path: str) -> str:
        """Get MIME type from file extension."""
        ext = os.path.splitext(image_path)[1].lower()
        mime_map = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
            ".gif": "image/gif",
        }
        return mime_map.get(ext, "image/jpeg")

    async def analyze_image(self, image_paths: List[str], prompt: str, model: str = None) -> str:
        """
        Multimodal analysis: photo paths + text prompt.
        Uses OpenAI Vision API format with base64 encoded images.
        """
        if not self.client:
            raise ValueError("AI client not initialized. Check API_KEY.")

        def _call_api():
            # Build multimodal message content
            content = [{"type": "text", "text": prompt}]

            for path in image_paths:
                if os.path.exists(path):
                    try:
                        b64_data = self._encode_image_to_base64(path)
                        mime_type = self._get_image_mime_type(path)
                        content.append({
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{b64_data}"
                            }
                        })
                    except Exception as e:
                        print(f"Error loading image {path}: {e}")
                else:
                    print(f"Image not found: {path}")

            if len(content) <= 1:
                return "Error: No valid images provided for analysis."

            try:
                response = self.client.chat.completions.create(
                    model=model or settings.AI_MODEL,
                    messages=[{"role": "user", "content": content}],
                    max_tokens=4096,
                )
                return response.choices[0].message.content
            except Exception as e:
                return f"AI API Error: {str(e)}"

        return await asyncio.to_thread(_call_api)

    async def generate_text(self, prompt: str, model: str = None) -> str:
        """
        Text-only generation.
        """
        if not self.client:
            raise ValueError("AI client not initialized. Check API_KEY.")

        def _call_api():
            try:
                response = self.client.chat.completions.create(
                    model=model or settings.AI_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=16384,
                )
                return response.choices[0].message.content
            except Exception as e:
                return f"AI API Error: {str(e)}"


        return await asyncio.to_thread(_call_api)

    async def generate_image(self, prompt: str, model: str = None, ref_photo_paths: list = None) -> bytes:
        """
        Generate image using compatible models.
        Supports:
        1. OpenAI DALL-E 3 (via client.images.generate)
        2. Gemini Image Models (via client.chat.completions.create with extra_body)
        
        Args:
            ref_photo_paths: Optional list of reference image paths for multimodal generation.
        """
        if not self.client:
             raise ValueError("AI client not initialized.")
        
        target_model = model or settings.AI_MODEL_IMAGE
        print(f"🎨 Generating image with prompt (model={target_model})...")

        # Strategy 1: DALL-E specific (Standard OpenAI Image API, no ref photos support)
        if "dall-e" in target_model.lower():
            return await self._generate_dalle(prompt, target_model)
        
        # Strategy 2: Chat-based Image Generation (e.g., Gemini-3-Image)
        return await self._generate_via_chat(prompt, target_model, ref_photo_paths)

    async def _generate_dalle(self, prompt: str, model: str) -> bytes:
        def _call_api():
            try:
                response = self.client.images.generate(
                    model=model,
                    prompt=prompt,
                    n=1,
                    size="1024x1024",
                    response_format="b64_json"
                )
                if response.data:
                    return response.data[0].b64_json
                return None
            except Exception as e:
                print(f"❌ DALL-E generation failed: {e}")
                return None

        b64_data = await asyncio.to_thread(_call_api)
        return base64.b64decode(b64_data) if b64_data else None

    async def _generate_via_chat(self, prompt: str, model: str, ref_photo_paths: list = None) -> bytes:
        import httpx
        import re

        def _call_api():
            try:
                # Build message content (multimodal if ref photos provided)
                content = []
                
                # Add reference photos first
                if ref_photo_paths:
                    for path in ref_photo_paths:
                        if os.path.exists(path):
                            try:
                                b64_data = self._encode_image_to_base64(path)
                                mime_type = self._get_image_mime_type(path)
                                content.append({
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:{mime_type};base64,{b64_data}"
                                    }
                                })
                                print(f"📎 Attached reference photo: {path}")
                            except Exception as e:
                                print(f"⚠️ Failed to attach ref photo {path}: {e}")
                
                # Add text prompt
                content.append({"type": "text", "text": prompt})
                
                response = self.client.chat.completions.create(
                    model=model,
                    extra_body={"size": "1024x1024"},
                    messages=[{
                        "role": "user",
                        "content": content if len(content) > 1 else prompt
                    }]
                )
                return response
            except Exception as e:
                print(f"❌ Chat-based generation failed: {e}")
                return None

        response = await asyncio.to_thread(_call_api)
        if not response:
            return None

        # Strategy A: Check if response contains image parts (multipart content)
        # Some APIs return images as separate content parts with base64 data
        choice = response.choices[0]
        message = choice.message
        
        # Check for multipart content (e.g., Gemini native format via proxy)
        if hasattr(message, 'content') and isinstance(message.content, list):
            for part in message.content:
                if isinstance(part, dict):
                    # Format: {"type": "image_url", "image_url": {"url": "data:image/png;base64,..."}}
                    if part.get("type") == "image_url":
                        url = part.get("image_url", {}).get("url", "")
                        if url.startswith("data:image"):
                            b64_str = url.split(",", 1)[1] if "," in url else ""
                            if b64_str:
                                print("✅ Extracted image from multipart content (image_url)")
                                return base64.b64decode(b64_str)
        
        # Strategy B: Parse text content for various image formats
        text_content = message.content if isinstance(message.content, str) else str(message.content)
        
        if not text_content:
            print("⚠️ Response content is empty")
            return None
        
        print(f"📝 Response content preview: {text_content[:200]}...")
        
        # B0: Markdown image with data URI: ![image](data:image/jpeg;base64,...) 
        # This is the format Gemini image models commonly return
        # Only take the FIRST match (ignore additional images)
        md_data_match = re.search(r'\!\[.*?\]\((data:image/[^;]+;base64,([A-Za-z0-9+/=]+))\)', text_content)
        if md_data_match:
            b64_str = md_data_match.group(2)
            num_images = len(re.findall(r'\!\[.*?\]\(data:image/', text_content))
            if num_images > 1:
                print(f"⚠️ Response contains {num_images} images, only using the first one")
            print(f"✅ Found markdown data URI image ({len(b64_str)} chars)")
            return base64.b64decode(b64_str)
        
        # B1: Bare data:image/xxx;base64,... (inline base64, not wrapped in markdown)
        b64_match = re.search(r'data:image/[^;]+;base64,([A-Za-z0-9+/=]+)', text_content)
        if b64_match:
            b64_str = b64_match.group(1)
            print(f"✅ Found inline base64 image data ({len(b64_str)} chars)")
            return base64.b64decode(b64_str)
        
        # B2: Markdown image link ![alt](url)
        url_match = re.search(r'\!\[.*?\]\((https?://[^\s)]+)\)', text_content)
        if url_match:
            image_url = url_match.group(1)
            print(f"⬇️ Found markdown image URL: {image_url}")
            return await self._download_image(image_url)
        
        # B3: Raw http/https URL
        url_match = re.search(r'(https?://[^\s"\'<>]+\.(?:png|jpg|jpeg|webp|gif))', text_content, re.IGNORECASE)
        if url_match:
            image_url = url_match.group(1)
            print(f"⬇️ Found raw image URL: {image_url}")
            return await self._download_image(image_url)
        
        # B4: Any http URL as last resort
        url_match = re.search(r'(https?://[^\s"\'<>]+)', text_content)
        if url_match:
            image_url = url_match.group(1)
            print(f"⬇️ Found URL (last resort): {image_url}")
            return await self._download_image(image_url)

        print(f"⚠️ Could not extract image from response. Full content:\n{text_content[:500]}")
        return None

    async def _download_image(self, url: str) -> bytes:
        import httpx
        print(f"⬇️ Downloading image from: {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            try:
                resp = await client.get(url, timeout=60.0)
                resp.raise_for_status()
                content_type = resp.headers.get("content-type", "")
                if "image" in content_type or len(resp.content) > 1000:
                    print(f"✅ Downloaded {len(resp.content)} bytes")
                    return resp.content
                else:
                    print(f"⚠️ Response doesn't look like an image (content-type: {content_type})")
                    return None
            except Exception as e:
                print(f"❌ Failed to download image: {e}")
                return None

gemini_service = GeminiService()
