import copy
from fractions import Fraction

from juego.estado import PUERTO

# Juego que se está jugando: "base", "A" (carnada) o "B" (mal tiempo).
VARIANTE = "base"

# Zonas donde puede haber tormenta en la variante B.
ZONAS_CON_TORMENTA = ["arrecife", "mar_abierto"]


def elegir_variante(nombre):
    """Cambia el juego que se va a jugar: "base", "A" o "B"."""
    global VARIANTE
    VARIANTE = nombre


def preparar_estado(estado):
    """Agrega al estado inicial lo que pide la variante: en la A, cada lancha empieza con 1 carnada."""
    for barco in estado["barcos"].values():
        barco["carnada"] = VARIANTE == "A"
    return estado


def agregar_acciones(estado, jugador, acciones):
    """En la variante A, al lado de cada acción con anzuelo agrega la misma acción con carnada."""
    if VARIANTE != "A":
        return acciones
    if not estado["barcos"][jugador].get("carnada", False):
        return acciones  # ya la gastó
    nuevas = []
    for destino, metodo in acciones:
        nuevas.append((destino, metodo))
        if metodo == "anzuelo":
            nuevas.append((destino, "carnada"))
    return nuevas


def aplicar_variante(salidas, estado, accion, jugador):
    """En la variante B agrega el d4 del mal tiempo después de pescar en el Arrecife o en Mar abierto."""
    if VARIANTE != "B":
        return salidas
    destino, metodo = accion
    if metodo is None:
        return salidas  # moverse sin pescar no provoca tormenta
    if destino not in ZONAS_CON_TORMENTA:
        return salidas

    nuevas = []
    for prob, nuevo in salidas:  # cada resultado de la pesca (ya con los puntos sumados)
        for dado in range(1, 5):  # d4 del tiempo, cada cara con probabilidad 1/4
            despues = copy.deepcopy(nuevo)
            despues["ultimo"]["tiempo"] = dado
            despues["ultimo"]["tormenta"] = dado == 1
            if dado == 1:  # tormenta
                barco = despues["barcos"][jugador]
                barco["puntos"] = max(barco["puntos"] - 1, 0)  # pierde 1 punto, nunca baja de 0
                barco["pos"] = PUERTO  # es arrastrada al puerto
            nuevas.append((prob * Fraction(1, 4), despues))
    return nuevas
