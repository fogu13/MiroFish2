"""
Validation utilities for MiroFish backend
"""

import re


def validate_id(value, prefix=None):
    """Validate that an ID is safe for use in file paths and API calls.
    Returns the validated ID or raises ValueError."""
    if not value or not isinstance(value, str):
        raise ValueError("Invalid ID: must be a non-empty string")
    # Allow alphanumeric, hyphens, underscores, and dots
    if not re.match(r'^[a-zA-Z0-9_\-\.]+$', value):
        raise ValueError("Invalid ID format: contains unsafe characters")
    if len(value) > 128:
        raise ValueError("Invalid ID: too long")
    if prefix and not value.startswith(prefix):
        raise ValueError(f"Invalid ID: expected prefix '{prefix}'")
    return value


def validate_ontology_output(data):
    """Validate that LLM-generated ontology has the required structure."""
    if not isinstance(data, dict):
        raise ValueError("Ontology must be a dictionary")
    if 'entity_types' not in data or not isinstance(data['entity_types'], list):
        raise ValueError("Ontology must contain 'entity_types' list")
    if len(data['entity_types']) == 0:
        raise ValueError("Ontology must have at least one entity type")
    for et in data['entity_types']:
        if not isinstance(et, dict) or 'name' not in et:
            raise ValueError("Each entity type must have a 'name' field")
    return data


def validate_positive_int(value, name, default=0, max_value=None):
    """Validate and coerce a value to a positive integer.

    Args:
        value: The value to validate (may be str, int, float, or None).
        name: Parameter name for error messages.
        default: Default if value is None.
        max_value: Optional upper bound (clamped, not rejected).

    Returns:
        A valid non-negative integer.

    Raises:
        ValueError: If the value cannot be converted to a non-negative integer.
    """
    if value is None:
        return default
    try:
        result = int(value)
    except (ValueError, TypeError):
        raise ValueError(f"{name} must be a valid integer")
    if result < 0:
        raise ValueError(f"{name} must be non-negative")
    if max_value is not None and result > max_value:
        result = max_value
    return result
