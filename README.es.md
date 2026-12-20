[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

# MANU 1.0.1 · Manual de usuario

MANU es un asistente de voz con ojos animados para NanoPi NEO v1 H3 y NanoHat OLED. Vosk procesa las órdenes locales en francés y Gemini Live permite conversar por Internet.

[**Descargar · PDF**](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-ES-v1.0.1.pdf)　·　[ZIP](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-v1.0.1.zip)　·　[GitHub Releases](https://github.com/s00r1/MANU/releases/tag/v1.0.1)

Imprime cuatro hojas A4 a una cara, en vertical y al 100 %. Dobla cada hoja por las dos líneas punteadas.

## Instalación y actualización

Usa Armbian Debian 13 Minimal (armv7l), Ethernet y una microSD de al menos 16 GB. Ejecuta estos comandos en la placa. El instalador puede reiniciarla.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Para actualizar, guarda una copia de los datos y la música. Ejecuta git pull --ff-only en el repositorio y repite el último comando. Comprueba el servicio y el audio. No publiques registros privados.

```bash
systemctl is-active manu
systemctl is-enabled manu
arecord -l
aplay -l
sudo journalctl -u manu -b -n 50 --no-pager
```

## 01 · Conoce a MANU

1. Con la placa apagada, coloca el NanoHat. Conecta un micro USB y un adaptador Wi-Fi con modo de punto de acceso. Conecta un altavoz amplificado a la salida de audio.
2. Enciende la placa y espera a que aparezcan los ojos. La primera vez sigue el apartado 02. Después basta con esperar a que se conecte.
3. Di «Wesh Manu» o pulsa K3. Espera al punto de escucha, pregunta y haz una pausa.

## 02 · Conectar el Wi-Fi

1. Consigue una clave Gemini compatible en aistudio.google.com/apikey. Detén la radio y pulsa K1.
2. Escanea el QR de la pantalla o elige MANU-SETUP. Acepta la conexión sin Internet. Si no se abre el portal, escanea el nuevo QR o visita http://192.168.77.1.
3. Escribe el nombre y la contraseña de tu red. Añade la clave en Conversation. Guarda y pulsa K2. Los ojos vuelven mientras se conecta.

## 03 · Los tres botones

1. K1 abre los ajustes. Si suena la radio, baja su volumen diez puntos.
2. K2 cierra los ajustes y activa la escucha. Con la radio encendida, sube el volumen diez puntos.
3. K3 inicia una conversación en reposo o interrumpe la voz, el procesamiento, la radio o una alarma. Sal de los ajustes con K2.

## 04 · Entender la mirada

1. El punto parpadeante indica que puedes hablar. Haz una pausa al terminar o di «réponds» para pedir la respuesta ya.
2. Las cejas indican que MANU está pensando. Las barras siguen su voz. Si no te oye, pulsa K3.
3. «Stop Manu» o «Manu stop» termina la conversación. Una frase propia de parada en Conversation sustituye a las dos.

## 05 · Elegir la voz

1. En K1 → Voix et volume, elige la voz Gemini y el idioma. Lee el ejemplo de cada estilo.
2. Banlieue / verlan usa jerga francesa. Franco-arabe mezcla francés y expresiones árabes. Ajusta la intensidad, el carácter y la entonación.
3. En Rythme et façon de parler elige la altura, el ritmo y la longitud de las respuestas. Personaliza el humor y el sarcasmo. Guarda y pulsa K2.

## 06 · Velocidad de voz

1. El idioma, el registro, la intensidad, el carácter, la entonación, la altura y el ritmo determinan la velocidad inicial.
2. Ajusta Vitesse de parole entre el 70 y el 140 %. Al 100 % se conserva la velocidad original. Prueba el 90 % para explicaciones.
3. Guarda antes de cambiar de estilo. Cada combinación recuerda su valor. El perfil personal tiene prioridad. La velocidad de la radio no cambia.

## 07 · Perfiles de voz

1. En Conversation elige Profils vocaux. Con el consentimiento de la persona, inicia el aprendizaje en Personnes y sigue las instrucciones en silencio.
2. Si hay dudas, MANU puede usar el perfil de invitado. Apaga la música, habla sin interrupciones y repite el entrenamiento si hace falta.
3. Personaliza voces y preferencias. Gestiona el historial y los recuerdos en los ajustes avanzados. En grupo, hablad por turnos.

## 08 · Sonido y pantalla

1. En Audio et matériel selecciona el micrófono USB y la salida de audio. Empieza con el volumen bajo. La prueba reproduce una grabación breve.
2. Separa el altavoz del micro. Baja la ganancia si MANU se interrumpe solo o súbela poco a poco si no te oye.
3. Ajusta por separado la voz, las alarmas y la radio. En Visage configura la forma de los ojos, el brillo, el parpadeo y la expresión.

## 09 · Alarmas y avisos

1. Revisa la zona horaria en Heure et réveils. «Mets un minuteur de huit minutes» inicia un temporizador de ocho minutos.
2. Con audio directo prueba «Recuérdame revisar el expediente el 20 de diciembre de 2027 a las 11:25». Comprueba fecha, texto y repeticiones.
3. K3 detiene la alarma. «Encore cinq minutes» la aplaza. Mantén la placa encendida y usa una segunda alarma para citas importantes.

## 10 · Radio y música

1. Pide una emisora por nombre, estilo, país o idioma. Prueba «Mets une radio de jazz au Japon». Gestiona favoritos y archivos locales en Musique.
2. Si falla, acepta otra emisora. Di «Wesh Manu», espera a que baje el volumen y di «coupe la radio», o pulsa K3.
3. «Baisse ta voix» baja la voz de MANU. «Baisse le son» baja la fuente activa. Durante la radio usa K1 y K2.

## 11 · Buscar en Internet

1. Indica lugar y fecha. En audio directo pregunta «¿Lloverá en Nantes el sábado?» o pide noticias de tu equipo.
2. Pide la fuente y la fecha. Los resultados pueden estar desactualizados o contener errores.
3. Prueba «Mañana a las ocho, dime el tiempo y las noticias y pon RTL2». Comprueba la programación. Los datos se consultan al ejecutarla.

## 12 · Resolver problemas

1. Si no responde, pulsa K3 y prueba el audio. En Diagnostic revisa la red, la clave y la cuota. Si cambió la red, repite el apartado 02.
2. Si la pantalla está negra, comprueba la alimentación. Desconéctala antes de recolocar el NanoHat. Pide que revisen el servicio y el bus I²C.
3. MANU-SETUP está abierto por defecto. Quien esté cerca puede acceder al historial y los ajustes. Ciérralo con K2 y evita datos sensibles.

## 13 · Cambiar de idioma

1. Di «Parle en espagnol» para pasar al español y «Reviens au français» para volver al francés. Fija el idioma inicial en Langue de réponse.
2. Pide español de México o árabe de Marruecos. La precisión de las variantes depende de Gemini.
3. Para traducir una vez, pide «Traduce buenas noches al italiano». Así conservas el idioma de la conversación.

## 14 · Hablar en español

1. Profils vocaux identifica a la persona y transcribe el francés en la placa. Gemini recibe texto y puede responder en español.
2. Para hablar en español, abre K1 → Conversation → Reconnaissance → Audio direct. Guarda y pulsa K2. Gemini recibe el audio y se suspende la identificación local.
3. Las órdenes locales siguen en francés. Si falla una variante, prueba el idioma estándar. K3 funciona sin hablar.

## 15 · Crear una rutina

1. En Heure et réveils elige la hora, los días, la repetición y el volumen de la alarma.
2. Combina hasta 12 pasos con timbre, mensaje, tiempo, pausa, chiste, noticias, pregunta, música o fin de reproducción.
3. Programa una prueba para dentro de dos minutos. Comprueba que se oye. La voz en línea necesita Internet y una clave válida. K3 detiene la alarma.

## 16 · Proyecto y ayuda

1. Tras pulsar K2, escanea este código o escribe la dirección para consultar el proyecto y sus actualizaciones.
2. Al pedir ayuda, indica la versión y los botones pulsados. Omite claves, contraseñas y conversaciones privadas.

[https://github.com/s00r1/MANU](https://github.com/s00r1/MANU)

[MIT](LICENSE) · [CHANGELOG](CHANGELOG.md)
