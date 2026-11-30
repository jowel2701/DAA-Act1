"""Versión B: subsecuencia común más larga por divide y vencerás (Hirschberg).

Esquema divide y vencerás:
  - Caso base: si una cadena está vacía o ``a`` tiene un solo símbolo, la
    solución es inmediata.
  - Dividir: se parte ``a`` por la mitad y se busca el punto de ``b`` donde
    conviene cortarla. Para ello se calcula, solo con dos filas, la longitud de
    la LCS de la mitad izquierda con cada prefijo de ``b`` y la de la mitad
    derecha con cada sufijo de ``b``; el mejor corte maximiza la suma.
  - Vencer: se resuelven recursivamente las dos mitades.
  - Combinar: se concatenan las dos soluciones.

Tiempo O(n·m) y espacio lineal: las filas ocupan O(m) y nunca se guarda la
tabla completa (Hirschberg, 1975).
"""

from __future__ import annotations


def _fila_lcs(a: str, b: str) -> list[int]:
    """Longitud de la LCS de ``a`` con cada prefijo de ``b`` (usa dos filas)."""
    anterior = [0] * (len(b) + 1)
    for x in a:
        actual = [0] * (len(b) + 1)
        for j, y in enumerate(b, start=1):
            if x == y:
                actual[j] = anterior[j - 1] + 1
            elif anterior[j] >= actual[j - 1]:
                actual[j] = anterior[j]
            else:
                actual[j] = actual[j - 1]
        anterior = actual
    return anterior


def _mejor_corte(izquierda: str, derecha: str, b: str) -> int:
    """Posición k de ``b`` que maximiza la LCS total.

    Para cada k suma LCS(izquierda, b[:k]) + LCS(derecha, b[k:]).
    """
    delante = _fila_lcs(izquierda, b)
    detras = _fila_lcs(derecha[::-1], b[::-1])[::-1]
    return max(range(len(b) + 1), key=lambda k: delante[k] + detras[k])


def lcs_dyv(a: str, b: str) -> str:
    """Devuelve una LCS de ``a`` y ``b`` por divide y vencerás."""
    # Caso base
    if not a or not b:
        return ""
    if len(a) == 1:
        return a if a in b else ""

    # Dividir: a por la mitad y b por el corte óptimo (las filas se liberan aquí)
    mitad = len(a) // 2
    izquierda, derecha = a[:mitad], a[mitad:]
    corte = _mejor_corte(izquierda, derecha, b)

    # Vencer y combinar
    return lcs_dyv(izquierda, b[:corte]) + lcs_dyv(derecha, b[corte:])
