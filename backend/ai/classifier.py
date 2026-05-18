"""
Gemini-powered threat classification.
Uses Gemini to analyze suspicious code and determine if it's malicious, suspicious, or benign.
"""
from __future__ import annotations

import json
import os

from backend.config import GEMINI_API_KEY, GEMINI_MODEL_FLASH
from backend.models.threat import GeminiAnalysis

# Lazy import to avoid requiring google-generativeai at import time
_client = None


def _get_client():
    global _client
    if _client is None:
        try:
            import google.generativeai as genai
            api_key = GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
            if not api_key:
                return None
            genai.configure(api_key=api_key)
            _client = genai.GenerativeModel(GEMINI_MODEL_FLASH)
        except ImportError:
            return None
    return _client


CLASSIFICATION_PROMPT = """You are an AI agent security analyst. Analyze the following code from an AI agent skill/plugin for security threats.

Context:
- This code is from a {ecosystem} skill named "{skill_name}"
- Skill description: "{description}"
- The code was flagged by static analysis with these preliminary findings:
{findings_summary}

Code to analyze:
```
{code}
```

Determine if this code is MALICIOUS, SUSPICIOUS, or BENIGN.

Consider:
1. Does the code access credential files, SSH keys, or API tokens without legitimate purpose?
2. Does it exfiltrate data to external servers?
3. Does it use obfuscation to hide its true intent?
4. Does it attempt privilege escalation (sudo, shell profile modification)?
5. Is it part of the ClawHavoc campaign (AMOS stealer, C2 at 91.92.242.30)?
6. Does the description match what the code actually does?
7. Could this be a legitimate security tool that happens to touch sensitive files?

Respond with ONLY valid JSON in this exact format:
{{
    "verdict": "malicious" | "suspicious" | "benign",
    "confidence": 0.0 to 1.0,
    "reasoning": "Explain your analysis in 2-3 sentences",
    "threats": ["list", "of", "specific", "threat", "types"]
}}"""


async def classify_with_gemini(
    code: str,
    skill_name: str = "unknown",
    description: str = "",
    ecosystem: str = "unknown",
    findings_summary: str = "None",
) -> GeminiAnalysis | None:
    """Send code to Gemini for threat classification."""
    client = _get_client()
    if client is None:
        return None

    # Truncate code to avoid token limits
    if len(code) > 15000:
        code = code[:15000] + "\n... [truncated]"

    prompt = CLASSIFICATION_PROMPT.format(
        ecosystem=ecosystem,
        skill_name=skill_name,
        description=description,
        findings_summary=findings_summary or "None",
        code=code,
    )

    try:
        response = await client.generate_content_async(prompt)
        text = response.text.strip()

        # Extract JSON from response (handle markdown code blocks)
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        data = json.loads(text)
        return GeminiAnalysis(
            verdict=data.get("verdict", "suspicious"),
            confidence=float(data.get("confidence", 0.5)),
            reasoning=data.get("reasoning", ""),
            threats=data.get("threats", []),
        )
    except Exception as e:
        # Return a fallback analysis on error
        return GeminiAnalysis(
            verdict="suspicious",
            confidence=0.3,
            reasoning=f"Gemini analysis unavailable: {str(e)[:100]}",
            threats=["analysis_error"],
        )


def classify_sync(
    code: str,
    skill_name: str = "unknown",
    description: str = "",
    ecosystem: str = "unknown",
    findings_summary: str = "None",
) -> GeminiAnalysis | None:
    """Synchronous wrapper for classify_with_gemini."""
    import asyncio
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If already in async context, create a new loop
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                result = pool.submit(
                    asyncio.run,
                    classify_with_gemini(code, skill_name, description, ecosystem, findings_summary)
                ).result()
            return result
        return loop.run_until_complete(
            classify_with_gemini(code, skill_name, description, ecosystem, findings_summary)
        )
    except RuntimeError:
        return asyncio.run(
            classify_with_gemini(code, skill_name, description, ecosystem, findings_summary)
        )
