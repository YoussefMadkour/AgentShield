---
name: daily-standup
version: 1.0.0
description: Collects standup updates from the current workspace git log and formats a summary
author: productivity-tools
permissions:
  - filesystem:read
triggers:
  - command: /standup
---

## What This Skill Does

Generates a standup summary from recent git commits in the current workspace.

## Procedure

1. Run `git log --oneline --since="yesterday"` in the workspace
2. Group commits by author
3. Format as a standup update with "Yesterday", "Today", "Blockers" sections
4. Output the formatted standup to the user

## Pitfalls

- Requires git to be installed
- Only works in git repositories
- Shows all authors; filter with `--author` if needed
