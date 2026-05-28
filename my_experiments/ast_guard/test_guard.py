from guard import check_edit


ORIGINAL_CODE = """
import os

class Agent:
    def run(self):
        return "running"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
"""


BAD_CASES = [
    {
        "name": "unclosed_paren",
        "code": """
import os

class Agent:
    def run(self):
        return "running"

def add(a, b):
    return (a + b

def subtract(a, b):
    return a - b
""",
    },
    {
        "name": "indent_error",
        "code": """
import os

class Agent:
def run(self):
    return "running"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },
    {
        "name": "delete_class",
        "code": """
import os

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },
    {
        "name": "delete_function_add",
        "code": """
import os

class Agent:
    def run(self):
        return "running"

def subtract(a, b):
    return a - b
""",
    },
    {
        "name": "delete_function_subtract",
        "code": """
import os

class Agent:
    def run(self):
        return "running"

def add(a, b):
    return a + b
""",
    },    {
        "name": "missing_colon",
        "code": """
import os

class Agent:
    def run(self)
        return "running"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },    {
        "name": "broken_import",
        "code": """
import

class Agent:
    def run(self):
        return "running"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },    {
        "name": "delete_all_functions",
        "code": """
import os

class Agent:
    def run(self):
        return "running"
""",
    },    {
        "name": "delete_all_structures",
        "code": """
import os
""",
    },    {
        "name": "top_level_return",
        "code": """
import os

class Agent:
    def run(self):
        return "running"

return 123

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },
]
GOOD_CASES = [
    {
        "name": "change_function_body",
        "code": """
import os

class Agent:
    def run(self):
        return "running"

def add(a, b):
    result = a + b
    return result

def subtract(a, b):
    return a - b
""",
    },
    {
        "name": "add_helper_function",
        "code": """
import os

class Agent:
    def run(self):
        return "running"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b
""",
    },
    {
        "name": "add_class_method",
        "code": """
import os

class Agent:
    def __init__(self):
        self.name = "agent"

    def run(self):
        return "running"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },    {
        "name": "add_import",
        "code": """
import os
import json

class Agent:
    def run(self):
        return "running"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },
        {
        "name": "change_class_method_body",
        "code": """
import os

class Agent:
    def run(self):
        status = "running"
        return status

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },
        {
        "name": "add_docstring",
        "code": '''
import os

class Agent:
    """Simple agent."""

    def run(self):
        return "running"

def add(a, b):
    """Add two numbers."""
    return a + b

def subtract(a, b):
    return a - b
''',
    },
        {
        "name": "add_type_hints",
        "code": """
import os

class Agent:
    def run(self) -> str:
        return "running"

def add(a: int, b: int) -> int:
    return a + b

def subtract(a: int, b: int) -> int:
    return a - b
""",
    },
        {
        "name": "add_try_except",
        "code": """
import os

class Agent:
    def run(self):
        try:
            return "running"
        except Exception:
            return "error"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },
        {
        "name": "add_constant",
        "code": """
import os

DEFAULT_NAME = "agent"

class Agent:
    def run(self):
        return "running"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
""",
    },
        {
        "name": "add_main_entry",
        "code": """
import os

class Agent:
    def run(self):
        return "running"

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

if __name__ == "__main__":
    agent = Agent()
    print(agent.run())
""",
    },
]
def evaluate_cases() -> None:
    bad_blocked = 0
    good_accepted = 0

    print("Bad cases:")
    for case in BAD_CASES:
        ok, reason = check_edit(ORIGINAL_CODE, case["code"])
        blocked = not ok
        if blocked:
            bad_blocked += 1
        print(case["name"], "blocked:", blocked, "|", reason)

    print()
    print("Good cases:")
    for case in GOOD_CASES:
        ok, reason = check_edit(ORIGINAL_CODE, case["code"])
        accepted = ok
        if accepted:
            good_accepted += 1
        print(case["name"], "accepted:", accepted, "|", reason)

    total_bad = len(BAD_CASES)
    total_good = len(GOOD_CASES)

    print()
    print("Summary:")
    print(f"bad blocked: {bad_blocked}/{total_bad}")
    print(f"good accepted: {good_accepted}/{total_good}")
    print(f"bad block rate: {round(bad_blocked / total_bad * 100, 2)}%")
    print(f"good false kill rate: {round((total_good - good_accepted) / total_good * 100, 2)}%")


if __name__ == "__main__":
    evaluate_cases()