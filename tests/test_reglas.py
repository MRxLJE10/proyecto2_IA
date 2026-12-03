import unittest
from fractions import Fraction

from juego.estado import estado_inicial, PERSONA, PNJ, PUERTO
from juego import reglas


def estado_a_medida(turno, pos_persona, pos_pnj, peces=None, red_persona=False):
    e = estado_inicial()
    e["turno"] = turno
    e["barcos"][PERSONA]["pos"] = pos_persona
    e["barcos"][PNJ]["pos"] = pos_pnj
    e["barcos"][PERSONA]["red_usada"] = red_persona
    if peces:
        e["peces"].update(peces)
    return e


def prob_capturar(salidas, cantidad):
    return sum(p for p, s in salidas if s["ultimo"]["capturados"] == cantidad)


class TestReglas(unittest.TestCase):

    def test_turnos_alternados(self):
        e = estado_inicial()
        self.assertEqual(reglas.jugador_actual(e), PERSONA)
        e["turno"] = 1
        self.assertEqual(reglas.jugador_actual(e), PNJ)

    def test_en_puerto_no_se_pesca(self):
        acciones = reglas.acciones_legales(estado_inicial(), PERSONA)
        self.assertIn((PUERTO, None), acciones)
        self.assertNotIn(("manglar", None), acciones)

    def test_probabilidades_suman_uno(self):
        e = estado_a_medida(0, PUERTO, "manglar")
        for accion in reglas.acciones_legales(e, PERSONA):
            salidas = reglas.resultados(e, accion)
            self.assertEqual(sum(p for p, _ in salidas), 1, accion)

    def test_anzuelo_manglar_sin_estorbo_es_5_6(self):
        e = estado_a_medida(0, PUERTO, PUERTO)
        salidas = reglas.resultados(e, ("manglar", "anzuelo"))
        self.assertEqual(prob_capturar(salidas, 1), Fraction(5, 6))

    def test_estorbo_en_manglar_baja_a_4_6(self):
        e = estado_a_medida(0, PUERTO, "manglar")
        salidas = reglas.resultados(e, ("manglar", "anzuelo"))
        self.assertEqual(prob_capturar(salidas, 1), Fraction(4, 6))

    def test_mar_abierto_con_estorbo_es_imposible(self):
        e = estado_a_medida(0, "arrecife", "mar_abierto")
        salidas = reglas.resultados(e, ("mar_abierto", "anzuelo"))
        self.assertEqual(prob_capturar(salidas, 1), 0)

    def test_red_no_captura_mas_de_los_que_quedan(self):
        e = estado_a_medida(0, PUERTO, PUERTO, peces={"bahia": 1})
        salidas = reglas.resultados(e, ("bahia", "red"))
        self.assertTrue(all(s["ultimo"]["capturados"] <= 1 for _, s in salidas))
        self.assertEqual(prob_capturar(salidas, 1), Fraction(1, 2))

    def test_red_con_estorbo_captura_menos(self):
        e = estado_a_medida(0, "bahia", "bahia")
        salidas = reglas.resultados(e, ("bahia", "red"))
        self.assertEqual(prob_capturar(salidas, 1), Fraction(1, 4))

    def test_red_se_gasta(self):
        e = estado_a_medida(0, PUERTO, PUERTO, red_persona=True)
        acciones = reglas.acciones_legales(e, PERSONA)
        self.assertNotIn(("manglar", "red"), acciones)
        self.assertIn(("manglar", "anzuelo"), acciones)

    def test_fin_de_partida_tras_6_turnos(self):
        e = estado_a_medida(5, PUERTO, PUERTO)
        salidas = reglas.resultados(e, (PUERTO, None))
        for _, nuevo in salidas:
            self.assertTrue(reglas.es_final(nuevo))

    def test_utilidad_desde_el_pnj(self):
        e = estado_inicial()
        e["barcos"][PNJ]["puntos"] = 3
        e["barcos"][PERSONA]["puntos"] = 2
        self.assertEqual(reglas.utilidad(e), 1)
        e["barcos"][PERSONA]["puntos"] = 5
        self.assertEqual(reglas.utilidad(e), -1)
        e["barcos"][PERSONA]["puntos"] = 3
        self.assertEqual(reglas.utilidad(e), 0)

    def test_manglar_y_bahia_no_son_vecinos(self):
        e = estado_a_medida(0, "manglar", PUERTO)
        destinos = [d for d, _ in reglas.acciones_legales(e, PERSONA)]
        self.assertNotIn("bahia", destinos)

    def test_anzuelo_probabilidad_por_zona(self):
        casos = [
            ("manglar", Fraction(5, 6)),
            ("bahia", Fraction(4, 6)),
            ("arrecife", Fraction(3, 6)),
            ("mar_abierto", Fraction(1, 6)),
        ]
        for zona, esperado in casos:
            e = estado_a_medida(0, PUERTO, PUERTO)
            salidas = reglas.resultados(e, (zona, "anzuelo"))
            self.assertEqual(prob_capturar(salidas, 1), esperado, zona)

    def test_red_distribucion_completa(self):
        e = estado_a_medida(0, PUERTO, PUERTO)
        salidas = reglas.resultados(e, ("bahia", "red"))
        self.assertEqual(prob_capturar(salidas, 0), Fraction(1, 2))
        self.assertEqual(prob_capturar(salidas, 1), Fraction(1, 4))
        self.assertEqual(prob_capturar(salidas, 2), Fraction(1, 4))

        e = estado_a_medida(0, "bahia", "bahia")
        salidas = reglas.resultados(e, ("bahia", "red"))
        self.assertEqual(prob_capturar(salidas, 0), Fraction(3, 4))
        self.assertEqual(prob_capturar(salidas, 1), Fraction(1, 4))
        self.assertEqual(prob_capturar(salidas, 2), 0)


if __name__ == "__main__":
    unittest.main()