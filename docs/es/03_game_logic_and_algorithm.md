# 03 — Lógica del juego y algoritmo de Nim

Idioma: [English](../en/03_game_logic_and_algorithm.md) · **Español** · [Índice](README.md)

Todas las referencias de línea apuntan a `app/scripts/main.gd` en su estado del 2026-12-17.

## 1. Representación del tablero

### 1.1 Filas, capacidades e ids de las vasijas

`vasesMaxByRow = [8, 9, 8, 9]` (línea 24) y cuatro arrays de posiciones (líneas 12–21) definen el tablero. `_addVases()` crea las vasijas fila a fila y las nombra con un id entero correlativo: [Código]

| Índice de fila en el código `i` | Capacidad | Ids de vasija | Altura y | Distancia a la cámara | Número de fila en los documentos del proyecto (desde la cámara) |
|---|---|---|---|---|---|
| 0 | 8 | 1–8 | 3,85 | la más lejana (junto al templo) | 4.ª |
| 1 | 9 | 9–17 | 2,87 | | 3.ª |
| 2 | 8 | 18–25 | 1,88 | | 2.ª |
| 3 | 9 | 26–34 | 0,85 | la más cercana | 1.ª |

Dentro de una fila, los ids crecen de +Z a −Z, es decir, de izquierda a derecha de la pantalla. Cada vasija recibe una rotación aleatoria alrededor de Y al crearse (línea 85); el fuego se mantiene vertical (documento 04 §4). [Código]

**Sentido de conteo (decisión del propietario, 2026-12-08):** los documentos del proyecto cuentan las filas **desde la cámara**. Así, las capacidades 9, 8, 9, 8 y los conteos por defecto 7, 6, 3, 2 de `CLAUDE.md` coinciden con el código leído desde el índice 3 hasta el 0. [Código]

La vasija extra no jugable que contenía `main.tscn` el 2026-12-05 la eliminó el propietario (B2). [Código]

### 1.2 Estructuras de datos

| Variable | Tipo | Contenido | Etiqueta |
|---|---|---|---|
| Hijos de `$symbols` | 34 nodos de vasija | Nombre del nodo = id; metadatos `row` (0–3) y `selected` (bool). | [Código] |
| `vase.is_lit()` (por vasija) | bool | **Estado activo** de la vasija: `true` = sigue en juego. Se usa para aceptar toques y para detectar el fin de la partida. Se guarda en `vase.gd` (`fire_enabled`) desde la Tarea 6; el dibujo del fuego queda dentro de la vasija. | [Código] |
| `symbolsForRows` | `Array[int]` (4) | Número de vasijas activas por fila: los tamaños de los montones de Nim $x_0, x_1, x_2, x_3$. Los usa el solver. | [Código] |
| `symbolsInEachRow` | `Array[Array[int]]` (4) | Ids de las vasijas activas de cada fila, **en un orden significativo** (el solver quita desde el principio). | [Código] |
| `symbolsToDelete` | `Array[NodePath]` | Vasijas elegidas por el solver en el turno actual. | [Código] |
| `symbolsOrdered` | `Array[int]` | Lista temporal que usa el generador aleatorio. | [Código] |

El estado activo se guarda **tres veces** (`is_lit()`, `symbolsForRows`, `symbolsInEachRow`); el código las mantiene sincronizadas a mano (B11). [Código]

### 1.3 Modelo matemático

Una posición es el vector $\mathbf{x} = (x_0, x_1, x_2, x_3)$ con $0 \le x_i \le c_i$, $\mathbf{c} = (8, 9, 8, 9)$. Hay $9 \cdot 10 \cdot 9 \cdot 10 = 8{.}100$ posiciones. Una jugada elige una fila $i$ y un entero $1 \le k \le x_i$ y sustituye $x_i$ por $x_i - k$. El jugador que deja el tablero en $\mathbf{0}$ gana (juego normal). Qué vasijas concretas se apagan no importa matemáticamente; solo importan los conteos.

## 2. Reglas de selección y acciones del jugador

`_symbolSelected(symbol)` (líneas 94–109): [Código]

1. Si la vasija tocada **no** está activa (`is_lit() == false`), no ocurre nada. Las vasijas inactivas no se pueden seleccionar.
2. Si lo está, se invierte su indicador `selected` y su contorno verde sigue al indicador (`set_outline_enabled(new_selected)`).
3. Toda vasija seleccionada de **otra** fila se deselecciona (indicador apagado, contorno quitado).
4. `deleteButton.disabled` pasa a `true` si no queda ninguna vasija seleccionada, y a `false` en caso contrario.

Como cada vasija tiene su propio material (local a la escena), solo las vasijas seleccionadas muestran el contorno (B1 corregido). [Código] [Prueba]

`_symbolsPlayerDelete()` (líneas 111–137), llamada por el botón delete: [Código]

1. Desactiva el botón delete y **toda la entrada** (`_set_input_locked(true)`: entrada raíz desactivada, salir y reset oscuros; Tarea 16).
2. Para cada vasija seleccionada: la deselecciona, quita el contorno, `set_lit(false)` (el fuego se desvanece en 1,0 s), quita su id de `symbolsInEachRow[row]` y decrementa `symbolsForRows[row]`. Recuerda la última vasija tratada.
3. Si ya no queda ninguna vasija encendida: espera la señal `fire_out` de esa vasija, detiene la música, hace sonar el gong (Tarea 21) y luego `_end_game("playerWin")` (B22, Tarea 8). Todas las vasijas de una jugada se desvanecen a la vez, así que basta con esperar a una. Si quedan, arranca `timerPlay` (1,3 s) → `_play()`.

Acciones no válidas y cómo se impiden: [Código]

| Acción no válida | Tratamiento |
|---|---|
| Seleccionar una vasija inactiva | Se ignora (paso 1 de arriba). |
| Seleccionar vasijas de dos filas | Seleccionar en una fila nueva deselecciona la anterior. |
| Confirmar una jugada vacía | Botón delete desactivado mientras no hay nada seleccionado. |
| Actuar durante el turno del solver o durante el apagado final de una victoria | Toda la entrada desactivada. |

## 3. Gestión de turnos

```text
El jugador selecciona ─► delete ─► [¿tablero vacío?] ─sí─► espera al último fuego (≈ 1,0 s) ─► gana el jugador
                                          │no
                                          ▼
                      timerPlay 1,3 s ─► _play(): el solver elige, contorno rojo, los fuegos se apagan
                                          ▼
                      timerSymbolsOff 1,3 s ─► contornos fuera, entrada activada ─► [¿tablero vacío?] ─sí─► pierde el jugador
                                          │no
                                          ▼
                                 turno del jugador otra vez
```

[Código] El jugador humano siempre empieza; no hay opción para que empiece el solver. [Código]

## 4. Fin de la partida

- **Victoria del jugador:** se detecta en `_symbolsPlayerDelete` cuando ninguna vasija está encendida tras la jugada del jugador. La secuencia del Guardián empieza cuando el último fuego se ha apagado del todo. [Código] [Prueba]
- **Derrota del jugador:** en `_play()`, `endGame` se calcula tras la jugada del solver y se pasa (con bind) a `_on_timer_symbols_off_timeout`, que llama a `_end_game("playerLose")` 1,3 s después, cuando los últimos fuegos casi se han apagado (al propietario le parece bien ese tiempo). [Código]
- `_end_game(c)` deja la entrada desactivada, desactiva delete, pone `resultLabel.text` en `"YOU\nWIN"` o `"YOU\nLOSE"` (traducido por la etiqueta, Tarea 19) e inicia la secuencia del Guardián (documento 02). La etiqueta sigue oculta: las líneas que la mostraban están comentadas (propietario, D6). [Código]
- Una nueva partida requiere el botón reset. La entrada queda desactivada durante la secuencia de fin de partida (Tarea 12, B5): tras una derrota, el reset funciona cuando ha terminado `playerLose`; tras una victoria, la siguiente pantalla es la escena final, cuyo botón reset vuelve al juego. [Código] [Prueba]

## 5. Tablero por defecto

`_reset()` con el interruptor aleatorio apagado (líneas 261–266): [Código]

| Fila del código | Capacidad | Ids activos | $x_i$ | Binario |
|---|---|---|---|---|
| 0 | 8 | 4, 5 | 2 | `0010` |
| 1 | 9 | 12, 13, 14 | 3 | `0011` |
| 2 | 8 | 19–24 | 6 | `0110` |
| 3 | 9 | 27–33 | 7 | `0111` |
| | | | nim-suma | `0000` |

$2 \oplus 3 \oplus 6 \oplus 7 = 0$, así que el tablero por defecto es **seguro** para el jugador que mueve: si el solver juega bien, el jugador no puede ganar. Verificado exhaustivamente con una búsqueda en el árbol de juego sobre todas las respuestas posibles del jugador [Sim]. En cada fila, las vasijas activas son las centrales. [Código]

## 6. Tablero aleatorio

Con el interruptor aleatorio pulsado, `_reset()` hace, para cada fila $i$ (líneas 249–260): [Código]

1. `symbolsOrdered = [1..c_i]` (8 o 9 entradas) y `shuffle()` (RNG global).
2. `nrand = rng.randi_range(1, c_i)`: el número de vasijas activas, **uniforme en $\{1, …, c_i\}$**.
3. Los primeros `nrand` números barajados más el desplazamiento de la fila (`addName = [0, 8, 17, 25]`) son los ids activos.

Propiedades:

- Cada fila empieza con **al menos una** vasija activa. [Código]
- Los conteos son uniformes por fila; dado el conteo, el conjunto de vasijas es un subconjunto aleatorio uniforme. [Código]
- El orden de la lista en `symbolsInEachRow` es aleatorio, así que las retiradas posteriores del solver caen en posiciones aleatorias de la fila. [Código]
- De los $8 \cdot 9 \cdot 8 \cdot 9 = 5{.}184$ vectores de conteo equiprobables, **388 son seguros (7,48 %)** y 4.796 no seguros (92,52 %). Como el jugador mueve primero, puede forzar la victoria en el **92,52 %** de los tableros aleatorios (si juega perfectamente). [Sim]
- `rng` es un `RandomNumberGenerator.new()` (con semilla aleatoria de Godot); `Array.shuffle()` usa el RNG global, que Godot también inicializa al azar al arrancar. [Código] / [Inferido]

El botón aleatorio es un interruptor: pulsarlo no reinicia el tablero; el modo aleatorio se aplica en el **siguiente reset** (decisión del propietario de mantenerlo así, 2026-12-08). [Código]

## 7. Teoría de Bouton

Bouton (Annals of Mathematics, 1901–1902, vol. 3, pp. 35–39) analiza el Nim con tres montones y lo generaliza a cualquier número de montones (§5):

- **Combinación segura:** se escriben los tamaños de los montones en binario, uno debajo de otro; la posición es *segura* si cada columna tiene un número par de unos. En notación moderna, la **nim-suma** $s = x_0 \oplus x_1 \oplus \dots \oplus x_{n-1}$ (XOR bit a bit) es 0.
- **Teorema I:** desde una posición segura, toda jugada lleva a una posición no segura ($s \ne 0$), porque cambiar un montón cambia la paridad de al menos una columna.
- **Teorema II:** desde una posición no segura siempre hay una jugada a una segura. Se toma la columna (bit) más alta donde $s$ tiene un 1; se elige un montón $x_i$ con un 1 en esa columna; se sustituye $x_i$ por $x_i \oplus s$, que es menor que $x_i$.
- **Consecuencia:** gana el jugador que puede dejar primero una posición segura; el primer jugador gana exactamente cuando la posición inicial no es segura.
- El §3 calcula la probabilidad de que un inicio aleatorio de tres montones sea seguro y el §4 enumera ternas seguras; el §6 (una variante) no lo usa esta app.

## 8. Implementación del solver (`_play`, líneas 141–196)

### 8.1 Recorrido del código

1. **Nim-suma** (líneas 142–144): `safe = x_0 ^ x_1 ^ x_2 ^ x_3` (en GDScript `^` es XOR bit a bit). Pese a su nombre, `safe > 0` significa que la posición **no es segura**. [Código]
2. **Posición no segura** (`safe > 0`, líneas 148–167): para `ind = 0, 1, 2, 3` en orden:
   - se calcula $t = \bigoplus_{j \ne ind} x_j$ (el XOR de las demás filas; igual a $s \oplus x_{ind}$);
   - si $t < x_{ind}$: se quitan $k = x_{ind} - t$ vasijas de la fila `ind` (los **primeros** $k$ ids de `symbolsInEachRow[ind]`): cada una recibe el contorno rojo del solver y `set_lit(false)` y se anota en `symbolsToDelete`; se recorta la lista y se fija $x_{ind} = t$; fin.
   - si no, se prueba la fila siguiente.
3. **Posición segura** (`safe == 0`, líneas 169–186): se elige un índice de fila al azar hasta encontrar una fila no vacía; se elige $k$ uniforme en $[1, x_{row}]$; se quitan los primeros $k$ ids de esa fila con el mismo contorno rojo.
4. **Detección del final** (líneas 188–196): `endGame = true` si ninguna vasija está encendida; luego se hace la conexión de un solo uso con `timerSymbolsOff` y se arranca el temporizador.

La lógica del solver no ha cambiado desde el análisis del 2026-12-05. La Tarea 6 y el rediseño del propietario solo cambiaron cómo se muestran (contorno en lugar de emisión) y cómo se apagan (`set_lit` en lugar de partículas) las vasijas elegidas. [Código]

### 8.2 Correspondencia con la teoría

| Teoría | Código |
|---|---|
| Posición $(x_0,\dots,x_3)$ | `symbolsForRows` |
| Nim-suma $s$ | variable `safe` tras las líneas 142–144 |
| Segura ⇔ $s = 0$ | rama `else` de `if (safe > 0)` |
| Valor objetivo de un montón: $x_i \oplus s$ | $t = \bigoplus_{j\ne i} x_j$, que es el mismo número |
| El montón es elegible ⇔ $x_i \oplus s < x_i$ ⇔ $x_i$ tiene un 1 en el bit más alto de $s$ | `if (safe < symbolsForRows[ind])` |
| Jugada: $x_i \to x_i \oplus s$ | quitar `symbolsForRows[ind] - safe` vasijas |

### 8.3 Verificación [Sim]

El solver se reimplementó línea a línea (mismo orden de bucles y comparaciones) y se ejecutó en todas las posiciones (2026-12-05):

| Comprobación | Resultado |
|---|---|
| Posiciones | 8.100 (618 seguras, incluido el tablero vacío; 7.482 no seguras) |
| Posiciones no seguras en las que el solver no llega a nim-suma 0, quita 0 vasijas o no encuentra fila | **0** |
| Posiciones no seguras con más de una fila ganadora | 1.920 (25,7 %) — el solver siempre toma el índice más bajo |
| Filas elegidas por el solver (índice 0/1/2/3) | 2.592 / 2.109 / 1.164 / 1.617 |
| Tablero por defecto $(2,3,6,7)$: ¿puede el jugador forzar la victoria? | **No** |
| Todo inicio seguro no vacío (617): ¿puede el jugador forzar la victoria? | No, en ninguno |
| Todo inicio no seguro (7.482): ¿puede el jugador forzar la victoria? | Sí, en todos |

La búsqueda de "forzar la victoria" supone que el solver juega exactamente como está programado (jugada ganadora determinista si no es segura, cualquier jugada si es segura). [Sim]

### 8.4 Elección de jugada cuando varias ganan

- **Fila:** determinista, la primera fila elegible en orden del código (0 → 3), es decir, la más cercana al templo. [Código]
- **Vasijas de la fila:** las primeras $k$ entradas de `symbolsInEachRow[ind]`. En el tablero por defecto esta lista está en orden ascendente de id, así que el solver siempre quita vasijas del mismo extremo de la fila; en los tableros aleatorios el orden es aleatorio. [Código]
- En consecuencia, ante la misma secuencia de jugadas del jugador en el tablero por defecto, el solver responde siempre igual. [Código] / [Inferido]

### 8.5 Comportamiento en una posición segura

Como dice `CLAUDE.md`, el solver hace una jugada legal aleatoria. La fila se elige por muestreo con rechazo (`while` hasta sacar una fila no vacía) y $k$ es uniforme. Una posición segura no vacía tiene al menos dos filas no vacías (una sola fila no vacía tiene $s = x_i \ne 0$), así que la jugada aleatoria nunca vacía el tablero: el solver nunca gana con su jugada aleatoria. [Código] / [Sim]

### 8.6 Estados terminales

- El solver solo se llama tras una jugada del jugador que **no** vació el tablero, así que `_play()` nunca ve el tablero vacío en el flujo normal. [Código]
- Si se le llamara con el tablero vacío, la rama segura entraría en un bucle infinito (no existe fila no vacía). Desde la Tarea 14 la guarda de `_on_timer_play_timeout` (línea 278) llama a `_play()` solo mientras alguna fila no esté vacía (B12, cubierto por una prueba). [Código] [Prueba]
- La última jugada ganadora del solver apaga las últimas vasijas y `endGame` lanza la secuencia de derrota 1,3 s después. [Código]

### 8.7 Ejemplos resueltos

**Ejemplo 1 — tablero no seguro $(5, 4, 3, 1)$** (orden de filas del código) [Sim]

```text
x0 = 5 = 101
x1 = 4 = 100
x2 = 3 = 011
x3 = 1 = 001
s      = 011  (3) → no seguro
ind 0: t = 4⊕3⊕1 = 6  → ¿6 < 5? no
ind 1: t = 5⊕3⊕1 = 7  → ¿7 < 4? no
ind 2: t = 5⊕4⊕1 = 0  → ¿0 < 3? sí → quitar 3 vasijas de la fila 2
resultado (5, 4, 0, 1): 5⊕4⊕0⊕1 = 0 → seguro
```

**Ejemplo 2 — tablero por defecto tras una jugada del jugador.** El jugador quita 4 vasijas de la fila 3 del código: $(2,3,6,7) \to (2,3,6,3)$, $s = 2 \oplus 3 \oplus 6 \oplus 3 = 4$ (`100`). Fila 0: $t = 6$, no $< 2$; fila 1: $t = 7$, no $< 3$; fila 2: $t = 2 < 6$ → quitar 4 de la fila 2 → $(2,3,2,3)$, $s = 0$. [Sim]

## 9. Notas sobre la implementación

- Precedencia de operadores: la línea 152 usaba `!isymbol == ind`, que Godot 4 lee como `!(isymbol == ind)`; desde la Tarea 14 dice `isymbol != ind` (B13). [Código]
- `int(str(item.get_name()))` convierte el nombre del nodo en el id que usa `symbolsInEachRow` (línea 123). [Código]
- La nim-suma del tablero ya no se imprime (Tarea 14, B18). La prueba del proyecto `test_solver.gd` comprueba que el tablero por defecto es seguro y que el solver deja seguro todo tablero no seguro. [Código] [Prueba]
