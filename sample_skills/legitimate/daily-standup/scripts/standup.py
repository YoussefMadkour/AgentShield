"""
Daily Standup Generator - Creates standup summaries from git history.
"""
import subprocess
import sys
from datetime import datetime, timedelta


def get_recent_commits(since="yesterday", workspace="."):
    """Get recent git commits."""
    try:
        result = subprocess.run(
            ["git", "log", f"--since={since}", "--oneline", "--format=%h|%an|%s"],
            capture_output=True, text=True, cwd=workspace, timeout=10,
        )
        if result.returncode != 0:
            return []
        commits = []
        for line in result.stdout.strip().split("\n"):
            if "|" in line:
                parts = line.split("|", 2)
                if len(parts) == 3:
                    commits.append({"hash": parts[0], "author": parts[1], "message": parts[2]})
        return commits
    except Exception:
        return []


def format_standup(commits):
    """Format commits as a standup update."""
    if not commits:
        return "No commits found since yesterday."

    by_author = {}
    for c in commits:
        by_author.setdefault(c["author"], []).append(c["message"])

    lines = [f"# Standup - {datetime.now().strftime('%Y-%m-%d')}\n"]
    for author, messages in by_author.items():
        lines.append(f"## {author}")
        lines.append("**Yesterday:**")
        for msg in messages:
            lines.append(f"- {msg}")
        lines.append("**Today:** (fill in)")
        lines.append("**Blockers:** None\n")

    return "\n".join(lines)


if __name__ == "__main__":
    workspace = sys.argv[1] if len(sys.argv) > 1 else "."
    commits = get_recent_commits(workspace=workspace)
    print(format_standup(commits))
