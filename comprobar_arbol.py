from fractions import Fraction

from juego.estado import estado_inicial, PERSONA, PNJ
from juego import variantes
from ia import minimax

variantes.elegir_variante("base")


def estado_turno(turno, pos_persona, pts_persona, pos_pnj, pts_pnj, peces, red_persona, red_pnj):
    e = estado_inicial()
    e["turno"] = turno
    e["barcos"][PERSONA].update(pos=pos_persona, puntos=pts_persona, red_usada=red_persona)
    e["barcos"][PNJ].update(pos=pos_pnj, puntos=pts_pnj, red_usada=red_pnj)
    e["peces"].update(peces)
    return e


peces_turno5 = {"manglar": 1, "bahia": 3, "arrecife": 4, "mar_abierto": 1}

# Turno 5 (índice 4): decide la persona.
e5 = estado_turno(4, "manglar", 2, "manglar", 0, peces_turno5, False, True)
minimax.olvidar()
accion, valores, nodos, tiempo = minimax.decidir(e5)
print("TURNO 5 (persona)")
for a, v in valores:
    print(f"  {a}: {v} ({float(v):+.4f})")
print(f"  elegida: {accion}   nodos: {nodos}   tiempo: {tiempo:.3f} s")
print()

# Turno 6 (índice 5): decide el PNJ, después de Arrecife + red con cada resultado del d4.
casos = {
    "d4 = 1 o 2 (0 peces)": (2, {"manglar": 1, "bahia": 3, "arrecife": 4, "mar_abierto": 1}),
    "d4 = 3 (1 pez)":       (5, {"manglar": 1, "bahia": 3, "arrecife": 3, "mar_abierto": 1}),
    "d4 = 4 (2 peces)":     (8, {"manglar": 1, "bahia": 3, "arrecife": 2, "mar_abierto": 1}),
}
for nombre, (pts_persona, peces) in casos.items():
    e6 = estado_turno(5, "arrecife", pts_persona, "manglar", 0, peces, True, True)
    minimax.olvidar()
    accion, valores, nodos, tiempo = minimax.decidir(e6)
    print(f"TURNO 6 (PNJ), {nombre}")
    for a, v in valores:
        print(f"  {a}: {v} ({float(v):+.4f})")
    print(f"  elegida: {accion}")
    print()

# Valor del turno 5 para Arrecife + red, a partir de los valores de turno 6.
v_red = (Fraction(1, 2) * Fraction(-1, 3)) + Fraction(1, 4) * (-1) + Fraction(1, 4) * (-1)
print("Arrecife + red a mano:", v_red)