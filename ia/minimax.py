import time
from fractions import Fraction

from juego import reglas, variantes
from juego.estado import PNJ

# Valores ya calculados: clave del estado -> valor. Así no se calcula dos veces el mismo estado.
memoria = {}

# Cuántos nodos (MAX, MIN y AZAR) se visitaron en la última búsqueda.
nodos = 0


def clave(estado):
    """Convierte el estado en una tupla para usarlo en un diccionario (no incluye el último lance)."""
    partes = [variantes.VARIANTE, estado["turno"]]
    for zona in sorted(estado["peces"]):
        partes.append(estado["peces"][zona])
    for jugador in sorted(estado["barcos"]):
        barco = estado["barcos"][jugador]
        partes.append(barco["pos"])
        partes.append(barco["puntos"])
        partes.append(barco["red_usada"])
        partes.append(barco.get("carnada", False))
    return tuple(partes)


def juntar(salidas):
    """Junta los resultados del dado que dejan el mismo estado, sumando sus probabilidades."""
    grupos = {}
    for prob, nuevo in salidas:
        k = clave(nuevo)
        if k in grupos:
            prob_anterior, estado_guardado = grupos[k]
            grupos[k] = (prob_anterior + prob, estado_guardado)
        else:
            grupos[k] = (prob, nuevo)
    return list(grupos.values())


def es_mejor(jugador, valor_nuevo, valor_actual):
    """Dice si valor_nuevo es mejor para el jugador: el PNJ busca el mayor y la persona el menor."""
    if jugador == PNJ:
        return valor_nuevo > valor_actual
    return valor_nuevo < valor_actual


def valor(estado):
    """Nodo MAX (turno del PNJ) o MIN (turno de la persona). Al final devuelve la utilidad (+1, 0 o -1)."""
    global nodos
    nodos += 1

    if reglas.es_final(estado):
        return Fraction(reglas.utilidad(estado))

    k = clave(estado)
    if k in memoria:
        return memoria[k]

    jugador = reglas.jugador_actual(estado)
    mejor = None
    for accion in reglas.acciones_legales(estado, jugador):
        v = valor_azar(estado, accion)
        if mejor is None or es_mejor(jugador, v, mejor):
            mejor = v

    memoria[k] = mejor
    return mejor


def valor_azar(estado, accion):
    """Nodo AZAR: suma de (probabilidad del resultado) * (valor del estado que queda)."""
    global nodos
    nodos += 1

    total = Fraction(0)
    for prob, nuevo in juntar(reglas.resultados(estado, accion)):
        total += prob * valor(nuevo)
    return total


def decidir(estado):
    """Calcula el valor de cada acción del jugador actual y elige la mejor.

    Devuelve: la acción elegida, la lista (acción, valor), los nodos recorridos y el tiempo en segundos.
    Desempate: si dos acciones tienen el mismo valor, se queda la primera de acciones_legales
    (primero quedarse en la zona, luego las vecinas; y anzuelo antes que carnada y que red).
    """
    global nodos
    nodos = 0
    inicio = time.time()

    jugador = reglas.jugador_actual(estado)
    valores = []
    mejor_accion = None
    mejor_valor = None
    for accion in reglas.acciones_legales(estado, jugador):
        v = valor_azar(estado, accion)
        valores.append((accion, v))
        if mejor_valor is None or es_mejor(jugador, v, mejor_valor):
            mejor_accion = accion
            mejor_valor = v

    tiempo = time.time() - inicio
    return mejor_accion, valores, nodos, tiempo


def olvidar():
    """Borra los valores guardados, para que la próxima búsqueda empiece de cero."""
    memoria.clear()
