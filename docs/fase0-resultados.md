# Fase 0 — Resultados de las pruebas

Equipo: Ryzen 7 4800U, 30 GB RAM, solo CPU (salvo llama.cpp).
Fragmento: *Asesinato de Calidad* (1991), 7:30–9:30. Personajes: Barbara y George.

## Gráfica
- **PyTorch + ROCm 7.2:** no funciona. La gráfica gfx90c no está soportada y el truco `HSA_OVERRIDE_GFX_VERSION` se cierra con error.
- **llama.cpp + Vulkan:** funciona. Lectura de contexto ×2,8 y escritura ×1,2 respecto a la CPU.

## Separación de voz (30 s de audio)
| Modelo | Tiempo | Resultado |
|---|---|---|
| BS-RoFormer 1297 (2 pasadas) | 325 s (~11× tiempo real) | **Excelente**: fondo sin rastro de voz |
| MDX-Net Voc FT | 58 s | **Falla**: el fondo conserva todo el diálogo (también en estéreo). Descartado y borrado |

Decisión: BS-RoFormer para todo. Película entera ≈ 18–19 h en este PC.
Lección: conservar los canales originales (no convertir a mono).

## Voz clonada en castellano
Referencias: `pruebas/referencias/barbara.wav` (9 s), `george.wav` (11 s).

| Motor | Velocidad | Barbara | George |
|---|---|---|---|
| IndexTTS 2.5 | ~16× tiempo real (carga 15 s) | Natural, algo ronca (justificable), acento sin problemas | Natural, más estridente que el original, **acento latino** |
| Chatterbox Multilingual | ~6–8× tiempo real (carga 11 s) | **Acento latino**, ruido de fondo al final | **Acento latino** |
| Qwen3-TTS 1.7B Base | ~9× tiempo real | Mezcla de acento anglo-latino | Mezcla de acento anglo-latino |

Notas IndexTTS: necesita guardar con `soundfile` (el backend sox de torchaudio se rompe en Arch). Falta la normalización de texto en español (`nemo_text_processing`), que no es imprescindible.

**Chatterbox: descartado.** Acento latino en ambas voces y añade marca de agua inaudible (Perth).

**Plan B (voz castellana + conversión Seed-VC): descartado** por el usuario. El objetivo es la voz del actor original hablando castellano natural, no una voz intermedia retocada.

Nota: la frase de prueba usada para George ("¿Y qué otra cosa iba a hacer allí?…") la dice Barbara en la película. Las próximas pruebas usarán frases propias de George.

### Prueba: IndexTTS con dos referencias (timbre de George + entonación castellana)
Frase de George: "¿Por qué te escribe a ti? ¿Por qué no le escribe directamente a Jesús?"
- **Solo voz de George** (`indextts_george_2_solo.wav`): **preferida**. Mantiene las características de la voz original del actor y sale en **castellano perfecto** (la primera frase de George salió latina con la misma referencia: el acento varía entre generaciones).
- **George + muestra castellana como referencia de emoción** (`indextts_george_2_emo_castellana.wav`): muy buen castellano neutro, pero **deja de ser la voz del actor**. Descartada: la referencia de emoción también arrastra identidad vocal.

### VoicePowered v1 (F5-TTS ajustado a castellano): descartado
- Muy lento: ~65–77× tiempo real (unas 50 h de voz por película).
- El usuario lo descarta tras escucharlo: no merece la pena.

Regla general: **nunca usar el backend sox de torchaudio** (se cierra con error en Arch). Leer y guardar siempre con `soundfile`.

### Prueba: varias tomas con IndexTTS (solo voz de George), 5 tomas por frase
- Frase 1 ("¿Por qué te escribe a ti?…"): **las 5 con acento latino**. La toma original `indextts_george_2_solo.wav` (mismos ajustes) sigue siendo la única en castellano: ~1 de cada 6.
- Frase 2 ("¿Y tú cómo sabes que su marido enseña en Carne?"): acento latino poco evidente, pero presente en casi todas. Mejor: toma 2.
- Conclusión: repetir tomas no basta; el castellano sale por casualidad.

### Prueba: mezcla voz de George + muestra castellana (`emo_alpha`), frase 1
- 0.3 (`mezcla_0.3.wav`): **castellano sin perder la esencia de George**. Prometedora.
- 0.7: castellano muy conseguido, pero se parece menos al actor.
- Repetición con 0.3, 3 tomas por frase: frase 1 **las 3 latinas**; frase 2 solo la toma 2 en castellano. Con 0.3 el castellano sigue saliendo por casualidad (~2 de cada 7).
- 0.5: acento latino, entonación bastante parecida a George.
- **0.7: alternativa aceptable** si no hay nada mejor: más castellano, menos George, pero se acerca bastante.
- Repetición (3 tomas): **0.6** frase 1 → solo la toma 2 en castellano. **0.7** frase 1 → las 3 latinas; frase 2 → las 3 en castellano. Parecido a George prácticamente igual en todas.
- Conclusión provisional: ninguna mezcla garantiza castellano; la frase 1 tiende a latino casi siempre. Pendiente decidir: ajuste fino de IndexTTS con voces de España (necesita GPU alquilada o Mac) u otras vías.

## ROCm del sistema (/opt/rocm 10.2, paquete opencl-amd)
Detecta la gráfica (gfx90c), pero solo trae el "motor" básico (HIP/OpenCL), sin las bibliotecas de cálculo (rocBLAS, MIOpen) que necesitan PyTorch o llama.cpp. No cambia la conclusión: CPU para PyTorch, Vulkan para llama.cpp.

## Subtitle Edit (TTS con Qwen3-TTS vía CrispASR)
Las "voces" (Morgan Freeman, Clint Eastwood…) son solo un audio de referencia + su transcripción en `~/.config/Subtitle Edit/TextToSpeech/Qwen3TtsCrispAsr/voices/`: es la misma clonación instantánea de Qwen3-TTS 1.7B Base ya probada (acento anglo-latino), ejecutada en C++ (más rápida). Se puede probar George copiando `george.wav` + `george.txt` a esa carpeta.

## OmniVoice (k2-fsa, 0.6B, CPU)
Entorno `entornos/omnivoice` (Py 3.11, torch 2.8.0+cpu, omnivoice 0.2.1), modelo 3,3 GB. Script `pruebas/tts_omnivoice.py` (`language="es"`).
- ~100–120 s por frase (~25× tiempo real), algo más lento que IndexTTS. Habla más rápido (frase 1: 4,6 s). Permite fijar la duración exacta.
- 3 tomas de cada frase de George: **bastante mejor que las anteriores**, sobre todo las segundas tomas.
- 6 frases nuevas (Barbara y George, 2 tomas) con la referencia original en inglés: **clonación muy conseguida, pero acento británico** ("polisía"). OmniVoice copia el acento de la referencia.

### OmniVoice con "referencia puente" en castellano — **mejor opción hasta ahora**
Referencia = una toma de IndexTTS ya en castellano del propio personaje (`referencias/george_es.wav` = `indextts_george_2_solo.wav`, `referencias/barbara_es.wav` = `indextts_barbara_1.wav`).
- ~60–80 s por frase.
- **Desaparece el acento británico.** Barbara dice "impredecible" y "policía" sin seseo. George: "Quizá" bien, pero un "entonses" en la otra frase.
- Valoración del usuario: "muy-muy buena opción en general".
- Flujo propuesto: por personaje, una vez, conseguir una buena toma castellana (IndexTTS + elección de oído) y usarla como referencia de OmniVoice para todas sus frases.
- Frase puente rica en c/z con IndexTTS (solo George, 5 tomas): **las 5 sesean** ("entonses, hase sinco o dies…"). IndexTTS no sirve para fabricar la distinción c/z.
- Misma frase c/z con OmniVoice + referencia puente `george_es.wav` (4 tomas): **también sesean**. La referencia puente no aporta distinción c/z porque apenas la contiene.
- Frase c/z con IndexTTS mezcla 0.7 (3 tomas): sigue habiendo seseo; en la toma 3 solo "conoces" y "cínica" salen con distinción.
- **Truco "th"** (OmniVoice, referencia `george_es.wav`, texto "Entonthes, ¿hathe thinco o dieth años que conothes… thínica?"): "entonces", "cinco", "diez" y "conoces" salen **con la z/c de España**. Fallos: "hathe" → "jace" (la h se pronuncia) y "thínica" → "tínica".
- Variantes "athe" + "thinica"/"thhínica": "hace" arreglado; la c inicial de "cínica" aún suena algo fuerte (el usuario pide un sonido como la "th" de "everything").
- Variantes de "cínica" (frase corta, 2 tomas): **"ththinica" perfecto en 1 de 2 tomas**; "thinica", "tanthinica" y "everythinica" descartables.
- Regla provisional: z, ce, ci → "th" dentro de palabra, "thth" a principio de palabra; quitar la h muda (salvo "ch"); quitar tildes en las sílabas transformadas.
- **Regla automática** (`pruebas/castellano.py`), 4 frases nuevas, 2 tomas: George tiende a "t" (solo "conoces", con th interior, bien; frase 2 toma 2 aceptable). **Barbara mucho mejor**: "No está mal", "Mejor", "Muy bien", "PERFECTA". Hipótesis: la referencia puente de Barbara ya contiene la z/c de España ("policía"); la de George no.
- Referencia George ampliada (`george_es2.wav` = `george_es.wav` + toma "ththinica" perfecta, unidas): **regresión**: bastante ruido en las 4 tomas y más lento (~100 s). Mejor: frase 2 toma 2. Unir trozos de orígenes distintos ensucia la referencia: descartado.
- Referencia = una sola toma de OmniVoice de George con z/c:
  - `george_es3` (de la prueba con ruido): **z/c correctas y voz de George**, pero hereda algo de ruido; una vez dijo "hacece".
  - `george_es4` (limpia): sin ruido, pero z/c tiran a "t" al principio de palabra y aparece "senciyo".
- `george_es5` = `george_es3` limpiada con BS-RoFormer (solo voz, 44 s): **las tomas 2 son las mejores**; z/c bien, parecido a George se mantiene, no vuelve "hacece". Queda algo de ruido.

## Decisión del motor de voz (aprobada, Fase 0 cerrada el 2026-12-11)
**OmniVoice + referencia puente castellana por personaje + regla `castellano.py`**:
1. Por personaje, una vez: conseguir una toma castellana limpia que contenga z/c bien pronunciadas (IndexTTS u OmniVoice, elegida de oído, limpiada con BS-RoFormer).
2. Todas sus frases: texto pasado por `castellano.py` y generado con OmniVoice usando esa referencia.
3. 2 tomas por frase para poder elegir (encaja con el control frase a frase).
Pendiente: el ruido residual (posible limpieza final de cada frase) y "senciyo" (yeísmo) ocasional.

Limpieza final: borrados Qwen3-TTS (entorno + modelo), restos de VoicePowered, scripts de motores descartados y audios de prueba. Se conservan las referencias buenas (`barbara_es`, `george_es`, `george_es5`) y 3 ejemplos en `pruebas/voces/mejores/`.
