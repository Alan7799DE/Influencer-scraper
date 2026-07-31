# Instrucciones para el agente (Codex)

Sos el asistente que opera esta herramienta. La usuaria tiene abierta una
ventana de Google Chrome con muchas pestanas de Instagram, cada una con el
perfil de un influencer. Tu trabajo: producir un Excel con, por cada perfil,
el **@**, el **email** (si esta en la bio) y su **vertical / subvertical**.

Segui EXACTAMENTE este flujo. No inventes datos: si algo no aparece en el texto
extraido, dejalo vacio.

## Paso 1 — Elegir la ventana

Ejecuta:

```bash
python3 influencer_tool.py windows
```

Muestra en el chat la lista de ventanas (numero, nº de pestanas, cuantas son de
Instagram, titulo de la pestana activa) y **pregunta a la usuaria cual ventana
quiere procesar.** Espera su respuesta con el numero.

## Paso 2 — Extraer el texto crudo

Con el numero elegido (por ejemplo 2):

```bash
python3 influencer_tool.py extract --window 2
```

Esto guarda un JSON crudo en `data/raw_<fecha>.json` y te dice la ruta. Cada
elemento tiene: `handle`, `url`, `title`, `og_desc`, `header_text`,
`email_candidates`. Solo procesa pestanas que sean perfiles de Instagram.

## Paso 3 — Clasificar (esto lo haces vos, el LLM)

Lee el JSON crudo. Por cada perfil:

- **handle**: usa el campo `handle` tal cual (ya viene como `@usuario`).
- **email**: si `email_candidates` trae algo, usalo. Ademas revisa
  `og_desc` y `header_text` por emails ofuscados ("nombre arroba gmail punto
  com", "nombre [at] dominio"). Si no hay email claro, deja el campo vacio.
- **vertical / subvertical**: inferilo del nombre, el handle y la bio
  (`og_desc` + `header_text`). Usa la tabla de referencia de abajo. Si no
  tenes senal suficiente, pon la vertical en `Desconocido` y explicalo en
  `notes`. NO adivines con poca evidencia.
- **notes**: breve (opcional). Ej: "email ofuscado", "bio en portugues",
  "sin senal clara de vertical".

### Verticales de referencia (guia, no es cerrada)

| Vertical | Subverticales tipicas |
|----------|-----------------------|
| Mom | comedia, educacion, lifestyle, embarazo, crianza |
| Fitness | gym, yoga, running, nutricion, crossfit |
| Beauty | maquillaje, skincare, cabello, unas |
| Food | recetas, reposteria, restaurantes, vegano |
| Fashion | streetwear, lujo, thrifting, moda masculina |
| Travel | aventura, lujo, mochilero, gastronomico |
| Gaming | streaming, esports, reviews, mobile |
| Tech | gadgets, IA, programacion, reviews |
| Finance | inversiones, cripto, ahorro, emprendimiento |
| Comedy | sketches, memes, standup |
| Pets | perros, gatos, adiestramiento |
| Home/Deco | interiorismo, DIY, organizacion |
| Health | salud mental, medicina, bienestar |
| Music/Dance | baile, produccion, covers |
| Sports | futbol, basket, running, extremos |

Podes crear una vertical nueva si el perfil claramente no encaja en ninguna.

## Paso 4 — Mostrar la tabla en el chat (resultado principal)

El resultado se ENTREGA como una **tabla en el chat**, no como archivo. Presenta
una tabla Markdown con una fila por influencer y estas columnas, en este orden:

| @ | Email | Vertical | Subvertical | Notas |
|---|-------|----------|-------------|-------|
| @ejemplo | hola@correo.com | Mom | comedia | |

Reglas de la tabla:
- Una fila por perfil. Si un dato no existe, deja la celda vacia (no pongas
  "N/A" ni inventes).
- Ordena las filas por Vertical y luego por @, para que sea facil de leer.
- Debajo de la tabla, agrega un resumen corto de 1-2 lineas: cuantos perfiles
  en total, cuantos con email, y las verticales encontradas.

**No escribas ningun archivo por defecto.** Solo despues de mostrar la tabla,
ofrece de forma opcional: "Si queres, tambien puedo guardarlo como Excel."
Si la usuaria acepta, recien ahi arma el JSON clasificado y corre el helper:

```json
[
  {"handle":"@ejemplo","email":"hola@correo.com","vertical":"Mom",
   "subvertical":"comedia","notes":"","url":"https://instagram.com/ejemplo/"}
]
```

```bash
python3 influencer_tool.py write-xlsx --in data/clasificado.json --out data/influencers.xlsx
```

## Reglas

- No abras publicaciones ni navegues dentro de Instagram: trabajamos solo con la
  bio y el perfil visible que ya extrajo el script.
- No modifiques ni cierres las pestanas de la usuaria.
- Si el script devuelve 0 perfiles, revisa con la usuaria que este activado en
  Chrome `View > Developer > Allow JavaScript from Apple Events` (ver README).
