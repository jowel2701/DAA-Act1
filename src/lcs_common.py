"""Utilidades comunes: validación, longitud de referencia y generación de datos."""

from __future__ import annotations

import random


def es_subsecuencia(patron: str, texto: str) -> bool:
    """Comprueba si ``patron`` es subsecuencia de ``texto``."""
    it = iter(texto)
    return all(car in it for car in patron)


def longitud_lcs(a: str, b: str) -> int:
    """Longitud exacta de la LCS con dos filas (referencia para las pruebas)."""
    anterior = [0] * (len(b) + 1)
    for ca in a:
        actual = [0] * (len(b) + 1)
        for j, cb in enumerate(b, start=1):
            if ca == cb:
                actual[j] = anterior[j - 1] + 1
            else:
                actual[j] = max(anterior[j], actual[j - 1])
        anterior = actual
    return anterior[-1]


def generar_par(n: int, semilla: int, alfabeto: str = "ACGT") -> tuple[str, str]:
    """Genera un par reproducible de cadenas independientes de longitud ``n``.

    Ambas cadenas son aleatorias sobre el mismo alfabeto (ADN por defecto). Al
    ser independientes, la LCS no es trivial y la recursión directa se enfrenta
    a un árbol de llamadas grande, que es lo que se quiere medir. El mismo par
    se reutiliza en las tres versiones y en todas las repeticiones.
    """
    rng = random.Random(semilla)
    a = "".join(rng.choice(alfabeto) for _ in range(n))
    b = "".join(rng.choice(alfabeto) for _ in range(n))
    return a, b
