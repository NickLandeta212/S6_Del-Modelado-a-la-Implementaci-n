"""Validación de una línea del CSV y construcción del Cliente."""
from __future__ import annotations

import re

from .cliente import Cliente
from .errores import ErrorValidacion


class ValidadorCliente:
    NUM_CAMPOS = 5  # id, nombre, email, ciudad, edad
    EMAIL_REGEX = re.compile(r"^[^@\s,]+@[^@\s,]+\.[^@\s,]+$")
    EDAD_MIN = 0
    EDAD_MAX = 120

    def validar(self, campos: list[str]) -> Cliente:
        """Devuelve un Cliente o lanza ErrorValidacion con todos los motivos."""
        campos = [c.strip() for c in campos]

        if len(campos) < self.NUM_CAMPOS:
            raise ErrorValidacion(
                [f"Línea incompleta ({len(campos)} campos, se esperaban {self.NUM_CAMPOS})"]
            )

        id_txt, nombre, email, ciudad, edad_txt = campos[: self.NUM_CAMPOS]
        sobrantes = [c for c in campos[self.NUM_CAMPOS:] if c]

        if not (nombre or email or ciudad or edad_txt):
            raise ErrorValidacion(["Línea incompleta (solo trae el ID)"])

        motivos: list[str] = []
        if sobrantes:
            motivos.append(f"Campo extra inesperado ('{sobrantes[0]}')")
        if not re.fullmatch(r"[0-9]+", id_txt) or int(id_txt) <= 0:
            motivos.append(f"ID inválido ('{id_txt}')")
        if not nombre:
            motivos.append("Nombre vacío")
        if not email:
            motivos.append("Email vacío")
        elif not self.EMAIL_REGEX.match(email):
            motivos.append(f"Email con formato inválido ('{email}')")
        if not ciudad:
            motivos.append("Ciudad vacía")

        edad = 0
        if not re.fullmatch(r"[0-9]+", edad_txt):
            motivos.append(f"Edad no numérica ('{edad_txt}')")
        else:
            edad = int(edad_txt)
            if not self.EDAD_MIN <= edad <= self.EDAD_MAX:
                motivos.append(f"Edad fuera de rango ({edad})")

        if motivos:
            raise ErrorValidacion(motivos)

        return Cliente(
            id=int(id_txt),
            nombre=" ".join(nombre.split()),
            email=email,
            ciudad=self.normalizar_ciudad(ciudad),
            edad=edad,
        )

    @staticmethod
    def normalizar_ciudad(ciudad: str) -> str:
        """'manta' / 'MANTA' -> 'Manta'."""
        return " ".join(p.capitalize() for p in ciudad.split())
