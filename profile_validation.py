import re


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_PATTERN = re.compile(r"^[0-9+()\-\s]+$")


def _contains_control_characters(value):
    return any(ord(character) < 32 for character in value)


def validate_profile_values(form_data):
    """Normaliza el formulario y devuelve sus valores junto con los errores."""
    values = {
        "nombre": form_data.get("nombre", "").strip(),
        "correo": form_data.get("correo", "").strip().lower(),
        "telefono": form_data.get("telefono", "").strip(),
    }
    errors = {}

    if len(values["nombre"]) < 2:
        errors["nombre"] = "El nombre debe contener al menos 2 caracteres."
    elif len(values["nombre"]) > 100:
        errors["nombre"] = "El nombre no puede superar 100 caracteres."
    elif _contains_control_characters(values["nombre"]):
        errors["nombre"] = "El nombre contiene caracteres no permitidos."

    if len(values["correo"]) > 254:
        errors["correo"] = "El correo no puede superar 254 caracteres."
    elif values["correo"] and not EMAIL_PATTERN.fullmatch(values["correo"]):
        errors["correo"] = "Ingresa un correo electrónico válido."

    if len(values["telefono"]) > 30:
        errors["telefono"] = "El teléfono no puede superar 30 caracteres."
    elif values["telefono"]:
        digit_count = sum(character.isdigit() for character in values["telefono"])
        if not PHONE_PATTERN.fullmatch(values["telefono"]):
            errors["telefono"] = "El teléfono contiene caracteres no permitidos."
        elif not 7 <= digit_count <= 15:
            errors["telefono"] = "El teléfono debe contener entre 7 y 15 dígitos."

    return values, errors
