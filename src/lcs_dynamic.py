"""Versión C: subsecuencia común más larga por programación dinámica tabular.

Rellena de abajo arriba la tabla completa L[i][j] con las longitudes de la LCS
de los prefijos a[:i] y b[:j]; cada celda usa solo celdas ya calculadas. Después
reconstruye la secuencia recorriendo la tabla hacia atrás. Tiempo O(m·n) y
espacio O(m·n), que es el precio de conservar toda la tabla.
"""

from __future__ import annotations


def lcs_dynamic(a: str, b: str) -> str:
    """Devuelve una LCS de ``a`` y ``b`` usando una tabla de (m+1)x(n+1)."""
    m, n = len(a), len(b)
    tabla = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        fila = tabla[i]
        anterior = tabla[i - 1]
        ai = a[i - 1]
        for j in range(1, n + 1):
            if ai == b[j - 1]:
                fila[j] = anterior[j - 1] + 1
            elif anterior[j] >= fila[j - 1]:
                fila[j] = anterior[j]
            else:
                fila[j] = fila[j - 1]

    # Reconstrucción: diagonal si coinciden; si no, hacia la celda mayor.
    i, j = m, n
    salida: list[str] = []
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            salida.append(a[i - 1])
            i -= 1
            j -= 1
        elif tabla[i - 1][j] >= tabla[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(salida))
