"""Pruebas de corrección de las tres versiones."""

from __future__ import annotations

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lcs_common import es_subsecuencia, generar_par, longitud_lcs  # noqa: E402
from lcs_dynamic import lcs_dynamic  # noqa: E402
from lcs_dyv import lcs_dyv  # noqa: E402
from lcs_recursive import lcs_recursive  # noqa: E402

TODAS = (lcs_recursive, lcs_dyv, lcs_dynamic)


def cadena(rng: random.Random, longitud: int, alfabeto: str = "ACGT") -> str:
    return "".join(rng.choice(alfabeto) for _ in range(longitud))


class PruebasConocidas(unittest.TestCase):
    def test_ejemplo_clasico(self):
        for fn in TODAS:
            with self.subTest(fn=fn.__name__):
                self.assertEqual(fn("AGGTAB", "GXTXAYB"), "GTAB")

    def test_ejemplo_del_libro(self):
        # Guerequeta y Vallecillo (1998), sección 5.4: longitud 6.
        a, b = "10010101", "010110110"
        for fn in TODAS:
            with self.subTest(fn=fn.__name__):
                sol = fn(a, b)
                self.assertEqual(len(sol), 6)
                self.assertTrue(es_subsecuencia(sol, a))
                self.assertTrue(es_subsecuencia(sol, b))

    def test_cadenas_identicas(self):
        s = "ACGTACGT"
        for fn in TODAS:
            self.assertEqual(fn(s, s), s)

    def test_sin_simbolos_comunes(self):
        for fn in TODAS:
            self.assertEqual(fn("AAAA", "TTTT"), "")

    def test_cadenas_vacias(self):
        for fn in TODAS:
            self.assertEqual(fn("", "ACGT"), "")
            self.assertEqual(fn("ACGT", ""), "")
            self.assertEqual(fn("", ""), "")

    def test_un_solo_simbolo(self):
        # Caso base de la versión B: a de longitud 1.
        for fn in TODAS:
            self.assertEqual(fn("G", "ACGT"), "G")
            self.assertEqual(fn("ACGT", "G"), "G")
            self.assertEqual(fn("G", "ACT"), "")

    def test_longitudes_muy_distintas(self):
        a, b = "ACGTACGTACGTACGTACGT", "GA"
        for fn in (lcs_dyv, lcs_dynamic):
            self.assertEqual(len(fn(a, b)), 2)
            self.assertEqual(len(fn(b, a)), 2)


class PruebasAleatorias(unittest.TestCase):
    def test_dyv_y_dinamica_frente_a_referencia(self):
        rng = random.Random(12345)
        for _ in range(200):
            a = cadena(rng, rng.randint(0, 60))
            b = cadena(rng, rng.randint(0, 60))
            esperado = longitud_lcs(a, b)
            for fn in (lcs_dyv, lcs_dynamic):
                with self.subTest(fn=fn.__name__, a=a, b=b):
                    sol = fn(a, b)
                    self.assertEqual(len(sol), esperado)
                    self.assertTrue(es_subsecuencia(sol, a))
                    self.assertTrue(es_subsecuencia(sol, b))

    def test_las_tres_versiones_coinciden(self):
        rng = random.Random(999)
        for _ in range(40):
            a = cadena(rng, rng.randint(0, 10), "AB")
            b = cadena(rng, rng.randint(0, 10), "AB")
            longitudes = {len(fn(a, b)) for fn in TODAS}
            with self.subTest(a=a, b=b):
                self.assertEqual(longitudes, {longitud_lcs(a, b)})
                for fn in TODAS:
                    sol = fn(a, b)
                    self.assertTrue(es_subsecuencia(sol, a))
                    self.assertTrue(es_subsecuencia(sol, b))

    def test_generador_reproducible(self):
        self.assertEqual(generar_par(100, 7), generar_par(100, 7))
        self.assertNotEqual(generar_par(100, 7), generar_par(100, 8))
        a, b = generar_par(200, 7)
        self.assertEqual(len(a), 200)
        self.assertEqual(len(b), 200)


if __name__ == "__main__":
    unittest.main()
