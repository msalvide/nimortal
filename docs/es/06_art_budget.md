# 06 — Presupuesto artístico del rediseño low-poly

Idioma: [English](../en/06_art_budget.md) · **Español** · [Índice](README.md)

Decisión del 2026-12-08 (Tarea 5): los elementos visuales se rediseñan en low-poly, manteniendo la historia. Teléfono de referencia: Samsung Galaxy A11 (Adreno 506, Android de 32 bits), renderizador Compatibility. Objetivo: 30 fps estables (≤ 33 ms por fotograma).

## Por qué estos límites (medido en el A11, 2026-12-08)

La escena densa tardaba 417 ms por fotograma. El coste era sobre todo **por píxel**: dibujar el 3D a la mitad de resolución ahorraba 240 ms; la montaña (0,26 M triángulos, grande en pantalla) costaba ≈ 145 ms, y el Guardián (1,8 M triángulos, pequeño en pantalla) ≈ 30 ms. Dos de las tres luces más las sombras costaban ≈ 225 ms. Las 34 vasijas (4.352 triángulos cada una), sin fuego ni sombras, funcionaban al límite de 60 fps. Tabla completa: `TASKS.md`, Tarea 5.

## Reglas

| Elemento | Presupuesto | Por qué |
|---|---|---|
| Luces en tiempo real | **1 luz direccional como máximo**, o ninguna | cada luz añade trabajo a cada píxel |
| Sombras en tiempo real | **ninguna** | sombras ≈ 175 ms; hornearlas en su lugar |
| Iluminación | horneada: `LightmapGI` de Godot (necesita UV2 en las mallas estáticas) o pintada en texturas / colores de vértice en Blender | casi gratis en ejecución; además permite controlar la oscuridad alrededor del brillo de la puerta |
| Materiales en superficies grandes (montaña, suelo, muros, templo) | un material sencillo: textura de color base (con la iluminación horneada), o sin sombreado; sin mapas de normales/rugosidad | las superficies que cubren gran parte de la pantalla dominan el coste |
| Superficies transparentes | solo el fuego y el brillo de la puerta; poca área en pantalla | la transparencia se dibuja encima de lo que hay detrás |
| Fuego | fuego por shader (`quadMeshShader.gdshader`), un quad por vasija | las partículas cuestan ≈ 95 ms y se ven mal en el teléfono |
| Escena completa | ≈ 150 k triángulos visibles como techo (≈ 50 k sin las vasijas) | tiempo de arranque y tamaño del APK; las vasijas solas son ≈ 150 k |
| Guardián | ≈ 10–20 k triángulos; expresión facial legible en el primer plano (textura + shape keys o huesos) | pequeño en pantalla salvo en el primer plano |
| Templo, montaña | ≈ 5–15 k triángulos cada uno; las puertas y el brillo pueden ser cajas | solo siluetas |
| Vasija | 4.352 triángulos está bien; menos es bienvenido | 34 copias |
| Texturas | 1024 × 1024 como máximo; 512 para objetos pequeños; un juego de texturas (atlas) por objeto si es posible | memoria, arranque, tamaño del APK |
| Resolución 3D | 100 %; 75 % disponible como alternativa (`scaling_3d_scale`); 75 % en uso desde la Tarea 16 | apenas se nota en un teléfono |

## Cómo se comprueba cada recurso nuevo

1. Exportarlo desde Blender y ponerlo en `main.tscn`. Mejor un `.glb` referenciado por la escena. Si la malla queda incrustada en un `.tscn`, mantener el objeto low-poly: las escenas de texto densas del 2026-12-05 eran enormes y lentas de cargar.
2. Compilar el perf probe (`app/tests/perf_probe/`, preset "Android perf probe") y ejecutarlo en el A11.
3. Aceptación: la escena completa mantiene **≥ 45 fps en el probe** (margen sobre el objetivo de 30 fps para efectos, UI y animación).

## Resultado (2026-12-17)

El rediseño del propietario (sin luces, texturas horneadas sin sombreado, escenario low-poly) y el Guardián low-poly (Tarea 9) se compararon con este presupuesto. [Código] [Prueba]

| Elemento | Presupuesto | Real | Dentro del presupuesto |
|---|---|---|---|
| Luces / sombras | ≤ 1 / ninguna | 0 / ninguna | sí |
| Iluminación | horneada | pintada en las texturas en Blender; todos los materiales sin sombreado | sí |
| Superficies grandes | material sencillo | sin sombreado, una textura cada una (el acantilado es una tarjeta low-poly, Tarea 16) | sí |
| Superficies transparentes | fuego y brillo de la puerta | quads del fuego (ocultos cuando están apagados); el brillo es opaco | sí |
| Escena completa | ≈ 150 k (≈ 50 k sin vasijas) | ≈ 111 k (≈ 37 k sin vasijas) | sí |
| Guardián | ≈ 10–20 k | cabeza 20.000 + casco 6.320 + collar 6.100 = 32.420 | la cabeza sí; el Guardián completo lo supera (aceptado: 60 fps en el primer plano) |
| Templo, montaña | ≈ 5–15 k cada uno | templo 329 (+ 2 puertas × 12), tarjeta del acantilado 3.584 (Tarea 16) | sí |
| Vasija | ≤ 4.352 | 2.176 | sí |
| Texturas 3D | ≤ 1024²; 512² para objetos pequeños | 512²–1024²; la vasija usa 1024²; la tarjeta del acantilado 2048² (Tarea 16: a 1024² sus bordes se veían dentados con la cámara acercada) | casi (acantilado por encima, aceptado por el propietario; la vasija podría ser de 512²) |
| Texturas de UI | (fuera de este presupuesto) | originales de 2048², importadas a 256² (Tarea 13) | ver documento 05, B26 |

Perf probe en el A11 (2026-12-17): todas las configuraciones al límite de 60 fps. La escena completa funcionó a 58,6 fps, con un peor fotograma de 19 ms. El primer plano del Guardián con su animación funcionó a 59,8 fps, con un fotograma de 40 ms. Aceptación (≥ 45 fps) cumplida con amplio margen. Arranque en frío ≈ 5,4 s, APK de depuración 78 MB (documento 04 §9). [Prueba]

Perf probe en el A11 (2026-12-19, Tarea 16: templo tallado, tarjeta del acantilado, cámara acercada, 3D al 75 %): escena completa 47,3 fps; primer plano del Guardián 60. Por debajo del límite de 60 fps pero aceptado por el propietario tras verlo en el teléfono; al 100 % la escena completa iba a 37,1 fps. [Prueba]

Escena final en el A11 (2026-12-25, Tarea 24): unos 48.400 triángulos, sin luces, tres imágenes de 2048 × 1024 (por encima del límite de texturas de 1024²; se acepta porque cada una cubre toda la pantalla), un rectángulo aditivo y 700 destellos pequeños: 60 fps, con 51 y 53 en los dos primeros segundos. [Prueba]
