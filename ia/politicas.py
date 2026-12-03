from fractions import Fraction

from juego import reglas
from ia import minimax

# Todas las políticas reciben (estado, rng) y devuelven una acción legal del jugador que tiene el turno.
# Sirven igual para el PNJ y para la persona simulada.


def politica_azar(estado, rng):
    """Elige una acción legal al azar."""
    jugador = reglas.jugador_actual(estado)
    acciones = reglas.acciones_legales(estado, jugador)
    return rng.choice(acciones)


def puntos_esperados(estado, accion):
    """Puntos que gana en promedio el jugador que tiene el turno si hace esa acción (solo este turno)."""
    jugador = reglas.jugador_actual(estado)
    antes = estado["barcos"][jugador]["puntos"]
    total = Fraction(0)
    for prob, nuevo in reglas.resultados(estado, accion):
        despues = nuevo["barcos"][jugador]["puntos"]
        total += prob * (despues - antes)
    return total


def politica_voraz(estado, rng):
    """Elige la acción con más puntos esperados en este turno. Si empatan, la primera."""
    jugador = reglas.jugador_actual(estado)
    mejor_accion = None
    mejor_puntos = None
    for accion in reglas.acciones_legales(estado, jugador):
        puntos = puntos_esperados(estado, accion)
        if mejor_puntos is None or puntos > mejor_puntos:
            mejor_accion = accion
            mejor_puntos = puntos
    return mejor_accion


def politica_minimax(estado, rng):
    """Elige con minimax: el PNJ toma la acción de mayor valor y la persona la de menor valor."""
    accion, valores, nodos, tiempo = minimax.decidir(estado)
    return accion
