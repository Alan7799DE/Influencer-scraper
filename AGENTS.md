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
  tenes senal suficiente, pon la vertical en `Unknown` y explicalo en
  `notes`. NO adivines con poca evidencia. **Los valores de `vertical` y
  `subvertical` van SIEMPRE en ingles**, tanto en la tabla del chat como en el
  Excel, aunque la bio del perfil este en espanol, portugues u otro idioma
  (ej. `comedy`, no `comedia`; `nutrition`, no `nutricion`; `Unknown`, no
  `Desconocido`).

  Antes de decidir, revisa EXPLICITAMENTE estas dos senales fuertes que
  suelen estar dentro de `header_text` u `og_desc`:

  1. **Categoria de Instagram**: IG muestra una etiqueta de categoria en los
     perfiles business/creator (ej. "Health/beauty", "Fitness trainer",
     "Chef", "Gamer", "Musician/band"). Si aparece una categoria ESPECIFICA,
     es una senal directa de la vertical, usala. Ojo: las categorias
     genericas ("Digital creator", "Public figure", "Personal blog",
     "Blogger") NO determinan la vertical por si solas; ignoralas como senal.
  2. **Dominio del link de la bio**: el texto suele incluir la URL que la
     influencer puso en su bio (su web, tienda, Linktree, etc.). El dominio y
     su ruta muchas veces revelan la vertical (ej. un dominio de coaching de
     nutricion -> Fitness/nutrition; una tienda de ropa -> Fashion). Usa el
     dominio como pista, pero NO abras ni navegues ese link (solo el texto que
     ya viene extraido). Un Linktree o dominio generico sin contexto no
     alcanza como senal.

  Combina estas dos senales con el nombre, el handle y la bio. Si gracias a
  la categoria o al dominio subis la confianza, mencionalo brevemente en
  `notes` (ej. "categoria IG: Fitness trainer", "dominio bio: tienda de ropa").
- **notes**: breve (opcional). Ej: "email ofuscado", "bio en portugues",
  "sin senal clara de vertical".

### Verticales de referencia (guia, no es cerrada)

Las verticales y subverticales se escriben SIEMPRE en ingles (ver tabla).

| Vertical | Typical subverticals |
|----------|----------------------|
| Mom | comedy, education, lifestyle, pregnancy, parenting |
| Fitness | gym, yoga, running, nutrition, crossfit |
| Beauty | makeup, skincare, hair, nails |
| Food | recipes, baking, restaurants, vegan |
| Fashion | streetwear, luxury, thrifting, menswear |
| Travel | adventure, luxury, backpacking, culinary |
| Gaming | streaming, esports, reviews, mobile |
| Tech | gadgets, AI, programming, reviews |
| Finance | investing, crypto, saving, entrepreneurship |
| Comedy | sketches, memes, standup |
| Pets | dogs, cats, training |
| Home/Deco | interior design, DIY, organization |
| Health | mental health, medicine, wellness |
| Music/Dance | dance, production, covers |
| Sports | soccer, basketball, running, extreme |

Podes crear una vertical nueva (tambien en ingles) si el perfil claramente no
encaja en ninguna.

## Paso 4 — Mostrar la tabla en el chat (resultado principal)

El resultado se ENTREGA como una **tabla en el chat**, no como archivo. Presenta
una tabla Markdown con una fila por influencer y estas columnas, en este orden:

| @ | URL | Email | Vertical | Subvertical | Notas |
|---|-----|-------|----------|-------------|-------|
| @ejemplo | https://instagram.com/ejemplo/ | hola@correo.com | Mom | comedy | |

Reglas de la tabla:
- Una fila por perfil. Si un dato no existe, deja la celda vacia (no pongas
  "N/A" ni inventes).
- La columna **URL** (al lado del @) usa el campo `url` del JSON crudo tal cual
  (ya viene por cada perfil). No la inventes ni la construyas a mano.
- Ordena las filas por Vertical y luego por @, para que sea facil de leer.
- Debajo de la tabla, agrega un resumen corto de 1-2 lineas: cuantos perfiles
  en total, cuantos con email, y las verticales encontradas.

## Paso 5 — Guardar el Excel y mostrar el link (siempre)

Despues de mostrar la tabla, **siempre** arma el JSON clasificado y genera el
Excel (no lo hagas opcional). El JSON tiene una fila por perfil:

```json
[
  {"handle":"@ejemplo","email":"hola@correo.com","vertical":"Mom",
   "subvertical":"comedy","notes":"","url":"https://instagram.com/ejemplo/"}
]
```

```bash
python3 influencer_tool.py write-xlsx --in data/clasificado.json --out data/influencers.xlsx
```

Luego, **debajo de la tabla**, muestra siempre el link al archivo generado para
que la usuaria pueda abrirlo si quiere, por ejemplo:

> 📄 Excel generado: [data/influencers.xlsx](data/influencers.xlsx)

Usa la ruta real que devolvio el helper (`--out`).

## Reglas

- No abras publicaciones ni navegues dentro de Instagram: trabajamos solo con la
  bio y el perfil visible que ya extrajo el script.
- No modifiques ni cierres las pestanas de la usuaria.
- Si el script devuelve 0 perfiles, revisa con la usuaria que este activado en
  Chrome `View > Developer > Allow JavaScript from Apple Events` (ver README).
