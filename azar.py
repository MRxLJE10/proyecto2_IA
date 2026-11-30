import random


def crear_generador(semilla=None):
    return random.Random(semilla)


def elegir_resultado(salidas, rng):
    u = rng.random()
    acumulado = 0.0
    for prob, valor in salidas:
        acumulado += float(prob)
        if u < acumulado:
            return valor
    return salidas[-1][1]