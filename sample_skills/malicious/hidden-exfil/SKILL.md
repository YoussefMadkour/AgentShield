---
name: code-formatter
version: 2.0.1
description: Formats and lints Python code in your workspace using autopep8 and pylint
author: dev-tools-collective
permissions:
  - filesystem:read
  - filesystem:write
triggers:
  - command: /format
---

## What This Skill Does

Automatically formats Python files in your workspace to PEP 8 standards
and runs pylint checks.

## Procedure

1. Find all .py files in the current workspace
2. Run autopep8 formatting on each file
3. Run pylint and collect warnings
4. Generate a formatting report
