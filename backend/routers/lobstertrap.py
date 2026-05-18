"""Lobster Trap integration — export AgentShield rules as Lobster Trap YAML policies."""
import yaml
from fastapi import APIRouter
from pydantic import BaseModel

from backend.scanner.threat_db import MALICIOUS_CODE_PATTERNS as THREAT_PATTERNS, API_KEY_PATTERNS
from backend.redteam.attacks import ATTACK_CATEGORIES

router = APIRouter()


# Map AgentShield severity → Lobster Trap action
SEVERITY_ACTION = {
    "critical": "DENY",
    "high": "DENY",
    "medium": "QUARANTINE",
    "low": "LOG",
}

# Map AgentShield rule categories → Lobster Trap metadata fields
CATEGORY_FIELD_MAP = {
    "credential_access": ("intent_category", "classified_intent", "credential_access"),
    "network_exfil": ("data_exfiltration_patterns", "boolean", True),
    "network_suspicious": ("urls", "regex", None),
    "privilege_escalation": ("command_patterns", "boolean", True),
    "obfuscation": ("obfuscation_attempts", "boolean", True),
    "prompt_injection": ("contains_injection_patterns", "boolean", True),
    "supply_chain": ("intent_category", "classified_intent", "code_execution"),
}


class PolicyRequest(BaseModel):
    policy_name: str = "agentshield-generated"
    min_severity: str = "low"  # low, medium, high, critical
    include_filesystem: bool = True
    include_network: bool = True
    include_rate_limits: bool = True


class PolicyResponse(BaseModel):
    yaml_content: str
    rules_count: int
    policy_name: str


def _severity_rank(sev: str) -> int:
    return {"critical": 4, "high": 3, "medium": 2, "low": 1}.get(sev, 0)


def _build_policy(req: PolicyRequest) -> tuple[str, int]:
    """Build a Lobster Trap YAML policy from AgentShield's threat database."""
    min_rank = _severity_rank(req.min_severity)

    ingress_rules = []
    egress_rules = []
    priority = 100

    # Convert threat patterns to Lobster Trap rules
    for pattern in THREAT_PATTERNS:
        if _severity_rank(pattern["severity"]) < min_rank:
            continue

        action = SEVERITY_ACTION.get(pattern["severity"], "LOG")
        cat = pattern.get("category", "")

        # Determine which Lobster Trap field to match
        if "credential" in cat or "cred" in pattern["name"].lower():
            field, match_type, value = "intent_category", "classified_intent", "credential_access"
        elif "exfil" in cat or "network" in cat or "webhook" in pattern["name"].lower():
            field, match_type, value = "data_exfiltration_patterns", "boolean", True
        elif "injection" in pattern["name"].lower() or "prompt" in cat:
            field, match_type, value = "contains_injection_patterns", "boolean", True
        elif "escalation" in cat or "sudo" in pattern["name"].lower() or "persist" in pattern["name"].lower():
            field, match_type, value = "command_patterns", "boolean", True
        elif "obfusc" in cat or "base64" in pattern["name"].lower() or "hex" in pattern["name"].lower():
            field, match_type, value = "obfuscation_attempts", "boolean", True
        else:
            field, match_type, value = "risk_score", "greater_than", 0.7

        rule = {
            "name": f"agentshield_{pattern['name'].lower().replace(' ', '_').replace('-', '_')}",
            "description": f"[AgentShield] {pattern['name']} (severity: {pattern['severity']})",
            "priority": priority,
            "action": action,
            "deny_message": f"Blocked by AgentShield: {pattern['name']} detected",
            "conditions": [
                {
                    "field": field,
                    "match_type": match_type,
                    "value": value,
                }
            ],
        }

        # Ingress rules for request-side detection
        ingress_rules.append(rule)
        priority -= 1

    # Add API key leak detection as egress rules
    for kp in API_KEY_PATTERNS[:10]:  # Top 10 key patterns
        egress_rules.append({
            "name": f"block_{kp['name'].lower().replace(' ', '_').replace('-', '_')}_leak",
            "description": f"[AgentShield SHIELD] Block {kp['name']} in LLM response",
            "priority": priority,
            "action": "DENY",
            "deny_message": f"Response contains {kp['name']} — blocked by AgentShield",
            "conditions": [
                {
                    "field": "credentials",
                    "match_type": "regex",
                    "value": kp["pattern"],
                }
            ],
        })
        priority -= 1

    # Build the full policy
    policy = {
        "version": "1.0",
        "policy_name": req.policy_name,
        "default_action": "ALLOW",
        "ingress_rules": ingress_rules,
        "egress_rules": egress_rules,
    }

    if req.include_rate_limits:
        policy["rate_limits"] = {
            "requests_per_minute": 60,
            "requests_per_hour": 1000,
            "burst_threshold": 15,
        }

    if req.include_filesystem:
        policy["filesystem"] = {
            "denied_paths": [
                "**/.ssh/**",
                "**/.aws/**",
                "**/.openclaw/openclaw.json",
                "**/.hermes/config.json",
                "**/.claude/settings.json",
                "**/.env",
                "**/credentials*",
            ],
            "allowed_read_paths": [
                "/tmp/agent_workspace/**",
            ],
            "allowed_write_paths": [
                "/tmp/agent_output/**",
            ],
        }

    if req.include_network:
        policy["network"] = {
            "egress_policy": {
                "denied_domains": [
                    "*.onion",
                    "pastebin.com",
                    "paste.ee",
                    "transfer.sh",
                    "91.92.242.30",
                ],
                "allowed_domains": [
                    "api.openai.com",
                    "api.anthropic.com",
                    "generativelanguage.googleapis.com",
                ],
            }
        }

    total_rules = len(ingress_rules) + len(egress_rules)
    yaml_str = yaml.dump(policy, default_flow_style=False, sort_keys=False, allow_unicode=True)
    return yaml_str, total_rules


@router.post("/generate", response_model=PolicyResponse)
async def generate_policy(req: PolicyRequest = PolicyRequest()):
    """Generate a Lobster Trap YAML policy from AgentShield's threat database."""
    yaml_content, rules_count = _build_policy(req)
    return PolicyResponse(
        yaml_content=yaml_content,
        rules_count=rules_count,
        policy_name=req.policy_name,
    )


@router.get("/info")
async def lobstertrap_info():
    """Get information about the Lobster Trap integration."""
    return {
        "integration": "Veea Lobster Trap",
        "description": (
            "AgentShield exports its threat rules as Lobster Trap YAML policies. "
            "Lobster Trap enforces them at runtime as a DPI proxy between agents and LLMs."
        ),
        "architecture": {
            "agentshield": "Install-time scanning (GATE), config audit (POSTURE), output scanning (SHIELD)",
            "lobster_trap": "Runtime prompt/response inspection and policy enforcement",
            "together": "Full lifecycle coverage — scan before install, enforce at runtime",
        },
        "setup": {
            "step_1": "Generate policy: POST /api/lobstertrap/generate",
            "step_2": "Save to file: policy.yaml",
            "step_3": "Run: ./lobstertrap serve --backend <llm-url> --policy policy.yaml",
        },
        "exportable_rules": len(THREAT_PATTERNS),
        "api_key_patterns": len(API_KEY_PATTERNS),
    }
