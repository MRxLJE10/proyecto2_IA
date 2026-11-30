PUERTO = "puerto"
PERSONA = "persona"
PNJ = "pnj"
TURNOS_TOTALES = 6

# Zonas con peces: puntos por pez, peces al inicio y número mínimo del d6 con anzuelo.
ZONAS = {
    "manglar": {"puntos": 1, "peces": 3, "anzuelo": 2},
    "bahia": {"puntos": 2, "peces": 3, "anzuelo": 3},
    "arrecife": {"puntos": 3, "peces": 4, "anzuelo": 4},
    "mar_abierto": {"puntos": 4, "peces": 1, "anzuelo": 6},
}

# A qué zonas se puede navegar desde cada una.
VECINOS = {
    PUERTO: ["manglar", "bahia"],
    "manglar": [PUERTO, "arrecife"],
    "bahia": [PUERTO, "arrecife"],
    "arrecife": ["manglar", "bahia", "mar_abierto"],
    "mar_abierto": ["arrecife"],
}


def estado_inicial():
    return {
        "turno": 0,
        "peces": {zona: datos["peces"] for zona, datos in ZONAS.items()},
        "barcos": {
            PERSONA: {"pos": PUERTO, "puntos": 0, "red_usada": False},
            PNJ: {"pos": PUERTO, "puntos": 0, "red_usada": False},
        },
    }


def mostrar_estado(estado):
    print(f"\nTurnos jugados: {estado['turno']} de {TURNOS_TOTALES}")
    print("Peces:", ", ".join(f"{zona}={n}" for zona, n in estado["peces"].items()))
    for jugador, barco in estado["barcos"].items():
        red = "usada" if barco["red_usada"] else "disponible"
        print(f"  {jugador:8} en {barco['pos']:12} puntos={barco['puntos']}  red={red}")