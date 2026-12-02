"""Business logic for document templates: variable detection."""
import re

# Matches "{{ variable_name }}" with optional whitespace inside the braces.
VARIABLE_PATTERN = re.compile(r"\{\{\s*(\w+)\s*\}\}")


def extract_variables(content: str) -> list[str]:
    """Return the variable names found in a template, in order of first
    appearance and without duplicates."""
    if not content:
        return []
    return list(dict.fromkeys(VARIABLE_PATTERN.findall(content)))
