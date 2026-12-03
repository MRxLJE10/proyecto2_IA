import copy
from fractions import Fraction

from juego.estado import VECINOS, ZONAS, PUERTO, PERSONA, PNJ, TURNOS_TOTALES
from juego import variantes


def jugador_actual(estado):
    return PERSONA if estado["turno"] % 2 == 0 else PNJ


def rival(jugador):
    return PNJ if jugador == PERSONA else PERSONA


def rival_en_zona(estado, jugador, zona):
    return estado["barcos"][rival(jugador)]["pos"] == zona


def es_final(estado):
    return estado["turno"] >= TURNOS_TOTALES


def utilidad(estado):
    pnj = estado["barcos"][PNJ]["puntos"]
    persona = estado["barcos"][PERSONA]["puntos"]
    if pnj > persona:
        return 1
    if pnj < persona:
        return -1
    return 0


def acciones_legales(estado, jugador):
    barco = estado["barcos"][jugador]
    acciones = []
    for destino in [barco["pos"]] + VECINOS[barco["pos"]]:
        # Sin pescar: en el puerto o si la zona ya no tiene peces.
        if destino == PUERTO or estado["peces"][destino] == 0:
            acciones.append((destino, None))
        else:
            acciones.append((destino, "anzuelo"))
            if not barco["red_usada"]:
                acciones.append((destino, "red"))
    return variantes.agregar_acciones(estado, jugador, acciones)  # variante A: agrega la carnada


def resultados(estado, accion):
    jugador = jugador_actual(estado)
    destino, metodo = accion
    base = copy.deepcopy(estado)
    base["barcos"][jugador]["pos"] = destino

    if metodo is None:
        base["ultimo"] = {"dado": None, "capturados": 0}
        salidas = [(Fraction(1), base)]
    elif metodo == "anzuelo" or metodo == "carnada":  # variante A: la carnada es un anzuelo con ventaja
        salidas = _pesca_anzuelo(base, jugador, destino, metodo == "carnada")
    else:
        salidas = _pesca_red(base, jugador, destino)

    for _, nuevo in salidas:
        nuevo["turno"] += 1

    return variantes.aplicar_variante(salidas, estado, accion, jugador)


def _pesca_anzuelo(e, jugador, zona, con_carnada=False):
    """d6: captura 1 pez si el resultado alcanza el número de la zona."""
    umbral = ZONAS[zona]["anzuelo"]
    if rival_en_zona(e, jugador, zona):
        umbral += 1  # estorbo. En mar abierto queda en 7: imposible.
    if con_carnada:  # variante A: se necesita 1 menos y la carnada se gasta
        umbral -= 1
        e["barcos"][jugador]["carnada"] = False
    salidas = []
    for dado in range(1, 7):
        capturados = 1 if dado >= umbral else 0
        nuevo = _capturar(e, jugador, zona, capturados, f"d6={dado}")
        salidas.append((Fraction(1, 6), nuevo))
    return salidas


def _pesca_red(e, jugador, zona):
    """d4: captura d4 - 2 peces (mínimo 0). Con estorbo, 1 pez menos. La red se gasta."""
    e["barcos"][jugador]["red_usada"] = True
    salidas = []
    for dado in range(1, 5):
        capturados = max(dado - 2, 0)
        if rival_en_zona(e, jugador, zona):
            capturados = max(capturados - 1, 0)
        nuevo = _capturar(e, jugador, zona, capturados, f"d4={dado}")
        salidas.append((Fraction(1, 4), nuevo))
    return salidas


def _capturar(e, jugador, zona, pedidos, texto_dado):
    nuevo = copy.deepcopy(e)
    capturados = min(pedidos, nuevo["peces"][zona])
    nuevo["peces"][zona] -= capturados
    nuevo["barcos"][jugador]["puntos"] += capturados * ZONAS[zona]["puntos"]
    nuevo["ultimo"] = {"dado": texto_dado, "capturados": capturados}
    return nuevo