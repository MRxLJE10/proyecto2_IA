"""Partida en consola: la persona contra un PNJ que elige al azar.

Uso: python jugar_aleatorio.py [semilla]
"""
import sys

from juego.estado import estado_inicial, mostrar_estado, PERSONA, PNJ
from juego import reglas
from azar import crear_generador, elegir_resultado


def describir(accion):
    destino, metodo = accion
    if metodo is None:
        return f"ir a {destino} (sin pescar)"
    return f"ir a {destino} y usar {metodo}"


def elegir_persona(acciones):
    print("Tus acciones:")
    for i, accion in enumerate(acciones, start=1):
        print(f"  {i}. {describir(accion)}")
    while True:
        texto = input("Elige un número: ")
        if texto.isdigit() and 1 <= int(texto) <= len(acciones):
            return acciones[int(texto) - 1]
        print("Número no válido.")


def main(semilla=None):
    rng = crear_generador(semilla)
    estado = estado_inicial()

    while not reglas.es_final(estado):
        mostrar_estado(estado)
        jugador = reglas.jugador_actual(estado)
        acciones = reglas.acciones_legales(estado, jugador)

        if jugador == PERSONA:
            accion = elegir_persona(acciones)
        else:
            accion = rng.choice(acciones)
            print(f"PNJ elige: {describir(accion)}")

        estado = elegir_resultado(reglas.resultados(estado, accion), rng)
        print(f"Lance de {jugador}: {estado['ultimo']}")

    mostrar_estado(estado)
    p = estado["barcos"][PERSONA]["puntos"]
    q = estado["barcos"][PNJ]["puntos"]
    print(f"\nMarcador final: persona {p} - PNJ {q}")
    resultado = {1: "Gana el PNJ", -1: "Gana la persona", 0: "Empate"}
    print(resultado[reglas.utilidad(estado)])


if __name__ == "__main__":
    semilla = int(sys.argv[1]) if len(sys.argv) > 1 else None
    main(semilla)