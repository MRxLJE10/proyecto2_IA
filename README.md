# proyecto2_IA
Dos lanchas salen del mismo puerto del Pacífico a competir por la pesca del día. Una la maneja una persona y la otra un PNJ (personaje no jugador), que decide con minimax con decisiones aleatorias. Gana quien consiga más puntos.

Solo usa Python 3 (biblioteca estándar).

## Cómo ejecutar

| Comando | Qué hace |
|---|---|
| `python main.py` | Partida persona contra PNJ minimax. Al inicio se escoge el juego base, la variante A (carnada) o la B (mal tiempo) y la semilla de los dados. |
| `python jugar_aleatorio.py [semilla]` | Partida contra un PNJ que elige al azar (juego base). |
| `python experimentos.py` | Experimentos 1 a 4 en el juego base y en las variantes A y B (unos 2 o 3 minutos). |
| `python experimentos.py base` | Solo un juego (`base`, `A` o `B`). |
| `python experimentos.py > resultados.txt` | Guarda las tablas en un archivo. |
| `python comprobar_arbol.py` | Reproduce los valores del árbol de los dos últimos turnos de la partida de la semilla 52. |
| `python -m unittest tests/test_reglas.py tests/test_variantes_minimax.py` | Corre las pruebas. |

## Organización del código

La lógica del juego, la IA y la interfaz están separadas:

| Parte | Archivos |
|---|---|
| Lógica del juego | `juego/estado.py`, `juego/reglas.py`, `juego/variantes.py` |
| IA | `ia/minimax.py`, `ia/politicas.py` |
| Interfaz y experimentos | `main.py`, `jugar_aleatorio.py`, `experimentos.py`, `comprobar_arbol.py` |
| Dados con semilla | `azar.py` |

## Contrato entre las reglas y la IA

`reglas.resultados(estado, accion)` devuelve una lista de pares `(probabilidad, nuevo_estado)`.
Las probabilidades son `Fraction` exactas y suman 1. El minimax solo usa esta función,
`acciones_legales`, `jugador_actual`, `es_final` y `utilidad`, por eso el mismo minimax sirve
para el juego base y para las dos variantes: solo cambian las reglas.

## Variantes

El juego se escoge con `variantes.elegir_variante("base" | "A" | "B")`.

- **A, carnada**: `preparar_estado` le da 1 carnada a cada lancha. `agregar_acciones` añade la
  acción `(zona, "carnada")` al lado de cada `(zona, "anzuelo")`. En `reglas._pesca_anzuelo`
  la carnada baja en 1 el número necesario del d6 y se gasta.
- **B, mal tiempo**: `aplicar_variante` toma los resultados de pescar en el Arrecife o en Mar
  abierto y les agrega el d4 del tiempo: con 1 la lancha pierde 1 punto (mínimo 0) y vuelve al
  puerto; con 2, 3 o 4 no pasa nada.

## Minimax

- `valor(estado)`: nodo MAX si juega el PNJ, MIN si juega la persona. Al final de la partida
  devuelve +1, 0 o −1 desde el punto de vista del PNJ.
- `valor_azar(estado, accion)`: nodo AZAR, suma de probabilidad × valor de cada resultado.
- Busca siempre hasta el final de la partida: no hay límite de profundidad ni función de evaluación.
- Los resultados del dado que dejan el mismo estado se juntan sumando sus probabilidades (`juntar`).
- Los valores ya calculados se guardan en un diccionario (`memoria`), así un estado que aparece
  por dos caminos se calcula una sola vez. El resultado es el mismo, solo es más rápido.
  En `main.py` la memoria se borra antes de cada jugada del PNJ, así los nodos y el tiempo que se
  muestran son los de una búsqueda completa desde el estado actual.
- **Desempate**: si dos acciones tienen el mismo valor, se elige la primera en el orden de
  `acciones_legales` (primero quedarse en la zona y luego las vecinas; anzuelo, luego carnada y luego red).

## Políticas para los experimentos

- `politica_minimax`: el PNJ elige el mayor valor; la persona simulada, el menor.
- `politica_voraz`: la acción con más puntos esperados en ese turno.
- `politica_azar`: una acción legal al azar.