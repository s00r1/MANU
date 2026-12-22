[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

![MANU · Una mirada, una voz, tres botones](docs/manu.svg)

<p align="center">
  <a href="https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-ES-v1.0.4.pdf"><b>Descargar el manual · PDF A4</b></a>　·　
  <a href="#installation">Instalación</a>　·　
  <a href="#voix">Voz y velocidad</a>　·　
  <a href="#aide">Solución de problemas</a>　·　
  <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <img alt="Versión 1.0.4" src="https://img.shields.io/badge/MANU-1.0.4-006D67">
  <img alt="Procesador Allwinner H3" src="https://img.shields.io/badge/ARMv7-H3-163751">
  <a href="https://github.com/s00r1/MANU/actions/workflows/tests.yml"><img alt="Pruebas de Python" src="https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg"></a>
</p>

### MANU 1.0.4 · Nombre del asistente, perfiles de voz y YouTube

[**Descargar el manual (PDF)**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-ES-v1.0.4.pdf) · [Leer en línea](docs/guides/MANU-Guide-ES-v1.0.4.pdf) · [Descargar MANU (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [Todos los manuales (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip) · [Versión 1.0.4](https://github.com/s00r1/MANU/releases/tag/v1.0.4)

En **K1 → Conversation** puedes cambiar el nombre de MANU, definir instrucciones comunes con prioridad y ver a quién reconoció MANU en la última petición. Para escuchar una canción en YouTube, pide el título y menciona al artista.

**«Wesh Manu, mañana a las ocho dime qué tiempo hará en Nantes y luego pon la radio».**

MANU es un compañero de voz francófono para **NanoPi NEO v1 H3**. NanoHat OLED le da una mirada expresiva. Un punto parpadea cuando escucha, levanta las cejas cuando piensa y una onda sigue su voz. Después de configurar la placa puedes guardar el móvil.

Vosk reconoce la activación y las órdenes locales en la placa. La conversación y la síntesis de voz en línea usan Gemini Live. Necesitas Internet y una clave compatible.

> **¿Ya tienes MANU instalado?** Empieza por [los tres botones](#boutons). Si lo vas a regalar, imprime el [manual de bolsillo](docs/guides/MANU-Guide-ES-v1.0.4.pdf) en A4 vertical, a una cara y al 100 %. Dobla cada hoja por las dos líneas punteadas sin recortar. El panel 16 contiene el QR del repositorio y su dirección completa. Lee los 16 paneles de izquierda a derecha con la hoja desplegada.

<a id="boutons"></a>
## Todo con tres botones

| Botón | Uso diario | Mientras suena la radio o YouTube |
|:---:|---|---|
| **K1** | Cerrar la conversación y abrir los ajustes | Volumen −10 puntos |
| **K2** | Salir de los ajustes, conectar al Wi-Fi y escuchar | Volumen +10 puntos |
| **K3** | En reposo, iniciar una conversación. En actividad, detener la conversación o la alarma | Detener la reproducción |

**Para hablar**, di «Wesh Manu» o pulsa K3. Espera al punto de escucha. Basta una pausa natural. Si hace falta, termina con «réponds». Para interrumpir, di **«Stop Manu»** o **«Manu stop»**. Una frase propia en K1 sustituye a ambas. MANU espera cerca de un segundo tras una respuesta breve y hasta 2,2 segundos si la frase queda incompleta. Audio direct usa la [detección de fin de voz de Gemini](https://aistudio.google.com/docs/live-api/capabilities). Si hay eco o ruido, K3 actúa en el dispositivo.

> Para una lectura completa, pide «Lee todo el texto hasta la última palabra». Deja que MANU termine o interrumpe con K3. La señal opcional «réponds» va al final de tu pregunta. Si se pierde la conexión, indica el último fragmento que oíste para continuar.

### Ejemplos para probar

| Tema | Dile a MANU… |
|---|---|
| Conversación | «Explícame las mareas como si tuviera diez años». |
| Memoria personal | «Recuerda que mi emisora favorita es FIP». |
| Temporizador | «Pon un temporizador de ocho minutos». |
| Recordatorio | «El 20 de diciembre de 2027 a las 11:25 recuérdame retomar el expediente de las visitas». |
| Alarma | «Despiértame mañana a las siete». Luego «Cinco minutos más». |
| Búsqueda | «Busca las últimas noticias del FC Nantes. ¿De cuándo son los artículos?» |
| Tiempo | «¿Lloverá en Marsella el domingo por la mañana?» |
| Radio mundial | «Pon una radio de rap francés» o «Busca jazz en Japón». |
| Voz | «Baja la voz». «Habla en inglés». «Pasa al modo francoárabe». |
| Mirada | «Guíñame un ojo». |

Con la radio encendida, di «Wesh Manu», espera a que baje el volumen y da la orden en siete segundos. «Baisse le son» controla la fuente activa. «Baisse ta voix» ajusta la voz de MANU. Si falla la emisión, acepta otra emisora o cambia de género.

**Para escuchar una canción concreta en YouTube**, di en francés «Fais-moi écouter Papaoutai de Stromae sur YouTube». MANU reproduce una sola canción y vuelve al modo de espera. K1 baja el volumen de la música, K2 lo sube y K3 detiene la reproducción. Si el reconocimiento de voz local en francés no entiende bien el título, prueba el modo **Audio direct** de Gemini.

Si ya tienes MANU, actualiza el código y vuelve a ejecutar `sudo bash install.sh` para instalar `yt-dlp` y `mpv`. Necesitas conexión a Internet. MANU envía los términos de búsqueda a YouTube sin iniciar sesión con una cuenta personal. Reproduce en línea el audio de vídeos públicos sin guardar una copia de la canción. Algunos vídeos no están disponibles.

<a id="installation"></a>
## Instalar en una placa nueva

### 1 · Reunir el material

| Elemento | Configuración prevista |
|---|---|
| Placa | FriendlyELEC NanoPi NEO de primera generación, Allwinner H3, ARM de 32 bits |
| Sistema | Armbian Debian 13 Trixie Minimal, arquitectura `armv7l` |
| Pantalla | NanoHat OLED, SSD1306 en I²C0 y botones K1, K2, K3 |
| Audio | Micrófono USB y altavoz amplificado con jack de 3,5 mm o dispositivos ALSA compatibles |
| Red | Ethernet para instalar y adaptador Wi-Fi Linux con modo de punto de acceso `nl80211` |
| Otros | Alimentación estable, microSD de 16 GB o más y móvil con navegador |

Descarga la imagen de [NanoPi NEO H3](https://armbian.com/boards/nanopineo) y sigue la [guía de inicio de Armbian](https://docs.armbian.com/User-Guide_Getting-Started/). Monta el NanoHat sin alimentación. Conecta Ethernet, el micro y el adaptador y enciende la placa. Completa la configuración de Armbian por consola o SSH.

### 2 · Instalar el software

Comprueba que `uname -m` indique `armv7l` y `cat /etc/os-release` muestre Debian 13. El instalador comprueba el modelo y puede reiniciar el NanoPi para activar I²C y el códec analógico.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

El script instala las dependencias, crea el entorno Python en `/opt/manu/venv`, descarga los modelos Vosk y activa [manu.service](manu.service). Al arrancar, comprueba `systemctl is-active manu`.

### 3 · Conectar desde el móvil

1. Antes de desconectarte de Internet, consigue una [clave Gemini en Google AI Studio](https://aistudio.google.com/apikey). Consulta las cuotas y condiciones del modelo Live en tu cuenta.
2. Si está sonando la radio o una canción de YouTube, detén la reproducción con K3. Pulsa **K1**. Cuando el portal esté listo, un QR sustituirá a los ojos. Escanéalo, confirma **MANU-SETUP** y mantén la conexión sin Internet. También puedes elegir la red en los ajustes Wi-Fi. Si la red tarda en aparecer, actualiza la lista Wi-Fi. Pulsa K1 de nuevo para reiniciar MANU-SETUP en otro canal.
3. El NanoPi genera ambos QR sin Internet. Si aparece la lista de redes, elige **MANU-SETUP**. Abre la notificación del portal o escanea el segundo QR. También puedes abrir **[http://192.168.77.1](http://192.168.77.1)** en el navegador.
4. Introduce los datos del Wi-Fi. Abre **Conversation**, añade la clave y pulsa **Enregistrer les réglages**.
5. Pulsa **K2**. Desaparece el QR, vuelven los ojos y MANU se conecta a tu red. Prueba «Quelle heure est-il ?».

> [!WARNING]
> El portal local está abierto por defecto, sin contraseña ni código. Cualquier persona cercana puede consultar el historial y cambiar la configuración. Úsalo en privado y ciérralo con K2 al terminar. Nunca publiques claves, copias de seguridad ni archivos de configuración.

<a id="voix"></a>
## Una voz a tu ritmo

En **K1 → Voix et volume** elige primero el estilo y el carácter. El control **Vitesse de parole** se adapta a tus elecciones. Ajústalo del **70 al 140 %** en pasos del 1 %. Guarda antes de cambiar de combinación.

| Ejemplo en francés | Entonación | Carácter | Velocidad sugerida¹ |
|---|---|---|---:|
| Banlieue / verlan | Expressive | Pote chambreur | 109 % |
| Pédagogique | Posée | Professeur patient | 78 % |
| Sportif | Dynamique | Commentateur sportif | 122 % |

¹ Con intensidad «Très marqué», altura «Grave» y ritmo «Variable et naturel». Idioma, registro, intensidad, altura, ritmo, entonación y carácter forman una combinación. Si ajustas la primera al 95 %, las otras dos conservan su velocidad. Elige los mismos siete valores para recuperar el 95 %.

El **100 %** mantiene la duración original. [El motor de audio](manu/tempo.py) usa libsonic para cambiar la duración sin alterar la altura. Procesa respuestas, anuncios y saludos. La radio y los tonos de alarma conservan su velocidad. Las pausas y la dicción de Gemini varían entre respuestas.

### Cambiar de idioma hablando

> **Tú** · Habla en árabe.<br>
> **Tú** · Ahora habla en árabe marroquí.<br>
> **Tú** · ¿Cómo estás hoy?<br>
> **Tú** · Vuelve al francés.

El cambio dura esta conversación. Elige **Langue de réponse** en K1 para fijar el idioma inicial. Puedes pedir variantes fuera del menú, aunque el vocabulario y la precisión regional pueden variar. «Traduce esta palabra al inglés» pide una sola traducción. **Franco-arabe** mantiene el francés como base.

- **Preguntas en francés** · Mantén Profils vocaux. MANU transcribe en francés y responde en el idioma elegido.
- **Quieres hablar en otro idioma** · En Conversation elige Audio direct, guarda y pulsa K2. El audio del micro se envía a Gemini y la identificación local se suspende durante la conversación.

### Ajustes avanzados

- **Personnalité** · 24 registros, 22 entonaciones y 23 caracteres. Ajusta humor, sarcasmo, calidez, energía, curiosidad, iniciativa, empatía, formalidad y espíritu juguetón.
- **Personnes** · Escribe un nombre en **K1 → Conversation → Nouvelle personne**, guarda y pulsa **K2**. La persona da su consentimiento de viva voz y repite las tres frases en francés que le propone MANU. **Profils vocaux** transcribe cada pregunta en francés en el dispositivo y envía el texto a Gemini. Si hay dudas, se usa el modo invitado. La memoria privada queda separada de la conversación grupal. Di en francés «Crée-moi un profil» o «Apprends ma voix». MANU comprueba primero si reconoce tu voz. Si ya aparece tu nombre, selecciónalo en **Profils** y marca **Enregistrer la voix au prochain K2**. Guarda y pulsa **K2** para volver a registrar tu voz sin duplicar el perfil.
- **Conversation** · En **Nom de l’assistant**, cambia Manu por **Léo** y guarda. Comprueba las frases de activación y parada que aparecen y pulsa K2. Por defecto, di «Wesh Léo» o «Léo» para activarlo y «Stop Léo» o «Léo stop» para detenerlo. Las frases personalizadas sustituyen las variantes correspondientes. Las indicaciones de **Instructions personnalisées pour tous** tienen prioridad sobre el personaje y las instrucciones individuales.
- **Audio et matériel** · Prueba micro y altavoz. Ajusta ganancia, umbral de ruido y volúmenes. El altavoz con jack debe ser amplificado. El USB puede servir solo para alimentarlo.
- **Visage** · Previsualiza los ojos y ajusta forma, expresividad, parpadeo y brillo.
- **Musique** · Configura emisoras y archivos locales. La búsqueda por nombre, idioma, género y país depende de Radio Browser y de los flujos disponibles.
- **Heure et réveils** · Verifica zona horaria, hora, fecha, repeticiones y acciones. Combina hasta 12 pasos con avisos, tiempo, noticias, música, pausas y parada. Revisa cada programación confirmada.
- **Diagnostic** · Consulta dispositivos, red, almacenamiento y servicio. Las claves de reserva pueden sustituir a otra si falla. Siguen vigentes las cuotas compartidas.

## Qué funciona en local

| En el NanoPi | Con Internet |
|---|---|
| Ojos OLED, botones y portal K1 | Conversación y voz Gemini Live |
| Activación y órdenes locales | Búsquedas, noticias y tiempo |
| Reloj, activación de alarmas y señal sonora | Anuncios generados al activarse |
| Reproducción de archivos locales | Búsqueda y reproducción de emisoras de radio y canciones de YouTube |

Las búsquedas públicas integradas no requieren otra clave. Los servicios reciben los términos necesarios. La cobertura, las fechas y la disponibilidad varían. Pide la fuente y verifica los datos importantes. Usa una alarma independiente para plazos críticos.

<a id="aide"></a>
## Solución de problemas

| Síntoma | Primera comprobación |
|---|---|
| No hay portal | Detén la reproducción con K3, pulsa K1, conéctate a MANU-SETUP y abre la dirección HTTP del panel 02. |
| No se activa por voz | Prueba K3 y el micro USB. Revisa la frase y la ganancia. |
| No reconoce mi voz | En el modo **Profils vocaux**, di una frase completa tras activar a MANU. Vuelve a **K1 → Conversation** para ver el resultado de la última comprobación. Si sigues en modo invitado, inténtalo a solas en un lugar tranquilo o selecciona **Voir ou réapprendre les voix**. |
| Canción no disponible en YouTube | Comprueba la conexión a Internet, indica el título y el artista o prueba otra versión de la canción. |
| Se corta la respuesta | Separa el micro del altavoz. Reduce la ganancia si el eco interrumpe la voz. |
| Falta la primera palabra | Comprueba el modo de espera del altavoz. MANU inserta unos 908 ms de silencio al abrir la salida jack. |
| Velocidad inesperada | Revisa el perfil y las siete opciones. Ejecuta `dpkg -s libsonic0` en la placa. |
| Pantalla negra | Verifica el servicio y revisa el montaje sin alimentación. Prueba el bus con `i2cdetect -y 0`. |
| Sin conversación en línea | Verifica Wi-Fi, fecha del sistema, clave y disponibilidad del modelo Live. |

<details>
<summary><b>Comandos de diagnóstico en la placa</b></summary>

```bash
systemctl is-enabled manu
systemctl status manu --no-pager
sudo journalctl -u manu -b -n 50 --no-pager
arecord -l
aplay -l
nmcli device status
timedatectl
```

Oculta los datos privados antes de compartir registros. El servicio se reinicia automáticamente si falla. [La comprobación de arranque](scripts/bootcheck.py) verifica la copia instalada antes de ejecutarla.

</details>

## Actualizar y colaborar

Desde la carpeta clonada en la placa y con Ethernet disponible, ejecuta `git pull --ff-only` y luego `sudo bash install.sh`. Si existe `settings.json`, el script guarda los ajustes en `/var/backups/manu`. Los modelos y la música quedan excluidos. Guarda una copia privada de tus archivos multimedia.

| Ruta | Función |
|---|---|
| [main.py](manu/main.py) · [local.py](manu/local.py) | Arranque, botones y reconocimiento local |
| [live.py](manu/live.py) · [tempo.py](manu/tempo.py) | Conversación, interrupciones y audio en tiempo real |
| [languages.py](manu/languages.py) · [styles.py](manu/styles.py) · [personality.py](manu/personality.py) | Instrucciones vocales, estilos y herencia de preferencias |
| [home.html](manu/home.html) · [portal.py](manu/portal.py) | Portal móvil y ajustes avanzados |
| [internet.py](manu/internet.py) · [radio.py](manu/radio.py) | Búsquedas y multimedia |
| [alarms.py](manu/alarms.py) · [scenarios.py](manu/scenarios.py) | Programación y secuencias de acciones |
| `/var/lib/manu` | Datos privados, modelos y música |

Para probar en Linux, instala `libsonic0` y ejecuta estos comandos desde la raíz del repositorio.

```bash
bash -n install.sh
python3 -m compileall -q manu
python3 -m unittest discover -v
```

La [batería de pruebas](.github/workflows/tests.yml) comprueba la memoria de velocidad, la duración y la altura de una señal procesada. Completa las pruebas con el micro, el jack y la pantalla físicos.

---

**MANU** · Proyecto de [s00r1](https://github.com/s00r1) · [Licencia MIT](LICENSE) · [Historial de cambios](CHANGELOG.md)

La licencia del repositorio cubre el código y la documentación del proyecto. Las dependencias, modelos descargados, servicios externos y emisiones de radio mantienen sus propias condiciones.
