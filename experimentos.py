"""Experimentos 1 a 4 del proyecto.

Uso:
  python experimentos.py              corre todo en el juego base y en las variantes A y B
  python experimentos.py base A       corre solo los juegos que se escriban
Para guardar las tablas: python experimentos.py > resultados.txt
"""
import sys

from juego.estado import estado_inicial, PERSONA, PNJ, PUERTO
from juego import reglas, variantes
from ia import minimax
from ia.politicas import politica_azar, politica_voraz, politica_minimax
from azar import crear_generador, elegir_resultado

NOMBRES_JUEGO = {"base": "Juego base", "A": "Variante A (carnada)", "B": "Variante B (mal tiempo)"}
ZONAS_MAPA = ["manglar", "bahia", "arrecife", "mar_abierto"]


def texto_accion(accion):
    """Texto corto de una acción, por ejemplo 'bahia + red'."""
    destino, metodo = accion
    if metodo is None:
        return f"{destino} (sin pescar)"
    return f"{destino} + {metodo}"


def jugar_partida(politica_persona, politica_pnj, rng, jugadas_pnj=None):
    """Juega una partida completa y devuelve la utilidad (+1 gana PNJ, 0 empate, -1 gana persona).

    Si se pasa la lista jugadas_pnj, ahí se guarda (turno, acción) de cada jugada del PNJ.
    """
    estado = variantes.preparar_estado(estado_inicial())
    while not reglas.es_final(estado):
        if reglas.jugador_actual(estado) == PERSONA:
            accion = politica_persona(estado, rng)
        else:
            accion = politica_pnj(estado, rng)
            if jugadas_pnj is not None:
                jugadas_pnj.append((estado["turno"], accion))
        estado = elegir_resultado(reglas.resultados(estado, accion), rng)
    return reglas.utilidad(estado)


def experimento_1():
    """Valor del estado inicial y valor de cada primera acción de la persona."""
    estado = variantes.preparar_estado(estado_inicial())
    minimax.olvidar()
    mejor, valores, nodos, tiempo = minimax.decidir(estado)
    valor_inicial = None
    print("Primera acción de la persona        valor (desde el PNJ)")
    for accion, v in valores:
        print(f"  {texto_accion(accion):30} {str(v):>12}  ({float(v):+.4f})")
        if valor_inicial is None or v < valor_inicial:
            valor_inicial = v
    print(f"Valor del estado inicial: {valor_inicial} ({float(valor_inicial):+.4f})")
    print(f"Mejor primera jugada de la persona: {texto_accion(mejor)}")
    if valor_inicial < 0:
        print("Ventaja: la persona (el valor es negativo para el PNJ)")
    elif valor_inicial > 0:
        print("Ventaja: el PNJ (el valor es positivo)")
    else:
        print("Nadie tiene ventaja (valor 0)")
    print(f"Nodos recorridos: {nodos}   Tiempo: {tiempo:.2f} s")
    return valor_inicial, mejor


def experimento_2(valor_inicial, partidas=10000, semilla=2):
    """Minimax contra minimax: el promedio de los resultados debe acercarse al valor inicial."""
    rng = crear_generador(semilla)
    suma = 0
    conteo = {1: 0, 0: 0, -1: 0}
    for _ in range(partidas):
        u = jugar_partida(politica_minimax, politica_minimax, rng)
        suma += u
        conteo[u] += 1
    promedio = suma / partidas
    print(f"Partidas: {partidas}   Semilla: {semilla}")
    print(f"Gana PNJ: {conteo[1]}   Empates: {conteo[0]}   Gana persona: {conteo[-1]}")
    print(f"Promedio de resultados: {promedio:+.4f}")
    print(f"Valor del estado inicial: {float(valor_inicial):+.4f}")
    print(f"Diferencia: {abs(promedio - float(valor_inicial)):.4f}")


def experimento_3(partidas=1000, semilla=3):
    """Tres PNJ (minimax, voraz, azar) contra persona al azar y persona voraz."""
    pnjs = [("minimax", politica_minimax), ("voraz", politica_voraz), ("azar", politica_azar)]
    personas = [("azar", politica_azar), ("voraz", politica_voraz)]
    print(f"{partidas} partidas por combinación. Resultados desde el PNJ.")
    print(f"{'PNJ':10}{'Persona':10}{'Victorias':>10}{'Empates':>10}{'Derrotas':>10}{'Promedio':>10}")
    for nombre_pnj, politica_pnj in pnjs:
        for nombre_persona, politica_persona in personas:
            rng = crear_generador(semilla)  # misma semilla para comparar en igualdad
            conteo = {1: 0, 0: 0, -1: 0}
            for _ in range(partidas):
                u = jugar_partida(politica_persona, politica_pnj, rng)
                conteo[u] += 1
            promedio = (conteo[1] - conteo[-1]) / partidas
            print(f"{nombre_pnj:10}{nombre_persona:10}{conteo[1]:>10}{conteo[0]:>10}{conteo[-1]:>10}{promedio:>+10.3f}")


def experimento_4(partidas=1000, semilla=4):
    """Cómo juega el PNJ minimax: zonas que visita, y en la variante A dónde y cuándo usa la carnada."""
    personas = [("minimax", politica_minimax), ("azar", politica_azar)]
    for nombre_persona, politica_persona in personas:
        rng = crear_generador(semilla)
        jugadas = []
        for _ in range(partidas):
            jugar_partida(politica_persona, politica_minimax, rng, jugadas)

        # Cuántas veces el PNJ termina su jugada en cada zona (puerto aparte).
        visitas = {z: 0 for z in ZONAS_MAPA}
        en_puerto = 0
        for _, (destino, _) in jugadas:
            if destino == PUERTO:
                en_puerto += 1
            else:
                visitas[destino] += 1

        print(f"Contra persona {nombre_persona}, {partidas} partidas ({len(jugadas)} jugadas del PNJ):")
        print("  Visitas del PNJ por zona: " + ", ".join(f"{z}={visitas[z]}" for z in ZONAS_MAPA))
        print(f"  Se queda en el puerto (sin pescar): {en_puerto}")
        peligrosas = visitas["arrecife"] + visitas["mar_abierto"]
        print(f"  Arrecife + Mar abierto: {peligrosas} ({100 * peligrosas / len(jugadas):.1f}% de sus jugadas)")

        if variantes.VARIANTE == "A":
            # Carnada: en qué zona y en qué jugada del PNJ (1, 2 o 3) la usa.
            usos = 0
            por_zona = {}
            por_jugada = {1: 0, 2: 0, 3: 0}
            for turno, (destino, metodo) in jugadas:
                if metodo == "carnada":
                    usos += 1
                    por_zona[destino] = por_zona.get(destino, 0) + 1
                    por_jugada[turno // 2 + 1] += 1
            print(f"  Jugadas del PNJ con carnada: {usos} de {len(jugadas)}")
            print("  Por zona: " + ", ".join(f"{z}={n}" for z, n in por_zona.items()))
            print("  Por jugada del PNJ: " + ", ".join(f"jugada {j}={n}" for j, n in por_jugada.items()))


def correr_juego(juego):
    """Corre los experimentos 1 a 4 en un juego."""
    variantes.elegir_variante(juego)
    minimax.olvidar()
    print("=" * 70)
    print(NOMBRES_JUEGO[juego])
    print("=" * 70)
    print("\n--- Experimento 1: valor inicial y primeras acciones ---")
    valor_inicial, mejor = experimento_1()
    print("\n--- Experimento 2: minimax contra minimax ---")
    experimento_2(valor_inicial)
    print("\n--- Experimento 3: PNJ contra personas simuladas ---")
    experimento_3()
    print("\n--- Experimento 4: forma de jugar del PNJ minimax ---")
    experimento_4()
    print()
    return valor_inicial, mejor


def main():
    """Corre los juegos pedidos y al final muestra la comparación del experimento 4."""
    juegos = sys.argv[1:] if len(sys.argv) > 1 else ["base", "A", "B"]
    resumen = []
    for juego in juegos:
        valor_inicial, mejor = correr_juego(juego)
        resumen.append((juego, valor_inicial, mejor))

    print("=" * 70)
    print("Comparación (experimento 4): valor inicial y mejor primera jugada")
    print("=" * 70)
    for juego, valor_inicial, mejor in resumen:
        print(f"  {NOMBRES_JUEGO[juego]:25} valor = {float(valor_inicial):+.4f}   mejor primera jugada: {texto_accion(mejor)}")


if __name__ == "__main__":
    main()