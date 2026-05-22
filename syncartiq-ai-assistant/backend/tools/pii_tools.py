"""pii_tools.py — PII masking utilities used across all agents."""

import re


def mask_email(email: str) -> str:
    """Return masked email: first char + *** + @domain."""
    if not email or "@" not in email:
        return "***"
    local, domain = email.split("@", 1)
    return f"{local[0]}***@{domain}"


def mask_phone(phone: str) -> str:
    """Return masked phone: last 4 digits visible, rest as X."""
    if not phone:
        return "***"
    digits = re.sub(r"\D", "", phone)
    if len(digits) >= 4:
        return "XXXXXX" + digits[-4:]
    return "****"


def mask_name(name: str) -> str:
    """Mask a person's name word-by-word: 'Ramesh Sankaran' → 'Ra***sh Sa***an'."""
    if not name:
        return "***"

    def _mask_word(w: str) -> str:
        if len(w) <= 2:
            return w[0] + "*" if len(w) == 2 else "*"
        if len(w) <= 4:
            return w[0] + "*" * (len(w) - 2) + w[-1]
        return w[:2] + "***" + w[-2:]

    return " ".join(_mask_word(w) for w in name.split())


def mask_address_line(line: str) -> str:
    """Mask address line token-by-token: '123 Main Street' → '12* Ma** St****'."""
    if not line:
        return "***"

    def _mask_token(t: str) -> str:
        if len(t) <= 2:
            return t[0] + "*" if len(t) == 2 else t
        return t[:2] + "*" * (len(t) - 2)

    return " ".join(_mask_token(t) for t in line.split())


def mask_address(address: dict) -> dict:
    """Return address dict with full_name and address_line_1 masked."""
    return {
        "address_id":     address.get("address_id", ""),
        "address_type":   address.get("address_type", ""),
        "full_name":      mask_name(address.get("full_name", "")),
        "address_line_1": mask_address_line(address.get("address_line_1", "")),
        "city":           address.get("city", ""),
        "state":          address.get("state", ""),
        "postal_code":    address.get("postal_code", ""),
        "country":        address.get("country", "India"),
        "is_default":     address.get("is_default", False),
    }


def mask_address_list(addresses: list[dict]) -> list[dict]:
    return [mask_address(a) for a in addresses]
