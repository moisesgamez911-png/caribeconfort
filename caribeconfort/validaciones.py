"""Validaciones sencillas para datos de personas."""

import re
import unicodedata
from collections import Counter


_SEPARADORES_NOMBRE = {" ", "'", "’", "ʼ", "-", "‐", "‑", "·"}


def telefono_numerico_valido(valor):
    """Acepta teléfonos escritos solo con dígitos, con longitud internacional usual."""
    telefono = str(valor or '').strip()
    return re.fullmatch(r'[0-9]{7,15}', telefono) is not None


def nombre_persona_valido(valor):
    """Acepta nombres Unicode y rechaza símbolos o repeticiones evidentemente abusivas."""
    nombre = unicodedata.normalize("NFC", str(valor or "")).strip()
    nombre = " ".join(nombre.split())
    if not nombre:
        return False

    esperando_letra = True
    letras = []
    for caracter in nombre:
        categoria = unicodedata.category(caracter)
        if categoria.startswith("L"):
            letras.append(caracter)
            esperando_letra = False
        elif categoria.startswith("M") and not esperando_letra and letras:
            # Permite marcas diacríticas combinadas de alfabetos Unicode.
            letras[-1] += caracter
        elif caracter in _SEPARADORES_NOMBRE and not esperando_letra:
            esperando_letra = True
        else:
            return False

    if esperando_letra or len(letras) < 2:
        return False

    letras_sin_marcas = [letra.casefold() for letra in letras]
    if re.search(r"(.)\1{3,}", "".join(letras_sin_marcas)):
        return False

    if len(letras) >= 10:
        repeticiones = Counter(letras_sin_marcas)
        if max(repeticiones.values()) / len(letras) > 0.7:
            return False

    return True
