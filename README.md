# iMandro

**Tu teléfono o tableta Android convertido en un panel de control para tu PC con Windows** — como un Stream Deck, pensado ante todo para trabajar en **Adobe Photoshop**: herramientas exactas, acciones, scripts, atajos de teclado, clics de ratón y apertura de programas, todo a un toque y por tu red local, **sin internet y sin cuentas**.

![El editor de iMandro en la PC](docs/editor.png)

![El panel de iMandro en el teléfono](docs/panel.png)

## Cómo funciona

- **En la PC** corre el programa de iMandro (Windows): guarda la configuración, atiende a los teléfonos y ejecuta lo que tocas. Se abre en **su propia ventana** y sigue trabajando en la bandeja del sistema aunque la cierres.
- **En el teléfono o la tableta** va el panel: una parrilla de botones grandes que tú diseñas desde el editor de la PC — páginas, columnas, colores, iconos y funciones a tu gusto.
- Cada teléfono se **empareja con un código de 6 dígitos** y tu permiso: ningún otro equipo de la misma Wi-Fi puede controlar tu PC.
- Conexión por **Wi-Fi local**; en Android también por **Bluetooth** y por **cable USB de emergencia**.
- La configuración vive en la PC: cualquier teléfono conectado a esa PC muestra el mismo panel. Cada equipo solo guarda sus ajustes propios (tema, posición de la barra de páginas, estilo, tamaño y vista de botones).

## Qué puede hacer cada botón

- Atajos de teclado (con Ctrl, Shift, Alt y Win combinados, también durante un clic de ratón).
- Las **70 herramientas de Photoshop** por su nombre interno exacto, **acciones** y **scripts JSX**.
- Clics de ratón (izquierdo, derecho, central, doble y rueda).
- Abrir programas o carpetas — con el botón **«Elegir aplicación…»**, que enseña la lista de aplicaciones instaladas en la PC.
- Volumen y teclas multimedia, comandos del sistema y cambio de página.
- Secuencias de varios pasos seguidos.

## Instalación

1. En la PC con Windows, instala **Instalar-iMandro-v2.7.exe** (está en la Release de esta versión).
2. En el teléfono Android, instala **iMandro-Android-v2.7.apk**; en la tableta, **iMandro-Touch-Android-v2.7.apk** (iMandro Touch, panel visual de Photoshop).
3. Abre iMandro en los dos equipos estando en la misma Wi-Fi, y empareja el teléfono con el código de 6 dígitos que enseña la PC.

## Novedades de la 2.7

- Actualización desde la misma aplicación: iMandro comprueba sola, como mucho cada 6 horas y solo si hay internet, si hay una versión nueva en las Releases de GitHub, y avisa con «Descargar ahora» / «Ahora no». Nada se descarga sin tu toque; «Ahora no» deja un punto ámbar en la fila, y «Buscar actualización» comprueba a mano. Descargar baja el instalador (PC) o el APK (teléfono) de la Release y lo abre para instalar encima.
- Botón «Quitar aviso de Photoshop» en el menú «PC y servidor» del editor: Photoshop 28 pregunta antes de ejecutar cada orden del teléfono y la tablet; el botón pone «WarnRunningScripts 0» en el archivo de ajustes de cada Photoshop detectado (con copia de seguridad y conservando el resto), detecta si ya está puesto y recuerda reiniciar Photoshop.
- Textos que no se aplastan en ninguna de las tres caras: en las filas estrechas el texto cede sitio sin partirse palabra por palabra, el nombre va en una o dos líneas con puntos suspensivos, la fecha se lee corta («23 dic, 01:55») y el botón o el estado baja a la segunda línea si no cabe. El botón «Nueva página» del editor, que salía con un estilo ajeno, es ahora un botón como los demás.
- Reporte de errores al repo: «Qué pasó» y «Qué esperabas», con la versión y el sistema añadidos solos (y Photoshop en la PC si se detecta); se abre en GitHub ya escrito o se copia, sin configuración ni datos personales.
- El editor de la PC organiza su columna izquierda como menús normales debajo de «Páginas del panel»: Copia de seguridad, Conexión, Emparejamiento, PC y servidor, Plantillas listas, Actualización, Reportar un error y Donaciones, cada uno naciendo de su fila con sus elementos escalonados.
- Donaciones en USDT (Tron TRC-20) dentro de la aplicación, con código QR generado localmente sin internet y botón para copiar la dirección.
- Desde la 2.0 iMandro son tres piezas con el mismo número: PC, teléfono y iMandro Touch para la tableta (panel visual de Photoshop: documentos, capas como lista, herramientas y vista previa, sin parpadear Photoshop).

## El código

- `pc/` — el programa de Windows: `servidor.py` (Python 3, solo biblioteca estándar), `aplicacion.py` (la ventana propia, con WebView2), `bandeja.py` (el icono de la bandeja) y `static/` (el editor y el panel).
- `android/` — la aplicación Android del teléfono (Java, una cáscara WebView que carga el mismo panel de `pc/static/`), con su receta de compilación en `COMPILACION.md`.
- `android-touch/` — iMandro Touch, la aplicación de la tableta (Java, WebView con `assets/touch.html`).

La llave de firma de Android **no** se publica (nunca debe publicarse): quien compile la APK debe generar la suya.

## Nota sobre los iconos de Windows

Esta publicación **no incluye el paquete de iconos con los logos reales de aplicaciones de Windows** (Chrome, Office, Adobe y demás): esos logos son marcas registradas de sus empresas y no son nuestros para redistribuir. El programa funciona igual con los paquetes de Photoshop y con «Mis iconos», donde cada quien puede añadir los suyos.

## Colabora

**Se busca colaborador para hacer el cliente de iPhone.** El panel ya es una página web y el cliente de Android sirve de referencia: faltaría la cáscara en Swift para iOS (conexión solo por Wi-Fi). El llamamiento completo, en español y en inglés, está en [docs/llamamiento-cliente-iphone.md](docs/llamamiento-cliente-iphone.md).

## Donaciones

Si iMandro te sirve, puedes apoyar su desarrollo con una donación
en USDT:

- **Red:** Tron (TRC-20)
- **Dirección:** `TExWmb8jiJBeeK37LF85YX3UYEkbxYrB6S`

![Código QR de la dirección USDT](qr-usdt-trc20.svg)

Envía solo USDT por la red Tron (TRC-20).

## Licencia

iMandro es software libre: puedes usarlo, estudiarlo, modificarlo y compartirlo bajo los términos de la **GNU General Public License v3.0** (archivo `LICENSE`).

**Copyright © 2026 Liesky Vázquez.**

El nombre **iMandro** y su logo son de su autor y no forman parte de la licencia del código.
