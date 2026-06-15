# utils/validators.py
import re

def is_valid_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))

def require_reference(method: str, ref: str | None) -> None:
    if method in ("Bank", "MPesa") and (not ref or not ref.strip()):
        raise ValueError("Reference required for Bank/M-Pesa payments.")
