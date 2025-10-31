
def _normalize_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    # Оставляем только цифры, добавляем +7 если нужно
    digits = "".join(filter(str.isdigit, phone))
    if digits.startswith("8") and len(digits) == 11:
        digits = "7" + digits[1:]
    if len(digits) == 10:
        digits = "7" + digits
    if len(digits) == 11 and digits.startswith("7"):
        return f"+{digits}"
    return None