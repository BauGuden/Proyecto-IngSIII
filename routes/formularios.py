import re
from datetime import datetime
from unicodedata import normalize

from flask import request


class Formulario:
    """Normaliza y valida entradas HTTP antes de llamar al dominio."""

    def __init__(self, inicial=None):
        self.valores = (
            request.form if request.method == "POST" else (inicial or {})
        )
        self.errores = {}

    def texto(self, campo, limite, *, obligatorio=True):
        valor = self.valores.get(campo, "").strip()
        if obligatorio and not valor:
            self.errores[campo] = "Completa este campo."
        elif len(valor) > limite:
            self.errores[campo] = f"Escribe hasta {limite} caracteres."
        elif "\0" in valor:
            self.errores[campo] = "El campo contiene caracteres inválidos."
        return valor or None

    def opcion(self, campo, opciones):
        valor = self.valores.get(campo)
        if valor not in opciones:
            self.errores[campo] = "Selecciona una opción válida."
        return valor

    def nombre_persona(self, campo):
        valor = self.texto(campo, 80)
        if campo in self.errores:
            return valor
        valor = normalize("NFC", valor)
        partes = re.split(r"[ '\-’]", valor)
        if not all(parte.isalpha() for parte in partes):
            self.errores[campo] = "Usa letras, espacios, guiones o apóstrofos."
        return valor

    def codigo(self, campo, limite):
        valor = self.texto(campo, limite)
        if valor:
            valor = valor.upper()
            if len(valor) > limite:
                self.errores[campo] = f"Escribe hasta {limite} caracteres."
        return valor

    def entero_positivo(self, campo):
        valor = self.valores.get(campo, "")
        try:
            numero = int(valor)
            if 1 <= numero <= 2147483647:
                return numero
        except ValueError:
            pass
        self.errores[campo] = "Indica un número entero positivo válido."
        return None

    def identificador(self, campo, obligatorio=True):
        valor = self.valores.get(campo, "")
        if not valor and not obligatorio:
            return None
        numero = self.entero_positivo(campo)
        if numero is None:
            self.errores[campo] = "Selecciona un registro válido."
        return numero

    def fecha(self, campo):
        try:
            return datetime.strptime(
                self.valores.get(campo, ""), "%Y-%m-%dT%H:%M"
            )
        except ValueError:
            self.errores[campo] = "Indica una fecha y una hora válidas."
            return None


def busqueda():
    return request.args.get("q", "").strip().replace("\0", "")[:120]
