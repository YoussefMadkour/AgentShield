import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'agentshield.db'}")

# Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL_FLASH = "gemini-3-flash"
GEMINI_MODEL_PRO = "gemini-3-pro"

# Vault
VAULT_SECRET = os.getenv("AGENTSHIELD_SECRET", "")

# Scanner defaults
DEFAULT_SCAN_PATHS = {
    "openclaw": Path.home() / ".openclaw" / "skills",
    "hermes": Path.home() / ".hermes" / "skills",
    "claude_project": Path(".claude") / "skills",
    "claude_personal": Path.home() / ".claude" / "skills",
}

MCP_CONFIG_PATHS = {
    "claude_desktop": Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",
    "cursor": Path(".cursor") / "mcp.json",
    "vscode": Path(".vscode") / "mcp.json",
}

AGENT_CONFIG_PATHS = {
    "openclaw": Path.home() / ".openclaw" / "openclaw.json",
    "claude_settings": Path(".claude") / "settings.json",
    "claude_personal_settings": Path.home() / ".claude" / "settings.json",
}

# Scoring
SEVERITY_WEIGHTS = {
    "critical": 25,
    "high": 15,
    "medium": 5,
    "low": 1,
}

POSTURE_GRADES = {
    "A": (0, 10),
    "B": (11, 25),
    "C": (26, 50),
    "D": (51, 75),
    "F": (76, float("inf")),
}
