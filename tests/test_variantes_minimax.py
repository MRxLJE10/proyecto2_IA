import unittest
from fractions import Fraction

from juego.estado import estado_inicial, PERSONA, PNJ, PUERTO
from juego import reglas, variantes
from ia import minimax
from ia.politicas import politica_voraz


def estado_con(variante, turno, pos_persona, pos_pnj, peces=None):
    """Arma un estado de prueba en la variante pedida."""
    variantes.elegir_variante(variante)
    e = variantes.preparar_estado(estado_inicial())
    e["turno"] = turno
    e["barcos"][PERSONA]["pos"] = pos_persona
    e["barcos"][PNJ]["pos"] = pos_pnj
    if peces:
        e["peces"].update(peces)
    return e


def prob_capturar(salidas, cantidad):
    """Suma la probabilidad de los resultados en los que se capturó esa cantidad de peces."""
    return sum(p for p, s in salidas if s["ultimo"]["capturados"] == cantidad)


class TestVarianteA(unittest.TestCase):

    def tearDown(self):
        variantes.elegir_variante("base")

    def test_aparece_la_carnada(self):
        e = estado_con("A", 0, PUERTO, PUERTO)
        acciones = reglas.acciones_legales(e, PERSONA)
        self.assertIn(("manglar", "carnada"), acciones)
        self.assertIn(("bahia", "carnada"), acciones)

    def test_en_el_juego_base_no_hay_carnada(self):
        e = estado_con("base", 0, PUERTO, PUERTO)
        acciones = reglas.acciones_legales(e, PERSONA)
        self.assertNotIn(("manglar", "carnada"), acciones)

    def test_tabla_de_la_carnada(self):
        # (zona, rival en la zona, probabilidad de capturar con carnada), según la tabla del enunciado
        casos = [
            ("manglar", False, Fraction(1)),
            ("bahia", False, Fraction(5, 6)),
            ("arrecife", False, Fraction(4, 6)),
            ("mar_abierto", False, Fraction(2, 6)),
            ("manglar", True, Fraction(5, 6)),
            ("bahia", True, Fraction(4, 6)),
            ("arrecife", True, Fraction(3, 6)),
            ("mar_abierto", True, Fraction(1, 6)),
        ]
        for zona, rival, esperado in casos:
            pos_pnj = zona if rival else PUERTO
            e = estado_con("A", 0, PUERTO, pos_pnj)
            salidas = reglas.resultados(e, (zona, "carnada"))
            self.assertEqual(prob_capturar(salidas, 1), esperado, (zona, rival))

    def test_la_carnada_se_gasta(self):
        e = estado_con("A", 0, PUERTO, PUERTO)
        for _, nuevo in reglas.resultados(e, ("manglar", "carnada")):
            self.assertFalse(nuevo["barcos"][PERSONA]["carnada"])
            self.assertNotIn(("manglar", "carnada"), reglas.acciones_legales(nuevo, PERSONA))


class TestVarianteB(unittest.TestCase):

    def tearDown(self):
        variantes.elegir_variante("base")

    def test_tormenta_en_arrecife(self):
        e = estado_con("B", 0, PUERTO, PUERTO)
        e["barcos"][PERSONA]["pos"] = "manglar"
        salidas = reglas.resultados(e, ("arrecife", "anzuelo"))
        self.assertEqual(sum(p for p, _ in salidas), 1)
        prob_tormenta = sum(p for p, s in salidas if s["ultimo"]["tormenta"])
        self.assertEqual(prob_tormenta, Fraction(1, 4))
        for _, s in salidas:
            if s["ultimo"]["tormenta"]:
                self.assertEqual(s["barcos"][PERSONA]["pos"], PUERTO)

    def test_puntos_nunca_bajan_de_cero(self):
        e = estado_con("B", 0, "arrecife", PUERTO)
        for _, s in reglas.resultados(e, ("arrecife", "anzuelo")):
            self.assertGreaterEqual(s["barcos"][PERSONA]["puntos"], 0)

    def test_se_suma_antes_de_restar(self):
        # Con 0 puntos, si captura 1 pez (3 puntos) y hay tormenta, queda con 2.
        e = estado_con("B", 0, "arrecife", PUERTO)
        salidas = reglas.resultados(e, ("arrecife", "anzuelo"))
        prob = sum(p for p, s in salidas if s["ultimo"]["tormenta"] and s["barcos"][PERSONA]["puntos"] == 2)
        self.assertEqual(prob, Fraction(1, 2) * Fraction(1, 4))

    def test_sin_tormenta_en_manglar_ni_sin_pescar(self):
        e = estado_con("B", 0, PUERTO, PUERTO)
        for _, s in reglas.resultados(e, ("manglar", "anzuelo")):
            self.assertNotIn("tormenta", s["ultimo"])
        e = estado_con("B", 0, "arrecife", PUERTO, peces={"arrecife": 0})
        for _, s in reglas.resultados(e, ("arrecife", None)):
            self.assertNotIn("tormenta", s["ultimo"])


class TestMinimax(unittest.TestCase):

    def tearDown(self):
        variantes.elegir_variante("base")
        minimax.olvidar()

    def test_ejemplo_del_enunciado(self):
        # Sección 4.1: turno 6, empate 2 a 2, PNJ en el Manglar (1 pez) sin red, persona en mar abierto.
        e = estado_con("base", 5, "mar_abierto", "manglar", peces={"manglar": 1, "arrecife": 4})
        e["barcos"][PNJ]["red_usada"] = True
        e["barcos"][PNJ]["puntos"] = 2
        e["barcos"][PERSONA]["puntos"] = 2
        accion, valores, nodos, tiempo = minimax.decidir(e)
        self.assertEqual(dict(valores), {
            ("manglar", "anzuelo"): Fraction(5, 6),
            (PUERTO, None): Fraction(0),
            ("arrecife", "anzuelo"): Fraction(1, 2),
        })
        self.assertEqual(accion, ("manglar", "anzuelo"))
        self.assertEqual(minimax.valor(e), Fraction(5, 6))

    def test_valor_inicial_es_el_minimo_de_la_persona(self):
        e = estado_con("base", 0, PUERTO, PUERTO)
        accion, valores, nodos, tiempo = minimax.decidir(e)
        menor = min(v for _, v in valores)
        self.assertEqual(minimax.valor(e), menor)

    def test_voraz_elige_mas_puntos(self):
        e = estado_con("base", 0, PUERTO, PUERTO)
        # Desde el puerto: la red en la Bahía espera (1/4 * 1 + 1/4 * 2) * 2 = 3/2 puntos, lo máximo
        # (el anzuelo en la Bahía espera 4/6 * 2 = 4/3).
        self.assertEqual(politica_voraz(e, None), ("bahia", "red"))


if __name__ == "__main__":
    unittest.main()
