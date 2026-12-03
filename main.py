"""Partida en consola: la persona contra el PNJ que decide con minimax.

Uso: python main.py
Al empezar se escoge el juego (base, variante A o variante B) y la semilla de los dados.
"""
from juego.estado import estado_inicial, mostrar_estado, PERSONA, PNJ
from juego import reglas, variantes
from ia import minimax
from azar import crear_generador, elegir_resultado

NOMBRES_METODO = {"anzuelo": "anzuelo", "red": "red", "carnada": "anzuelo con carnada"}


def describir(accion):
    """Texto de una acción, por ejemplo 'ir a bahia y pescar con red'."""
    destino, metodo = accion
    if metodo is None:
        return f"ir a {destino} (sin pescar)"
    return f"ir a {destino} y pescar con {NOMBRES_METODO[metodo]}"


def describir_lance(estado):
    """Texto con el resultado del dado del turno que se acaba de jugar."""
    ultimo = estado["ultimo"]
    if ultimo["dado"] is None:
        texto = "no hubo pesca"
    else:
        texto = f"{ultimo['dado']}, capturó {ultimo['capturados']} pez(es)"
    if "tiempo" in ultimo:  # variante B
        texto += f". d4 del tiempo = {ultimo['tiempo']}"
        if ultimo["tormenta"]:
            texto += ": ¡TORMENTA! pierde 1 punto y vuelve al puerto"
        else:
            texto += ": no hay tormenta"
    return texto


def mostrar_carnadas(estado):
    """En la variante A muestra si cada lancha todavía tiene su carnada."""
    if variantes.VARIANTE != "A":
        return
    for jugador, barco in estado["barcos"].items():
        texto = "disponible" if barco["carnada"] else "usada"
        print(f"  {jugador:8} carnada={texto}")


def pedir_opcion(pregunta, opciones):
    """Muestra opciones numeradas y devuelve la que escoja el usuario."""
    print(pregunta)
    for i, opcion in enumerate(opciones, start=1):
        print(f"  {i}. {opcion}")
    while True:
        texto = input("Elige un número: ")
        if texto.isdigit() and 1 <= int(texto) <= len(opciones):
            return int(texto) - 1
        print("Número no válido.")


def elegir_juego():
    """Menú inicial: escoge el juego y la semilla de los dados."""
    juegos = ["base", "A", "B"]
    nombres = ["Juego base", "Variante A: carnada", "Variante B: mal tiempo"]
    indice = pedir_opcion("¿Qué juego quieres jugar?", nombres)
    variantes.elegir_variante(juegos[indice])

    texto = input("Semilla para los dados (Enter = al azar): ")
    if texto.strip().lstrip("-").isdigit():
        return int(texto)
    return None


def turno_persona(estado):
    """La persona escoge su acción en el menú."""
    acciones = reglas.acciones_legales(estado, PERSONA)
    textos = [describir(a) for a in acciones]
    indice = pedir_opcion("Tus acciones:", textos)
    return acciones[indice]


def turno_pnj(estado):
    """El PNJ busca con minimax hasta el final y muestra el valor de cada acción, los nodos y el tiempo."""
    minimax.olvidar()  # cada búsqueda empieza de cero, para contar bien los nodos
    accion, valores, nodos, tiempo = minimax.decidir(estado)
    print("PNJ piensa (valor desde el PNJ: +1 gana, 0 empate, -1 pierde):")
    for a, v in valores:
        print(f"  {describir(a):40} valor = {str(v):>12}  ({float(v):+.4f})")
    print(f"Nodos recorridos: {nodos}   Tiempo: {tiempo:.3f} s")
    print(f"PNJ elige: {describir(accion)}")
    return accion


def main():
    """Ciclo de la partida: 6 turnos alternados, empieza la persona."""
    semilla = elegir_juego()
    rng = crear_generador(semilla)
    estado = variantes.preparar_estado(estado_inicial())
    print(f"\nJuego: {variantes.VARIANTE}   Semilla: {semilla}")

    while not reglas.es_final(estado):
        mostrar_estado(estado)
        mostrar_carnadas(estado)
        jugador = reglas.jugador_actual(estado)

        if jugador == PERSONA:
            accion = turno_persona(estado)
        else:
            accion = turno_pnj(estado)

        estado = elegir_resultado(reglas.resultados(estado, accion), rng)
        print(f"Lance de {jugador}: {describir_lance(estado)}")

    mostrar_estado(estado)
    p = estado["barcos"][PERSONA]["puntos"]
    q = estado["barcos"][PNJ]["puntos"]
    print(f"\nMarcador final: persona {p} - PNJ {q}")
    resultado = {1: "Gana el PNJ", -1: "Gana la persona", 0: "Empate"}
    print(resultado[reglas.utilidad(estado)])


if __name__ == "__main__":
    main()
