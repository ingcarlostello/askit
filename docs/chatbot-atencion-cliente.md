# Askit — Chatbot de atención al cliente con RAG

> **Nombre:** Askit · **Dominio:** askit.site (Hostinger, DNS → Vercel) · **Eslogan:** «Respuestas reales, 24/7.» / «Real answers, 24/7.» · **Idiomas:** inglés y español (toda la app, ver 5.6)

> **Documento vivo.** Sujeto a cambios y nuevas secciones.
> **Estado:** en desarrollo · Fase 1 (design system) terminada el 2026-11-03
> **Versión:** v31
> **Última actualización:** 2026-11-03

---

## 1. Resumen

**Qué es:** un MVP de chatbot que responde preguntas de clientes (productos, precios, garantías, devoluciones, envíos) usando **solo la documentación del negocio**, en lugar de respuestas genéricas del modelo. Puede reducir la carga del equipo de soporte.

**Para qué (dos objetivos simultáneos):**
1. Demostrar habilidades como desarrollador **AI Full Stack**: una solución RAG completa, desde la interfaz hasta su funcionamiento interno.
2. Servir de **vitrina** para clientes potenciales, consultorías, freelance y oportunidades laborales.

**Prueba de éxito:** alguien ve un video de 30 segundos y piensa: *«Mi empresa tiene ese problema. Esta persona sabe cómo resolverlo».*

**Visión SaaS:** a futuro se vende como SaaS. El visitante prueba una demo con un negocio ficticio y, si le gusta, se registra (Clerk) y compra la suscripción para crear el asistente de su propio negocio. MVP con **un solo plan** (ver sección 10).

**Lo que NO es:** un chatbot genérico que responde sobre cualquier tema, ni un competidor de plataformas empresariales.

---

## 2. Principios

- **Nicho concreto**, no chatbot genérico.
- **Todo visible y comparable en pantalla:** qué pasaba antes → qué cambié en el código → qué mejora obtuvo el usuario.
- **Responder solo con lo que está en los documentos.** Si no está, decirlo.
- **Es un MVP:** nada que no ayude a demostrar RAG.
- **Medir antes de afirmar:** no publicar porcentajes de precisión ni ahorros sin mediciones reales.
- **Problemas reales, no teoría abstracta:** cada avance se explica en lenguaje cotidiano.

---

## 3. Nicho y negocios de demo

**Tensión a resolver:** "nicho concreto" vs "multinegocio".
**Propuesta:** arquitectura multinegocio desde el diseño (cada negocio aislado), pero **lanzar con un solo negocio de demo**. Los demás se agregan después reutilizando el mismo motor.

| Sector | Preguntas típicas | Nota |
|---|---|---|
| **Restaurante *La Terraza*** | ¿Opciones vegetarianas? ¿Horario? ¿Reservas? ¿Cancelación? ¿Precios del menú? | **Decidido para v1.** Fácil de entender en un video |
| Comercio / tienda online | Productos, precios, garantías, devoluciones, envíos, métodos de pago | Siguiente candidato (Fase 8) |
| Clínica *Clínica Vida* | Horarios, cómo pedir cita, documentos a llevar | Sin diagnósticos médicos. Más riesgo → dejar para después |
| Logística *Logística Express* | Cobertura, tiempos estimados, devoluciones, reclamaciones | Políticas ficticias, sin seguimiento real de paquetes |

- Todos los datos son **ficticios** y están claramente identificados como tales.
- Lo que cambia entre negocios: documentos, instrucciones e identidad visual. El motor es el mismo.

---

## 4. Flujo principal

```
1. El negocio carga sus documentos
   (preguntas frecuentes, políticas, productos y servicios)
          ↓
2. RAG busca la información relevante
   (recupera los fragmentos que ayudan a responder)
          ↓
3. El cliente conversa con el chatbot
   (recibe una respuesta y puede consultar su fuente)
```

**Flujo de una consulta:**
1. El cliente pregunta: «¿Puedo devolver un producto después de 30 días?».
2. El sistema busca fragmentos relevantes **solo en los documentos del negocio seleccionado**.
3. Envía la pregunta + el contexto recuperado al LLM.
4. Devuelve la respuesta junto con la fuente que la sustenta.
5. Si no hay información fiable, **no inventa una política**.

---

## 5. Alcance del MVP

### 5.1 Funciones mínimas
- [ ] Cargar documentos en **PDF, TXT, Markdown (.md), Word (.docx), PowerPoint (.pptx), Excel (.xlsx) y CSV** (y pegar texto para crear preguntas frecuentes). Detalle en 5.4.
- [ ] Hacer preguntas en lenguaje natural, en inglés o en español; el bot responde en el idioma de la pregunta.
- [ ] Toda la app en **inglés y español**: landing, demo, panel, widget, mensajes del bot, correos y textos legales. Detalle en 5.6.
- [ ] Mostrar respuestas con referencias al documento y al fragmento que las respaldan.
- [ ] Reconocer cuándo la información disponible no basta para responder.
- [ ] Comparar el resultado **con y sin** recuperación de documentos.
- [ ] Rechazar **cualquier** tema que no esté en los documentos cargados (ej.: «¿En qué año se extinguieron los dinosaurios?») con una respuesta tipo «Eso no está en mi base de datos». Detalle en sección 6.

### 5.2 Módulos
| Módulo | Qué incluye |
|---|---|
| **A. Chat** | Preguntas y respuestas naturales, preguntas sugeridas para la demo, acceso a la fuente de cada respuesta |
| **B. Gestión de documentos** | Subir los 7 formatos (5.4), ver documentos disponibles, estado de procesamiento, pegar texto para FAQ, guía «Cómo preparar tus documentos» junto a la zona de carga |
| **C. Configuración del negocio** | Sector de demo, nombre, saludo inicial, canal de contacto, fuentes de información. Los negocios comparten el motor, **no** los documentos |
| **E. Widget embebible** | Ventanita de chat para sitios web (burbuja flotante vía `<script>`). Ver 5.5 |
| **D. Respuestas con fuentes** | Referencias verificables en cada respuesta; si no hay evidencia suficiente, lo reconoce y ofrece el canal de contacto del negocio, si está configurado (ver sección 6) |

### 5.3 Fuera del alcance (por ahora)
WhatsApp · reservas reales · pagos dentro del chat · CRM · voz · seguimiento real de pedidos · múltiples planes o cobro por uso · agentes autónomos avanzados · formatos de Office antiguos (.doc, .ppt, .xls) · OCR de PDF escaneados.

### 5.5 Widget embebible (solo web)

Una página de chat alojada en `askit.site/embed/<negocio>`:

| Canal | Integración | Esfuerzo del cliente |
|---|---|---|
| Sitio web | `<script>` que dibuja una burbuja flotante y abre la ventana de chat (iframe a la página de embed) | Pegar una línea |
| Sin código | Link directo `askit.site/c/<negocio>` | Compartir el link |

**Requisitos:**
- Clave **pública** por negocio en el script (nunca secreta).
- **Dominios permitidos** por negocio: CSP `frame-ancestors` + validación en el backend, para que nadie use el widget de otro y le gaste la cuota.
- Personalización: color, posición de la burbuja, saludo, logo (theming del design system).
- Las preguntas del widget cuentan en la cuota del plan Pro.
- Responsive: la ventana funciona en navegadores móviles (sitios web vistos desde el celular).

**Fuera del MVP:** integración en apps móviles (WebView o SDK nativo).

### 5.4 Formatos de documento soportados

| Formato | Librería Python sugerida | Cómo se fragmenta |
|---|---|---|
| PDF (.pdf) | `pymupdf` o `pdfplumber` | Por párrafos/secciones; guardar número de página para la cita |
| Texto (.txt) | nativo | Por párrafos |
| Markdown (.md) | nativo | Por encabezados (`#`, `##`); el encabezado sirve de título de la cita |
| Word (.docx) | `python-docx` | Por encabezados y párrafos; tablas convertidas a texto |
| PowerPoint (.pptx) | `python-pptx` | Una diapositiva = un fragmento (título + texto + notas) |
| Excel (.xlsx) | `openpyxl` / `pandas` | Por filas o grupos de filas, repitiendo los encabezados de columna en cada fragmento; guardar hoja y fila para la cita |
| CSV (.csv) | `pandas` | Igual que Excel |

**Notas:**
- Excel y CSV son **datos tabulares** (ej.: catálogo con precios): no se fragmentan como texto corrido. Cada fila debe incluir el nombre de sus columnas («Producto: X · Precio: Y · Garantía: Z») para que el embedding tenga sentido.
- La cita debe indicar la ubicación según el formato: página (PDF), diapositiva (PPTX), hoja y fila (XLSX/CSV), sección (MD/DOCX).
- Solo formatos modernos de Office. Los antiguos (.doc, .ppt, .xls) requieren conversión con LibreOffice → fuera del MVP.
- PDF escaneados (imágenes sin texto) se detectan y se marcan con error «sin texto extraíble».

**Guía «Cómo preparar tus documentos»** (decidido 2026-11-02): va junto a la zona de carga, en la sección Documents del panel. Explica en lenguaje sencillo qué formatos dan mejores respuestas, en este orden:

1. **Markdown o FAQ pegada** en el panel: cada encabezado o pregunta queda como un fragmento con título claro.
2. **Word con estilos de título** (Título 1, Título 2): se fragmenta por secciones.
3. **Excel o CSV con una fila por cosa** (un producto, un plato, una sede) y encabezados de columna claros.
4. **TXT**: funciona, pero sin títulos las citas son menos precisas.
5. **PDF digital** (exportado desde Word o similar): se lee, pero columnas, encabezados y pies de página pueden mezclarse.
6. **PowerPoint**: una diapositiva por fragmento; suele tener poco texto.
7. **PDF escaneado**: **no se lee** (no hay OCR en el MVP); hay que subir la versión digital o pasar el texto.

La guía también se escribe en inglés y español (5.6).

### 5.6 Idiomas: inglés y español (decidido 2026-11-03)

**Regla:** la app soporta inglés y español, así que **todo lo que ve una persona existe en los dos idiomas**. Ningún texto queda solo en uno.

**Qué va en ambos idiomas:**
- Landing, formulario de lista de espera y mensaje de confirmación.
- Login y registro (Clerk, con su localización en español).
- Demo de *La Terraza*: saludo, preguntas sugeridas y textos de la interfaz.
- Panel Pro: las 10 secciones, estados vacíos, errores, toasts, la guía «Cómo preparar tus documentos».
- Widget y link público: saludo, botones, textos fijos.
- Mensajes fijos del bot: rechazos (sección 6), canal de contacto y chat bloqueado.
- Correos (Resend): confirmación de la lista de espera, aviso de lanzamiento y avisos de límite al 80 % y al 100 %.
- Textos legales: términos de servicio, política de privacidad y política de tratamiento de datos (Ley 1581).
- Marca: eslogan («Respuestas reales, 24/7.» / «Real answers, 24/7.», ver 1.4), imagen Open Graph y sellos «Funciona con / Powered by askit» (ya están en ES y EN en el kit).

**Cómo se elige el idioma:**
- **Landing:** rutas `/es` y `/en` con `hreflang`; la primera visita usa el idioma del navegador; selector ES / EN visible en el encabezado.
- **Panel:** idioma del navegador al registrarse; se cambia en Account → idioma del panel y se guarda en la cuenta. Los correos al dueño salen en ese idioma.
- **Widget y link público:** los textos fijos y el saludo siguen el idioma del navegador del visitante; el bot responde en el idioma de cada pregunta.
- **Lista de espera:** se guarda el idioma del inscrito para mandarle el correo de lanzamiento en su idioma.

**Contenido que escribe el dueño del negocio:** saludo, mensaje de rechazo, preguntas sugeridas y canal de contacto se configuran en **los dos idiomas** (Assistant). Si deja uno vacío, se usa el del otro idioma y el panel se lo señala.

**Documentos:** el dueño los sube en el idioma que tenga; no hace falta duplicarlos. Voyage es multilingüe, así que una pregunta en inglés encuentra un documento en español: el bot responde en inglés y la cita muestra el pasaje original. Los documentos de *La Terraza* van en español y la demo se prueba en los dos idiomas (eso, además, demuestra el RAG multilingüe).

**Implementación:**
- Frontend: ningún texto escrito directo en los componentes. Todo sale de archivos de traducción (`apps/web/messages/es.json` y `en.json`, p. ej. con `next-intl`).
- Backend: los mensajes fijos del bot y las plantillas de correo tienen versión `es` y `en`.
- Una prueba falla si una clave existe en un idioma y no en el otro.
- Fechas, números y precios con formato de cada idioma (19,99 USD · USD 19.99).
- Los diseños se revisan con los textos en ambos idiomas: el español suele ser más largo y no debe cortar botones ni pestañas.

**Hecho cuando:** al cambiar el idioma cambia todo texto visible, y la prueba de claves no encuentra textos sin traducir.

---

## 6. Preguntas que no están en los documentos

**Regla:** si la respuesta no está en los documentos cargados, el bot **no responde**, sin importar el tema. Ni conocimiento general, ni suposiciones.

**Respuesta:** frases del tipo «Eso no está en mi base de datos», con algunas variantes para que no suene repetitivo. Siempre en el idioma de la pregunta (5.6):

| Español | Inglés |
|---|---|
| «Eso no está en mi base de datos.» | «That's not in my database.» |
| «No tengo información sobre eso en mis documentos.» | «I don't have information about that in my documents.» |
| «Solo puedo responder con la información de [negocio], y eso no aparece en ella.» | «I can only answer with [business]'s information, and that isn't in it.» |

| Ejemplo | Por qué se rechaza |
|---|---|
| «¿En qué año se extinguieron los dinosaurios?» | Tema ajeno al negocio |
| «¿Hacen envíos a Leticia?» (no aparece en las políticas) | Del tema, pero no documentado |
| «¿Qué es una garantía?» (sin definición en los documentos) | Conocimiento general: tampoco se responde |

**Canal de contacto** (decidido 2026-11-02, ya no es opcional): en el caso «del tema, pero no documentado», el bot añade «Te recomiendo contactar a [negocio] en [canal]» / «I recommend contacting [business] at [channel]» si el negocio configuró un canal (Assistant → canal de contacto). Si no hay canal configurado, solo da la respuesta de rechazo. En las preguntas fuera de tema no se ofrece el canal.

Con el límite mensual de preguntas alcanzado (10.3), el chat se bloquea y el visitante solo ve «El chat no está disponible en este momento» / «Chat isn't available right now», **sin mostrar el canal de contacto**.

**Implementación (no depender solo del prompt):**
1. **Umbral de similitud en la recuperación:** si ningún fragmento supera el umbral, no se llama al LLM → respuesta fija, cero costo de generación.
2. **Prompt de sistema estricto:** responder solo con el contexto recuperado.
3. **Salida estructurada** (JSON): respuesta + `answerable: true/false` + IDs de los fragmentos citados.
4. **Validar citas:** comprobar que cada fragmento citado existe en el contexto recuperado.

> ⚠️ El umbral se calibra con el set de evaluación (Fase 7): muy alto rechaza preguntas válidas, muy bajo deja pasar ruido.

### 6.1 Preguntas sin responder → mejora de los documentos

Cada pregunta que el bot no pudo responder se guarda y se le muestra al dueño del negocio. Si la considera útil, la agrega a sus documentos y el bot ya podrá responderla.

1. **Registro:** cada rechazo guarda la pregunta, la fecha, el canal (widget / link), el idioma y el tipo de rechazo (*del tema, pero no documentado* o *fuera de tema*), siempre con `business_id`.
2. **Agrupación:** las preguntas parecidas se agrupan en una sola, con un contador (p. ej. «¿Hacen envíos al aeropuerto? · 6 veces»). Se comparan por embeddings, que ya se calculan para la búsqueda.
3. **Dónde las ve el dueño:**
   - En la sección **Uncovered questions** del panel: lista ordenada por frecuencia, con filtro por tipo y por fecha.
   - Como resumen en **Overview** («No cubiertas aún»).
4. **Qué puede hacer con cada una:**
   - **Responderla:** escribe la respuesta, que se guarda como un documento FAQ del negocio y se indexa al momento. La siguiente vez el bot responde y cita esa FAQ.
   - **Subir un documento** que la cubra.
   - **Descartarla** si no le interesa.
   - Las de *fuera de tema* (p. ej. los dinosaurios) **se muestran aparte**, en su propia lista. No se ocultan: el dueño también las ve, por si alguna le sirve para actualizar sus documentos.
   - No hay aviso por correo: todo se consulta dentro del panel.
5. **Cierre del ciclo:** una pregunta respondida o cubierta pasa a «Resuelta». Si vuelve a llegar y el bot la responde con fuente, el panel lo cuenta como un acierto nuevo.
6. **Privacidad:** se guarda solo el texto de la pregunta, sin datos del visitante. Las preguntas entran en la exportación y el borrado de datos (Ley 1581).

---

## 7. Arquitectura y stack

| Capa | Tecnología | Hosting | Responsabilidad |
|---|---|---|---|
| Interfaz web | Next.js + TypeScript | Vercel (dominio en Hostinger, DNS apuntando a Vercel) | Chat, panel de documentos, selección del negocio |
| Servicio RAG | Python + FastAPI | Railway | Procesar archivos, chunking, embeddings, recuperar contexto, construir respuestas |
| Base de datos | PostgreSQL + pgvector | Neon | Documentos, fragmentos, embeddings y `business_id` del negocio propietario |
| LLM | DeepSeek (API, por ahora) | — | Generación de respuestas |
| Embeddings | Voyage `voyage-4` (ver 7.1) | — | Vectorización de documentos y preguntas |
| Correo | Resend | — (se envía desde la API) | Confirmación de la lista de espera y avisos de límite al dueño |
| Archivos originales | Cloudflare R2 (bucket privado) | — | Guardar el archivo que sube el dueño para poder reindexarlo |

Todo vive en un **monorepo** (ver 7.4).

**Notas:**
- **DeepSeek:** su API es compatible con el SDK de OpenAI, así que cambiar de LLM después es casi solo cambiar `base_url` y modelo. Dejarlo detrás de una interfaz propia (`LLMProvider`) para poder comparar modelos en la Fase 7.
- **DeepSeek no ofrece modelo de embeddings** en su API oficial (solo modelos de chat) → los embeddings vienen de otro proveedor.
- **Frontend:** Vercel (deploy desde Git, previews por rama). El dominio se compra en Hostinger y su DNS apunta a Vercel.

**Aislamiento por negocio (desde el diseño, no desde el prompt):**
- Toda consulta de recuperación filtra por `business_id`.
- Las operaciones sobre documentos verifican permisos.
- **Row-Level Security** en Postgres como segunda barrera (decidido 2026-11-03): cada tabla con `business_id` tiene una política que solo deja ver las filas del negocio de la petición. Es adicional al filtro, no lo reemplaza.
- **Solo la API toca la base de datos** (decidido 2026-11-03), incluida la lista de espera: el formulario de la landing llama a un endpoint de la API y el correo de confirmación sale desde la API. La web no tiene `DATABASE_URL` ni clave de Resend.
- Prueba explícita: una consulta al restaurante **nunca** recupera la política de la clínica.

**Decidido:** Opción A (Next.js + FastAPI). Diversifica el portafolio frente a Xtrakto (todo TypeScript).

### 7.1 Modelo de embeddings — opciones

| Opción | Tipo | A favor | En contra |
|---|---|---|---|
| **OpenAI `text-embedding-3-small`** | API gestionada | El más documentado, barato, integración trivial; suele rendir cerca de los modelos grandes en recuperación | No es el mejor en idiomas distintos al inglés |
| **Google Gemini Embedding** | API gestionada | Fuerte en multilingüe; dimensiones configurables (de 256 a 3072) | Configuración de cuenta/cuotas algo más engorrosa |
| **Voyage 4** | API gestionada | Mejor calidad de recuperación entre las APIs en comparativas recientes | Un proveedor más que gestionar |
| **Qwen3-Embedding (open-weight)** | Pesos abiertos, vía API de terceros (ej. OpenRouter) | Líder en recuperación multilingüe con pesos públicos; sin dependencia de un solo proveedor | Autoalojarlo requiere GPU (Railway no aplica); vía terceros añade intermediario |

**Costo (verificado 2026-10-19, precio por 1M de tokens):**

| Opción | Gratis | Precio de pago |
|---|---|---|
| Voyage `voyage-4-lite` / `voyage-4` | 200M tokens gratis por cuenta | $0.02 / $0.06 |
| Gemini Embedding | Free tier permanente con límites de uso (AI Studio) | $0.15 |
| OpenAI `text-embedding-3-small` | No | $0.02 |
| Qwen3-Embedding vía terceros | No (pesos gratis si se autoaloja con GPU) | ~$0.07 |

Referencia: 1M de tokens ≈ 1.500 páginas. A escala de MVP, cualquiera cuesta centavos.

**Recomendación:** **Voyage `voyage-4`**. Los 200M tokens gratis cubren todo el MVP y es de las de mejor calidad. Plan B gratis: Gemini (free tier). En la Fase 7, comparar Voyage contra Gemini con el set de 30 preguntas en español; esa comparación es, además, un post de LinkedIn.

**Antes de elegir, tener en cuenta:**
- La columna `vector(N)` de pgvector tiene dimensión fija: cambiar de modelo obliga a re-generar todos los embeddings. Guardar `embedding_model` en cada fragmento.
- Usar el **mismo modelo** para documentos y preguntas.
- Verificar precios en la web de cada proveedor al decidir: cambian con frecuencia.

### 7.2 Framework vs a mano — decidido: enfoque mixto

| Parte | Cómo se hace | Por qué |
|---|---|---|
| **Ingesta** (leer los 7 formatos y fragmentar) | Framework/librería (ej. lectores de LlamaIndex) | Es el trabajo pesado y repetitivo; no aporta a la demo |
| **Consulta** (búsqueda en pgvector con `business_id`, umbral de rechazo, prompt, citas, modo con/sin RAG, métricas de tokens y costo) | A mano (~150 líneas) | Es lo que diferencia la demo y lo que se muestra en LinkedIn; control total y fácil de depurar |

**Regla:** la ingesta debe entregar fragmentos con metadatos propios (`business_id`, `source`, ubicación: página/diapositiva/hoja-fila/sección). Así el framework se puede cambiar sin tocar la consulta.

### 7.4 Repositorio — decidido: monorepo

Un solo repositorio `askit`, **sin Turborepo ni Nx** (son dos apps en lenguajes distintos; no hay paquetes compartidos que justifiquen la herramienta).

```
askit/
├── apps/
│   ├── web/    Next.js + TypeScript → Vercel (Root Directory: apps/web)
│   └── api/    Python + FastAPI → Railway (Root Directory: apps/api)
├── docs/       documentación del proyecto (p. ej. DEPLOYMENT.md)
├── eval/       set de preguntas y scripts de evaluación (Fase 7)
└── README.md
```

- Cada app tiene su propio `.env.example`, sus dependencias y su despliegue; Vercel y Railway solo miran su carpeta.
- Un cambio que toca frontend y backend a la vez va en un solo commit o PR.
- Creado en la Fase 1 (2026-11-03); `main` en el commit `e51fca6`.
- Reglas de arquitectura y desarrollo: `askit-architecture-rules.md` (en los archivos del proyecto; todavía no está en el repo). Su sección 21 registra las decisiones de stack del 2026-11-03.

### 7.3 Documento de despliegue a producción (`DEPLOYMENT.md`)

Documento aparte, en el repositorio (`docs/`, ver 7.4), que lista **cada plataforma que interviene en producción y todo lo que debe estar configurado en ella** para que la app funcione. Sirve para volver a desplegar desde cero, revisar una caída o cambiar de cuenta sin depender de la memoria.

**Reglas:**
- Las claves van siempre **de ejemplo** (`sk_live_xxxxxxxx`), nunca las reales. Las reales viven solo en cada plataforma o en un gestor de contraseñas.
- Por cada variable: nombre, para qué sirve, de dónde se obtiene y si es pública (`NEXT_PUBLIC_*`) o secreta.
- Se mantiene junto con un `.env.example` por app (`apps/web` y `apps/api`) con los mismos nombres.
- Cada cambio de configuración en producción se refleja aquí en el mismo momento.

**Estructura por plataforma:** qué se usa · variables de entorno · configuración en el panel (dominios, URLs de callback, webhooks, extensiones) · cómo verificar que funciona.

**Esqueleto inicial** (nombres tentativos; se confirman al construir):

| Plataforma | Qué se configura | Variables de ejemplo |
|---|---|---|
| **Hostinger** (dominio) | Registros DNS de `askit.site` apuntando a Vercel (A / CNAME) y al backend si usa subdominio (p. ej. `api.askit.site` → Railway) | — |
| **Vercel** (Next.js) | Proyecto con Root Directory `apps/web`, dominio `askit.site`, variables por entorno (Production / Preview) | `NEXT_PUBLIC_API_URL=https://api.askit.site` · `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_live_xxxxxxxx` · `CLERK_SECRET_KEY=sk_live_xxxxxxxx` · `NEXT_PUBLIC_APP_URL=https://askit.site` |
| **Railway** (FastAPI) | Servicio con Root Directory `apps/api`, dominio `api.askit.site`, comando de arranque, salud (`/health`) | `DATABASE_URL=postgresql://user:pass@host/db?sslmode=require` · `DEEPSEEK_API_KEY=sk-xxxxxxxx` · `DEEPSEEK_MODEL=deepseek-flash` · `VOYAGE_API_KEY=pa-xxxxxxxx` · `CLERK_JWKS_URL=https://xxxx.clerk.accounts.dev/.well-known/jwks.json` · `POLAR_ACCESS_TOKEN=polar_oat_xxxxxxxx` · `POLAR_WEBHOOK_SECRET=whsec_xxxxxxxx` · `R2_ACCOUNT_ID=xxxxxxxx` · `R2_ACCESS_KEY_ID=xxxxxxxx` · `R2_SECRET_ACCESS_KEY=xxxxxxxx` · `R2_BUCKET=askit-documents` · `RESEND_API_KEY=re_xxxxxxxx` · `EMAIL_FROM=hola@askit.site` · `ALLOWED_ORIGINS=https://askit.site` · `SIMILARITY_THRESHOLD=0.xx` · `MAX_STORAGE_MB=10` · `MONTHLY_QUESTION_LIMIT=2000` · `TEST_QUESTIONS_PER_DAY=10` · `DEMO_QUESTIONS_PER_DAY=10` · `SPAM_BLOCK_MINUTES=60` |
| **Neon** (Postgres) | Proyecto y base, extensión `pgvector` activada, cadena de conexión con pooling, rama de producción separada de la de desarrollo | (la `DATABASE_URL` de Railway) |
| **Clerk** | Instancia de producción, dominio `askit.site`, URLs de inicio de sesión y redirección, proveedores de login, localización en español e inglés | (claves de Vercel y Railway) |
| **Polar.sh** | Producto «Pro» a 19,99 USD/mes con descripción en inglés y español, URL de éxito del checkout (verificar si el checkout se puede mostrar en español; si no, anotarlo como excepción), endpoint del webhook y eventos suscritos | (token y secreto en Railway) |
| **DeepSeek** | Clave de API, saldo y alertas de gasto | (clave en Railway) |
| **Voyage AI** | Clave de API, uso del plan gratis | (clave en Railway) |
| **Resend** (correo: waitlist y avisos de límite, plantillas en ES y EN) | Dominio `askit.site` verificado (registros SPF / DKIM en Hostinger), remitente `hola@askit.site` | `RESEND_API_KEY=re_xxxxxxxx` · `EMAIL_FROM=hola@askit.site` (solo en Railway: la API envía todos los correos) |
| **Cloudflare R2** (archivos originales) | Bucket **privado** `askit-documents` (sin acceso público), token de API con permiso solo sobre ese bucket | (claves en Railway) |

**Hecho cuando:** alguien con acceso a las cuentas puede dejar producción funcionando solo con este documento.

---

## 8. Fases

> Cada fase tiene objetivo, entregables y criterio de "hecho". El contenido de LinkedIn corre **en paralelo** desde la Fase 1.

### Fase 0 — Definiciones
- [x] Nombre: Askit (askit.site).
- [x] Negocio de demo para v1: restaurante.
- [x] Idioma: inglés y español en toda la app (5.6).
- [x] Stack (sección 7).

**Hecho cuando:** las decisiones de la sección 11 que bloquean el diseño están cerradas.

### Fase 1 — Design system ✅ (terminada el 2026-11-03)

> **Hecha y aprobada por Carlos el 2026-11-03.** En `main` del repo `askit` (commit `e51fca6`): tokens en claro y oscuro, componentes base (1.2) y página de referencia bilingüe en `/[locale]/design-system`. Pasa a otras fases: el kit de marca en `apps/web/public/` (Fase 3) y dónde elige el usuario el tema (1.5, sin decidir).

**Design system de la app: «Lime / Neutral»** (documento `design-system-dashboard.md`). Los diseños anteriores de la UI del chatbot (v1, dark v2–v4 y dashboard dark) quedan descartados.

| Token | Valor |
|---|---|
| Modo | **Claro (predeterminado) y oscuro.** El tema se elige entre claro, oscuro o sistema. Valores del oscuro en 1.5 |
| Superficies | canvas `#E4E4E4` → tarjeta `#FFFFFF` → interno `#E8E8E8` → controles `#FFFFFF` (sobre el interno) o `#F2F2F2` (directo sobre la tarjeta); destacada `#262626` |
| Acento único | Lime `#C7F33C` (pale `#E1F2AE`). Nunca como texto; máx. ~10 % de la vista |
| Texto | `#1C1C1C`; secundario `#5E5E5E` (versión AA) |
| Tipografía | Inter 300/400/500; jerarquía por tamaño, no por negrita |
| Formas | Tarjetas radio 24 sin borde; botones y tags en píldora; botones icono circulares 40–44 |
| Sombra de las tarjetas | **La elige el usuario** (Account → Apariencia); **predeterminada: sin sombra**. 3 opciones: **sin sombra** · **typical** `0 6px 6px hsl(0deg 0% 0% / 0.3)` · **optimized** `0 1px 1px, 0 2px 2px, 0 4px 4px, 0 8px 8px, 0 16px 16px`, todas en `hsl(0deg 0% 0% / 0.075)`. Se aplica a todas las tarjetas (blancas, oscura y lima), siempre con desplazamiento horizontal 0. Fuente: [Josh W. Comeau](https://www.joshwcomeau.com/css/designing-shadows/) |
| Gráficos | Sin eje Y ni grid; un solo dato destacado con rayado diagonal + etiqueta lime |
| Semánticos | Rechazo / advertencia `#F5B544` y error `#E5484D`, solo como punto de 8 px o borde izquierdo de 3 px |
| Reglas por vista | Máx. 1 tarjeta oscura y 1 tarjeta lime |

Decidir y documentar:
- [x] **Colores:** ver tabla.
- [x] **Tipografía:** Inter, escala de 12 estilos del design system.
- [x] **Espaciado, radios, bordes y sombras:** ver 1.1.
- [x] **Componentes base:** ver 1.2.
- [x] **Iconografía:** ver 1.3.
- [x] **Tono de voz del bot:** neutro y breve.
- [x] **Theming por negocio:** cada negocio configura el color y el logo de su widget y su link público (módulo C).
- [x] **Logo e identidad de Askit:** ver 1.4.
- [x] **Modo oscuro:** ver 1.5.
- [x] **Idiomas:** los textos de ejemplo de este documento están en español, pero cada uno tiene su versión en inglés (5.6).

#### 1.1 Espaciado, radios, bordes y sombras

Valores tomados de los diseños del canvas.

| Token | Valor |
|---|---|
| Unidad base | **4 px**. Escala: 4 · 8 · 12 · 16 · 20 · 24 · 32 · 48. Se permiten 2, 6, 10 y 14 dentro de componentes pequeños (tags, filas de lista) |
| Separación entre tarjetas | 16 px en escritorio y tablet, 12 px en móvil |
| Relleno de tarjeta | 20 px en escritorio y tablet, 16 px en móvil |
| Márgenes de página | 32 px escritorio · 24 px tablet · 16 px móvil |
| Radios | Tarjeta 24 · panel grande (landing) 32 · bloque interno, input de texto largo y burbuja 16 · segmento activo y chip de fuente 12 · etiqueta de valor 8 · botones, inputs de una línea y tags `9999` (píldora) |
| Bordes | Las tarjetas no llevan borde. Solo se usan en: botón secundario con contorno (1 px `rgba(0,0,0,0.25–0.35)`), zona de carga (1 px discontinuo `rgba(0,0,0,0.25)`), separadores (1 px `#E8E8E8`) y estados (borde izquierdo de 3 px ámbar o rojo) |
| Sombras de UI (fijas) | Segmento activo: `0 1px 2px rgba(0,0,0,.04), 0 4px 12px rgba(0,0,0,.04)` · barra inferior móvil: `0 -1px 0 rgba(0,0,0,.04), 0 -8px 24px rgba(0,0,0,.06)` · menú lateral y popovers: `0 16px 48px rgba(0,0,0,.18)` · ventana del widget: `0 16px 40px rgba(0,0,0,.16)` |
| Sombra de tarjetas | Preferencia del usuario (ver tabla de arriba) |
| Tamaños de pantalla | Móvil < 640 px · tablet 640–1024 px · escritorio ≥ 1024 px |
| Área táctil mínima | 40 × 40 px (44 en móvil) |

#### 1.2 Componentes base

| Componente | Especificación |
|---|---|
| Botón primario | Píldora `#262626` (o `#000000` en la landing), texto blanco 14–15 px / 400, alto 44 (48 en CTAs grandes) |
| Botón secundario | Píldora `#F2F2F2` sobre la tarjeta, o `#FFFFFF` sobre un bloque interno; o contorno de 1 px sobre fondos de color |
| Botón de icono | Círculo de 40–44 px, `#F2F2F2`, icono de 18 px; activo en `#262626` con icono blanco |
| Input de una línea | Píldora de 48 px, fondo `#E8E8E8`, sin borde, texto 16 px (evita el zoom en iOS), placeholder `#5E5E5E`, label visible o accesible |
| Textarea | Radio 16, fondo `#E8E8E8` (o blanco sobre lima), relleno 14 × 16, texto 16 / 22 |
| Zona de carga | Bloque interno radio 16 con borde discontinuo; icono, «Arrastra o elige archivos», formatos aceptados y espacio usado de los 10 MB. Archivo no válido: mensaje en la zona con borde izquierdo rojo, nombre del archivo y formatos aceptados |
| Badge de estado | Píldora de 24–28 px con punto de 8 px: listo (`#1C1C1C`), procesando (`#8C8C8C`), advertencia (`#F5B544`), error (`#E5484D`). El color nunca va solo: siempre con texto |
| Burbuja del cliente | `#E8E8E8`, radio `16 16 4 16`, alineada a la derecha, máx. 80 % del ancho |
| Burbuja del bot | `#F2F2F2` sobre tarjeta blanca (blanco sobre fondos grises), radio `4 16 16 16`. Rechazo: borde izquierdo ámbar de 3 px. Respuesta inventada (modo sin documentos): borde izquierdo rojo |
| Chip de fuente | Radio 12, `#E8E8E8`, icono de archivo 13 px + «archivo · página/fila/diapositiva» |
| Pasaje citado | Bloque interno con el fragmento resaltado en `#E1F2AE` |
| Preguntas sugeridas | Píldoras de 40 px `#E8E8E8` en fila con scroll horizontal |
| Control segmentado | Contenedor `#E8E8E8` radio 16, relleno 4; segmento activo blanco radio 12 con sombra de segmento. Se usa para con / sin documentos y para la sombra de las tarjetas |
| Toggle | 48 × 28 px; encendido lima, apagado `#8C8C8C`; perilla blanca de 22 px |
| Etiqueta de valor (gráficos) | 24 px de alto, radio 8, 11 px / 500, fondo lima y texto negro |
| Toast | Píldora `#262626` con texto blanco 14 px, abajo al centro (encima de la barra inferior en móvil), 4 s; error con punto rojo. *Sin diseño en el canvas aún* |
| Estado vacío | Bloque con rayado diagonal, un mensaje corto y una acción principal (p. ej. «Sube tu primer documento») |
| Skeleton de carga | Bloques `#E8E8E8` con la forma del contenido final y pulso suave de opacidad (sin brillo animado). Respeta `prefers-reduced-motion`. *Sin diseño en el canvas aún* |
| Barra inferior (móvil) | Ver Fase 2 |
| Menú lateral (móvil y tablet) | 300 px de ancho, blanco, radio `0 24 24 0`, fondo oscurecido `rgba(0,0,0,0.32)`; fila activa en píldora `#E1F2AE` |

#### 1.3 Iconografía

- Iconos de línea de la librería **Lucide** (los trazos de los diseños son de Lucide): `viewBox` 24, trazo 2 px, extremos y uniones redondeados, sin relleno.
- Tamaños: 13–16 px dentro de chips y botones con texto · 18 px en botones de icono · 20–22 px en la barra inferior y el botón de menú.
- Color: hereda el del texto (`currentColor`). Nunca lima como color de icono (el lima solo aparece en el visor del logo, ver 1.4).
- Los iconos solos llevan `aria-label`; los que acompañan un texto van con `aria-hidden`.
- Iconos en uso: overview (grid), documents (file), conversations (message-circle), assistant (bot), widget (code), test (sparkles), uncovered (help-circle), usage (activity), billing (credit-card), account (user), support (headphones), notificaciones (bell), menú (menu), cerrar (x), enviar (arrow-right), subir (download/upload), buscar (search), filtros (sliders).

#### 1.4 Logo e identidad (aprobado 2026-11-02)

- **Logo:** «Bot burbuja» (opción 21 de 25 exploradas). Cabeza de bot con forma de burbuja de chat, contorno en tinta (`#1C1C1C`) y visor lima (`#C7F33C`) con dos ojos.
- **Nombre:** «askit» en minúsculas, Inter Display Medium, espaciado −1,5 %, convertido a trazos.
- **Versiones:** horizontal (principal), apilada, símbolo y solo nombre; cada una a color, sobre oscuro, negro y blanco. Versión pequeña del símbolo para 16–24 px.
- **Favicon e ícono de app:** losa `#1C1C1C` con el bot en `#F2F2F2` y visor lima.
- **Botón del widget (predeterminado):** círculo lima de 56 px con el bot en tinta. Cada negocio podrá cambiar el color (theming, módulo C).
- **Reglas:** espacio libre X = alto del visor; mínimo 80 px el horizontal y 24 px el símbolo; el lima nunca como texto y, en fondo claro, siempre con borde de tinta.
- **Eslogan:** «Respuestas reales, 24/7.» en español y «Real answers, 24/7.» en inglés (ambos aprobados; el de inglés el 2026-11-03). Va en Inter 300, en la imagen Open Graph y en el banner de LinkedIn.
- **Archivos:** kit de marca v1 en los archivos del proyecto, `logo/askit-kit-de-marca-v1/` (y `.zip`): logos SVG/PNG, favicon, íconos de app, botón del widget, sellos «Funciona con askit», imágenes para redes, `web/head.html` y `site.webmanifest`. Guía de marca: https://claude.ai/artifact/DsHTvBtV4xfszG1tFnKW3m

#### 1.5 Modo oscuro (decidido 2026-11-03)

El design system tiene versión oscura. El **claro sigue siendo el predeterminado**. El tema se elige entre **claro, oscuro o sistema** (sigue `prefers-color-scheme`) y se aplica con el atributo `data-theme` en la raíz, cambiando solo los valores de los tokens: los componentes no cambian. Implementado en `main` del repo `askit` (commit `e51fca6`).

| Token | Claro | Oscuro |
|---|---|---|
| Canvas | `#E4E4E4` | `#0F0F0F` |
| Tarjeta | `#FFFFFF` | `#1A1A1A` |
| Interno (inset) | `#E8E8E8` | `#242424` |
| Controles | `#FFFFFF` / `#F2F2F2` | `#2E2E2E` |
| Elevado (raised) | — | `#383838` |
| Tarjeta destacada (inverse) | `#262626` con texto blanco | `#F2F2F2` con texto negro: **la tarjeta oscura pasa a clara** |
| Tinta (ink) | `#1C1C1C` | `#FFFFFF` |
| Texto | `#1C1C1C` | `#F5F5F5` |
| Texto secundario | `#5E5E5E` | `#A3A3A3` |
| Separador | `#E8E8E8` | `#2E2E2E` |
| Rayado (hatch) | — | `#5A5A5A` |
| Neutro (procesando, toggle apagado) | `#8C8C8C` | `#737373` |
| Lima | `#C7F33C` | `#C7F33C` (sin cambio) |
| Lima pálida | `#E1F2AE` | `rgba(199,243,60,.22)` |
| Contorno / borde discontinuo | negro a .25–.35 / .25 | blanco a .3 / .25 |
| Fondo oscurecido (scrim) | `rgba(0,0,0,0.32)` | `rgba(0,0,0,.6)` |

- Las reglas de uso no cambian: lima nunca como texto, máx. ~10 % de la vista, máx. 1 tarjeta destacada y 1 lima por vista.
- Los colores semánticos (ámbar y rojo) se mantienen.
- **Sin decidir:** dónde elige el usuario el tema (propuesta: Account → Apariencia, junto a la sombra de las tarjetas), y si la landing y el widget también lo ofrecen.

**Entregable:** tokens (variables CSS / config de Tailwind) en claro y oscuro + página de referencia + kit de marca v1. ✅ Todo entregado.

**Hecho cuando:** los tokens y los componentes base están en código y la página de referencia está aprobada. ✅ Aprobada el 2026-11-03.

### Fase 2 — Diseños de UI (antes de programar)

**Panel del plan Pro — 10 secciones** (diseñadas en el canvas «Askit UI concept», filas «Pro 1–10»):

| # | Sección | Qué contiene |
|---|---|---|
| 1 | Overview | Métricas del mes, preguntas por día, checklist de configuración, preguntas sin cubrir y últimas preguntas |
| 2 | Documents | Subir 7 formatos, guía «Cómo preparar tus documentos» junto a la zona de carga (5.4), pegar FAQ, lista con estado (listo / procesando / error) y filtro |
| 3 | Conversations | Historial con filtro (con fuente / no está en documentos / fuera de tema), detalle con cita y pasaje |
| 4 | Assistant | Nombre, saludo, idioma de respuesta, mensaje de rechazo, canal de contacto (saludo, rechazo, canal y preguntas sugeridas en ES y EN), mostrar fuentes, preguntas sugeridas, vista previa en vivo |
| 5 | Widget & link | Snippet, dominios permitidos, apariencia (color, posición, logo), vista previa y link público con QR |
| 6 | Test my bot | Chat privado con modo con / sin documentos, pasajes encontrados con su relevancia, latencia / tokens / costo |
| 7 | Uncovered questions | Preguntas del tema que el bot rechazó, mapa por día, editor para responderlas una vez |
| 8 | Usage | Consumo frente a los límites del plan, curva acumulada del mes, por canal / idioma / resultado |
| 9 | Billing | Plan Pro, método de pago, datos de facturación, facturas y cancelación (vía Polar) |
| 10 | Account | Perfil (Clerk), idioma del panel, zona horaria, **apariencia (sombra de las tarjetas: sin sombra / typical / optimized; el selector de tema claro / oscuro / sistema está por decidir, ver 1.5)**, notificaciones, exportar y borrar datos (Ley 1581) |

Los nombres de las secciones aparecen en inglés en el canvas; en la app van en el idioma elegido (5.6).

Navegación (detalle de móvil y tablet abajo):
- **Escritorio (≥ 1024 px):** secciones 1–5 en pestañas superiores; 6–10 en el riel lateral de iconos.
- **Tablet (640–1024 px):** secciones 1–5 en pestañas superiores, en su propia fila; 6–10 y Support en el menú lateral con hamburguesa.
- **Móvil (< 640 px):** secciones 1–5 en la barra inferior fija; 6–10 y Support en el menú lateral con hamburguesa.

**Versión móvil (390 px)** — canvas, fila «Móvil 1–10». Reglas: una columna (gap 12), título a 32 px, KPIs en carrusel deslizable, botones de acción a ancho completo, inputs a 16 px (evita el zoom de iOS).
- **Barra inferior fija** (ancho completo, blanca, esquinas superiores redondeadas) con las 5 secciones principales: Overview, Documents, Chats (Conversations), Assistant y Widget. Cada pestaña lleva icono y etiqueta; la activa tiene una píldora lima pálida detrás del icono.
- **Menú lateral (drawer)** que se abre con el botón de hamburguesa del encabezado y se cierra con la X o tocando fuera. Contiene las herramientas: Test my bot, Uncovered questions, Usage, Billing, Account, y Support abajo.
- **Tarjetas igual que en escritorio:** cards blancas (`#FFFFFF`); la oscura y la lima se mantienen. La sombra sigue la misma preferencia del usuario (sin sombra / typical / optimized). En el canvas cada pantalla móvil tiene el ajuste `shadow`.
- Conversaciones pasa de lista a detalle con botón atrás; en Widget & link el link público va primero (en el celular es lo que más se comparte).

**Versión tablet (834 px, iPad y tablets Android)** — canvas, fila «Tablet 1–10». Tamaños de pantalla: móvil < 640 px · tablet 640–1024 px · escritorio ≥ 1024 px.
- Pestañas de las 5 secciones arriba, como en escritorio, en su propia fila.
- Herramientas (Test my bot, Uncovered questions, Usage, Billing, Account, Support) en el menú lateral con hamburguesa, como en móvil.
- Tarjetas en 2–3 columnas según el contenido: KPIs de 2 en 2 o de 3 en 3; gráficos y listas largas a ancho completo; Conversations y Uncovered questions con lista y detalle lado a lado.
- Mismas cards blancas y misma preferencia de sombra (ajuste `shadow` en cada pantalla).

**Variante con cards blancas** — canvas, fila «Pro 1–10 (cards blancas)». Mismas 10 pantallas de escritorio; las cards neutras (`#F2F2F2`) pasan a blanco (`#FFFFFF`); la card oscura (`#262626`) y la lima se mantienen. Dentro de una card blanca, los elementos que eran blancos (botones circulares, burbujas del bot, avatar, vista previa del sitio) pasan a `#F2F2F2` para no perderse. Las pestañas, el riel y los botones del encabezado siguen en `#F2F2F2`.

**Variante con cards blancas + sombra** — canvas, fila «Pro 1–10 (cards blancas + sombra)». Igual a la anterior, con sombra en todas las cards (blancas, oscura y lima), tomada de [Designing Beautiful Shadows in CSS](https://www.joshwcomeau.com/css/designing-shadows/) (Josh W. Comeau). Por defecto usa la sombra *typical*: `0 6px 6px hsl(0deg 0% 0% / 0.3)`, que es la sombra «tradicional» del artículo. El ajuste `shadow` de cada pantalla permite cambiar a la sombra *optimized* (5 capas): `0 1px 1px`, `0 2px 2px`, `0 4px 4px`, `0 8px 8px` y `0 16px 16px`, todas en `hsl(0deg 0% 0% / 0.075)`. Ambas usan desplazamiento horizontal 0, igual que el resto de sombras del sistema (una sola fuente de luz, desde arriba). En el canvas, el selector también tiene `small`, `medium` y `large` (elevaciones del artículo), pero solo para comparar: al producto entran sin sombra, *typical* y *optimized*.

Pantallas:
- [x] Landing de lista de espera (v4 en el canvas, con modo «waitlist» / «live»).
- [ ] Chat (vista del cliente) con panel de fuentes.
- [ ] Vista de comparación con / sin RAG.
- [ ] Widget: burbuja flotante + ventana de chat (desktop y navegador móvil).
- [ ] Gestión de documentos, con la guía «Cómo preparar tus documentos» junto a la zona de carga.
- [ ] Configuración del negocio (incluye el canal de contacto).
- [ ] Selector de negocio de demo.
- [ ] Selector de idioma ES / EN en la landing, el panel y el widget.

Estados: vacío · cargando · error · "no está en los documentos" · fuera de tema. Versiones mobile y desktop, revisadas con los textos en inglés y en español.

**Hecho cuando:** todas las pantallas y estados están diseñados y aprobados.

### Fase 3 — Dominio + landing de lista de espera
- [x] Nombre elegido: **Askit**.
- [x] Dominio comprado: **askit.site** (Hostinger), por 1 año. Renovación: alrededor del 18–20 de octubre de 2027 (precio por anotar; se deja para después).
- [ ] Apuntar el DNS de askit.site a Vercel.
- [x] Diseño de la landing en **Lime / Neutral**: hero con el panel dentro de un móvil, tarjetas flotantes, sección Features con el panel dentro de una laptop y carrusel de 3 funciones, cómo funciona, comparación con un bot genérico, precio, FAQ y lista de espera. Tiene dos modos: `waitlist` (antes del lanzamiento) y `live` (CTA a la demo).
- [ ] Landing en **inglés y español** (`/es` y `/en`, selector de idioma, `hreflang`), con el eslogan en cada idioma: «Respuestas reales, 24/7.» y «Real answers, 24/7.».
- [ ] Landing: propuesta de valor con el eslogan «Respuestas reales, 24/7.», demo visual (gif o video corto), formulario de **nombre + correo**, mensaje de confirmación.
- [ ] Usar el kit de marca v1 (1.4): logo, favicon, íconos de app, `site.webmanifest` y etiquetas de `head.html` en `apps/web/public/`; imagen Open Graph con el eslogan. Falta agregar al kit la imagen Open Graph y el banner de LinkedIn en inglés (hoy solo están en español).
- [ ] Reutilizar la lista de espera de Xtrakto (formulario, validación y flujo); el guardado y el correo pasan por la API de Askit (ver 7).
- [ ] Checkbox de consentimiento + política de tratamiento de datos (Ley 1581 de 2012, habeas data), en ambos idiomas.
- [ ] Validación, sin duplicados, anti-spam (honeypot y rate limit).
- [x] Aviso a los inscritos cuando esté lista: **un correo** (vía Resend), en el idioma con que se inscribió.
- [x] Formulario con campo opcional **tipo de negocio**.

**Hecho cuando:** la landing está publicada en el dominio y guarda inscripciones.

**Justo después de la Fase 3 — cuenta de Polar.sh:** Polar pide la landing publicada para aprobar la cuenta de vendedor, así que la solicitud se hace en cuanto la landing esté en línea.
- [ ] Solicitar la cuenta de vendedor en Polar.sh con la landing publicada; confirmar que la aprueba desde Colombia y cómo paga (transferencia o PayPal).
- Corre en paralelo con la Fase 4; tiene que estar aprobada antes de construir el checkout (Fase 8).

### Fase 4 — Ingesta de documentos
- [ ] Subida de PDF, TXT, MD, DOCX, PPTX, XLSX y CSV, y pegado de texto.
- [ ] Un extractor por formato detrás de una interfaz común (`extract(file) → [bloques con texto + ubicación]`).
- [ ] Extracción de texto → chunking según formato (sección 5.4; tamaño y solapamiento por medir) → embeddings → guardado con `business_id`.
- [ ] Detectar PDF escaneados sin texto y marcarlos con error.
- [ ] Estado visible: pendiente / procesando / listo / error.
- [ ] Límite de **10 MB en total por cuenta**, con documentos ilimitados mientras no se pase (ver 10.3).
- [ ] Guardar el archivo original en **Cloudflare R2** (bucket privado) para poder reindexarlo si cambia el fragmentado o el modelo de embeddings. Se borra al borrar el documento o la cuenta (Ley 1581).
- [ ] Validar el formato por extensión y por contenido real. Si sube un archivo no válido, mostrarle cuál es y qué formatos se aceptan.

**Hecho cuando:** un documento subido aparece como "listo" y sus fragmentos se pueden recuperar.

### Fase 5 — Chat con RAG y fuentes
- [ ] Recuperación top-k filtrada por `business_id`.
- [ ] Respuesta con citas clicables (documento + fragmento).
- [ ] Preguntas sugeridas.
- [ ] Modo comparación **con / sin RAG** lado a lado.
- [ ] Streaming de respuesta (opcional).

**Hecho cuando:** una pregunta documentada se responde correctamente con su fuente visible.

### Fase 6 — Guardrails
- [ ] Umbral de similitud.
- [ ] Respuesta para "del tema, pero no documentado", con el canal de contacto del negocio si está configurado (sección 6).
- [ ] Respuesta para "fuera de tema".
- [ ] Validación de citas.
- [ ] Prueba de aislamiento entre negocios.

**Hecho cuando:** la pregunta de los dinosaurios y una política inexistente se rechazan sin inventar nada.

### Fase 7 — Evaluación + demo pública
- [ ] Set de ~30 preguntas con respuesta esperada, **en inglés y en español**: fáciles, ambiguas, sin respuesta, fuera de tema e intentos de mezclar negocios.
- [ ] Métricas por pregunta: ¿respuesta correcta?, ¿fuente pertinente?, latencia, tokens, costo.
- [ ] Script repetible para comparar configuraciones (chunking, top-k, modelo).
- [ ] Registro e inicio de sesión con **Clerk** (requerido para entrar a la demo).
- [ ] Demo con *La Terraza* solo para usuarios registrados; límite de **10 consultas por día por usuario registrado** (y rate limit por IP como respaldo); documentos fijos; interfaz, saludo y preguntas sugeridas en ambos idiomas; panel de administración protegido. Ojo: este límite es **distinto** del tope de 10 preguntas diarias del chat de prueba del dueño del plan Pro (ver 10.3).
- [ ] **Documento de despliegue a producción** (`DEPLOYMENT.md`, aparte de este plan). Se crea en el primer despliegue a producción (esta fase) y se actualiza en la Fase 8. Ver 7.3.

**Hecho cuando:** hay resultados medidos y la demo pública está en línea.

### Fase 8 — SaaS: registro, suscripción y panel del cliente
- [ ] Cuenta de vendedor en **Polar.sh** aprobada (se tramita justo después de la Fase 3, porque requiere la landing publicada).
- [ ] Checkout del plan **Pro** vía Polar desde la misma cuenta de Clerk + webhooks que activan/desactivan el acceso.
- [ ] CTA en la demo: «Crea tu asistente» → registro → pago.
- [ ] Panel del cliente: crear su negocio, subir documentos, configurar nombre y saludo (en ambos idiomas), probar su bot.
- [ ] Canal para los clientes del negocio: **link público** (`askit.site/c/<negocio>`) + **widget embebible** para sitios web (`<script>`). Ver 5.5.
- [ ] Panel: copiar el snippet del widget, configurar dominios permitidos y apariencia.
- [ ] Panel: selector de sombra de las tarjetas en Account (sin sombra / typical / optimized). Se guarda en la cuenta del usuario, se aplica con una variable CSS (`--card-shadow`) y cambia al instante, sin recargar.
- [ ] Límites del plan aplicados en el backend (10 MB, 2.000 preguntas/mes, 10 preguntas de prueba, bloqueo por spam). Ver 10.3.
- [ ] Términos de servicio y política de privacidad, en inglés y español.

**Hecho cuando:** un usuario nuevo puede registrarse, pagar, subir sus documentos y compartir su bot con un link.

### Fase 9 — Más negocios de demo
- [ ] Agregar 2 negocios ficticios reutilizando el mismo motor.
- [ ] Demostrar en video que no se mezclan.

### Post-MVP — Servicios
Ver sección 10.

---

## 9. Contenido para LinkedIn

**Patrón editorial:** problema real → qué probé → qué cambié → resultado visible → por qué importa.
**Alternar:** posts para personas no técnicas (dueños de negocio) y posts más técnicos (reclutadores y desarrolladores).
**Empezar pronto:** no esperar a terminar la app; el propio design system ya es contenido.

| Tema del post | Qué se muestra en el video |
|---|---|
| El problema | Chatbot genérico vs uno que consulta las políticas reales |
| Precio inventado | Sin RAG el modelo inventa un precio; con RAG muestra el real y su fuente |
| Qué es RAG | Una pregunta, los fragmentos encontrados y la respuesta, en palabras sencillas |
| Reducir respuestas inventadas | Pregunta sin respuesta en los documentos y cómo el sistema reconoce que no sabe |
| Fuera de tema | La pregunta de los dinosaurios y cómo se rechaza |
| Mejorar la recuperación | Misma pregunta con fragmentos poco relevantes vs con contexto útil |
| No mezclar negocios | Consulta al restaurante que nunca recupera la política de la clínica |
| Controlar costos | Tokens y costo por consulta con distintas configuraciones (mediciones reales) |
| Mejorar la velocidad | Tiempo de respuesta antes y después de una optimización |
| Diseñar una buena UI | Una persona no técnica carga documentos y prueba el asistente |

---

## 10. Modelo de negocio

### 10.1 SaaS (principal)

**Flujo:** landing → registro (Clerk) → demo con *La Terraza* → «Crea tu asistente» → pago (Polar, misma cuenta) → panel propio.

| Elemento | Decisión |
|---|---|
| Autenticación | **Clerk** (solo login) |
| Planes | **Un solo plan: Pro** |
| Cobro | **Polar.sh** (Merchant of Record) |
| Prueba gratis | **La demo** (*La Terraza*), con registro en Clerk para entrar y **10 consultas por día por usuario**. Sin trial: si le gusta, paga de una vez |
| Precio y límites | **19,99 USD/mes**. Límites en 10.3 |

**Por qué no Clerk Billing:** solo usa Stripe, y Stripe no acepta negocios en Colombia sin crear empresa en EE. UU. o Reino Unido. Además: solo USD, no maneja impuestos, no es MoR, no soporta 3D Secure (esos pagos fallan) y no permite reembolsos. Un MoR resuelve cobro e impuestos y paga a Colombia por transferencia o PayPal.

### 10.2 Servicios (complementarios)

No hace falta viralidad: una conversación con una empresa que tenga el problema vale más que muchos likes.

| Servicio | Qué incluye |
|---|---|
| Prueba de concepto | Adaptar el chatbot a los documentos de un negocio y comprobar si resuelve sus preguntas frecuentes |
| Implementación personalizada | Configurar fuentes, adaptar la apariencia y desplegar una versión para sus clientes |
| Mantenimiento y mejora | Añadir documentos, revisar respuestas incorrectas, evaluar calidad, controlar el costo de uso |

Los precios se definen después de validar el alcance con clientes potenciales (dependen del volumen de consultas, integraciones y requisitos de privacidad).


### 10.3 Plan Pro: precio, límites y protección

| Elemento | Decisión |
|---|---|
| Precio | **19,99 USD/mes** |
| Documentos | Ilimitados, mientras el total no pase de **10 MB** por cuenta |
| Formatos no válidos | Se rechazan con un mensaje que nombra el archivo y lista los formatos aceptados (PDF, TXT, MD, DOCX, PPTX, XLSX, CSV) |
| Preguntas de clientes | **2.000 al mes** (cálculo abajo) |
| Chat de prueba (Test my bot, del dueño) | No cuenta para el límite; tope de **10 preguntas por día** |
| Demo pública (*La Terraza*) | No es parte del plan Pro: es la prueba gratis. **10 consultas por día por usuario registrado** (Clerk). Es un límite distinto del chat de prueba: aquel es del dueño probando su propio bot; este es de cualquier usuario registrado probando *La Terraza* |
| Cuándo se reinician los límites | Los diarios (10 consultas de la demo, 10 del chat de prueba) a las **00:00 UTC**, igual para todos; el panel muestra esa hora en la zona horaria del usuario. El mensual (2.000) sigue el **ciclo de cobro de Polar** de la suscripción, no el mes calendario (decidido 2026-11-03) |
| Al llegar al límite | El chat se bloquea hasta el siguiente ciclo de facturación. El visitante ve «El chat no está disponible en este momento», sin el canal de contacto. El dueño recibe un correo y un aviso en el panel al **80 %** y al **100 %** |
| Spam | Bloqueo de **1 hora** (ver abajo) |

**Cálculo de las 2.000 preguntas** (precios consultados el 21-10-2026):
- **LLM:** DeepSeek V4.1 Flash cuesta 0,30 USD por millón de tokens de entrada y 1,20 USD por millón de salida, en horario pico; fuera de pico cuesta la mitad. Una respuesta usa unos 4.000 tokens de entrada (prompt + fragmentos) y 300 de salida, así que sale a unos 0,0016 USD. 2.000 preguntas ≈ **3,2 USD/mes** en el peor caso. Las preguntas rechazadas por el umbral de similitud no llaman al LLM, así que cuestan 0.
- **Embeddings:** Voyage, dentro del plan gratis.
- **Polar:** el plan Starter cobra 5 % + 0,50 USD, más 1,5 % si la tarjeta no es de EE. UU., es decir ≈ 1,80 USD por cobro. A eso se suman los costos de pago a Colombia (2 USD/mes, más 0,25 % + 0,25 USD por pago y hasta 1 % de conversión de moneda).
- **Resultado:** de 19,99 USD quedan ≈ 18 USD; menos 3,2 de LLM, ≈ **15 USD de margen por cliente** antes de la infraestructura fija (Railway, Neon, Vercel), que se reparte entre todos.
- Se revisa con los tokens reales medidos en la Fase 7.

**Protección contra spam en el chat:**
- **Qué cuenta como spam:** más de ~8 mensajes por minuto, o el mismo mensaje 3 veces seguidas. Los umbrales se ajustan con uso real.
- **Bloqueo:** 1 hora, aplicado a la vez sobre todos los identificadores disponibles.
  - **Visitante del widget o del link** (anónimo): un ID de visitante firmado por el servidor y guardado en el navegador (cookie), más la IP.
  - **Usuario de la demo:** su ID de Clerk, más la IP.
- **La IP sola no basta**, y se bloquea con un umbral más alto: muchas personas comparten IP (el wifi del restaurante, una red móvil), y bloquear solo por IP afectaría a clientes legítimos. Combinar ID de visitante, cuenta e IP es lo más seguro: borrar cookies no basta para saltarse el bloqueo, y una IP compartida no bloquea a todos.
- Los mensajes bloqueados no cuentan para el límite de 2.000.

---

## 11. Decisiones abiertas

- [x] Nombre del proyecto: **Askit**. Dominio comprado: **askit.site**.
- [x] Negocio de demo para v1: **restaurante** (*La Terraza*).
- [x] Stack: **Opción A** — Next.js + Python/FastAPI.
- [x] LLM: **DeepSeek** (por ahora).
- [x] Modelo de embeddings: **Voyage `voyage-4`** (plan B: Gemini Embedding, free tier).
- [x] Hosting: frontend en **Vercel** (dominio en Hostinger con DNS a Vercel), Python en **Railway**, Postgres en **Neon**.
- [x] Idioma: **inglés y español**, tanto la app como el contenido. **Todo lo que ve una persona va en los dos idiomas** (ver 5.6, 2026-11-03). El bot responde en el idioma en que le preguntan (Voyage es multilingüe; incluir preguntas en ambos idiomas en el set de evaluación).
- [x] Campo opcional **tipo de negocio** en la lista de espera: sí.
- [x] RAG: **mixto** — framework para la ingesta, consulta a mano (ver 7.2).
- [x] Modelo: **SaaS** con un solo plan; login con **Clerk**.
- [x] Proveedor de cobro (MoR): **Polar.sh**.
- [x] Nombre del plan: **Pro**.
- [x] Precio del plan Pro: **19,99 USD/mes**. Límites en 10.3; se revisan con los costos reales de la Fase 7.
- [x] Prueba: **la demo pública es la prueba gratis**; sin trial. Si le gusta, paga de una vez.
- [x] Herramienta para los diseños de UI: canvas de diseño de Claude («Askit UI concept»).
- [x] Design system de la app: **Lime / Neutral** (modo claro). Tokens en la Fase 1.
- [x] La landing también usa **Lime / Neutral** (la v4 dark queda descartada).
- [x] Panel Pro: **cards blancas**; el usuario elige la sombra con un control de 3 opciones: **sin sombra**, ***typical*** y ***optimized***.
- [x] Sombra predeterminada de las tarjetas: **sin sombra**.
- [x] Al llegar al límite de preguntas: **el chat se bloquea** y se avisa al dueño (ver 10.3).
- [x] El chat de prueba **no cuenta** para el límite; tiene su propio tope de **10 preguntas**.
- [x] Las 10 preguntas de prueba son **por día**.
- [x] Tono del bot: **neutro y breve**.
- [x] Widget y link público con **color y logo** de cada negocio.
- [x] Móvil: la barra inferior lleva las 5 secciones principales; las herramientas (incluidos Account y Support) van en un menú lateral con botón de hamburguesa.
- [x] Repositorio: **monorepo** `askit` sin Turborepo ni Nx — `apps/web` (Next.js + TS, Vercel), `apps/api` (Python + FastAPI, Railway), `docs/`, `eval/`, `README.md` (ver 7.4). *(2026-11-02)*
- [x] Correo: **Resend** (ver 7.3). *(2026-11-02)*
- [x] Guía **«Cómo preparar tus documentos»**: sí, junto a la zona de carga (ver 5.4). *(2026-11-02)*
- [x] Límite de la demo de *La Terraza*: **10 consultas por día por usuario registrado**; distinto del tope del chat de prueba del dueño (ver 10.3). *(2026-11-02)*
- [x] Canal de contacto: cuando el bot no sabe algo del tema, **ofrece el canal del negocio** si está configurado; con el límite mensual alcanzado el chat se bloquea sin mostrarlo (ver sección 6). *(2026-11-02)*
- [x] Logo: **«Bot burbuja»** (opción 21) y kit de marca v1 aprobados (ver 1.4). *(2026-11-02)*
- [x] Eslogan: **«Respuestas reales, 24/7.»** *(2026-11-02)*
- [x] Eslogan en inglés: **«Real answers, 24/7.»** *(2026-11-03)*
- [x] Cuenta de Polar.sh: se tramita **justo después de la Fase 3**, porque requiere la landing publicada. *(2026-11-02)*
- [x] Design system con **modo oscuro**; el claro sigue predeterminado; tema claro / oscuro / sistema (ver 1.5). *(2026-11-03)*
- [x] Solo la **API** toca la base de datos, incluida la lista de espera; todos los correos salen desde la API (ver 7). *(2026-11-03)*
- [x] Archivos originales en **Cloudflare R2** (bucket privado), borrados con el documento o la cuenta (ver 7 y Fase 4). *(2026-11-03)*
- [x] **Row-Level Security** en Postgres como segunda barrera del aislamiento por negocio (ver 7). *(2026-11-03)*
- [x] Límites diarios a las 00:00 UTC; límite mensual según el ciclo de cobro de Polar (ver 10.3). *(2026-11-03)*
- [ ] Precio de renovación del dominio askit.site: se deja para después.
- [ ] Dónde elige el usuario el tema claro / oscuro / sistema (propuesta: Account → Apariencia) y si la landing y el widget también lo ofrecen.

---

## 12. Registro de cambios

- **2026-11-03 (v31)** — Fase 1 (design system) terminada: Carlos aprobó la página de referencia. `main` del repo `askit` en `e51fca6`, con tokens en claro y oscuro, componentes base y página de referencia bilingüe en `/[locale]/design-system`. Estado del documento: en desarrollo. Siguen abiertos dónde elige el usuario el tema; el kit de marca en `public/` queda en la Fase 3.
- **2026-11-03 (v30)** — Decisiones de arquitectura (Carlos las delegó; detalle en `askit-architecture-rules.md`, sección 21). Las que afectan el producto: solo la API toca la base de datos, incluida la lista de espera, y todos los correos salen desde la API (7, 7.3); los archivos originales se guardan en Cloudflare R2 privado para poder reindexarlos y se borran con el documento o la cuenta (7, 7.3, Fase 4); Row-Level Security en Postgres como segunda barrera del aislamiento (7); los límites diarios se reinician a las 00:00 UTC y el mensual sigue el ciclo de cobro de Polar (10.3). Nueva referencia a las reglas de arquitectura en 7.4.
- **2026-11-03 (v29)** — Design system con modo oscuro (nueva 1.5): valores de cada token en claro y oscuro, la tarjeta destacada pasa a clara en oscuro y el lima no cambia. El claro sigue predeterminado; tema claro / oscuro / sistema vía `data-theme`, ya implementado en la rama `fase-1-design-system`. Queda abierto dónde elige el usuario el tema.
- **2026-11-03 (v28)** — Eslogan en inglés aprobado: «Real answers, 24/7.» (encabezado, 1.4, 5.6, Fase 3 y sección 11). Queda como tarea agregar al kit de marca la imagen Open Graph y el banner de LinkedIn en inglés.
- **2026-11-03 (v27)** — La app soporta inglés y español, y todo lo que ve una persona va en los dos idiomas. Nueva sección 5.6: qué se traduce, cómo se elige el idioma (rutas `/es` y `/en`, idioma de la cuenta, idioma del navegador en el widget), contenido del dueño en los dos idiomas, documentos en un solo idioma con respuesta multilingüe e implementación con archivos de traducción. Ajustes en 5.1, sección 6 (rechazos en inglés), Fase 1, Fase 2 (selector de idioma), Fase 3 (landing bilingüe), Fases 7 y 8, 7.3 (Clerk, Polar, Resend) y sección 11. El eslogan en inglés sigue sin aprobar y ahora hace falta para la landing.
- **2026-11-02 (v26)** — Decisiones del 2026-11-02: monorepo `askit` sin Turborepo/Nx (nueva 7.4; Root Directory de Vercel y Railway en 7.3); correo con Resend; guía «Cómo preparar tus documentos» junto a la zona de carga, con el orden de formatos recomendado (5.4); límite de la demo de *La Terraza* de 10 consultas por día por usuario registrado, distinto del chat de prueba del dueño (Fase 7, 10.1, 10.3); el canal de contacto deja de ser opcional cuando el bot no sabe algo del tema y no se muestra con el límite mensual alcanzado (sección 6, módulo D, Fase 6). Se elige el logo «Bot burbuja» (opción 21 de 25) y se entrega el kit de marca v1: logos SVG/PNG, favicon, íconos de app, botón del widget, sellos, imágenes para redes y guía de marca (nueva 1.4). Eslogan aprobado: «Respuestas reales, 24/7.». La verificación de Polar.sh pasa a justo después de la Fase 3 (requiere la landing publicada). Correcciones: fecha del encabezado, navegación de la Fase 2 para escritorio, tablet y móvil; el precio de renovación del dominio queda para después.
- **2026-10-21 (v25)** — Nueva tarea en la Fase 7 y sección 7.3: documento de despliegue a producción (`DEPLOYMENT.md`) con plataformas, configuración y variables de entorno de ejemplo.
- **2026-10-21 (v24)** — Precio sube a 19,99 USD/mes; sombra predeterminada: sin sombra; 10 preguntas de prueba por día. Design system documentado: espaciado, radios, bordes, sombras de UI, componentes base e iconografía (1.1–1.3).
- **2026-10-21 (v23)** — Versión tablet del panel Pro (10 pantallas de 834 px) y tamaños de pantalla definidos.
- **2026-10-21 (v22)** — El panel móvil usa las mismas cards blancas y la misma preferencia de sombra que el escritorio.
- **2026-10-21 (v21)** — Móvil: las secciones principales pasan a la barra inferior y las herramientas a un menú lateral con hamburguesa (reemplaza la pestaña More).
- **2026-10-21 (v20)** — Respuestas a decisiones abiertas: precio de 14,99 USD, límites del plan Pro (10 MB, 2.000 preguntas/mes, 10 de prueba), bloqueo por spam, chat bloqueado al llegar al límite, tono neutro y breve, theming por negocio, pestaña More en móvil, preguntas fuera de tema visibles aparte. Nueva sección 10.3.
- **2026-10-21 (v19)** — Nueva sección 6.1: las preguntas sin responder se registran, se agrupan y se le muestran al dueño para que las agregue a sus documentos. Barra inferior del panel móvil rediseñada como barra de pestañas con etiquetas.
- **2026-10-20 (v18)** — Cards blancas en el panel Pro. Nueva preferencia del usuario en Account: sombra de las tarjetas (sin sombra / typical / optimized).
- **2026-10-20 (v17)** — Variante del panel Pro con cards blancas y sombra (*typical* por defecto, *optimized* opcional).
- **2026-10-20 (v16)** — Variante del panel Pro de escritorio con cards blancas (10 pantallas).
- **2026-10-20 (v15)** — Landing rediseñada en Lime / Neutral, con el producto dentro de una laptop y un móvil; modos `waitlist` y `live`.
- **2026-10-20 (v14)** — Versión móvil del panel Pro (10 pantallas de 390 px).
- **2026-10-20 (v13)** — Nuevo design system Lime / Neutral para la app; diseños anteriores descartados. Panel Pro con 10 secciones diseñadas.
- **2026-10-19 (v12)** — Dirección visual elegida (dark grid, índigo `#4F5BFF`, Plus Jakarta Sans); tokens iniciales en la Fase 1; landing v4 diseñada.
- **2026-10-19 (v11)** — Módulo E: widget embebible solo para sitios web (script); apps móviles fuera del MVP.
- **2026-10-19 (v10)** — La demo requiere registro con Clerk; Clerk pasa a la Fase 7.
- **2026-10-19 (v9)** — Cobro con Polar.sh, plan Pro, la demo pública es la prueba gratis (sin trial).
- **2026-10-19 (v8)** — Visión SaaS: demo → registro (Clerk) → suscripción de un solo plan. Cobro vía Merchant of Record en lugar de Clerk Billing. Nueva Fase 8 (SaaS); más negocios de demo pasa a Fase 9.
- **2026-10-19 (v7)** — Nombre: Askit. Dominio comprado: askit.site. Fase 0 completa.
- **2026-10-19 (v6)** — RAG mixto: framework para ingesta, consulta a mano.
- **2026-10-19 (v5)** — Demo v1: restaurante. Idioma: inglés y español.
- **2026-10-19 (v4)** — Embeddings decididos: Voyage `voyage-4`.
- **2026-10-19 (v3)** — Frontend decidido en Vercel con dominio en Hostinger; costos de embeddings y recomendación cambiada a Voyage `voyage-4`.
- **2026-10-19 (v2)** — Formatos soportados ampliados (PDF, TXT, MD, DOCX, PPTX, XLSX, CSV); regla única de rechazo para todo lo que no esté en los documentos; decididos stack (opción A), LLM (DeepSeek) y hosting (Vercel/Hostinger, Railway, Neon); opciones de embeddings.
- **2026-10-19** — Versión inicial: objetivos, alcance, flujo, arquitectura, fases 0–8, plan de contenido y monetización.
