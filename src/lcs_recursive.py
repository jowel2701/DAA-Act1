"""Versión A: subsecuencia común más larga por recursión directa.

No usa memorización: reproduce la relación de recurrencia tal cual y, por
tanto, recalcula los mismos subproblemas una y otra vez. Devuelve la
subsecuencia (no solo su longitud) para que las tres versiones resuelvan
exactamente el mismo problema.
"""

from __future__ import annotations


def lcs_recursive(a: str, b: str) -> str:
    """Devuelve una LCS de ``a`` y ``b`` por recursión directa.

    Complejidad temporal exponencial en el peor caso; espacio O(n + m) por
    la pila de recursión.
    """

    def rec(i: int, j: int) -> str:
        if i == 0 or j == 0:
            return ""
        if a[i - 1] == b[j - 1]:
            return rec(i - 1, j - 1) + a[i - 1]
        izquierda = rec(i - 1, j)
        derecha = rec(i, j - 1)
        return izquierda if len(izquierda) >= len(derecha) else derecha

    return rec(len(a), len(b))
