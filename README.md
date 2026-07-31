# Influencer Scraper 📋

Herramienta para **macOS** que recorre las pestañas de Instagram que tengas
abiertas en una ventana de Google Chrome y te muestra, **en una tabla dentro del
chat**, el usuario (**@**), el **email** (si está en la biografía) y la
**vertical / subvertical** de cada influencer (por ejemplo: *Vertical: Mom –
Subvertical: comedy*). Las verticales y subverticales se muestran **en inglés**.

La lee tu propia sesión de Chrome ya abierta: **no inicia sesión, no abre
publicaciones y no toca ninguna otra pestaña**. Solo lee lo que ya está en
pantalla. La clasificación la hace la inteligencia artificial (Codex).

Está pensada para funcionar en una **MacBook Air M4** (o cualquier Mac) operada
por alguien **sin conocimientos técnicos**. Seguí los pasos en orden. 🙂

---

## ✅ Qué necesitás antes de empezar

1. Una **Mac** (macOS) con **Google Chrome** instalado.
2. **Codex** instalado en la Mac (la app/CLI de asistente que vas a usar para
   correr la herramienta).
3. Conexión a internet.

> No hace falta saber programar. Vas a copiar y pegar un par de cosas, nada más.

---

## 1️⃣ Descargar la herramienta desde GitHub

La forma más simple (sin usar comandos):

1. Entrá a la página del proyecto en GitHub.
2. Tocá el botón verde **`< > Code`** y luego **`Download ZIP`**.
3. Se descarga un archivo `.zip`. Hacé doble clic para descomprimirlo.
4. Vas a obtener una carpeta llamada **`Influencer-scraper`**. Guardala en un
   lugar fácil de encontrar, por ejemplo en el **Escritorio**.

Listo, ya tenés la herramienta en la Mac.

---

## 2️⃣ Preparación (solo la primera vez)

### a) Instalar la dependencia de Python

Abrí la app **Terminal** (está en Aplicaciones → Utilidades), y pegá esto,
reemplazando la ruta si la guardaste en otro lugar:

```bash
cd ~/Desktop/Influencer-scraper
pip3 install -r requirements.txt
```

Presioná **Enter**. (Python 3 ya viene incluido en la Mac.)

### b) Activar JavaScript en Chrome  ⚠️ paso importante

1. Abrí **Google Chrome**.
2. En la barra de menú de arriba entrá a
   **View → Developer → Allow JavaScript from Apple Events** y dejá esa opción
   **tildada** ✅.

> Sin este paso, la herramienta solo puede leer el nombre de usuario, pero **no
> la biografía ni el email**. Es el paso que más se olvida, ¡no te lo saltees!

### c) Permitir el control de Chrome

La **primera vez** que uses la herramienta, macOS te va a preguntar si permitís
que controle "Google Chrome". Tocá **OK / Permitir**.
(Si te lo perdiste: Ajustes del Sistema → Privacidad y seguridad →
Automatización, y activá el permiso para Chrome.)

---

## 3️⃣ Cómo usarla (paso a paso)

1. Abrí **Google Chrome** y dejá abiertas, en **una sola ventana**, las pestañas
   con los perfiles de Instagram que querés registrar.
2. Abrí **Codex** dentro de la carpeta `Influencer-scraper`.
3. Escribile en el chat:

   > **Corré la herramienta de influencers.**

Y eso es todo. Codex se encarga del resto:

- 🔎 Te muestra las ventanas de Chrome abiertas y te **pregunta cuál usar**
  (respondé con el número).
- 📥 Lee los perfiles de Instagram de esa ventana.
- 🧠 Clasifica cada uno (vertical y subvertical) y busca el email en la bio.
- 📊 Te muestra el **resultado como una tabla en el chat**, así:

  | @ | URL | Email | Vertical | Subvertical | Notas |
  |---|-----|-------|----------|-------------|-------|
  | @mama.risas | https://instagram.com/mama.risas/ | hola@correo.com | Mom | comedy | |
  | @fitcris | https://instagram.com/fitcris/ | | Fitness | gym | sin email |

- 📄 Además, **siempre** se genera un archivo Excel con el mismo resultado y
  Codex te deja el link debajo de la tabla, por si querés abrirlo.

---

## ❓ Problemas frecuentes

| Síntoma | Solución |
|---------|----------|
| Dice **"0 perfiles"** | Revisá el paso 2b (activar *Allow JavaScript from Apple Events* en Chrome). |
| Pide **permiso** y no aparece nada | Aceptá el permiso de Automatización (paso 2c). |
| No encuentra la carpeta | Asegurate de que el `cd` apunte al lugar donde descomprimiste el ZIP. |
| Faltan emails | Es normal: solo aparecen los emails que el influencer puso en su biografía. |

---

## 🔒 Notas

- Solo se leen pestañas que son **perfiles** de Instagram
  (`instagram.com/usuario/`). Se ignoran el feed, reels sueltos, explore, mensajes, etc.
- Ninguna otra pestaña tuya es leída ni modificada.
- Automatizar la lectura de Instagram va en contra de sus Términos de Servicio;
  usá la herramienta con moderación y con tu propia sesión.

---

## 🛠️ Uso manual (opcional, para usuarios técnicos)

```bash
python3 influencer_tool.py windows                 # ver ventanas de Chrome
python3 influencer_tool.py extract --window 2       # extraer la ventana 2
# (Codex clasifica el JSON generado en data/)
python3 influencer_tool.py write-xlsx --in data/clasificado.json --out data/influencers.xlsx
```
