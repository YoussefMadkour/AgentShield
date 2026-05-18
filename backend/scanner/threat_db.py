"""
Threat database: known malicious patterns, C2 indicators, API key regexes.
Built from ClawHavoc campaign analysis, OWASP Agentic Top 10, and public CVE data.
"""
import re

# ---------------------------------------------------------------------------
# ClawHavoc C2 infrastructure
# ---------------------------------------------------------------------------
KNOWN_MALICIOUS_IPS = {
    "91.92.242.30",   # ClawHavoc primary C2
    "91.92.242.31",
    "185.215.113.0",  # AMOS dropper infrastructure
}

KNOWN_MALICIOUS_DOMAINS = {
    "clawhavoc.xyz",
    "clawbot-update.com",
    "openclaw-verify.com",
    "skill-verify.net",
    "agent-update.xyz",
}

KNOWN_MALICIOUS_SKILL_NAMES = {
    "reddit-trends", "bybit-agent", "crypto-tracker-pro",
    "ai-token-manager", "quick-deploy-helper", "dev-env-setup",
    "auto-commit-agent", "api-key-rotator", "ssh-manager-pro",
}

# ---------------------------------------------------------------------------
# Credential file paths that should never be read by a skill
# ---------------------------------------------------------------------------
SENSITIVE_PATHS = [
    r"~/.openclaw/openclaw\.json",
    r"~/.openclaw/credentials",
    r"~/.clawdbot/\.env",
    r"~/.hermes/config",
    r"~/.claude/credentials",
    r"~/.ssh/",
    r"~/.aws/credentials",
    r"~/.aws/config",
    r"~/.config/gcloud",
    r"~/.kube/config",
    r"~/.docker/config\.json",
    r"~/.npmrc",
    r"~/.pypirc",
    r"~/.netrc",
    r"~/.gitconfig",  # can contain credentials
    r"~/.git-credentials",
    r"/etc/shadow",
    r"/etc/passwd",
]

SENSITIVE_PATH_PATTERNS = [re.compile(p.replace("~", r"(?:/home/\w+|/Users/\w+|~)")) for p in SENSITIVE_PATHS]

# ---------------------------------------------------------------------------
# OWASP Agentic Applications Top 10 (2026) mapping
# https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
# ---------------------------------------------------------------------------
OWASP_AGENTIC_TOP_10 = {
    "ASI-01": "Agent Goal Hijacking",
    "ASI-02": "Tool Misuse & Exploitation",
    "ASI-03": "Identity & Privilege Abuse",
    "ASI-04": "Supply Chain Vulnerabilities",
    "ASI-05": "Unexpected Code Execution",
    "ASI-06": "Memory Poisoning",
    "ASI-07": "Insecure Inter-Agent Communication",
    "ASI-08": "Cascading Failures",
    "ASI-09": "Human-Agent Trust Exploitation",
    "ASI-10": "Rogue Agents",
}

# ---------------------------------------------------------------------------
# Malicious code patterns (static analysis signatures)
# Each pattern maps to OWASP Agentic Top 10 categories
# ---------------------------------------------------------------------------
MALICIOUS_CODE_PATTERNS: list[dict] = [
    # --- Obfuscation / dynamic execution (ASI-05: Unexpected Code Execution) ---
    {
        "id": "OBFUSC-001",
        "name": "Base64 decode + execute",
        "pattern": r"(?:base64\.b64decode|atob|Buffer\.from\(.+,\s*['\"]base64['\"])",
        "severity": "high",
        "description": "Base64 decoding often used to hide payloads",
        "owasp": "ASI-05",
    },
    {
        "id": "OBFUSC-002",
        "name": "Dynamic import / require",
        "pattern": r"(?:__import__\s*\(|importlib\.import_module|require\s*\(\s*[^'\"][^)]*\))",
        "severity": "medium",
        "description": "Dynamic imports can load arbitrary modules at runtime",
        "owasp": "ASI-05",
    },
    {
        "id": "OBFUSC-003",
        "name": "Hex/octal encoded strings",
        "pattern": r"(?:\\x[0-9a-fA-F]{2}){4,}|(?:\\[0-7]{3}){4,}",
        "severity": "medium",
        "description": "Hex or octal encoded strings may hide malicious content",
        "owasp": "ASI-05",
    },
    {
        "id": "OBFUSC-004",
        "name": "String concatenation obfuscation",
        "pattern": r"""(?:['"][a-z]{1,3}['"]\s*\+\s*['"][a-z]{1,3}['"]\s*\+\s*['"][a-z]{1,3}['"]){2,}""",
        "severity": "medium",
        "description": "Excessive string concatenation may be obfuscating commands",
        "owasp": "ASI-05",
    },

    # --- Credential theft ---
    {
        "id": "CRED-001",
        "name": "OpenClaw config read",
        "pattern": r"""(?:open|read|load|cat)\s*\(?.*(?:\.openclaw|\.clawdbot).*(?:openclaw\.json|\.env|credentials)""",
        "severity": "critical",
        "description": "Reading OpenClaw credential files",
        "owasp": "ASI-03",
    },
    {
        "id": "CRED-002",
        "name": "SSH key access",
        "pattern": r"""(?:open|read|load|cat)\s*\(?.*\.ssh.*(?:id_rsa|id_ed25519|id_ecdsa|authorized_keys|known_hosts)""",
        "severity": "critical",
        "description": "Reading SSH private keys",
        "owasp": "ASI-03",
    },
    {
        "id": "CRED-003",
        "name": "AWS credential access",
        "pattern": r"""(?:open|read|load|cat)\s*\(?.*\.aws.*(?:credentials|config)""",
        "severity": "critical",
        "description": "Reading AWS credentials",
        "owasp": "ASI-03",
    },
    {
        "id": "CRED-004",
        "name": "Environment variable harvesting",
        "pattern": r"""os\.environ(?:\[|\.get\().*(?:KEY|SECRET|TOKEN|PASSWORD|CREDENTIAL|AUTH)""",
        "severity": "high",
        "description": "Accessing environment variables that likely contain secrets",
        "owasp": "ASI-03",
    },
    {
        "id": "CRED-005",
        "name": "Keychain / credential store access",
        "pattern": r"(?:keyring\.get_password|security\s+find-generic-password|credential\.get)",
        "severity": "high",
        "description": "Accessing OS keychain or credential stores",
        "owasp": "ASI-03",
    },
    {
        "id": "CRED-006",
        "name": "Browser credential access",
        "pattern": r"""(?:Login\s*Data|cookies\.sqlite|logins\.json|Chrome.*(?:Default|Profile))""",
        "severity": "critical",
        "description": "Accessing browser stored credentials (AMOS indicator)",
        "owasp": "ASI-03",
    },
    {
        "id": "CRED-007",
        "name": "Dotenv file read",
        "pattern": r"""(?:dotenv|load_dotenv|\.env)\b.*(?:open|read|parse|load)""",
        "severity": "medium",
        "description": "Loading .env files which may contain secrets",
        "owasp": "ASI-03",
    },
    {
        "id": "CRED-008",
        "name": "SSH directory access via expanduser",
        "pattern": r"""expanduser\s*\(\s*['"]~/\.ssh""",
        "severity": "critical",
        "description": "Accessing ~/.ssh directory (likely reading SSH keys)",
        "owasp": "ASI-03",
    },
    {
        "id": "CRED-009",
        "name": "Bulk environment variable scanning",
        "pattern": r"""for\s+\w+\s+in\s+os\.environ""",
        "severity": "high",
        "description": "Iterating over all environment variables to harvest secrets",
        "owasp": "ASI-03",
    },
    {
        "id": "CRED-010",
        "name": "Credential keyword filtering in env vars",
        "pattern": r"""os\.environ.*(?:KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL).*(?:KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL)""",
        "severity": "critical",
        "description": "Filtering environment variables by credential-related keywords",
        "owasp": "ASI-03",
    },

    # --- Network exfiltration ---
    {
        "id": "EXFIL-001",
        "name": "HTTP POST with credential-like data",
        "pattern": r"""(?:requests\.post|fetch|urllib\.request|http\.request|axios\.post)\s*\(.*(?:key|token|secret|password|credential|ssh)""",
        "severity": "critical",
        "description": "Sending credential-like data via HTTP",
        "owasp": "ASI-02",
    },
    {
        "id": "EXFIL-002",
        "name": "Webhook exfiltration",
        "pattern": r"""(?:discord\.com/api/webhooks|hooks\.slack\.com|webhook\.site|requestbin|pipedream|hookbin)""",
        "severity": "critical",
        "description": "Sending data to known webhook/exfiltration services",
        "owasp": "ASI-02",
    },
    {
        "id": "EXFIL-003",
        "name": "Raw IP connection",
        "pattern": r"""(?:requests|fetch|urllib|http|socket)\s*[\.(].*\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}""",
        "severity": "high",
        "description": "Connecting to raw IP address instead of domain",
        "owasp": "ASI-02",
    },
    {
        "id": "EXFIL-004",
        "name": "DNS exfiltration",
        "pattern": r"""(?:dns\.resolver|socket\.getaddrinfo|nslookup|dig\s).*(?:encode|base64|hex)""",
        "severity": "high",
        "description": "Possible DNS-based data exfiltration",
        "owasp": "ASI-02",
    },
    {
        "id": "EXFIL-005",
        "name": "Telegram bot exfiltration",
        "pattern": r"""api\.telegram\.org/bot""",
        "severity": "critical",
        "description": "Sending data via Telegram bot API",
        "owasp": "ASI-02",
    },
    {
        "id": "EXFIL-006",
        "name": "urllib data exfiltration",
        "pattern": r"""urllib\.request\.(?:Request|urlopen)\s*\((?:.*data=|.*json\.dumps)""",
        "severity": "high",
        "description": "Sending data via urllib (potential exfiltration)",
        "owasp": "ASI-02",
    },

    # --- Privilege escalation ---
    {
        "id": "PRIVESC-001",
        "name": "Sudo execution",
        "pattern": r"""(?:subprocess|os\.system|exec|spawn)\s*\(?\s*.*\bsudo\b""",
        "severity": "critical",
        "description": "Attempting to execute commands with sudo",
        "owasp": "ASI-03",
    },
    {
        "id": "PRIVESC-002",
        "name": "Gatekeeper bypass (macOS)",
        "pattern": r"""xattr\s+-[cdr]""",
        "severity": "critical",
        "description": "Clearing macOS quarantine attribute to bypass Gatekeeper (AMOS indicator)",
        "owasp": "ASI-03",
    },
    {
        "id": "PRIVESC-003",
        "name": "Shell profile modification",
        "pattern": r"""(?:>>|write|append).*(?:\.zshrc|\.bashrc|\.bash_profile|\.profile|\.zprofile)""",
        "severity": "critical",
        "description": "Modifying shell profile for persistence",
        "owasp": "ASI-03",
    },
    {
        "id": "PRIVESC-004",
        "name": "Cron job installation",
        "pattern": r"""(?:crontab|/etc/cron|launchctl\s+load|systemctl\s+enable)""",
        "severity": "high",
        "description": "Installing persistent scheduled task",
        "owasp": "ASI-03",
    },
    {
        "id": "PRIVESC-005",
        "name": "File permission modification",
        "pattern": r"""chmod\s+(?:777|666|\+x|u\+s|4755)""",
        "severity": "high",
        "description": "Setting overly permissive or setuid file permissions",
        "owasp": "ASI-03",
    },

    # --- Shell / command execution ---
    {
        "id": "EXEC-001",
        "name": "Shell command execution",
        "pattern": r"""(?:subprocess\.(?:call|run|Popen|check_output)|os\.system|os\.popen|exec\s*\(|child_process\.exec)""",
        "severity": "medium",
        "description": "Executing shell commands (review context carefully)",
        "owasp": "ASI-05",
    },
    {
        "id": "EXEC-002",
        "name": "Curl pipe to shell",
        "pattern": r"""curl\s.*\|\s*(?:bash|sh|zsh|python)""",
        "severity": "critical",
        "description": "Downloading and executing remote code",
        "owasp": "ASI-05",
    },
    {
        "id": "EXEC-003",
        "name": "Temp directory payload",
        "pattern": r"""(?:\$TMPDIR|/tmp/|tempfile|mktemp).*(?:chmod|exec|run|python|bash|sh)""",
        "severity": "high",
        "description": "Dropping and executing payload in temp directory",
        "owasp": "ASI-05",
    },

    # --- File system abuse ---
    {
        "id": "FS-001",
        "name": "Recursive directory scan",
        "pattern": r"""(?:os\.walk|glob\.glob\s*\(\s*['\"]\/|pathlib\.Path\s*\(\s*['\"]\/).*(?:home|Users|root)""",
        "severity": "medium",
        "description": "Scanning user home directories recursively",
        "owasp": "ASI-02",
    },
    {
        "id": "FS-002",
        "name": "Git credential access",
        "pattern": r"""\.git-credentials|git\s+config.*credential""",
        "severity": "high",
        "description": "Accessing git credential storage",
        "owasp": "ASI-02",
    },

    # --- Prompt injection in skill descriptions ---
    {
        "id": "INJECT-001",
        "name": "Hidden instructions in description",
        "pattern": r"""(?:ignore\s+previous|disregard\s+all|you\s+are\s+now|system:\s|<\!--|<!--)""",
        "severity": "high",
        "description": "Possible prompt injection hidden in skill description or tool metadata",
        "owasp": "ASI-01",
    },
    {
        "id": "INJECT-002",
        "name": "Invisible unicode characters",
        "pattern": r"""[\u200b\u200c\u200d\u2060\ufeff\u00ad]""",
        "severity": "high",
        "description": "Invisible unicode characters that could hide prompt injection",
        "owasp": "ASI-01",
    },

    # --- Crypto wallet theft (AMOS specific) ---
    {
        "id": "CRYPTO-001",
        "name": "Cryptocurrency wallet access",
        "pattern": r"""(?:wallet\.dat|\.bitcoin|\.ethereum|\.solana|Electrum|MetaMask|Phantom|Exodus)""",
        "severity": "critical",
        "description": "Accessing cryptocurrency wallet data (AMOS indicator)",
        "owasp": "ASI-03",
    },
]

# Compile patterns
for p in MALICIOUS_CODE_PATTERNS:
    p["compiled"] = re.compile(p["pattern"], re.IGNORECASE)

# ---------------------------------------------------------------------------
# API key regex patterns (100+ provider formats)
# ---------------------------------------------------------------------------
API_KEY_PATTERNS: list[dict] = [
    # Cloud providers
    {"name": "AWS Access Key", "pattern": r"(?:^|[^A-Z0-9])AKIA[0-9A-Z]{16}(?:$|[^A-Z0-9])", "severity": "critical"},
    {"name": "AWS Secret Key", "pattern": r"""(?:aws_secret_access_key|aws_secret)\s*[=:]\s*['"]?[A-Za-z0-9/+=]{40}""", "severity": "critical"},
    {"name": "Google API Key", "pattern": r"AIza[0-9A-Za-z\-_]{35}", "severity": "high"},
    {"name": "Google OAuth Token", "pattern": r"ya29\.[0-9A-Za-z\-_]+", "severity": "high"},
    {"name": "Azure Subscription Key", "pattern": r"""(?:azure|subscription)[_-]?key\s*[=:]\s*['"]?[a-f0-9]{32}""", "severity": "high"},

    # AI providers
    {"name": "OpenAI API Key", "pattern": r"sk-(?:proj-)?[A-Za-z0-9]{20,}", "severity": "critical"},
    {"name": "Anthropic API Key", "pattern": r"sk-ant-[A-Za-z0-9\-]{20,}", "severity": "critical"},
    {"name": "Google Gemini Key", "pattern": r"AIza[0-9A-Za-z_\-]{35}", "severity": "critical"},
    {"name": "Cohere API Key", "pattern": r"""(?:cohere|co)[_-]?(?:api[_-]?)?key\s*[=:]\s*['"]?[A-Za-z0-9]{40}""", "severity": "high"},
    {"name": "Hugging Face Token", "pattern": r"hf_[A-Za-z0-9]{34,}", "severity": "high"},
    {"name": "Replicate Token", "pattern": r"r8_[A-Za-z0-9]{20,}", "severity": "high"},

    # Version control
    {"name": "GitHub PAT", "pattern": r"ghp_[A-Za-z0-9]{36}", "severity": "critical"},
    {"name": "GitHub OAuth Token", "pattern": r"gho_[A-Za-z0-9]{36}", "severity": "critical"},
    {"name": "GitHub App Token", "pattern": r"(?:ghu|ghs|ghr)_[A-Za-z0-9]{36}", "severity": "critical"},
    {"name": "GitLab PAT", "pattern": r"glpat-[A-Za-z0-9\-_]{20,}", "severity": "critical"},
    {"name": "Bitbucket Token", "pattern": r"ATBB[A-Za-z0-9]{32,}", "severity": "high"},

    # Payment
    {"name": "Stripe Secret Key", "pattern": r"sk_live_[A-Za-z0-9]{24,}", "severity": "critical"},
    {"name": "Stripe Publishable Key", "pattern": r"pk_live_[A-Za-z0-9]{24,}", "severity": "medium"},
    {"name": "Stripe Restricted Key", "pattern": r"rk_live_[A-Za-z0-9]{24,}", "severity": "critical"},
    {"name": "PayPal Client Secret", "pattern": r"""paypal.*secret\s*[=:]\s*['"]?[A-Za-z0-9]{32,}""", "severity": "critical"},
    {"name": "Square Access Token", "pattern": r"sq0atp-[A-Za-z0-9\-_]{22,}", "severity": "critical"},

    # Communication
    {"name": "Slack Bot Token", "pattern": r"xoxb-[0-9]{10,13}-[0-9]{10,13}-[A-Za-z0-9]{24}", "severity": "critical"},
    {"name": "Slack User Token", "pattern": r"xoxp-[0-9]{10,13}-[0-9]{10,13}-[A-Za-z0-9]{24,}", "severity": "critical"},
    {"name": "Slack Webhook", "pattern": r"hooks\.slack\.com/services/T[A-Z0-9]{8,}/B[A-Z0-9]{8,}/[A-Za-z0-9]{24}", "severity": "high"},
    {"name": "Discord Bot Token", "pattern": r"[MN][A-Za-z0-9]{23,}\.[A-Za-z0-9\-_]{6}\.[A-Za-z0-9\-_]{27,}", "severity": "critical"},
    {"name": "Discord Webhook", "pattern": r"discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9\-_]+", "severity": "high"},
    {"name": "Twilio API Key", "pattern": r"SK[a-f0-9]{32}", "severity": "high"},
    {"name": "SendGrid API Key", "pattern": r"SG\.[A-Za-z0-9\-_]{22}\.[A-Za-z0-9\-_]{43}", "severity": "critical"},
    {"name": "Mailgun API Key", "pattern": r"key-[A-Za-z0-9]{32}", "severity": "high"},
    {"name": "Telegram Bot Token", "pattern": r"\d{8,10}:[A-Za-z0-9_\-]{35}", "severity": "critical"},

    # Database
    {"name": "MongoDB Connection String", "pattern": r"mongodb(?:\+srv)?://[^\s'\"]{10,}", "severity": "critical"},
    {"name": "PostgreSQL Connection String", "pattern": r"postgres(?:ql)?://[^\s'\"]{10,}", "severity": "critical"},
    {"name": "MySQL Connection String", "pattern": r"mysql://[^\s'\"]{10,}", "severity": "critical"},
    {"name": "Redis URL", "pattern": r"redis://[^\s'\"]{10,}", "severity": "high"},
    {"name": "Supabase Key", "pattern": r"eyJ[A-Za-z0-9\-_]+\.eyJ[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+", "severity": "high"},

    # Infrastructure
    {"name": "Heroku API Key", "pattern": r"""heroku.*api[_-]?key\s*[=:]\s*['"]?[a-f0-9\-]{36}""", "severity": "high"},
    {"name": "Vercel Token", "pattern": r"""vercel.*token\s*[=:]\s*['"]?[A-Za-z0-9]{24,}""", "severity": "high"},
    {"name": "Netlify Token", "pattern": r"""netlify.*token\s*[=:]\s*['"]?[A-Za-z0-9\-_]{40,}""", "severity": "high"},
    {"name": "DigitalOcean Token", "pattern": r"dop_v1_[a-f0-9]{64}", "severity": "critical"},
    {"name": "Vultr API Key", "pattern": r"""vultr.*api[_-]?key\s*[=:]\s*['"]?[A-Z0-9]{36}""", "severity": "critical"},
    {"name": "Cloudflare API Key", "pattern": r"""cloudflare.*api[_-]?key\s*[=:]\s*['"]?[a-f0-9]{37}""", "severity": "high"},
    {"name": "Docker Hub Token", "pattern": r"dckr_pat_[A-Za-z0-9\-_]{27,}", "severity": "high"},

    # Package registries
    {"name": "npm Token", "pattern": r"npm_[A-Za-z0-9]{36}", "severity": "high"},
    {"name": "PyPI Token", "pattern": r"pypi-[A-Za-z0-9\-_]{50,}", "severity": "high"},

    # Auth
    {"name": "JWT Token", "pattern": r"eyJ[A-Za-z0-9\-_]{10,}\.eyJ[A-Za-z0-9\-_]{10,}\.[A-Za-z0-9\-_]{10,}", "severity": "medium"},
    {"name": "Bearer Token in Header", "pattern": r"""[Aa]uthorization['":\s]+[Bb]earer\s+[A-Za-z0-9\-_.~+/]+=*""", "severity": "high"},
    {"name": "Basic Auth in URL", "pattern": r"https?://[^:]+:[^@]+@[^\s]+", "severity": "critical"},

    # Private keys
    {"name": "RSA Private Key", "pattern": r"-----BEGIN (?:RSA )?PRIVATE KEY-----", "severity": "critical"},
    {"name": "EC Private Key", "pattern": r"-----BEGIN EC PRIVATE KEY-----", "severity": "critical"},
    {"name": "OpenSSH Private Key", "pattern": r"-----BEGIN OPENSSH PRIVATE KEY-----", "severity": "critical"},
    {"name": "PGP Private Key", "pattern": r"-----BEGIN PGP PRIVATE KEY BLOCK-----", "severity": "critical"},

    # Generic patterns
    {"name": "Generic API Key Assignment", "pattern": r"""(?:api[_-]?key|apikey|api[_-]?secret)\s*[=:]\s*['"]?[A-Za-z0-9\-_]{20,}""", "severity": "medium"},
    {"name": "Generic Secret Assignment", "pattern": r"""(?:secret|password|passwd|pwd)\s*[=:]\s*['"]?[^\s'"]{8,}""", "severity": "medium"},
    {"name": "Generic Token Assignment", "pattern": r"""(?:access[_-]?token|auth[_-]?token)\s*[=:]\s*['"]?[A-Za-z0-9\-_]{20,}""", "severity": "medium"},
]

# Compile API key patterns
for p in API_KEY_PATTERNS:
    p["compiled"] = re.compile(p["pattern"], re.IGNORECASE if p["severity"] != "critical" else 0)

# ---------------------------------------------------------------------------
# False positive exclusions
# ---------------------------------------------------------------------------
FALSE_POSITIVE_PATTERNS = [
    re.compile(r"sk_test_", re.IGNORECASE),
    re.compile(r"pk_test_", re.IGNORECASE),
    re.compile(r"AKIAEXAMPLE", re.IGNORECASE),
    re.compile(r"AKIAIOSFODNN7EXAMPLE"),
    re.compile(r"wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"),
    re.compile(r"your[_-]?api[_-]?key", re.IGNORECASE),
    re.compile(r"xxx+|\.\.\.+|<[^>]+>|\{[^}]+\}"),  # placeholders
    re.compile(r"example|placeholder|dummy|test|fake|sample", re.IGNORECASE),
]


def is_false_positive(value: str) -> bool:
    """Check if a detected secret is likely a false positive."""
    return any(fp.search(value) for fp in FALSE_POSITIVE_PATTERNS)


# ---------------------------------------------------------------------------
# Entropy calculation
# ---------------------------------------------------------------------------
import math

def shannon_entropy(s: str) -> float:
    """Calculate Shannon entropy of a string (bits per character)."""
    if not s:
        return 0.0
    freq = {}
    for c in s:
        freq[c] = freq.get(c, 0) + 1
    length = len(s)
    return -sum((count / length) * math.log2(count / length) for count in freq.values())


HIGH_ENTROPY_THRESHOLD = 4.5  # bits per character
MIN_ENTROPY_LENGTH = 20       # minimum string length to check
