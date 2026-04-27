---
name: pynamingreview
description: Review Python code and enforce standardized variable naming
user-invocable: true
context: inline
when-to-use: Use when the user asks to check Python variable naming style or requests rename suggestions
---

# Python Naming Review Skill

Your task is to review Python variable naming quality using this rule:
- All Python code in this project must use proper/standardized variable names.

User input (file path, snippet, or request details):
$ARGUMENTS

Output requirements:
1. List naming issues you found.
2. For each issue, provide a clear rename suggestion in snake_case.
3. If names are already good, explicitly say no naming issues were found.
4. Keep the response concise and practical.
