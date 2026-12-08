# 03 — Lógica del juego y algoritmo de Nim

Idioma: [English](../en/03_game_logic_and_algorithm.md) · **Español** · [Índice](README.md)

Todas las referencias de línea apuntan a `app/scripts/main.gd`.

## 1. Representación del tablero

### 1.1 Filas, capacidades e ids de las vasijas

`vasesMaxByRow = [8, 9, 8, 9]` (línea 24) y cuatro arrays de posiciones (líneas 12–22) definen el tablero. `_addVases()` crea las vasijas fila a fila y las nombra con un id entero correlativo: [Código]

| Índice de fila en el código `i` | Capacidad | Ids de vasija | Altura y | Distancia a la cámara | Número de fila "visto por el jugador" |
|---|---|---|---|---|---|
| 0 | 8 | 1–8 | 3,66 | la más lejana (junto al templo) | 4.ª |
| 1 | 9 | 9–17 | 2,80 | | 3.ª |
| 2 | 8 | 18–25 | 2,00 | | 2.ª |
| 3 | 9 | 26–34 | 1,50 | la más cercana | 1.ª |

Dentro de una fila, los ids crecen de +Z a −Z (de un extremo del arco al otro). [Código] Qué extremo aparece a la izquierda de la pantalla depende de la orientación de la cámara; con la cámara mirando hacia −X, +Z queda a la izquierda de la pantalla. [Inferido]

**Relación con `CLAUDE.md`:** `CLAUDE.md` da capacidades 9, 8, 9, 8 y cantidades activas 7, 6, 3, 2 para "la primera, segunda, tercera y cuarta fila". Esto coincide con el código si las filas se cuentan **desde la cámara** (primero la fila índice 3). El código indexa las filas al revés (desde el templo). Ambas descripciones son coherentes, pero el orden está invertido y no se indica en ningún sitio. [Código]

**Vasija extra:** `main.tscn` contiene una instancia de vasija más (nodo `vase`) en el hueco central de la fila 2 del código (la fila con un número par de vasijas). Vista desde la cámara, esa fila muestra por tanto 9 vasijas, pero solo 8 son jugables. [Código] / [Inferido]

### 1.2 Estructuras de datos

| Variable | Tipo | Contenido | Etiqueta |
|---|---|---|---|
| hijos de `$symbols` | 34 nodos de vasija | Nombre del nodo = id; metadatos `row` (0–3) y `selected` (bool). | [Código] |
| `fatuo.emitting` (por vasija) | bool | **Estado activo** de la vasija: `true` = fuego = todavía en juego. Se usa para aceptar clics y para detectar el fin de la partida. | [Código] |
| `symbolsForRows` | `Array[int]` (4) | Número de vasijas activas por fila: los tamaños de los montones de Nim $x_0, x_1, x_2, x_3$. Lo usa el solver. | [Código] |
| `symbolsInEachRow` | `Array[Array[int]]` (4) | Ids de las vasijas activas de cada fila, **en un orden significativo** (el solver quita desde el principio). | [Código] |
| `symbolsToDelete` | `Array[NodePath]` | Vasijas elegidas por el solver en el turno actual. | [Código] |
| `symbolsOrdered` | `Array[int]` | Lista temporal usada por el generador aleatorio. | [Código] |

Por tanto, el estado activo se guarda **tres veces** (`emitting`, `symbolsForRows`, `symbolsInEachRow`); el código los mantiene sincronizados a mano. [Código]

### 1.3 Modelo matemático

Una posición es el vector $\mathbf{x} = (x_0, x_1, x_2, x_3)$ con $0 \le x_i \le c_i$, $\mathbf{c} = (8, 9, 8, 9)$. Hay $9 \cdot 10 \cdot 9 \cdot 10 = 8.100$ posiciones. Una jugada elige una fila $i$ y un entero $1 \le k \le x_i$ y sustituye $x_i$ por $x_i - k$. Gana el jugador que deja el tablero en $\mathbf{0}$ (juego normal). Matemáticamente no importa qué vasijas concretas se apagan; solo importan las cantidades.

## 2. Reglas de selección y acciones del jugador

`_symbolSelected(symbol)` (líneas 98–112): [Código]

1. Si la vasija pulsada **no** está activa (`fatuo.emitting == false`), no ocurre nada. Las vasijas inactivas no se pueden seleccionar.
2. Si no, se alterna su indicador `selected`, la emisión del material se pone en verde (`Color(0,1,0)`, intensidad 0,20) y `emission_enabled` se **invierte**.
3. Toda vasija seleccionada de **otra** fila se deselecciona (`selected = false`, emisión desactivada).
4. `deleteButton.disabled` pasa a `true` si no queda ninguna vasija seleccionada y a `false` en caso contrario.

`_symbolsPlayerDelete()` (líneas 114–135), llamada por el botón delete: [Código]

1. Desactiva el botón delete y **toda la entrada** (`root.set_disable_input(true)`).
2. Para cada vasija seleccionada: la deselecciona, desactiva la emisión, pone el lifetime de las partículas a 1,0 y `emitting = false` (el fuego se extingue), quita su id de `symbolsInEachRow[row]` y decrementa `symbolsForRows[row]`.
3. Si ninguna vasija sigue emitiendo → `_end_game("playerWin")`; si no, arranca `timerPlay` (1,3 s) → `_play()`.

Acciones no válidas y cómo se evitan: [Código]

| Acción no válida | Tratamiento |
|---|---|
| Seleccionar una vasija inactiva | Se ignora (paso 1 anterior). |
| Seleccionar vasijas de dos filas | Seleccionar en una fila nueva deselecciona la fila anterior. |
| Confirmar una jugada vacía | El botón delete está desactivado mientras no haya nada seleccionado. |
| Actuar durante el turno del solver | Toda la entrada está desactivada hasta que se quita el resaltado del solver. |
| Hacer clic en el nodo `vase` extra | **No se trata**: error de script (no se encuentra la ruta `symbols/vase/...`). |

## 3. Gestión de turnos

```text
El jugador selecciona ─► delete ─► [¿tablero vacío?] ─sí─► gana el jugador
                                          │no
                                          ▼
                     timerPlay 1,3 s ─► _play(): el solver elige, resalta en rojo, apaga fuegos
                                          ▼
                     timerSymbolsOff 1,3 s ─► resaltado apagado, entrada activada ─► [¿tablero vacío?] ─sí─► pierde el jugador
                                          │no
                                          ▼
                                 otra vez turno del jugador
```

[Código] El jugador humano siempre empieza; no hay opción para que empiece el solver. [Código]

## 4. Fin de la partida

- **Victoria del jugador:** se detecta en `_symbolsPlayerDelete` cuando, tras la jugada del jugador, ningún `fatuo` emite. [Código]
- **Derrota del jugador:** en `_play()`, `endGame` se calcula tras la jugada del solver y se pasa (con bind) a `_on_timer_symbols_off_timeout`, que llama a `_end_game("playerLose")` 1,3 s después. [Código]
- `_end_game(c)` reactiva la entrada, desactiva delete, fija `resultLabel.text` a `"YOU \nWIN"` o `"YOU \nLOSE"`, hace **visible** la etiqueta e inicia la secuencia del Guardián (documento 02). [Código]
- Una partida nueva requiere el botón reset. Reset se acepta en cualquier momento en que la entrada esté activada, también mientras se reproduce la secuencia de cámara/Guardián del final (documento 05, B5). [Código]

## 5. Tablero por defecto

`_reset()` con el interruptor random desactivado (líneas 258–263): [Código]

| Fila del código | Capacidad | Ids activos | $x_i$ | Binario |
|---|---|---|---|---|
| 0 | 8 | 4, 5 | 2 | `0010` |
| 1 | 9 | 12, 13, 14 | 3 | `0011` |
| 2 | 8 | 19–24 | 6 | `0110` |
| 3 | 9 | 27–33 | 7 | `0111` |
| | | | suma nim | `0000` |

$2 \oplus 3 \oplus 6 \oplus 7 = 0$, así que el tablero por defecto es **seguro** para el jugador que mueve: si el solver juega correctamente, el jugador no puede ganar. Verificado de forma exhaustiva mediante una búsqueda en el árbol de juego sobre todas las respuestas posibles del jugador [Sim]. En cada fila, las vasijas activas son las centrales. [Código]

## 6. Tablero aleatorio

Con el interruptor random pulsado, `_reset()` hace, para cada fila $i$ (líneas 246–257): [Código]

1. `symbolsOrdered = [1..c_i]` (8 o 9 elementos) y `shuffle()` (RNG global).
2. `nrand = rng.randi_range(1, c_i)`: el número de vasijas activas, **uniforme en $\{1, …, c_i\}$**.
3. Los primeros `nrand` números barajados más el desplazamiento de la fila (`addName = [0, 8, 17, 25]`) son los ids activos.

Propiedades:

- Cada fila empieza con **al menos una** vasija activa. [Código]
- Las cantidades son uniformes por fila; dada la cantidad, el conjunto de vasijas es un subconjunto aleatorio uniforme. [Código]
- El orden de la lista en `symbolsInEachRow` es aleatorio, así que las vasijas que quite después el solver estarán en posiciones aleatorias de la fila. [Código]
- De los $8 \cdot 9 \cdot 8 \cdot 9 = 5.184$ vectores de cantidades equiprobables, **388 son seguros (7,48 %)** y 4.796 no seguros (92,52 %). Como el jugador mueve primero, puede forzar la victoria en el **92,52 %** de los tableros aleatorios (si juega perfectamente). [Sim]
- `rng` es un `RandomNumberGenerator.new()` (con semilla aleatoria puesta por Godot); `Array.shuffle()` usa el RNG global, al que Godot también da una semilla aleatoria al arrancar. [Código] / [Inferido]

Nota: pulsar el botón random no reinicia el tablero por sí mismo; el modo aleatorio se aplica en el **siguiente reset**. [Código]

## 7. La teoría de Bouton

Bouton (Annals of Mathematics, 1901–1902, vol. 3, pp. 35–39) analiza el Nim con tres montones y lo generaliza a cualquier número de montones (§5):

- **Combinación segura:** se escriben los tamaños de los montones en binario, uno debajo de otro; la posición es *segura* si cada columna tiene un número par de unos. En notación moderna, la **suma nim** $s = x_0 \oplus x_1 \oplus \dots \oplus x_{n-1}$ (XOR bit a bit) es 0.
- **Teorema I:** desde una posición segura, toda jugada lleva a una posición no segura ($s \ne 0$), porque cambiar un montón cambia la paridad de al menos una columna.
- **Teorema II:** desde una posición no segura siempre hay una jugada a una segura. Se toma la columna (bit) más alta en la que $s$ tiene un 1; se elige un montón $x_i$ con un 1 en esa columna; se sustituye $x_i$ por $x_i \oplus s$, que es menor que $x_i$.
- **Consecuencia:** gana el jugador que primero pueda dejar una posición segura; el primer jugador gana exactamente cuando la posición inicial no es segura.
- El §3 calcula la probabilidad de que un inicio aleatorio de tres montones sea seguro y el §4 enumera los tríos seguros; el §6 (una variante) no lo usa esta app.

## 8. Implementación del solver (`_play`, líneas 137–198)

### 8.1 Recorrido por el código

1. **Suma nim** (líneas 138–140): `safe = x_0 ^ x_1 ^ x_2 ^ x_3` (en GDScript `^` es el XOR bit a bit). A pesar de su nombre, `safe > 0` significa que la posición **no es segura**. [Código]
2. **Posición no segura** (`safe > 0`, líneas 144–163): para `ind = 0, 1, 2, 3` en orden:
   - calcula $t = \bigoplus_{j \ne ind} x_j$ (el XOR de las otras filas; igual a $s \oplus x_{ind}$);
   - si $t < x_{ind}$: quita $k = x_{ind} - t$ vasijas de la fila `ind` (los **primeros** $k$ ids de `symbolsInEachRow[ind]`), les pone emisión roja (intensidad 0,20), detiene sus partículas, las anota en `symbolsToDelete`, recorta la lista y fija $x_{ind} = t$; termina.
   - si no, prueba la fila siguiente.
3. **Posición segura** (`safe == 0`, líneas 165–181): elige un índice de fila aleatorio hasta encontrar una fila no vacía; elige $k$ uniforme en $[1, x_{row}]$; quita los primeros $k$ ids de esa fila (emisión rojo oscuro `Color(0.5,0,0)`; la intensidad no se fija, así que conserva el último valor escrito en el material compartido).
4. **Detección del final** (líneas 187–191): `endGame = true` si ningún `fatuo` emite; después se hace la conexión de un solo uso con `timerSymbolsOff` y se arranca el temporizador.

### 8.2 Correspondencia con la teoría

| Teoría | Código |
|---|---|
| Posición $(x_0,\dots,x_3)$ | `symbolsForRows` |
| Suma nim $s$ | variable `safe` tras las líneas 138–140 |
| Segura ⇔ $s = 0$ | rama `else` de `if (safe > 0)` |
| Valor objetivo de un montón: $x_i \oplus s$ | $t = \bigoplus_{j\ne i} x_j$, que es el mismo número |
| Montón elegible ⇔ $x_i \oplus s < x_i$ ⇔ $x_i$ tiene un 1 en el bit más alto de $s$ | `if (safe < symbolsForRows[ind])` |
| Jugada: $x_i \to x_i \oplus s$ | quitar `symbolsForRows[ind] - safe` vasijas |

### 8.3 Verificación [Sim]

El solver se reimplementó línea a línea (mismo orden de bucle y mismas comparaciones) y se ejecutó sobre todas las posiciones:

| Comprobación | Resultado |
|---|---|
| Posiciones | 8.100 (618 seguras, incluido el tablero vacío; 7.482 no seguras) |
| Posiciones no seguras en las que el solver no llega a suma nim 0, quita 0 vasijas o no encuentra fila | **0** |
| Posiciones no seguras con más de una fila ganadora | 1.920 (25,7 %) — el solver siempre toma el índice más bajo |
| Filas elegidas por el solver (índice 0/1/2/3) | 2.592 / 2.109 / 1.164 / 1.617 |
| Tablero por defecto $(2,3,6,7)$: ¿puede el jugador forzar la victoria? | **No** |
| Todo inicio seguro no vacío (617): ¿puede el jugador forzar la victoria? | No, en ninguno |
| Todo inicio no seguro (7.482): ¿puede el jugador forzar la victoria? | Sí, en todos |

La búsqueda de "forzar la victoria" supone que el solver juega exactamente como está programado (jugada ganadora determinista si la posición no es segura, cualquier jugada si es segura). [Sim]

### 8.4 Elección de jugada cuando varias ganan

- **Fila:** determinista, la primera fila elegible en el orden del código (0 → 3), es decir, la fila más cercana al templo. [Código]
- **Vasijas dentro de la fila:** los primeros $k$ elementos de `symbolsInEachRow[ind]`. En el tablero por defecto esta lista está en orden creciente de id, así que el solver siempre quita vasijas del mismo extremo de la fila; en los tableros aleatorios el orden es aleatorio. [Código]
- En consecuencia, ante la misma secuencia de jugadas del jugador en el tablero por defecto, el solver responde siempre igual. [Código] / [Inferido]

### 8.5 Comportamiento en una posición segura

Como dice `CLAUDE.md`, el solver hace una jugada legal aleatoria. La fila se elige por muestreo con rechazo (`while` hasta sacar una fila no vacía) y $k$ es uniforme. Una posición segura no vacía tiene al menos dos filas no vacías (con una sola fila no vacía, $s = x_i \ne 0$), así que la jugada aleatoria nunca vacía el tablero: el solver nunca gana con su jugada aleatoria. [Código] / [Sim]

### 8.6 Estados terminales

- El solver solo se llama tras una jugada del jugador que **no** vació el tablero, así que en el flujo normal `_play()` nunca ve el tablero vacío. [Código]
- Si se le llamara con el tablero vacío, la rama segura entraría en un bucle infinito (no existe ninguna fila no vacía). La protección de `_on_timer_play_timeout` (`$symbols.get_children().size() > 0`) siempre es verdadera (34 hijos) y no protege contra esto. [Código]
- La última jugada ganadora del solver apaga las vasijas finales y `endGame` dispara la secuencia de derrota 1,3 s después. [Código]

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

**Ejemplo 2 — tablero por defecto tras una jugada del jugador.** El jugador quita 4 vasijas de la fila 3 del código: $(2,3,6,7) \to (2,3,6,3)$, $s = 2 \oplus 3 \oplus 6 \oplus 3 = 4$ (`100`). Fila 0: $t = 6$, no es $< 2$; fila 1: $t = 7$, no es $< 3$; fila 2: $t = 2 < 6$ → quitar 4 de la fila 2 → $(2,3,2,3)$, $s = 0$. [Sim]

## 9. Notas sobre la implementación

- Operadores: las líneas 106 y 148 usan `!a == b`. En Godot 4 el operador `!`/`not` tiene menor precedencia que `==`, así que se lee como `!(a == b)` (es decir, `a != b`), que es el significado buscado. Con la precedencia contraria, la línea 148 compararía un `bool` con un `int` y fallaría en ejecución cada vez que el solver se encontrara una posición no segura. Por tanto, el comportamiento buscado depende de esta regla de precedencia; no se comprobó con la app en ejecución. [Código] / [Inferido]
- `int(str(item.get_name()))` convierte el nombre del nodo de nuevo en el id que se usa en `symbolsInEachRow` (línea 124). [Código]
- `_reset()` imprime la suma nim del tablero nuevo (`print("safe ", safe)`): un valor 0 significa que el jugador no puede ganar contra un juego correcto. [Código]
