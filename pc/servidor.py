# -*- coding: utf-8 -*-
"""iMandro — Programa de la PC.
Recibe los toques de los teléfonos por la red local y ejecuta la acción
en esta computadora (atajos de teclado, acciones de Photoshop, programas…).
También sirve el editor con el que se cambian los botones.
Creador: Liesky Vázquez.

1.7.7 — los arreglos de la auditoría de la 1.7.6:
- Sondeo ligero del panel: GET /api/estado devuelve solo la versión,
  la revisión de la configuración y el programa en primer plano; la
  configuración entera solo viaja cuando su revisión cambia.
- Las teclas sueltas que no son A-Z/0-9 se traducen con VkKeyScanW
  del diseño de teclado activo (la «Ñ» y el «+» ya salen bien).
- La carpeta propia entra en sys.path antes de importar módulos
  hermanos: con el Python embebido, «import bandeja» moría en
  silencio y la bandeja nunca arrancaba.
- Nace servidor.log, junto a la configuración: los arranques y los
  fallos que antes no se veían en ningún sitio.
- «Iniciar con Windows» opcional (GET/POST /api/autoinicio), apagado
  de fábrica: un acceso directo en la carpeta de Inicio del usuario.

1.7.8 — dos únicos cambios:
- El menú de la bandeja, con sus textos: la familia del menú
  (AppendMenuW y compañía) gana sus prototipos ctypes en bandeja.py;
  sin ellos el texto viajaba mal convertido y el menú salía en blanco.
- «Efecto al tocar» en el panel: cada equipo escoge en sus Ajustes el
  efecto que se ve al tocar un botón (Destello, Salto, Pulso, Onda,
  Marca o Ninguno). Es cosa del panel; el servidor no cambia en esto.

1.7.9 — versión de seguridad y durabilidad (auditoría de la 1.7.8;
informe en AUDITORIA-1.7.8.md y plan en PLAN-1.7.9.md). Por fuera se
ve y se usa igual; por dentro:
- El token del editor solo se entrega sin cabecera Origin o con
  Origin y Host de la lista blanca literal (localhost, 127.0.0.1,
  IPs propias, con su puerto): el origen «null» ya no lo recibe ni
  se refleja en el CORS. Por cable USB, el teléfono escribe el
  código de emparejamiento la primera vez, como por Wi-Fi.
- La administración (configuración, dispositivos, autoinicio,
  buscar rutas, estado interno) exige el token del editor; un
  teléfono emparejado ya no puede usarla.
- Freno de emparejamiento compartido entre HTTP y Bluetooth: a los
  10 códigos fallidos seguidos, pausa de 60 s que se dobla en cada
  ronda. El token Bluetooth se revalida en cada mensaje: revocar
  vale en caliente. Líneas Bluetooth con tope de 8 MB.
- imandro-dispositivos.json gana la red de la configuración: copia
  .bak en cada guardado y, si se daña, se conserva como
  .corrupta-<fecha> y se restaura la copia, avisando en
  servidor.log. Los avisos de daño de los dos archivos ya van
  también al registro.
- Copia previa a la actualización: al primer arranque de una
  versión nueva sobre datos de otra, configuración y dispositivos
  se copian con el sello «pre-<versión>-<fecha» antes de cargar
  nada; restaurar es renombrar la copia a su nombre.
- Robustez: timeout de socket de 60 s al aceptar, autorización
  antes de leer el cuerpo, espera «multi» validada (0–5 000 ms) y
  la vía PowerShell del puente consulta el papelito si su espera
  vence, como las demás.

1.7.10 — dos únicos cambios:
- El menú de la bandeja, instrumentado (bandeja.py): la línea
  «activa» de bandeja.log se escribe al registrar el icono, con la
  bandeja viva, y enseñar el menú anota cada paso (qué AppendMenuW
  devuelve falso, el resultado de TrackPopupMenu con el último
  error de Windows, cualquier excepción) sin cambiar su estructura
  ni sus textos. El servidor no cambia en esto.
- El editor gana «Mover a…» y «Copiar a…» entre páginas (tarjeta
  del botón y arrastre hasta el nombre de la página destino): es
  cosa del editor (static/editor.html); el formato de la
  configuración y el protocolo (2) no cambian.

1.8 — tres cambios reunidos por orden de Liesky, que descartó la
numeración pensada primero («O mejor ponle 1.8»). El primero,
en bandeja.py: el menú de la
bandeja cambia cómo mete sus textos. Era AppendMenuW con cadenas
anchas vía ctypes y en la PC de Liesky el menú se abría con toda
su estructura pero sin pintar ni una letra (medido y confirmado
con el diario de la 1.7.10; los menús de Windows sí pintan los
suyos en esa PC). Ahora el menú se arma con InsertMenuItemW +
MENUITEMINFOW, la vía de las aplicaciones de verdad, y antes de
enseñarlo se lee de vuelta su primer texto (GetMenuStringW) y
queda en bandeja.log, junto a los milisegundos que estuvo
abierto.

El segundo cambio es del editor: su columna lateral de
páginas se ensancha arrastrando el borde (solo editor.html).
El tercero, añadido por orden de Liesky (2026-11-11, tras
aprobar la maqueta): la tarjeta CONEXIÓN del editor enseña la
fila «Dirección en tu red · IP y puerto», como en las demás
aplicaciones. La IP principal sale de ip_principal() (sobre
ips_locales()) y el puerto es el propio; los dos viajan en el
sondeo ligero /api/estado, que el panel sigue consumiendo como
siempre (ignora los campos nuevos).

1.9.1 — correcciones de la revisión externa del código (solo los
puntos que Liesky aprobó el 2026-11-13; el punto 1 de esa revisión
queda para su propia versión posterior):
- La bandeja dibuja su menú ella misma (bandeja.py, menú de dibujo
  propio): las letras vuelven porque ya no dependen del pintor de
  menús de Windows. Y si el servidor termina por puerto ocupado, la
  bandeja retira su icono antes de salir; «Cerrar iMandro» cierra
  también la ventana del editor.
- La «Ñ» sale por fin: VkKeyScanW se llama con su prototipo
  declarado (carácter ancho); sin él, ctypes mandaba el carácter
  como ANSI, Windows devolvía -1 y se caía en el ord() de siempre
  (0xD1, la tecla equivocada). El «+» funcionaba porque está en la
  tabla fija y no pasaba por esa llamada.
- Las teclas se inyectan con SendInput (la vía moderna) en vez de
  keybd_event, con las estructuras INPUT de 64 bits declaradas.
  Si el programa en primer plano corre como administrador (mayor
  integridad que el servidor), el editor lo avisa junto al programa
  detectado: Windows no deja que los atajos le lleguen.
- La instancia única usa un kernel32 con use_last_error de verdad.
- El código de emparejamiento se compara con
  secrets.compare_digest, por HTTP y por Bluetooth.
- Los pasos de «Varios pasos seguidos» se despachan por la misma
  lógica que los botones sueltos (herramientas, scripts, abrir,
  multimedia, ratón y sistema incluidos); un paso que no se
  reconoce devuelve error en vez de ignorarse en silencio.
- Candados en las modificaciones de los dispositivos y en el
  registro de actividad; las IPs locales se cachean unos segundos.
- Los archivos estáticos (panel, editor, iconos) se sirven con
  ETag y must-revalidate en vez de no-store: el navegador los
  revalida y los cambios llegan igual de al instante, pero sin
  descargarlos enteros cada vez. El no-store queda solo en /api/*.

1.9.3 — tres cambios aprobados por Liesky el 2026-11-17:
- Punto 1 de la revisión externa (acción por referencia): el
  teléfono ya no manda la acción entera del botón; manda solo la
  referencia {página, botón} y el _rev de la configuración que
  usó, y el servidor busca la acción en SU configuración guardada.
  Si el _rev no coincide, contesta 409 y no se ejecuta nada (el
  panel refresca su configuración). La acción cruda solo se acepta
  con el token del editor (el «Probar ahora»); con un token de
  emparejamiento se rechaza con el aviso de actualizar a la 1.9.3,
  que es lo que recibe un panel de la 1.9.2 contra este servidor.
  Cada botón lleva un «id» estable: migración única e idempotente
  al primer arranque (marca «_ids193») que asigna los que falten
  sin tocar nada más, y el mismo aseguramiento al guardar la
  configuración (los botones nuevos y las copias reciben el suyo).
  La misma semántica va por HTTP, Bluetooth y cable USB (que es
  HTTP por adb reverse). «Editar en la PC» del menú del teléfono
  ya no manda una acción cruda: pide por /api/abrir-editor (o el
  tipo «abrir-editor» por Bluetooth) que el servidor abra SU
  editor, sin llevar ninguna acción encima.
- «Iniciar minimizado en la bandeja»: deslizador nuevo junto a
  «Iniciar con Windows» (que también pasa a ser un deslizador).
  El ajuste vive en imandro-arranque.json, junto a la
  configuración. El acceso directo de Inicio trae la marca
  «--inicio-windows» en sus argumentos: con el autoinicio puesto
  y el minimizado activado, ese arranque deja el servidor
  funcionando y el icono en la bandeja SIN abrir la ventana del
  editor; el arranque a mano se comporta como siempre.
- El punto verde del panel al reconectar: cosa del panel
  (static/panel.html); el servidor no cambia en esto.

1.9.8-etapa1 — etapa 1 de la maqueta del panel nuevo (copia de prueba):
- Modelo v200: páginas con subpáginas con nombre («subs»), botones
  con tamaño («size»), favoritos («fav») y widgets («widget»: stats,
  ministat, audio, player); la configuración de fábrica es la de la
  maqueta (4 principales, 10 subpáginas, 94 widgets). Migración
  «migrar_v200()»: una config 1.9.7 plana gana una subpágina por
  página, sin tocar «columns» ni «app». El protocolo sigue en 2.

Etapa 3 — audio, brillo, USB y No molestar reales:
- GET/POST /api/audio: volumen y silencio generales y por aplicación
  (Photoshop, Spotify, Chrome, Sistema), micrófono, dispositivos de
  salida, brillo y No molestar. Todo por ctypes (Core Audio, WMI,
  SetupDi/cfgmgr32, WNF), sin dependencias nuevas; fuera de Windows,
  GET contesta nulls y POST ok False.
- «ejectusb» expulsa el USB de verdad y «donotdisturb» alterna No
  molestar de verdad (antes los dos eran provisionales).

1.9.10 — vista de cifras detalladas del panel nuevo (maqueta unida
aprobada el 2026-12-08): leer_stats() gana GPU detallada (reloj,
consumo, límite, ventilador), GHz de CPU, tiempo encendido, % de
RAM, Wi-Fi (SSID y señal), TODOS los discos fijos, E/S de disco,
los 3 procesos que más CPU usan y temperatura de CPU y de placa por
un programa externo de temperaturas (sin él, esas dos van como
null). Historial en anillo de 60 muestras para los gráficos (GET
/api/historial, mismo token que /api/stats). Configuración nueva
con qué cifras se ven. Nada de lo anterior cambia: los campos
viejos siguen iguales. 1.9.12: de todo esto quedan solo los discos
y su E/S; el resto se retiró (ver la entrada 1.9.12).

1.9.11 — dos vistas nuevas del panel (maqueta aprobada el
2026-12-08): métricas de un servidor externo genérico en formato
abierto, con su lista de modelos, y uso en línea por día con aviso.
Configuración nueva de entonces y endpoints propios. 1.9.12: las
dos vistas se retiraron enteras, con su configuración y sus
endpoints (ver la entrada 1.9.12). Nada de lo anterior cambia: los
campos viejos siguen iguales.

1.9.12 — limpieza aprobada el 2026-12-09 (maqueta de iconos):
- De la 1.9.10 queda solo lo de los discos: TODOS los discos fijos
  y su E/S en /api/stats, las minis 2x1 por disco visible en Estado
  en vivo y los interruptores de discos en las propiedades del
  widget «Estadísticas de la PC» (clave nueva «discos_visibles»).
  Fuera: cifras de rendimiento fácil (reloj/consumo/ventilador de
  GPU, GHz, tiempo encendida, % de RAM, Wi-Fi, Top 3), temperaturas
  de CPU y de placa con su programa externo (y su carpeta lhm/ del
  instalador), la vista de gráficos y GET /api/historial.
- De la 1.9.11 no queda nada: fuera las dos vistas, sus endpoints
  y sus claves de configuración.
- Iconos nuevos de trazo fino (1,5 px): 4 de subpáginas de PC y 10
  de botones de Programas y Sistema; las páginas principales ya
  pueden cambiar su icono desde el editor (p.icon/p.iconData).
- El código ya no lleva nombres de aplicaciones del usuario: los
  botones de fábrica que abrían dos de ellas se quitaron (su
  configuración personal no se toca: sus botones siguen ahí).

1.9.13 — Estado en vivo por widgets separados (maqueta aprobada el
2026-12-09, 5 cambios):
- El widget único «stats» se sustituye por 6 widgets «stat» 2x2
  (Procesador, Gráfica, Memoria RAM, Red Wi-Fi y un widget de disco
  por disco visible, con «disco»: "C:"/"D:"); cada uno se mueve,
  duplica y quita en el editor. La migración (_migrar_1913, en
  migrar_v200 como _migrar_1912) sustituye el widget único en su
  mismo sitio, toma los discos visibles de «discos_visibles» (que
  _migrar_1912 ya trajo de «rendimiento») y borra las minis de disco
  y Temp. GPU; también quita de la configuración los 3 botones de
  listas del Reproductor si siguen siendo los de fábrica (abrir
  Spotify.exe), y borra la clave «discos_visibles», que ya no lee
  nadie: ver un disco es poner su widget, no verlo es quitarlo.
- /api/stats: cada disco gana «used_gb» (total − libre), que el
  panel enseña como cifra grande del widget de disco con su barra
  de % usado y su lectura/escritura; el % de ocupación por disco
  (busy_pct) sigue midiéndose pero no se enseña.
- La baldosa «Brillo de la pantalla» enseña su número junto al
  deslizador («Brillo 80 %») con el valor real de /api/audio; si no
  se puede leer, «—», nunca inventado.
- Paginación: las celdas de los widgets «stat» no cuentan para el
  límite de 24 (no son botones), así que Estado en vivo (30 celdas:
  6×4 + 6 de botones) no se parte en «Estado en vivo · 2»; si una
  subpágina pasa de 24 por botones reales, la paginación mueve solo
  botones, como siempre.
- Iconos nuevos de trazo fino (1,5 px): cpu, gpu, ram, wifi.

1.9.14 — arreglo de los textos de versión viejos (15 dic 2026): la
tarjeta Información de Ajustes y la tarjeta de aviso de versión del
panel enseñaban «1.9.10» escrito a mano; ahora el número visible
sale de una sola constante del panel (VERSION_APP) y el de reserva
del editor pasa a la versión actual. Sin cambios de diseño ni de
comportamiento. Limpieza: el código ya no lleva nombres de
aplicaciones del usuario (fuera la entrada de icono de _migrar_1912
y la mención del docstring de _migrar_1913; verificado con una
configuración anterior a la 1.9.12 que la migración sigue quedando
bien y los botones personales se quedan).

2.7 — Actualización desde la aplicación y reporte de errores
(27 dic 2026, orden de Liesky «Ok» sobre la maqueta aprobada):
filas «Actualización» y «Reportar un error» en los menús de la
izquierda del editor y en Ajustes del teléfono. La aplicación
comprueba sola, como mucho cada 6 horas y solo si hay internet,
si hay una versión nueva en las Releases de GitHub
(li8898/iMandro) y avisa discreto con «Descargar ahora» /
«Ahora no»: nada se descarga sin su toque, «Ahora no» deja el
punto ámbar en la fila y «Buscar actualización» comprueba a mano.
Descargar baja el instalador (PC) o el APK (teléfono) de la
Release y lo abre para instalar encima; sin internet todo sigue
igual y se dice claro. El reporte lleva «Qué pasó» y «Qué
esperabas», se le añade solo la versión y el sistema (y
Photoshop en la PC si se detecta), y se abre en GitHub ya
escrito o se copia; sin configuración ni datos personales.
En la PC el único dueño de comprobar/descargar es este servidor
(/api/actualizacion); en el teléfono, el panel con el puente de
Android para descargar e instalar. Touch: solo el número.
2.7 corregida (mismo número, 27 dic 2026 noche): Photoshop 28
preguntaba antes de ejecutar cada orden del teléfono/tablet
(«Va a ejecutar la secuencia de comandos… WarnRunningScripts 0
en PSUserConfig.txt»). Botón «Quitar aviso de Photoshop» en el
menú «PC y servidor» del editor: escribe «WarnRunningScripts 0»
en PSUserConfig.txt de cada Photoshop detectado (carpeta de
ajustes en %APPDATA% de Adobe, 2026/28 y anteriores que encuentre,
más la derivada del Photoshop instalado aunque aún no tenga
carpeta de ajustes), conservando el resto del archivo y con
copia de seguridad; detecta si ya está puesto y lo muestra, y
dice claro que hay que reiniciar Photoshop. Único dueño en este
servidor (/api/aviso-photoshop, solo editor). Teléfono y Touch
sin cambios.

2.6 — Menús de la izquierda del editor y Donaciones (27 dic 2026,
orden de Liesky «Ok», propuesta 1 sin emojis y con el estilo de
la aplicación): debajo de «Páginas del panel», las cinco tarjetas
sueltas (Copia de seguridad, Conexión, Emparejamiento, PC y
servidor, Plantillas listas) son una lista de menús normales con
icono de la casa, nombre, estado y chevron; cada menú nace de su
fila con elementos escalonados y dentro va lo mismo que hacía
cada tarjeta, sin perder ninguna opción. Donaciones nueva:
dirección pública USDT Tron (TRC-20), QR incrustado generado
localmente sin internet y botón Copiar con confirmación.
Teléfono y Touch: solo el número (panel 54).

2.5 — Capas de Touch solo lista y selector de iconos del editor
(24 dic 2026, orden de Liesky «Ok créala», sin puente dentro de
Photoshop: lo paró él y no se mete nada en Photoshop): Capas como
antes, sin miniaturas de capa ni de máscara y sin controles de
máscara; filas limpias con ojo, nombre, tipo/grupo con despliegue
y escogida clara, y arriba fusión/opacidad/relleno editables y
bloqueos como en la 2.4. Al entrar en Capas, al cambiar de página
y tras tocar algo, una sola mirada corta sin duplicar documentos
ni pedir miniaturas; Actualizar manual ligero con «Sin cambios»;
cada cambio de capa toca solo su fila. La miniatura de documento
(Documentos/Vista previa) sale solo de caché al navegar y solo se
genera cuando él la pide (Actualizar/Reintentar). Selector de
iconos del editor PC como la idea 3 aprobada: nombre debajo,
favorito ámbar marcado, buscador y menú que nace del botón
«Cambiar icono…» con elementos escalonados; ideas 1 y 2 no se
hacen e iconos de siempre intactos. Los endpoints de miniatura de
capa/máscara y de máscara se conservan en el servidor por
compatibilidad, pero Touch ya no los pide ni los enseña.
Teléfono: solo el número (panel 51).

2.4 — Actualizar ligero y cambios por capa en Capas de Touch
(23 dic 2026, pedido de Liesky: «cada Actualizar parpadea porque
lee todas las capas, y al cambiar el modo de fusión también
parpadea por todas. Quiere que sea natural»): el refresco es una
sola lectura corta de huella y el servidor contesta qué filas
cambiaron y de cuáles regenerar miniatura (solo esas); sin
cambios, Touch avisa «Sin cambios» y no rehace la lista ni pide
miniaturas. Fusión/opacidad/relleno/ojo/bloqueos/máscara aplican
y confirman solo esa capa en la misma entrada JSX, sin invalidar
la lista ni las miniaturas de todas (esa era la causa del
parpadeo por capas). Filas estables en la tablet con scroll
conservado y lo nuevo entrando suave. Iconos intactos, los de
siempre. Teléfono: solo el número (panel 50).

2.3 — Capas de Touch como el panel de Photoshop (23 dic 2026,
maqueta aprobada por Liesky): panel a todo el ancho con solo la
pestaña Capas, modo de fusión, Opacidad y Relleno editables arriba
(el relleno, fillOpacity, de verdad por JSX), fila «Bloq.:»,
filas altas con miniatura grande de capa y de máscara desde la
caché existente (solo filas visibles, de una en una, sin
regenerar al navegar) y acciones de máscara Ver/Activar/
Desactivar/Seleccionar verificadas en Photoshop; añadir máscara
no se finge: esa vía por descriptor falló en su Photoshop en el
kit, así que Touch avisa y se añade en Photoshop. Una sola
entrada JSX por refresco y Photoshop minimizado sin despertar,
como en la 2.2. Teléfono: solo el número (panel 49).

2.2 — Fuera el parpadeo de Photoshop al cargar capas o
actualizar (23 dic 2026, pedido por Liesky: «Parpadea cuando está
cargando las capas o actualizando las cosas»): nuevo
GET /api/photoshop/refresco?doc= que lee estado y capas en UNA
sola entrada JSX (antes estado y capas por separado, dos
entradas); la miniatura de máscara/capa ya no se invalida por el
historial del documento entero, solo por su generación propia y
el Actualizar manual si cambió; las máscaras de la lista se
piden solo de filas visibles, de una en una con pausa; y la
miniatura de documento al navegar sirve la última buena
(soloCache=1) sin duplicar el documento, generando solo en
Actualizar o si no hay ninguna. Actualizar sin cambios: una
lectura agrupada y cero duplicados. Teléfono: solo el número.

2.1 — Photoshop minimizado no se despierta y miniatura de
máscara (23 dic 2026): fuera el refresco de estado cada 20 s de
Touch (era lo que traía Photoshop minimizado al primer plano cada
ratico); antes de cualquier JSX de Touch el servidor comprueba la
ventana de Photoshop sin tocarla (EnumWindows + IsIconic) y si
está minimizado no manda nada: sirve lo último leído con su hora
y las operaciones contestan 409 minimizado para que la tablet
avise antes de traerlo al frente («despertar» confirmado). Los
botones del teléfono no cambian. En Capas, cada capa con máscara
de usuario enseña su miniaturita al lado (GET
/api/photoshop/miniatura-mascara, misma caché/cola/última buena;
JSX que duplica la capa con su máscara a un temporal y copia allí
el canal, sin tocar selección ni canales del original).

2.0 — iMandro en tres piezas (23 dic 2026): PC, teléfono y Touch
(tablet, panel visual de Photoshop con /api/photoshop/* y
/api/touch/config, pestaña «Touch · tablet» en el editor). Iconos
nuevos de Photoshop (el juego aprobado de Touch) como grupo
principal del selector y del panel; fuera los packs ps1/ps5, con
migración idempotente de las claves «pack:» guardadas
(MIGRACION_ICONOS_PACK). «Sonando ahora»: el respaldo AIMP mira
también la ventana oculta, para enseñar la canción con AIMP
minimizado a la bandeja del sistema.

1.9.15 — dos arreglos pedidos por Liesky el 17 dic 2026:
- «Sonando ahora» enseña lo real: GET /api/reproduciendo lee la
  sesión multimedia de Windows (SMTC) por un puente PowerShell/WinRT
  (como el puente de Photoshop) y, si no hay sesión con datos, el
  título de la ventana de AIMP (que solo no reporta a SMTC). Fuera
  las 3 listas inventadas de «A continuación» del widget. Por
  Bluetooth no llegan estos datos, como stats/audio: el widget
  enseña «Sin datos», sin inventar.
- Atajo que termina en «+»: el editor ya guarda «Ctrl++» (antes
  guardaba «Ctrl» y el servidor contestaba «tecla no válida: Ctrl»);
  el servidor acepta además los alias en español Mayús y Espacio
  escritos a mano o venidos de una configuración vieja. Las
  pulsaciones de las combinaciones de siempre no cambian.
"""

import base64, ctypes, glob, hashlib, json, os, secrets, shutil, socket, subprocess, sys, tempfile, threading, time
import base64, ctypes, glob, hashlib, json, os, secrets, shutil, socket, subprocess, sys, tempfile, threading, time
import platform
import re
import unicodedata
import urllib.error
import urllib.request
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

VERSION = "2.7"
# Identificador del protocolo PC <-> teléfono (1.7). La 1.6.2 y anteriores
# no lo llevaban (para el panel cuentan como protocolo 1). Si el panel y la
# PC no coinciden en protocolo, el panel avisa de que hay que actualizar
# las dos a la vez en vez de fallar en silencio.
PROTOCOLO = 2
# Versión del panel (v6): el panel estampa su número en PANEL_VERSION
# (panel.html) y el servidor devuelve el suyo en /api/estado; si el
# panel del teléfono es más viejo que el del servidor (APK sin
# actualizar con el servidor), el panel avisa sin bloquear nada. El
# panel de la PC siempre va en sync (lo sirve el servidor), así que
# el aviso solo sale en el teléfono. Sube con cada versión del panel.
PANEL_VERSION = 55
CREADOR = "Liesky Vázquez"
BASE = os.path.dirname(os.path.abspath(__file__))
# 1.7.7: con el Python embebido del instalador, sys.path NO trae esta
# carpeta (python312._pth), y un «import bandeja» moría en silencio:
# la bandeja nunca arrancaba y nadie veía el error (la misma lección
# de un fallo anterior con otra aplicación). La carpeta propia va la
# primera, antes de
# importar ningún módulo hermano.
if BASE not in sys.path:
    sys.path.insert(0, BASE)
# iMandro Touch: monitor de Photoshop en módulo aparte. Si el
# módulo faltara (instalación a medias), el servidor arranca como
# siempre y solo las rutas /api/photoshop/* contestan 503: Touch
# nunca puede tumbar lo que ya funciona.
try:
    import photoshop_monitor
except Exception:
    photoshop_monitor = None
STATIC = os.path.join(BASE, "static")
ARCHIVO_CONFIG = os.path.join(BASE, "imandro-config.json")
ARCHIVO_DISPOSITIVOS = os.path.join(BASE, "imandro-dispositivos.json")
ARCHIVO_LOG = os.path.join(BASE, "servidor.log")
# 2.5 corregida: sesión y cierre querido. Al arrancar se anota la
# sesión (pid y hora); «Cerrar iMandro» y el instalador dejan la
# marca de cierre querido. Si la sesión anterior terminó sin esa
# marca, el siguiente arranque lo escribe en servidor.log: así se
# sabe si lo cerraron desde fuera (otro instalador, Administrador
# de tareas…) o se cayó, y a qué hora. El vigilante (otro proceso
# de este mismo servidor.py, modo --vigilante) lo levanta solo si
# muere sin cierre querido, sin pelear con un cierre querido ni
# con el instalador de iMandro (que deja la marca antes de cerrar
# los procesos de su carpeta, vigilante incluido).
ARCHIVO_SESION = os.path.join(BASE, "imandro-sesion.json")
ARCHIVO_CIERRE_QUERIDO = os.path.join(BASE, "imandro-cierre-querido.json")
# 1.9.3: el ajuste «Iniciar minimizado en la bandeja», en su propio
# archivo junto a la configuración (ver cargar_arranque()).
ARCHIVO_ARRANQUE = os.path.join(BASE, "imandro-arranque.json")
_candado_log = threading.Lock()

def registra_servidor(texto):
    """Registro del servidor (1.7.7): arranques y los fallos que antes
    eran invisibles (bajo pythonw los print() no van a ninguna parte)
    quedan escritos en servidor.log, junto a la configuración, con
    fecha y hora. Nunca lanza: si el registro falla, el servidor
    sigue. Al pasar de ~1 MB se empieza de nuevo conservando el
    final (~200 KB), para que no crezca sin fin."""
    try:
        linea = "%s · %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), texto)
        with _candado_log:
            try:
                if os.path.getsize(ARCHIVO_LOG) > 1024 * 1024:
                    with open(ARCHIVO_LOG, "rb") as f:
                        f.seek(0, 2)
                        f.seek(max(0, f.tell() - 200 * 1024))
                        datos = f.read()
                    corte = datos.find(b"\n")
                    if corte >= 0:
                        datos = datos[corte + 1:]
                    with open(ARCHIVO_LOG, "wb") as f:
                        f.write(datos)
            except Exception:
                pass
            with open(ARCHIVO_LOG, "a", encoding="utf-8") as f:
                f.write(linea)
    except Exception:
        pass
PUERTO = 8931
PUERTO_DESCUBRIR = 8932   # los teléfonos preguntan aquí
PUERTO_AVISO = 8933       # la PC anuncia su presencia aquí

ES_WINDOWS = sys.platform.startswith("win")

# CREATE_NO_WINDOW: ningún proceso hijo enseña consola en la PC (v1.6.1;
# se acabaron las ventanitas de CMD/PowerShell que entraban y salían).
SIN_VENTANA = 0x08000000 if ES_WINDOWS else 0

# ---------------------------------------------------------------- configuración
def boton(nombre, icono, color, accion, size=None, widget=None, fav=False,
          stat=None, channel=None, disco=None):
    """Un botón de la configuración. Los campos nuevos del modelo v200
    (etapa 1) solo se escriben cuando tienen valor: sin «size» es 1x1,
    sin «widget» es un botón normal, sin «fav» no es favorito.
    «stat» solo va con widget «ministat» (disk|battery|temp|clock) o
    con widget «stat» (cpu|gpu|ram|net|disk, 1.9.13); «disco» solo va
    con widget «stat» y stat «disk» (la letra del disco que enseña ese
    widget, p. ej. "C:"). «channel» marca los canales del mezclador de
    la subpágina Mezcla, que el panel dibuja como filas dentro del
    widget «audio»."""
    b = {"name": nombre, "icon": icono, "color": color, "action": accion}
    if size:
        b["size"] = size
    if widget:
        b["widget"] = widget
    if fav:
        b["fav"] = True
    if stat:
        b["stat"] = stat
    if channel:
        b["channel"] = channel
    if disco:
        b["disco"] = disco
    return b

def h(keys):  return {"type": "hotkey", "keys": keys}
def pa(nombre): return {"type": "psaction", "name": nombre, "set": ""}
def nada():   return {"type": "none"}
def media(k): return {"type": "media", "key": k}
def abrir(t): return {"type": "open", "target": t}
def sist(c):  return {"type": "system", "cmd": c}
def multi(pasos): return {"type": "multi", "steps": pasos}
def mouse(btn, mods=""):
    """Clic o rueda del ratón (tipo «mouse», F-02): el ejecutor ya
    existe (ejecutar_raton(), usado por ejecutar() y por los pasos
    «multi»); aquí solo se construye la acción."""
    accion = {"type": "mouse", "btn": btn}
    if mods:
        accion["mods"] = mods
    return accion
def script(jsx): return {"type": "psscript", "script": jsx}
_ADDADJ = ("function addAdj(t){var d=new ActionDescriptor();var r=new ActionReference();"
           "r.putClass(stringIDToTypeID('adjustmentLayer'));d.putReference(stringIDToTypeID('null'),r);"
           "var u=new ActionDescriptor();u.putClass(stringIDToTypeID('type'),stringIDToTypeID(t));"
           "d.putObject(stringIDToTypeID('using'),stringIDToTypeID('adjustmentLayer'),u);"
           "executeAction(stringIDToTypeID('make'),d,DialogModes.NO);} ")
def adj(t): return script(_ADDADJ + "if(app.documents.length) addAdj('" + t + "');")
def pag(p):   return {"type": "page", "page": p}
def tool(t):  return {"type": "pstool", "tool": t}

AZUL, VIOLETA, VERDE, AMBAR = "#4cc3ff", "#b18cff", "#3ddc97", "#f6b73c"

def jsx_herramienta(tid):
    """JSX que selecciona UNA herramienta de Photoshop por su nombre interno,
    aunque comparta letra con las demás de su grupo.
    Desde la 1.7.6 lleva DOS métodos dentro del mismo script: primero el
    de siempre (executeAction), y solo si ese lanza un error se prueba
    con app.currentTool. Hay herramientas rebeldes (Selección de objetos
    es la famosa: la comunidad de Adobe documenta que hay versiones de
    Photoshop donde no se deja activar por un camino) y así cada una
    entra por el que su Photoshop acepte. Las que ya funcionaban siguen
    entrando por el primer método, sin cambiar en nada."""
    return ("try{var r=new ActionReference();r.putClass(stringIDToTypeID('" + tid + "'));"
            "var d=new ActionDescriptor();d.putReference(charIDToTypeID('null'),r);"
            "executeAction(charIDToTypeID('slct'),d,DialogModes.NO);}"
            "catch(e){app.currentTool='" + tid + "';}")

def pagina_herramientas():
    """La página «Herramientas» de la v1.5, con las 12 herramientas que escogió
    Liesky (números 1, 7, 10, 11, 13, 23, 28, 32, 36, 37, 53 y 68 de la lista
    completa de 70), cada una con su selección exacta."""
    return {"id": "herramientas", "name": "Herramientas", "icon": "varita", "columns": 3,
            "sliders": [],
            "buttons": [
                boton("Mover", "ps:mover", AZUL, tool("moveTool")),
                boton("Lazo", "ps:lazo", AZUL, tool("lassoTool")),
                boton("Selección de objetos", "ps:seleccion-objetos", AZUL, tool("objectSelectionTool")),
                boton("Selección rápida", "ps:seleccion-rapida", AZUL, tool("quickSelectTool")),
                boton("Recortar", "ps:recortar", AZUL, tool("cropTool")),
                boton("Quitar manchas", "ps:corrector-puntual", AZUL, tool("spotHealingBrushTool")),
                boton("Quitar", "ps:quitar-ia", VIOLETA, tool("removeTool")),
                boton("Pincel", "ps:pincel", AZUL, tool("paintbrushTool")),
                boton("Tampón de clonar", "ps:tampon", AZUL, tool("cloneStampTool")),
                boton("Borrador", "ps:borrador", AZUL, tool("eraserTool")),
                boton("Borrador de fondo", "ps:borrador-fondo", AZUL, tool("backgroundEraserTool")),
                boton("Texto horizontal", "ps:texto", AZUL, tool("typeCreateOrEditTool")),
            ]}

def config_por_defecto():
    """Configuración de fábrica del modelo v200 (etapa 1): el contenido
    de la maqueta del panel nuevo — 4 páginas principales, 10
    subpáginas con nombre y 94 widgets:
      Photoshop 43 (Retoque 15, Herramientas 16, Acciones 12)
      PC 41 (Estado en vivo 11, Programas 10, Sistema 17, Secuencias 3)
      Música 10 (Reproductor 5, Mezcla 5) · Ajustes 0.
    Las 4 principales nacen sin programa («app»: null): es Liesky
    quien les pone uno en el editor si quiere. Todas con 4 columnas.
    Los iconos y colores son las claves de la maqueta (el panel nuevo
    las dibuja); las acciones salen de la 1.9.7 donde el botón ya
    existía (mismo atajo, herramienta exacta o acción de Photoshop)
    y de la maqueta donde es nuevo.
    Conteo: sigue las baldosas del panel, con una agrupación que el
    panel ya hace así — el widget «audio» es UN botón que dibuja el
    mezclador; el micrófono (su deslizador y «Silenciar micrófono»)
    vive dentro del widget audio, y los 4 canales (Photoshop,
    Spotify, Chrome, Sistema) van como botones con «channel». En
    Reproductor, el widget «player» («Sonando ahora») enseña la
    reproducción real de la PC (1.9.15: GET /api/reproduciendo; las
    3 listas inventadas de «A continuación» se quitaron). 1.9.13:
    cada estadística de
    Estado en vivo es SU propio widget «stat» 2x2 (Procesador,
    Gráfica, Memoria RAM, Red Wi-Fi y un widget de disco por disco,
    C: y D:), cada uno movible, duplicable y quitable en el editor.
    Tamaños: solo se escribe «size» cuando no es 1x1 — los 6 widgets
    «stat» 2x2, «Suavizar piel» 2x2, «Separación de frecuencias» y
    «Luces y sombras» 2x1, «Acción: Retrato» y «Acción: Piel suave»
    2x1, «Abrir Photoshop» de Estado en vivo 2x1, «Volumen» de
    Sistema 2x2, «Abrir configuración» 2x1, «Brillo de la pantalla»
    2x1 y las 3 secuencias 2x1. Celdas por subpágina (contando cada
    widget «stat» como lo dibuja el panel, 4): Retoque 20,
    Herramientas 16, Acciones 14, Estado en vivo 30, Programas 10,
    Sistema 22, Secuencias 6; Reproductor y Mezcla van por su modelo
    (el reproductor y el mezclador no son rejilla de baldosas).
    Cableado (etapa 1): las órdenes del sistema de Sistema ya se
    ejecutan en _ejecutar_sistema() (suspend, shutdown, restart,
    monitoroff, emptyrecycle, taskmgr, ejectusb y donotdisturb,
    además de lock, screenshot y explorer). Desde la etapa 3,
    «ejectusb» expulsa el USB de verdad y «donotdisturb» alterna
    No molestar de verdad (ver _ejecutar_sistema). Los
    deslizadores (Volumen, Brillo, Cambiar sonido, canales de
    audio) siguen con acción «none»: su lado del servidor es
    GET/POST /api/audio (etapa 3) y el panel se escribe contra él."""
    return {
        "app": "iMandro", "version": VERSION, "_rev": 1,
        "pcName": socket.gethostname(),
        # 1.9.13: ya no hay clave «discos_visibles»: cada disco se ve
        # con su propio widget «stat» (ver Estado en vivo) y para no
        # verlo se quita el widget. La migración de la 1.9.13 borra la
        # clave de las configuraciones que aún la traigan.
        "customIcons": {},
        "customButtons": {},
        "pages": [
            {"id": "photoshop", "name": "Photoshop", "icon": "brush", "columns": 4, "app": None,
             "subs": [
                 {"id": "ps-retoque", "name": "Retoque", "buttons": [
                     boton("Deshacer", "undo", "neutral", h("Ctrl+Z")),
                     boton("Rehacer", "redo", "neutral", h("Ctrl+Shift+Z")),
                     boton("Guardar", "save", "teal", h("Ctrl+S")),
                     boton("Exportar", "export", "teal", h("Ctrl+Alt+Shift+S"), fav=True),
                     boton("Suavizar piel", "skin", "amber", pa("Suavizar piel"), size="2x2", fav=True),
                     boton("Quitar manchas", "heal", "violet", tool("spotHealingBrushTool")),
                     boton("Tampón de clonar", "clone", "violet", tool("cloneStampTool")),
                     boton("Pincel corrector", "brush", "violet", tool("magicStampTool")),
                     boton("Licuar", "liquify", "rose", h("Ctrl+Shift+X")),
                     boton("Separación de frecuencias", "freq", "violet", pa("Separación de frecuencias"), size="2x1"),
                     boton("Luces y sombras", "light", "amber", pa("Luces y sombras"), size="2x1"),
                     boton("Enfocar ojos", "eye", "sky", pa("Enfocar ojos")),
                     boton("Blanquear dientes", "teeth", "sky", pa("Blanquear dientes")),
                     boton("Quitar brillo", "shine", "amber", pa("Quitar brillo")),
                     boton("Recortar", "crop", "teal", tool("cropTool")),
                 ]},
                 {"id": "ps-herramientas", "name": "Herramientas", "buttons": [
                     boton("Mover", "app", "neutral", tool("moveTool")),
                     boton("Selección", "blank", "neutral", tool("marqueeRectTool")),
                     boton("Lazo", "clone", "neutral", tool("lassoTool")),
                     boton("Varita mágica", "shine", "violet", tool("magicWandTool")),
                     boton("Recortar", "crop", "teal", tool("cropTool")),
                     boton("Pincel", "brush", "violet", tool("paintbrushTool")),
                     boton("Tampón de clonar", "clone", "violet", tool("cloneStampTool")),
                     boton("Parche", "heal", "violet", tool("patchTool")),
                     boton("Borrador", "blank", "neutral", tool("eraserTool")),
                     boton("Degradado", "freq", "neutral", tool("gradientTool")),
                     boton("Texto", "key", "neutral", tool("typeCreateOrEditTool")),
                     boton("Mano", "app", "neutral", tool("handTool")),
                     boton("Zoom", "eye", "neutral", tool("zoomTool")),
                     boton("Cuentagotas", "heal", "neutral", tool("eyedropperTool")),
                     boton("Forma", "blank", "neutral", tool("rectangleTool")),
                     boton("Relleno", "liquify", "neutral", tool("paintBucketTool")),
                 ]},
                 {"id": "ps-acciones", "name": "Acciones", "buttons": [
                     boton("Guardar como JPG", "save", "teal", h("Ctrl+Shift+S")),
                     boton("Exportar para web", "export", "teal", h("Ctrl+Alt+Shift+S")),
                     boton("Crear copia", "clone", "neutral", h("Ctrl+J")),
                     boton("Aplanar imagen", "freq", "neutral", script("if(app.documents.length) app.activeDocument.flatten();")),
                     boton("Duplicar capa", "clone", "neutral", h("Ctrl+J")),
                     boton("Acción: Retrato", "skin", "amber", pa("Retrato"), size="2x1"),
                     boton("Acción: Piel suave", "skin", "amber", pa("Piel suave"), size="2x1"),
                     boton("Acción: Blanco y negro", "light", "neutral", pa("Blanco y negro")),
                     boton("Acción: Quinceañera", "shine", "amber", pa("Quinceañera")),
                     boton("Guardar PSD", "save", "teal", h("Ctrl+S")),
                     boton("Cerrar sin guardar", "blank", "rose", h("Ctrl+W")),
                     boton("Nueva capa", "app", "neutral", h("Ctrl+Shift+N")),
                 ]},
             ]},
            {"id": "pc", "name": "PC", "icon": "monitor", "columns": 4, "app": None,
             "subs": [
                 {"id": "pc-estado", "name": "Estado en vivo", "icon": "pulse", "buttons": [
                     # 1.9.13: cada estadística es SU propio widget
                     # «stat» 2x2 (antes un solo widget «stats» dibujaba
                     # las 5 baldosas). Cada uno se mueve, duplica y
                     # quita en el editor; el «sub» es el modelo que la
                     # baldosa enseña arriba a la derecha. Los widgets
                     # de disco llevan su letra en «disco» (C: y D:,
                     # como hasta ahora: en la 1.9.12 el panel dibujaba
                     # una mini por disco visible, C: y D: en su PC).
                     boton("Procesador", "cpu", "violet", nada(), size="2x2", widget="stat", stat="cpu"),
                     boton("Gráfica", "gpu", "amber", nada(), size="2x2", widget="stat", stat="gpu"),
                     boton("Memoria RAM", "ram", "teal", nada(), size="2x2", widget="stat", stat="ram"),
                     boton("Red Wi-Fi", "wifi", "sky", nada(), size="2x2", widget="stat", stat="net"),
                     boton("Disco C:", "drive", "violet", nada(), size="2x2", widget="stat", stat="disk", disco="C:"),
                     boton("Disco D:", "drive", "violet", nada(), size="2x2", widget="stat", stat="disk", disco="D:"),
                     boton("Abrir Photoshop", "ps", "violet", abrir("photoshop"), size="2x1"),
                     boton("Volumen", "volume", "amber", nada()),
                     boton("Bloquear", "lock", "rose", sist("lock")),
                     boton("Batería UPS", "battery", "lime", nada(), widget="ministat", stat="battery"),
                     boton("Reloj", "clock", "neutral", nada(), widget="ministat", stat="clock"),
                 ]},
                 {"id": "pc-programas", "name": "Programas", "icon": "apps", "buttons": [
                     boton("Abrir Photoshop", "ps", "violet", abrir("photoshop")),
                     boton("Abrir Chrome", "chrome", "sky", abrir("chrome.exe")),
                     boton("Abrir Lightroom", "photo", "sky", abrir("lightroom")),
                     boton("Abrir Explorador", "folder", "neutral", abrir("explorer.exe")),
                     boton("Abrir Spotify", "music", "teal", abrir("Spotify.exe")),
                     boton("Abrir Word", "word", "sky", abrir("WINWORD.EXE")),
                     boton("Abrir Excel", "excel", "lime", abrir("EXCEL.EXE")),
                       boton("Abrir Notas", "notes", "neutral", abrir("notepad.exe")),
                     boton("Abrir Calculadora", "calc", "neutral", abrir("calc.exe")),
                     boton("Abrir Configuración", "cog", "neutral", abrir("ms-settings:")),
                 ]},
                 {"id": "pc-sistema", "name": "Sistema", "icon": "sliders", "buttons": [
                     boton("Volumen", "volume", "amber", nada(), size="2x2"),
                     boton("Silencio", "volume", "rose", media("mute")),
                     boton("Bloquear", "lock", "rose", sist("lock")),
                     boton("Suspender", "moon", "neutral", sist("suspend")),
                     boton("Apagar", "power", "rose", sist("shutdown")),
                     boton("Reiniciar", "redo", "neutral", sist("restart")),
                     boton("Captura de pantalla", "crop", "teal", sist("screenshot")),
                     boton("Abrir configuración", "cog", "neutral", abrir("ms-settings:"), size="2x1"),
                     boton("Brillo de la pantalla", "light", "amber", nada(), size="2x1"),
                     boton("Cambiar sonido", "volume", "sky", nada()),
                     boton("No molestar", "belloff", "rose", sist("donotdisturb")),
                     boton("Apagar pantalla", "monitoroff", "neutral", sist("monitoroff")),
                     boton("Vaciar papelera", "trash", "neutral", sist("emptyrecycle")),
                     boton("Administrador de tareas", "tasks", "sky", sist("taskmgr")),
                     boton("Expulsar USB", "eject", "teal", sist("ejectusb")),
                     boton("Ir a Photoshop", "arrow", "sky", pag("photoshop")),
                     boton("Clic derecho", "mouse", "neutral", mouse("right")),
                 ]},
                 {"id": "pc-secuencias", "name": "Secuencias", "icon": "steps", "buttons": [
                     boton("Empezar a editar", "play", "violet",
                           multi([abrir("photoshop"), abrir("fotos")]),
                           size="2x1"),
                     boton("Terminar el día", "moon", "amber",
                           multi([h("Ctrl+S"), h("Alt+F4"), sist("shutdown")]),
                           size="2x1"),
                     boton("Nueva secuencia", "blank", "neutral", nada(), size="2x1"),
                 ]},
             ]},
            {"id": "musica", "name": "Música", "icon": "music", "columns": 4, "app": None,
             "subs": [
                 {"id": "mu-reproductor", "name": "Reproductor", "buttons": [
                     boton("Sonando ahora", "music", "violet", nada(), size="4x2", widget="player"),
                     boton("Anterior", "undo", "neutral", media("prev")),
                     boton("Reproducir / Pausar", "play", "teal", media("playpause")),
                     boton("Siguiente", "redo", "neutral", media("next")),
                     boton("Silencio", "volume", "rose", media("mute")),
                     # 1.9.13: fuera las 3 baldosas de listas. 1.9.15:
                     # «Sonando ahora» enseña lo que suena de verdad
                     # (SMTC o el título de AIMP), sin listas.
                 ]},
                 {"id": "mu-mezcla", "name": "Mezcla", "buttons": [
                     boton("Audio por aplicación", "volume", "amber", nada(), size="2x2", widget="audio"),
                     boton("Photoshop", "volume", "violet", nada(), channel="Photoshop"),
                     boton("Spotify", "volume", "teal", nada(), channel="Spotify"),
                     boton("Chrome", "volume", "sky", nada(), channel="Chrome"),
                     boton("Sistema", "volume", "amber", nada(), channel="Sistema"),
                 ]},
             ]},
            {"id": "ajustes", "name": "Ajustes", "icon": "cog", "columns": 4, "app": None,
             "subs": [
                 {"id": "aj-ajustes", "name": "Ajustes", "buttons": []},
             ]},
        ],
    }
CONFIG = None
candado_config = threading.RLock()

# ------------------------------------------------- seguridad: emparejamiento
# Desde la 1.7 ningún teléfono controla la PC sin emparejarse antes:
# la PC enseña un código de 6 dígitos en el editor; el teléfono lo escribe
# una sola vez y recibe un token largo que guarda y envía en cada petición
# (cabecera «X-iMandro-Token» por HTTP, primer mensaje «auth» por Bluetooth).
# En el servidor solo se guardan los hash (SHA-256) de los tokens, nunca el
# token en claro, en un archivo aparte: imandro-dispositivos.json.
# El editor de la PC recibe su propio token por /api/token-local, que solo
# responde a peticiones que vienen de ESTA PC (bucle local o su propia IP)
# y, desde la 1.7.9, solo sin cabecera Origin o con Origin y Host de la
# lista blanca literal; ver la nota junto a ese endpoint en do_GET.
DISPOSITIVOS = {"codigo": "", "lista": []}
candado_dispositivos = threading.Lock()

def _hash_token(token):
    return hashlib.sha256((token or "").encode("utf-8")).hexdigest()

def guardar_dispositivos():
    """Guardado atómico (temporal + renombrar) con copia .bak de la
    versión anterior en cada guardado (1.7.9): el archivo de
    dispositivos gana la misma red que la configuración."""
    with candado_dispositivos:
        if os.path.exists(ARCHIVO_DISPOSITIVOS):
            try:
                shutil.copyfile(ARCHIVO_DISPOSITIVOS, ARCHIVO_DISPOSITIVOS + ".bak")
            except Exception:
                pass
        tmp = ARCHIVO_DISPOSITIVOS + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(DISPOSITIVOS, f, ensure_ascii=False)
        os.replace(tmp, ARCHIVO_DISPOSITIVOS)

def _dispositivos_validos(datos):
    return (isinstance(datos, dict) and bool(datos.get("codigo"))
            and isinstance(datos.get("lista"), list))

def cargar_dispositivos():
    """Carga los emparejamientos sin perderlos NUNCA en silencio
    (1.7.9, auditoría S2): si el archivo está dañado, se conserva
    renombrado «.corrupta-<fecha>», se avisa también a servidor.log
    y se arranca con la última copia .bak válida; solo si no hay
    ninguna se empieza de cero, con código nuevo — y el daño queda
    escrito. Antes, un archivo dañado borraba TODOS los
    emparejamientos sin dejar rastro."""
    global DISPOSITIVOS
    if os.path.exists(ARCHIVO_DISPOSITIVOS):
        try:
            with open(ARCHIVO_DISPOSITIVOS, encoding="utf-8") as f:
                datos = json.load(f)
            if not _dispositivos_validos(datos):
                raise ValueError("el archivo no tiene la forma esperada")
            DISPOSITIVOS = datos
            return
        except Exception as e:
            guardada = ""
            try:
                guardada = ARCHIVO_DISPOSITIVOS + ".corrupta-" + time.strftime("%Y%m%d-%H%M%S")
                os.replace(ARCHIVO_DISPOSITIVOS, guardada)
            except Exception:
                guardada = "(no se pudo renombrar)"
            aviso = ("AVISO: el archivo de dispositivos estaba dañado (%s). "
                     "Se conserva en %s y se intenta la última copia buena."
                     % (e, guardada))
            print("[iMandro] " + aviso, flush=True)
            registra_servidor(aviso)
            bak = ARCHIVO_DISPOSITIVOS + ".bak"
            if os.path.exists(bak):
                try:
                    with open(bak, encoding="utf-8") as f:
                        datos = json.load(f)
                    if not _dispositivos_validos(datos):
                        raise ValueError("la copia tampoco es válida")
                    DISPOSITIVOS = datos
                    guardar_dispositivos()
                    aviso2 = ("Dispositivos recuperados de la copia .bak "
                              "(%d en la lista)." % len(DISPOSITIVOS.get("lista", [])))
                    print("[iMandro] " + aviso2, flush=True)
                    registra_servidor(aviso2)
                    return
                except Exception:
                    DISPOSITIVOS = None
    DISPOSITIVOS = {"codigo": "%06d" % secrets.randbelow(1000000), "lista": []}
    guardar_dispositivos()

# ------------------------------------------- freno de emparejamiento
# 1.7.9 (auditoría B1): el código de 6 dígitos es permanente; sin
# freno, un programa dentro de la red podía probarlo sin límite hasta
# acertar. Contador de fallos COMPARTIDO entre la puerta HTTP
# (/api/emparejar) y la Bluetooth («emparejar» en atender_bt): a los
# 10 fallos seguidos el emparejamiento se pausa 60 s — durante la
# pausa ni el código bueno entra — y la pausa se dobla en cada ronda
# (60, 120, 240… hasta un tope de 1 h). Un acierto reinicia todo.
# Cada bloqueo queda escrito en servidor.log. El código NO caduca ni
# se regenera solo: encaja con la forma de trabajar de Liesky y el
# freno ya quita el peligro práctico.
_freno = {"fallos": 0, "pausa_hasta": 0.0, "duracion": 60}
_candado_freno = threading.Lock()
FRENO_FALLOS = 10
FRENO_PAUSA_INICIAL = 60
FRENO_PAUSA_MAXIMA = 3600

def freno_activo():
    """Segundos de pausa de emparejamiento que quedan (0 = sin pausa)."""
    with _candado_freno:
        quedan = _freno["pausa_hasta"] - time.time()
    return quedan if quedan > 0 else 0.0

def freno_registra_fallo():
    """Anota un código fallido; al llegar a FRENO_FALLOS seguidos
    entra la pausa de la ronda (que se dobla para la siguiente)."""
    with _candado_freno:
        _freno["fallos"] += 1
        if _freno["fallos"] >= FRENO_FALLOS:
            duracion = _freno["duracion"]
            _freno["pausa_hasta"] = time.time() + duracion
            _freno["duracion"] = min(duracion * 2, FRENO_PAUSA_MAXIMA)
            _freno["fallos"] = 0
            registra_servidor("Emparejamiento pausado %d s: demasiados "
                              "códigos incorrectos seguidos." % duracion)

def freno_registra_acierto():
    """Un emparejamiento bueno reinicia el contador y la pausa."""
    with _candado_freno:
        _freno["fallos"] = 0
        _freno["duracion"] = FRENO_PAUSA_INICIAL
        _freno["pausa_hasta"] = 0.0

def msg_pausa_emparejar(quedan):
    """El mensaje que el panel enseña durante la pausa: explica la
    espera que toca, sin más tecnicismos."""
    if quedan > 90:
        return ("demasiados intentos: espera %d minutos e inténtalo otra vez"
                % int(round(quedan / 60.0)))
    return "demasiados intentos: espera un minuto e inténtalo otra vez"

# --------------------------------------- ventana de emparejamiento
# 1.9.2 (punto 2 de la revisión, el «modo emparejar»): el
# emparejamiento nace PAUSADO. Un teléfono nuevo solo entra mientras
# el editor tiene abierta la ventana con su botón «Permitir
# emparejar (2 minutos)» (POST /api/emparejar-ventana, solo editor);
# al pasar el tiempo, la ventana se cierra sola. Fuera de ella,
# /api/emparejar y el «emparejar» de Bluetooth contestan «pausado»
# con el aviso claro de abajo, y el panel enseña ese mismo texto.
# El freno de intentos de la 1.7.9 sigue vivo DENTRO de la ventana:
# son dos pausas distintas y no se pisan — la de la ventana manda
# primero porque sin ventana ni se mira el código.
_ventana_emp = {"hasta": 0.0}
_candado_ventana_emp = threading.Lock()
VENTANA_EMPAREJAR_S = 120
MSG_EMPAREJAR_PAUSADO = ("El emparejamiento está pausado. "
                         "Ábrelo desde el editor de la PC.")

def emparejar_quedan():
    """Segundos de ventana de emparejamiento que quedan (0 = pausado)."""
    with _candado_ventana_emp:
        quedan = _ventana_emp["hasta"] - time.time()
    return quedan if quedan > 0 else 0.0

def abrir_ventana_emparejar(segundos=VENTANA_EMPAREJAR_S):
    """Abre la ventana de emparejamiento los segundos dados (el editor
    pide 120) y devuelve cuántos quedan."""
    try:
        segundos = int(segundos)
    except Exception:
        segundos = VENTANA_EMPAREJAR_S
    segundos = max(1, min(segundos, 600))
    with _candado_ventana_emp:
        _ventana_emp["hasta"] = time.time() + segundos
    registra_servidor("Ventana de emparejamiento abierta %d s desde "
                      "el editor." % segundos)
    return emparejar_quedan()

# --------------------------------- copia previa a la actualización
def _copias_previas_actualizacion():
    """Copia previa a la actualización (1.9): la primera vez que una
    versión nueva arranca sobre datos de una anterior, ANTES de
    cargar y migrar nada, la configuración y los dispositivos se
    copian con el sello «pre-<versión>-<fecha>» junto a los
    originales. Se hace una sola vez por salto de versión (si ya hay
    una copia con el sello de esta versión, no se repite). Restaurar
    = cerrar iMandro y renombrar la copia a su nombre
    (imandro-config.json / imandro-dispositivos.json); queda escrito
    en servidor.log cada vez que se hace. Nunca lanza: si la copia
    falla, el arranque sigue."""
    try:
        if glob.glob(ARCHIVO_CONFIG + ".pre-" + VERSION + "-*") or \
           glob.glob(ARCHIVO_DISPOSITIVOS + ".pre-" + VERSION + "-*"):
            return  # la copia de este salto ya se hizo
        version_datos = ""
        if os.path.exists(ARCHIVO_CONFIG):
            try:
                with open(ARCHIVO_CONFIG, encoding="utf-8") as f:
                    version_datos = str(json.load(f).get("version", "") or "")
            except Exception:
                version_datos = ""
        if version_datos == VERSION:
            return  # los datos ya son de esta versión: nada que sellar
        sello = time.strftime("%Y%m%d-%H%M%S")
        hechas = []
        for ruta in (ARCHIVO_CONFIG, ARCHIVO_DISPOSITIVOS):
            if os.path.exists(ruta):
                destino = "%s.pre-%s-%s" % (ruta, VERSION, sello)
                try:
                    shutil.copyfile(ruta, destino)
                    hechas.append(os.path.basename(destino))
                except Exception:
                    pass
        if hechas:
            registra_servidor(
                "Copia previa a la actualización a la %s hecha (los datos "
                "eran de la %s): %s. Para volver atrás: cierra iMandro y "
                "renombra la copia a su nombre (imandro-config.json / "
                "imandro-dispositivos.json)."
                % (VERSION, version_datos or "versión anterior",
                   ", ".join(hechas)))
    except Exception:
        pass

def token_valido(token):
    """Devuelve el dispositivo autorizado de ese token, o None."""
    if not token:
        return None
    h = _hash_token(token)
    # 1.9.1 (punto 7): la escritura de «ultimo» también va con el
    # candado de dispositivos — guardar_dispositivos lo tomaba para
    # el archivo, pero esta mutación en memoria quedaba fuera.
    with candado_dispositivos:
        for d in DISPOSITIVOS.get("lista", []):
            if secrets.compare_digest(d.get("hash", ""), h):
                d["ultimo"] = time.strftime("%Y-%m-%d %H:%M")
                return d
    return None

def crear_token(nombre):
    token = secrets.token_urlsafe(32)
    with candado_dispositivos:
        DISPOSITIVOS.setdefault("lista", []).append({
            "id": secrets.token_hex(4),
            "nombre": (nombre or "Teléfono").strip()[:60] or "Teléfono",
            "hash": _hash_token(token),
            "creado": time.strftime("%Y-%m-%d %H:%M"),
            "ultimo": time.strftime("%Y-%m-%d %H:%M"),
        })
    guardar_dispositivos()
    return token

def token_del_editor():
    """Token propio y permanente del editor de esta PC. Se crea la primera
    vez y se reutiliza; aparece en la lista como «Editor de esta PC»."""
    for d in DISPOSITIVOS.get("lista", []):
        if d.get("editor") and d.get("token"):
            return d["token"]
    token = secrets.token_urlsafe(32)
    with candado_dispositivos:
        DISPOSITIVOS.setdefault("lista", []).append({
            "id": "editor", "nombre": "Editor de esta PC", "editor": True,
            "hash": _hash_token(token), "token": token,
            "creado": time.strftime("%Y-%m-%d %H:%M"),
            "ultimo": time.strftime("%Y-%m-%d %H:%M"),
        })
    guardar_dispositivos()
    return token

# 2.0: fuera los packs ps1/ps5. Equivalencia de cada icono de pack
# (por el nombre tras el número, igual en ps1 y ps5) al icono nuevo
# de Photoshop («ps:<id>», el juego aprobado de Touch) o a un SVG de
# uso general. La misma tabla vive en static/iconos-nuevos.js
# (MIGRACION_PACK) para el editor y el panel. Una clave de pack que
# no esté en la tabla pasa al genérico «blank», sin inventar.
MIGRACION_ICONOS_PACK = {
    "nuevo": "ps:documentos",
    "abrir": "folder",
    "guardar": "save",
    "guardar_como": "save",
    "cerrar": "blank",
    "importar": "ps:documentos",
    "exportar": "export",
    "imprimir": "pagina",
    "información": "ps:ojo",
    "preferencias": "cog",
    "deshacer": "undo",
    "rehacer": "redo",
    "historial": "ps:pincel-historia",
    "acciones": "play",
    "procesar_lote": "steps",
    "marco_rectangular": "ps:marco",
    "marco_elíptico": "ps:marco-eliptico",
    "lazo": "ps:lazo",
    "lazo_poligonal": "ps:lazo-poligonal",
    "lazo_magnético": "ps:lazo-magnetico",
    "selección_rápida": "ps:seleccion-rapida",
    "varita_mágica": "ps:varita",
    "seleccionar_sujeto": "ps:seleccion-objetos",
    "seleccionar_cielo": "ps:seleccion-objetos",
    "rango_de_color": "ps:muestra-color",
    "invertir_selección": "ps:marco",
    "deseleccionar": "ps:marco",
    "máscara_rápida": "ps:mascara",
    "perfeccionar_borde": "ps:seleccion-rapida",
    "pluma_de_selección": "ps:pluma-curvatura",
    "selección_de_objetos": "ps:seleccion-objetos",
    "recortar": "ps:recortar",
    "recorte_perspectiva": "ps:recorte-perspectiva",
    "sector": "ps:sector",
    "mover": "ps:mover",
    "mesa_de_trabajo": "ps:mesa-trabajo",
    "cuentagotas": "ps:cuentagotas",
    "regla": "ps:regla",
    "nota": "ps:nota",
    "mano": "ps:mano",
    "zoom": "ps:zoom",
    "rotar_vista": "ps:rotar-vista",
    "encajar_pantalla": "ps:vista-previa",
    "guías": "ps:regla",
    "mostrar_reglas": "ps:regla",
    "pincel": "ps:pincel",
    "lápiz": "ps:lapiz",
    "pincel_mezclador": "ps:pincel-mezclador",
    "borrador": "ps:borrador",
    "borrador_de_fondo": "ps:borrador-fondo",
    "borrador_mágico": "ps:borrador-magico",
    "degradado": "ps:degradado",
    "bote_de_pintura": "ps:bote-pintura",
    "desenfocar": "ps:desenfocar",
    "enfocar": "ps:enfocar",
    "dedo": "ps:dedo",
    "sobreexponer": "ps:sobreexponer",
    "subexponer": "ps:subexponer",
    "esponja": "ps:esponja",
    "clonar": "ps:tampon",
    "pincel_corrector": "ps:corrector",
    "parche": "ps:parche",
    "mover_contenido": "ps:mover-contenido",
    "ojos_rojos": "ps:ojos-rojos",
    "eliminar_objeto": "ps:quitar-ia",
    "blanquear_dientes": "teeth",
    "quitar_manchas": "ps:corrector-puntual",
    "panel_capas": "ps:capas",
    "nueva_capa": "ps:capas",
    "grupo": "ps:grupo",
    "máscara_de_capa": "ps:mascara",
    "máscara_de_recorte": "ps:mascara",
    "capa_de_ajuste": "sliders",
    "estilos_de_capa": "ps:capas",
    "modo_de_fusión": "ps:capas",
    "opacidad": "ps:ojo",
    "relleno": "ps:bote-pintura",
    "bloquear_capa": "ps:candado",
    "mostrar_ocultar": "ps:ojo",
    "enlazar_capas": "ps:grupo",
    "alinear_capas": "ps:mover",
    "distribuir_capas": "ps:mover",
    "niveles": "sliders",
    "curvas": "curvas",
    "exposición": "light",
    "tono_saturación": "ps:colores",
    "equilibrio_de_color": "ps:colores",
    "blanco_y_negro": "mitad",
    "filtro_de_fotografía": "photo",
    "mezclador_de_canales": "ps:colores",
    "consulta_de_color_lut": "ps:colores",
    "mapa_de_degradado": "ps:degradado",
    "intensidad": "sliders",
    "corrección_selectiva": "ps:colores",
    "reemplazar_color": "ps:sustitucion-color",
    "umbral": "mitad",
    "posterizar": "ps:colores",
    "galería_de_filtros": "ps:ajustes",
    "desenfoque_gaussiano": "ps:desenfocar",
    "desenfoque_movimiento": "ps:desenfocar",
    "desenfoque_de_lente": "ps:desenfocar",
    "enfocar_más": "ps:enfocar",
    "ruido": "ps:esponja",
    "licuar": "liquify",
    "corrección_de_lente": "camera",
    "distorsionar": "liquify",
    "viñeta": "ps:vista-previa",
    "camera_raw": "camera",
    "filtros_neuronales": "shine",
    "desenfoque": "ps:desenfocar",
    "pixelizar": "app",
    "efectos_3d": "ps:forma-poligono",
    "texto": "ps:texto",
    "texto_vertical": "ps:texto-vertical",
    "deformar_texto": "ps:texto",
    "rectángulo": "ps:forma-rectangulo",
    "elipse": "ps:forma-elipse",
    "línea": "ps:forma-linea",
    "forma_personalizada": "ps:forma-personalizada",
    "pluma": "ps:pluma",
    "pluma_curvatura": "ps:pluma-curvatura",
    "trazado": "ps:seleccion-trazado"
}


def _migrar_clave_icono(clave):
    if not isinstance(clave, str) or not clave.startswith("pack:"):
        return clave
    base = clave[5:].rsplit("/", 1)[-1]
    i = 0
    while i < len(base) and base[i].isdigit():
        i += 1
    if i < len(base) and base[i] == "_":
        base = base[i + 1:]
    return MIGRACION_ICONOS_PACK.get(base, "blank")


def migrar_iconos_pack(cfg):
    """2.0: las claves «pack:ps1/…»/«pack:ps5/…» guardadas en
    botones, páginas, subpáginas y favoritos de iconos pasan a su
    equivalente nuevo. Idempotente: sin claves de pack no cambia
    nada (devuelve False) y correrla dos veces da lo mismo. No toca
    «Mis iconos»/«Mis botones» (son imágenes propias, no claves)."""
    if not isinstance(cfg, dict):
        return False
    cambio = False

    def _en(obj):
        nonlocal cambio
        if isinstance(obj, dict) and isinstance(obj.get("icon"), str):
            nuevo = _migrar_clave_icono(obj["icon"])
            if nuevo != obj["icon"]:
                obj["icon"] = nuevo
                cambio = True

    for pg in cfg.get("pages", []) or []:
        if not isinstance(pg, dict):
            continue
        _en(pg)
        for b in pg.get("buttons", []) or []:
            _en(b)
        for s in pg.get("subs", []) or []:
            if not isinstance(s, dict):
                continue
            _en(s)
            for b in s.get("buttons", []) or []:
                _en(b)
    favs = cfg.get("favIconos")
    if isinstance(favs, list):
        nuevos = []
        for f in favs:
            nf = _migrar_clave_icono(f)
            if nf != f:
                cambio = True
            if nf not in nuevos:
                nuevos.append(nf)
        if nuevos != favs:
            cfg["favIconos"] = nuevos
            cambio = True
    return cambio


def quitar_barras(cfg):
    """v1.6.1: las barras deslizantes desaparecen. Se retiran de cada
    página al cargar la configuración, para que una copia vieja las
    pierda también en la PC y nunca lleguen a los teléfonos.
    Etapa 1 (v200): solo se quitan las barras; las «subs» y los campos
    nuevos («size», «widget», «fav», «app», «stat», «channel») se
    conservan tal cual."""
    for pg in (cfg or {}).get("pages", []):
        pg.pop("sliders", None)

def cargar_config():
    """Carga la configuración sin perderla NUNCA en silencio (1.7):
    si el archivo está dañado, se conserva renombrado «.corrupta-<fecha>»,
    se avisa y se arranca con la última copia .bak válida; solo si no hay
    ninguna se usa la de fábrica (y la dañada sigue guardada aparte)."""
    global CONFIG
    if os.path.exists(ARCHIVO_CONFIG):
        try:
            with open(ARCHIVO_CONFIG, encoding="utf-8") as f:
                CONFIG = json.load(f)
            if not isinstance(CONFIG, dict) or "pages" not in CONFIG:
                raise ValueError("la configuración no tiene páginas")
            quitar_barras(CONFIG)
            migrar_v150()
            migrar_v172()
            migrar_v200()
            migrar_ids_botones()
            if migrar_iconos_pack(CONFIG):
                guardar_config(subir_rev=False)
            asegurar_touch_config()
            return
        except Exception as e:
            guardada = ""
            try:
                guardada = ARCHIVO_CONFIG + ".corrupta-" + time.strftime("%Y%m%d-%H%M%S")
                os.replace(ARCHIVO_CONFIG, guardada)
            except Exception:
                guardada = "(no se pudo renombrar)"
            # 1.7.9 (auditoría S1): el aviso va también a servidor.log;
            # antes solo iba a un print() que bajo pythonw no se ve en
            # ningún sitio y la recuperación no dejaba rastro.
            aviso = ("AVISO: la configuración estaba dañada (%s). "
                     "Se conserva en %s y se intenta la última copia buena."
                     % (e, guardada))
            print("[iMandro] " + aviso, flush=True)
            registra_servidor(aviso)
            bak = ARCHIVO_CONFIG + ".bak"
            if os.path.exists(bak):
                try:
                    with open(bak, encoding="utf-8") as f:
                        CONFIG = json.load(f)
                    if not isinstance(CONFIG, dict) or "pages" not in CONFIG:
                        raise ValueError("la copia tampoco es válida")
                    quitar_barras(CONFIG)
                    guardar_config(subir_rev=False)
                    migrar_v150()
                    migrar_v172()
                    migrar_v200()
                    migrar_ids_botones()
                    if migrar_iconos_pack(CONFIG):
                        guardar_config(subir_rev=False)
                    asegurar_touch_config()
                    aviso2 = "Configuración recuperada de la copia .bak."
                    print("[iMandro] " + aviso2, flush=True)
                    registra_servidor(aviso2)
                    return
                except Exception:
                    CONFIG = None
    CONFIG = config_por_defecto()
    asegurar_ids_botones(CONFIG)
    CONFIG["_ids193"] = True
    asegurar_touch_config()
    guardar_config(subir_rev=False)

def guardar_config(subir_rev=True):
    """Guardado atómico (temporal + renombrar) con copia .bak automática
    de la configuración anterior en cada guardado (1.7), para poder volver
    atrás si un guardado o una importación salen mal."""
    with candado_config:
        if subir_rev:
            CONFIG["_rev"] = int(CONFIG.get("_rev", 1)) + 1
        if os.path.exists(ARCHIVO_CONFIG):
            try:
                shutil.copyfile(ARCHIVO_CONFIG, ARCHIVO_CONFIG + ".bak")
            except Exception:
                pass
        tmp = ARCHIVO_CONFIG + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(CONFIG, f, ensure_ascii=False)
            f.flush()
            try:
                os.fsync(f.fileno())
            except Exception:
                pass
        os.replace(tmp, ARCHIVO_CONFIG)


def asegurar_touch_config():
    """iMandro Touch: la personalización de Touch vive en la
    clave nueva «touch» de la configuración, sin tocar el modelo
    v200. Migración idempotente como las de siempre: una
    configuración anterior (sin la clave) la gana con los valores
    por defecto y guardar_config() deja su .bak; una que ya la trae
    completa no se reescribe."""
    if photoshop_monitor is None or not isinstance(CONFIG, dict):
        return
    actual = CONFIG.get("touch")
    normalizada = photoshop_monitor.normalizar_config_touch(actual, actual)
    if actual != normalizada:
        CONFIG["touch"] = normalizada
        guardar_config(subir_rev=False)


def migrar_v150():
    """v1.5: añade la página «Herramientas» a las configuraciones que ya existían.

    Se hace una sola vez (queda la marca «_herramientas150»): si el usuario
    borra la página después, no vuelve a aparecer. No toca ninguna otra página
    ni ningún botón de la configuración.
    Etapa 1 (v200): una config ya en modelo v200 NO recibe la página:
    «Herramientas» ya existe como subpágina de Photoshop, y añadir la
    página vieja la duplicaría (5 páginas en vez de 4). Se detecta por
    que alguna página ya tenga «subs», o por que ya exista una sub
    llamada «Herramientas»."""
    if CONFIG.get("_herramientas150"):
        return
    CONFIG["_herramientas150"] = True
    paginas = CONFIG.get("pages", [])
    if any(pg.get("subs") for pg in paginas):
        return
    if any((s.get("name") or "").strip().lower() == "herramientas"
           for pg in paginas for s in pg.get("subs", [])):
        return
    if not any(pg.get("id") == "herramientas" for pg in paginas):
        CONFIG.setdefault("pages", []).append(pagina_herramientas())
    guardar_config(subir_rev=False)

def migrar_v172():
    """v1.7.2: en la página «Herramientas», los botones de «Selección de
    objetos» y «Quitar manchas» pasan a los iconos nuevos del paquete de
    Photoshop (las entradas 023_selección_de_objetos y 061_quitar_manchas,
    que estrenan dibujo en esta versión). Hasta la 1.7.1 esos dos botones
    apuntaban a «023_seleccionar_sujeto» y a la tirita genérica «curita».

    Se hace una sola vez (marca «_iconos172») y solo toca esos dos botones
    de esa página, identificados por su herramienta; ningún otro botón ni
    ninguna otra página de la configuración se modifica."""
    if CONFIG.get("_iconos172"):
        return
    CONFIG["_iconos172"] = True
    nuevos = {
        "objectSelectionTool": "ps:seleccion-objetos",
        "spotHealingBrushTool": "ps:corrector-puntual",
    }
    for pg in CONFIG.get("pages", []):
        if pg.get("id") != "herramientas":
            continue
        for b in pg.get("buttons", []):
            accion = b.get("action") or {}
            if accion.get("type") == "pstool" and accion.get("tool") in nuevos:
                b["icon"] = nuevos[accion["tool"]]
    guardar_config(subir_rev=False)

def _migrar_1912():
    """1.9.12: limpieza aprobada el 2026-12-09. Idempotente y sin
    romper nada (corre en cada arranque, como las _asegurar de
    antes; con todo ya migrado no cambia nada):
    - Discos: la visibilidad pasa de la clave vieja «rendimiento»
      (diskc, diskd…) a «discos_visibles» ({"c": true, "d": false});
      un False puesto a mano sigue siendo False. Después se borra
      «rendimiento» entera.
    - Se borran las claves de las dos vistas retiradas de la 1.9.11.
    - Iconos nuevos de trazo fino (1,5 px): los botones de fábrica
      que aún llevan el icono viejo reciben el nuevo (solo si el
      nombre y el icono viejo coinciden con los de fábrica: un icono
      cambiado a mano no se toca). Las 4 subpáginas de PC reciben su
      icono (pulse/apps/sliders/steps) si aún no tienen uno, y la
      página Ajustes pasa de «gear» a «cog».
    Devuelve True si cambió algo."""
    cambio = False
    # Discos: de «rendimiento» a «discos_visibles».
    rend = CONFIG.get("rendimiento")
    if isinstance(rend, dict):
        vis = CONFIG.get("discos_visibles")
        if not isinstance(vis, dict):
            vis = {}
            CONFIG["discos_visibles"] = vis
        for clave, valor in list(rend.items()):
            if (isinstance(clave, str) and clave.startswith("disk")
                    and len(clave) == 5):
                letra = clave[4:].lower()
                if letra not in vis:
                    vis[letra] = bool(valor)
                    cambio = True
    if "rendimiento" in CONFIG:
        del CONFIG["rendimiento"]
        cambio = True
    if "servidor_ia" in CONFIG:
        del CONFIG["servidor_ia"]
        cambio = True
    if "ia_linea" in CONFIG:
        del CONFIG["ia_linea"]
        cambio = True
    # Iconos nuevos de los botones de fábrica (nombre + icono viejo).
    nuevos_iconos = [
        ("Abrir Chrome", "chrome", "app"),
        ("Abrir Lightroom", "photo", "app"),
        ("Abrir Word", "word", "folder"),
        ("Abrir Excel", "excel", "folder"),
        ("Abrir Notas", "notes", "folder"),
        ("Abrir Calculadora", "calc", "clock"),
        ("Abrir Configuración", "cog", "key"),
        ("Abrir configuración", "cog", "key"),
        ("Suspender", "moon", "clock"),
        ("Apagar", "power", "blank"),
        ("Terminar el día", "moon", "clock"),
    ]
    iconos_sub = {"pc-estado": "pulse", "pc-programas": "apps",
                  "pc-sistema": "sliders", "pc-secuencias": "steps"}
    for pg in CONFIG.get("pages", []) or []:
        if not isinstance(pg, dict):
            continue
        if pg.get("id") == "ajustes" and pg.get("icon") == "gear":
            pg["icon"] = "cog"
            cambio = True
        botones = []
        for s in pg.get("subs", []) or []:
            if not isinstance(s, dict):
                continue
            nuevo = iconos_sub.get(s.get("id"))
            if nuevo and not s.get("icon"):
                s["icon"] = nuevo
                cambio = True
            botones.extend(s.get("buttons", []) or [])
        botones.extend(pg.get("buttons", []) or [])
        for b in botones:
            if not isinstance(b, dict):
                continue
            for nombre, nuevo, viejo in nuevos_iconos:
                if b.get("name") == nombre and b.get("icon") == viejo:
                    b["icon"] = nuevo
                    cambio = True
                    break
    return cambio


def _migrar_1913():
    """1.9.13: Estado en vivo por widgets separados (maqueta aprobada
    el 2026-12-09). Idempotente y sin romper nada (corre en cada
    arranque, como _migrar_1912; con todo ya migrado no cambia nada):
    - El widget único «stats» («Estadísticas de la PC») se sustituye
      en su mismo sitio por 6 widgets «stat» 2x2: Procesador, Gráfica,
      Memoria RAM, Red Wi-Fi y un widget de disco por cada disco
      visible, con «disco»: "C:"/"D:". Los discos visibles son los
      que da _discos() en esta PC menos los apagados en
      «discos_visibles» (ausente = visible; _migrar_1912 ya trajo ahí
      los que la 1.9.10 guardaba en «rendimiento»). La mini de disco
      de la configuración no lleva «letra» (es un solo botón
      «Disco SSD»), así que las letras salen de los discos reales de
      la PC, no de la mini.
    - Se borran las minis de disco (stat "disk") y de Temp. GPU (stat
      "temp"): el widget de disco ya enseña usado + lectura/escritura
      y la baldosa Gráfica ya enseña la temperatura. Se quedan
      Batería UPS y Reloj.
    - Se quitan los 3 botones de listas del Reproductor («Lista para
      editar», «Quinceañera 2026», «Música suave de estudio») SOLO si
      siguen siendo los de fábrica (abrir Spotify.exe): si el botón
      con ese nombre fue editado (otro programa u otra acción), se
      deja. Ningún otro botón se toca: sus botones personales
      (tus botones personales) se quedan.
    - Se borra la clave «discos_visibles»: ya no la lee nadie (ver un
      disco es poner su widget, no verlo es quitarlo).
    Los widgets nuevos nacen SIN «id»: migrar_ids_botones() (que corre
    después en cargar_config) les asigna uno estable. La copia .bak
    de antes de migrar la hace guardar_config(), como siempre.
    Devuelve True si cambió algo."""
    cambio = False

    def _nombre_disco(letra):
        # Como etiquetaFilaDisco() del panel: «Disco C:» en Windows;
        # en Linux el punto de montaje, con su último tramo.
        L = str(letra or "")
        if L == "/":
            return "Disco /"
        if len(L) == 1:
            return "Disco " + L + ":"
        if len(L) == 2 and L[1] == ":":
            return "Disco " + L
        trozos = [t for t in L.split("/") if t]
        return "Disco " + (trozos[-1] if trozos else L)

    try:
        discos_reales = [d.get("letter") for d in _discos()
                         if isinstance(d, dict) and d.get("letter")]
    except Exception:
        discos_reales = []
    vis = CONFIG.get("discos_visibles")
    if not isinstance(vis, dict):
        vis = {}
    letras = [L for L in discos_reales
              if vis.get(str(L).lower()) is not False]
    if not letras:
        # Sin discos legibles: valen las letras de «discos_visibles»
        # que no estén apagadas (una sola letra, como "c").
        letras = [k.upper() + ":" for k, v in sorted(vis.items())
                  if v is not False and isinstance(k, str) and len(k) == 1]
    nuevos_stat = [
        {"name": "Procesador", "icon": "cpu", "color": "violet",
         "stat": "cpu"},
        {"name": "Gráfica", "icon": "gpu", "color": "amber",
         "stat": "gpu"},
        {"name": "Memoria RAM", "icon": "ram", "color": "teal",
         "stat": "ram"},
        {"name": "Red Wi-Fi", "icon": "wifi", "color": "sky",
         "stat": "net"},
    ]
    for letra in letras:
        nuevos_stat.append({"name": _nombre_disco(letra), "icon": "drive",
                            "color": "violet", "stat": "disk",
                            "disco": letra})

    def _listas_botones(pg):
        listas = []
        for s in pg.get("subs", []) or []:
            if isinstance(s, dict) and isinstance(s.get("buttons"), list):
                listas.append(s["buttons"])
        if isinstance(pg.get("buttons"), list):
            listas.append(pg["buttons"])
        return listas

    nombres_listas = ("Lista para editar", "Quinceañera 2026",
                      "Música suave de estudio")
    for pg in CONFIG.get("pages", []) or []:
        if not isinstance(pg, dict):
            continue
        for botones in _listas_botones(pg):
            i = 0
            while i < len(botones):
                b = botones[i]
                if isinstance(b, dict) and b.get("widget") == "stats":
                    nuevos = []
                    for n in nuevos_stat:
                        w = {"name": n["name"], "icon": n["icon"],
                             "color": n["color"],
                             "action": {"type": "none"}, "size": "2x2",
                             "widget": "stat", "stat": n["stat"]}
                        if n.get("disco"):
                            w["disco"] = n["disco"]
                        nuevos.append(w)
                    botones[i:i + 1] = nuevos
                    i += len(nuevos)
                    cambio = True
                    continue
                i += 1
            antes = len(botones)
            botones[:] = [b for b in botones
                          if not (isinstance(b, dict)
                                  and b.get("widget") == "ministat"
                                  and b.get("stat") in ("disk", "temp"))]
            if len(botones) != antes:
                cambio = True
            antes = len(botones)
            botones[:] = [b for b in botones
                          if not (isinstance(b, dict)
                                  and b.get("name") in nombres_listas
                                  and isinstance(b.get("action"), dict)
                                  and b["action"].get("type") == "open"
                                  and b["action"].get("target") == "Spotify.exe")]
            if len(botones) != antes:
                cambio = True
    if "discos_visibles" in CONFIG:
        del CONFIG["discos_visibles"]
        cambio = True
    return cambio


def migrar_v200():
    """Etapa 1 (v200): las páginas pasan del formato plano de la 1.9.7
    ({buttons} en la página) al modelo con subpáginas con nombre.
    Cada página sin «subs» recibe una sola subpágina con su mismo
    nombre y sus botones, y el «buttons» de nivel página desaparece.
    No toca «columns» ni «app»: una config 1.9.7 con 3 columnas sigue
    con 3, y una página vinculada a Photoshop sigue vinculada.
    Se hace una sola vez (marca «_v200», como las migraciones de
    siempre); con las subpáginas ya puestas no cambia nada. Las
    páginas nuevas que cree el editor ya nacen con «subs» y con
    «columns»: 4.
    1.9.12: además migra la limpieza de esa versión (ver
    _migrar_1912), también en configuraciones que ya pasaron por
    esta migración. 1.9.13: además migra los widgets separados de
    Estado en vivo (ver _migrar_1913), que corre DESPUÉS de
    _migrar_1912 porque lee «discos_visibles» (que esa trae de
    «rendimiento»).
    El tamaño del widget de música («player») NO se migra: manda el
    «size» guardado que escogió Liesky en el editor (4x2 todo lo
    ancho, 2x2 o 2x1; orden suya del 27 dic 2026). Quien ya lo tenía
    a todo lo ancho se queda así hasta cambiarlo, y un tamaño válido
    nunca se reescribe al arrancar."""
    cambio = _migrar_1912()
    cambio = _migrar_1913() or cambio
    if cambio:
        guardar_config(subir_rev=False)
    if CONFIG.get("_v200"):
        return
    CONFIG["_v200"] = True
    for pg in CONFIG.get("pages", []):
        botones = pg.pop("buttons", None)
        subs = pg.get("subs")
        if subs:
            if botones:
                # Página con subs y botones viejos a la vez: los botones
                # pasan a la primera subpágina en vez de perderse.
                subs[0].setdefault("buttons", []).extend(botones)
            continue
        pg["subs"] = [{"id": "%s-1" % (pg.get("id") or "pagina"),
                       "name": pg.get("name") or "",
                       "buttons": botones or []}]
    asegurar_ids_botones(CONFIG)
    guardar_config(subir_rev=False)

def asegurar_ids_botones(cfg):
    """1.9.3 (punto 1): cada botón de la configuración lleva un «id»
    estable, que es lo que el teléfono manda al tocarlo (la acción ya
    no viaja: la busca el servidor en su configuración guardada).
    Aquí se asignan los ids que falten y se deshacen los duplicados
    (una copia de un botón nace con el id de su original: el primero
    conserva el suyo y la copia recibe uno nuevo). No se toca ningún
    otro campo. Devuelve True si cambió algo; es idempotente: con
    todos los ids puestos y sin duplicados no cambia nada.
    Etapa 1 (v200): también se asignan dentro de las «subs»; una
    página plana vieja (sin subs) se lee igual que antes."""
    usados = set()
    contador = [0]

    def nuevo_id():
        while True:
            contador[0] += 1
            candidato = "b%d" % contador[0]
            if candidato not in usados:
                usados.add(candidato)
                return candidato

    cambio = [False]

    def asigna(botones):
        for b in botones or []:
            bid = b.get("id")
            if not bid or bid in usados:
                b["id"] = nuevo_id()
                cambio[0] = True
            else:
                usados.add(bid)

    for pg in (cfg or {}).get("pages", []):
        subs = pg.get("subs")
        if subs:
            for s in subs:
                asigna(s.get("buttons", []))
        else:
            asigna(pg.get("buttons", []))
    return cambio[0]

def migrar_ids_botones():
    """1.9.3 (punto 1): migración única al primer arranque de esta
    versión — los botones de las configuraciones que ya existían
    reciben su «id» estable (marca «_ids193», como las migraciones
    de siempre). No sube la _rev ni toca nada más de la
    configuración; los emparejamientos y los tokens no cambian."""
    if CONFIG.get("_ids193"):
        return
    asegurar_ids_botones(CONFIG)
    CONFIG["_ids193"] = True
    guardar_config(subir_rev=False)

# ------------------------------------- Win32 declarado (1.9.1)
# Instancias propias de las DLL con use_last_error=True y los
# prototipos declarados UNA vez: con ctypes.windll, get_last_error()
# no es fiable y las llamadas sin firma improvisan la conversión de
# cada argumento (así se perdía la «Ñ»: VkKeyScanW recibía el
# carácter como ANSI y devolvía -1). Las pruebas pueden sustituir la
# función SendInput por una falsa (SEND_INPUT_PRUEBA) y el resolvedor
# de caracteres por otro (VK_KEY_SCAN), sin Windows.
_user32_declarado = None
_kernel32_declarado = None
_advapi32_declarado = None
SEND_INPUT_PRUEBA = None

# Callback de EnumWindows (1.9.15, respaldo AIMP): en Windows es
# WINFUNCTYPE (stdcall); fuera, CFUNCTYPE para que el módulo cargue
# igual en la VM de pruebas, donde nunca se llama.
_WNDENUMPROC = (ctypes.WINFUNCTYPE if ES_WINDOWS else ctypes.CFUNCTYPE)(
    wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


class KEYBDINPUT(ctypes.Structure):
    # dwExtraInfo es ULONG_PTR (c_size_t). En el Windows de 64 bits
    # la estructura mide 24 bytes; el ctypes de Linux la cuenta como
    # 32 por su alineación, y da igual: lo que SendInput exige es el
    # tamaño de INPUT, que sale 40 en los dos sitios.
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.c_size_t)]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT),
                ("_relleno", ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    # En 64 bits: type (4) + relleno (4) + la unión alineada a 8
    # (32 bytes, como la MOUSEINPUT mayor) = 40 bytes en total.
    # El banco lo verifica con sizeof.
    _fields_ = [("type", wintypes.DWORD), ("u", _INPUT_UNION)]


def _user32():
    global _user32_declarado
    if _user32_declarado is None:
        u = ctypes.WinDLL("user32", use_last_error=True)
        u.VkKeyScanW.argtypes = [ctypes.c_wchar]
        u.VkKeyScanW.restype = ctypes.c_short
        u.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT),
                                ctypes.c_int]
        u.SendInput.restype = wintypes.UINT
        u.GetForegroundWindow.argtypes = []
        u.GetForegroundWindow.restype = wintypes.HWND
        u.GetWindowThreadProcessId.argtypes = [wintypes.HWND,
                                               ctypes.POINTER(wintypes.DWORD)]
        u.GetWindowThreadProcessId.restype = wintypes.DWORD
        # 1.9.15 (respaldo AIMP de «Sonando ahora»): enumerar las
        # ventanas y leer su título y su clase.
        u.EnumWindows.argtypes = [_WNDENUMPROC, wintypes.LPARAM]
        u.EnumWindows.restype = wintypes.BOOL
        u.IsWindowVisible.argtypes = [wintypes.HWND]
        u.IsWindowVisible.restype = wintypes.BOOL
        # 2.1: saber si Photoshop está minimizado SIN tocar su
        # ventana (IsIconic solo pregunta; no lo trae al frente).
        u.IsIconic.argtypes = [wintypes.HWND]
        u.IsIconic.restype = wintypes.BOOL
        u.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        u.GetWindowTextLengthW.restype = ctypes.c_int
        u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR,
                                     ctypes.c_int]
        u.GetWindowTextW.restype = ctypes.c_int
        u.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR,
                                    ctypes.c_int]
        u.GetClassNameW.restype = ctypes.c_int
        # v6 (brillo DDC/CI): enumerar los monitores para abrir sus
        # monitores físicos con dxva2. El callback es
        # _MONITORENUMPROC (definido en la sección de brillo).
        u.EnumDisplayMonitors.argtypes = [wintypes.HDC, ctypes.c_void_p,
                                          _MONITORENUMPROC, wintypes.LPARAM]
        u.EnumDisplayMonitors.restype = wintypes.BOOL
        _user32_declarado = u
    return _user32_declarado


def _kernel32():
    global _kernel32_declarado
    if _kernel32_declarado is None:
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL,
                                   wintypes.LPCWSTR]
        k.CreateMutexW.restype = wintypes.HANDLE
        k.SetLastError.argtypes = [wintypes.DWORD]
        k.SetLastError.restype = None
        k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL,
                                  wintypes.DWORD]
        k.OpenProcess.restype = wintypes.HANDLE
        k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD,
                                                 wintypes.LPWSTR,
                                                 ctypes.POINTER(wintypes.DWORD)]
        k.QueryFullProcessImageNameW.restype = wintypes.BOOL
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        k.CloseHandle.restype = wintypes.BOOL
        # Etapa 3 (_expulsar_usb): unidades y volúmenes.
        k.GetLogicalDrives.argtypes = []
        k.GetLogicalDrives.restype = wintypes.DWORD
        k.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
        k.GetDriveTypeW.restype = wintypes.UINT
        k.GetVolumeNameForVolumeMountPointW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR,
                                                        wintypes.DWORD]
        k.GetVolumeNameForVolumeMountPointW.restype = wintypes.BOOL
        # 1.9.10: discos fijos.
        k.GetDiskFreeSpaceExW.argtypes = [wintypes.LPCWSTR,
                                          ctypes.POINTER(ctypes.c_ulonglong),
                                          ctypes.POINTER(ctypes.c_ulonglong),
                                          ctypes.POINTER(ctypes.c_ulonglong)]
        k.GetDiskFreeSpaceExW.restype = wintypes.BOOL
        k.GetVolumeInformationW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR,
                                            wintypes.DWORD,
                                            ctypes.POINTER(wintypes.DWORD),
                                            ctypes.POINTER(wintypes.DWORD),
                                            ctypes.POINTER(wintypes.DWORD),
                                            wintypes.LPWSTR, wintypes.DWORD]
        k.GetVolumeInformationW.restype = wintypes.BOOL
        # 1.9.9 (_bus_tipo): tipo de bus por IOCTL, sin depender del
        # árbol de dispositivos.
        k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                                  ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                                  wintypes.HANDLE]
        k.CreateFileW.restype = wintypes.HANDLE
        k.DeviceIoControl.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p,
                                      wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD,
                                      ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
        k.DeviceIoControl.restype = wintypes.BOOL
        _kernel32_declarado = k
    return _kernel32_declarado


def _advapi32():
    global _advapi32_declarado
    if _advapi32_declarado is None:
        a = ctypes.WinDLL("advapi32", use_last_error=True)
        a.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD,
                                       ctypes.POINTER(wintypes.HANDLE)]
        a.OpenProcessToken.restype = wintypes.BOOL
        a.GetTokenInformation.argtypes = [wintypes.HANDLE, ctypes.c_int,
                                          ctypes.c_void_p, wintypes.DWORD,
                                          ctypes.POINTER(wintypes.DWORD)]
        a.GetTokenInformation.restype = wintypes.BOOL
        a.GetSidSubAuthorityCount.argtypes = [ctypes.c_void_p]
        a.GetSidSubAuthorityCount.restype = ctypes.POINTER(ctypes.c_ubyte)
        a.GetSidSubAuthority.argtypes = [ctypes.c_void_p, wintypes.DWORD]
        a.GetSidSubAuthority.restype = ctypes.POINTER(wintypes.DWORD)
        _advapi32_declarado = a
    return _advapi32_declarado


def _envia_tecla(vk, bajar):
    """Un pulso (bajar o subir) por SendInput, la vía moderna
    (1.9.1, punto 8 de la revisión; antes era keybd_event). Misma
    semántica de siempre: INPUT_KEYBOARD con KEYEVENTF_KEYUP al
    subir. En las pruebas, SEND_INPUT_PRUEBA captura la secuencia."""
    inp = INPUT()
    inp.type = 1  # INPUT_KEYBOARD
    inp.u.ki.wVk = vk
    inp.u.ki.wScan = 0
    inp.u.ki.dwFlags = 0 if bajar else 0x0002  # KEYEVENTF_KEYUP
    inp.u.ki.time = 0
    inp.u.ki.dwExtraInfo = 0
    if SEND_INPUT_PRUEBA is not None:
        SEND_INPUT_PRUEBA(inp)
        return
    _user32().SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

# ------------------------------------------------------- programa en primer plano
_fg_cache = {"t": 0.0, "v": "", "pid": 0}
_fg_elev_cache = {"t": 0.0, "v": None}

def programa_en_primer_plano():
    """Nombre del ejecutable de la ventana activa (p. ej. «Photoshop.exe»).

    Sirve para los perfiles por programa: el panel salta solo a la página
    vinculada al programa que el usuario abra en la PC. Fuera de Windows
    devuelve «» (o lo que fije IMANDRO_FG_SIM, para pruebas)."""
    sim = os.environ.get("IMANDRO_FG_SIM")
    if sim is not None:
        return sim
    if not ES_WINDOWS:
        return ""
    ahora = time.time()
    if ahora - _fg_cache["t"] < 0.8:
        return _fg_cache["v"]
    valor = ""
    pid_fg = 0
    try:
        user32 = _user32()
        kernel32 = _kernel32()
        hwnd = user32.GetForegroundWindow()
        if hwnd:
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value:
                pid_fg = pid.value
                handle = kernel32.OpenProcess(0x1000, False, pid.value)  # QUERY_LIMITED_INFORMATION
                if handle:
                    try:
                        buf = ctypes.create_unicode_buffer(1024)
                        tam = wintypes.DWORD(1024)
                        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(tam)):
                            valor = os.path.basename(buf.value)
                    finally:
                        kernel32.CloseHandle(handle)
    except Exception:
        valor = ""
        pid_fg = 0
    _fg_cache["t"] = ahora
    _fg_cache["v"] = valor
    _fg_cache["pid"] = pid_fg
    return valor

def _nivel_integridad_proceso(pid):
    """El RID del nivel de integridad del token de un proceso (el
    último subauthority de su SID de TokenIntegrityLevel), o None si
    no se puede leer. Referencia: 0x1000 bajo, 0x2000 medio,
    0x3000 alto (administrador)."""
    try:
        kernel32 = _kernel32()
        advapi32 = _advapi32()
        handle = kernel32.OpenProcess(0x1000, False, pid)  # QUERY_LIMITED_INFORMATION
        if not handle:
            return None
        try:
            token = wintypes.HANDLE()
            if not advapi32.OpenProcessToken(handle, 0x0008, ctypes.byref(token)):  # TOKEN_QUERY
                return None
            try:
                class SID_AND_ATTRIBUTES(ctypes.Structure):
                    _fields_ = [("Sid", ctypes.c_void_p),
                                ("Attributes", wintypes.DWORD)]
                class TOKEN_MANDATORY_LABEL(ctypes.Structure):
                    _fields_ = [("Label", SID_AND_ATTRIBUTES)]
                tam = wintypes.DWORD(0)
                advapi32.GetTokenInformation(token, 25, None, 0, ctypes.byref(tam))  # TokenIntegrityLevel
                if not tam.value:
                    return None
                buf = ctypes.create_string_buffer(tam.value)
                if not advapi32.GetTokenInformation(token, 25, buf, tam.value, ctypes.byref(tam)):
                    return None
                etiqueta = ctypes.cast(buf, ctypes.POINTER(TOKEN_MANDATORY_LABEL)).contents
                sid = etiqueta.Label.Sid
                if not sid:
                    return None
                puntero_cuenta = advapi32.GetSidSubAuthorityCount(sid)
                if not puntero_cuenta:
                    return None
                cuenta = puntero_cuenta.contents.value
                if not cuenta:
                    return None
                puntero_rid = advapi32.GetSidSubAuthority(sid, cuenta - 1)
                if not puntero_rid:
                    return None
                return puntero_rid.contents.value
            finally:
                kernel32.CloseHandle(token)
        finally:
            kernel32.CloseHandle(handle)
    except Exception:
        return None

def fg_elevado():
    """True si el programa en primer plano corre con un nivel de
    integridad MAYOR que el de este servidor (1.9.1, punto 8 de la
    revisión): entonces Windows (UIPI) no deja que SendInput le
    entregue los atajos, y el editor lo avisa de forma discreta junto
    al programa detectado. False si no hay elevación; None fuera de
    Windows o si no se puede saber — el editor solo avisa con True.
    Caché de unos segundos: el aviso no necesita ser instantáneo."""
    global _fg_elev_cache
    if not ES_WINDOWS:
        return None
    ahora = time.time()
    if ahora - _fg_elev_cache["t"] < 3.0:
        return _fg_elev_cache["v"]
    programa_en_primer_plano()  # refresca _fg_cache (nombre y PID)
    valor = None
    pid_fg = _fg_cache.get("pid") or 0
    if pid_fg and pid_fg != os.getpid():
        suyo = _nivel_integridad_proceso(pid_fg)
        mio = _nivel_integridad_proceso(os.getpid())
        if suyo is not None and mio is not None:
            valor = bool(suyo > mio)
    elif pid_fg:
        valor = False  # el propio servidor en primer plano: misma integridad
    _fg_elev_cache["t"] = ahora
    _fg_elev_cache["v"] = valor
    return valor

# ------------------------------------------------------- estadísticas en vivo (etapa 2)
# GET /api/stats: CPU %, GPU (uso y temperatura, por nvidia-smi), RAM,
# red (subida/bajada), disco SSD (libre/total), batería (estado de energía
# de Windows) y reloj de la PC. Solo librería estándar + ctypes/subprocess,
# como el resto del servidor. Caché de 2 s: el panel sondea cada 2 s y las
# tasas (CPU, red) necesitan dos muestras para el delta.
# Lo que NO se puede leer se devuelve como null — nunca se inventa un
# número que parezca real.
_stats_cache = {"t": 0.0, "v": None}
_stats_prev = {"cpu": None, "red": None}   # muestras anteriores para los deltas
_stats_gpu = {"t": 0.0, "v": None}        # nvidia-smi se cachea 5 s aparte


def _cpu_muestra():
    """(idle, total, instante) para el % de CPU, o None."""
    try:
        if ES_WINDOWS:
            k = _kernel32()
            k.GetSystemTimes.argtypes = [ctypes.POINTER(wintypes.FILETIME)] * 3
            k.GetSystemTimes.restype = wintypes.BOOL
            idle = wintypes.FILETIME()
            kernel = wintypes.FILETIME()
            user = wintypes.FILETIME()
            if not k.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
                return None

            def a64(ft):
                return (ft.dwHighDateTime << 32) | ft.dwLowDateTime
            return a64(idle), a64(kernel) + a64(user), time.time()
        with open("/proc/stat", "r", encoding="utf-8") as f:
            partes = f.readline().split()
        if not partes or partes[0] != "cpu":
            return None
        nums = [int(x) for x in partes[1:8]]
        return nums[3] + nums[4], sum(nums), time.time()
    except Exception:
        return None


def _ram_gb():
    """(usada_GB, total_GB) o (None, None)."""
    try:
        if ES_WINDOWS:
            class MEM(ctypes.Structure):
                _fields_ = [("dwLength", wintypes.DWORD),
                            ("dwMemoryLoad", wintypes.DWORD),
                            ("ullTotalPhys", ctypes.c_ulonglong),
                            ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong),
                            ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong),
                            ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            k = _kernel32()
            k.GlobalMemoryStatusEx.argtypes = [ctypes.POINTER(MEM)]
            k.GlobalMemoryStatusEx.restype = wintypes.BOOL
            m = MEM()
            m.dwLength = ctypes.sizeof(MEM)
            if not k.GlobalMemoryStatusEx(ctypes.byref(m)):
                return None, None
            total = m.ullTotalPhys / 1e9
            return round(total - m.ullAvailPhys / 1e9, 1), round(total, 1)
        total = disp = None
        with open("/proc/meminfo", "r", encoding="utf-8") as f:
            for linea in f:
                if linea.startswith("MemTotal:"):
                    total = int(linea.split()[1]) / 1e6
                elif linea.startswith("MemAvailable:"):
                    disp = int(linea.split()[1]) / 1e6
        if total is None or disp is None:
            return None, None
        return round(total - disp, 1), round(total, 1)
    except Exception:
        return None, None


class _MIB_IFROW(ctypes.Structure):
    """Fila de GetIfTable (iphlpapi): solo importan los octetos y el estado."""
    _fields_ = [("wszName", ctypes.c_wchar * 256),
                ("dwIndex", wintypes.DWORD),
                ("dwType", wintypes.DWORD),
                ("dwMtu", wintypes.DWORD),
                ("dwSpeed", wintypes.DWORD),
                ("dwPhysAddrLen", wintypes.DWORD),
                ("bPhysAddr", ctypes.c_ubyte * 8),
                ("dwAdminStatus", wintypes.DWORD),
                ("dwOperStatus", wintypes.DWORD),
                ("dwLastChange", wintypes.DWORD),
                ("dwInOctets", wintypes.DWORD),
                ("dwInUcastPkts", wintypes.DWORD),
                ("dwInNUcastPkts", wintypes.DWORD),
                ("dwInDiscards", wintypes.DWORD),
                ("dwInErrors", wintypes.DWORD),
                ("dwInUnknownProtos", wintypes.DWORD),
                ("dwOutOctets", wintypes.DWORD),
                ("dwOutUcastPkts", wintypes.DWORD),
                ("dwOutNUcastPkts", wintypes.DWORD),
                ("dwOutDiscards", wintypes.DWORD),
                ("dwOutErrors", wintypes.DWORD),
                ("dwOutQLen", wintypes.DWORD),
                ("dwDescrLen", wintypes.DWORD),
                ("bDescr", ctypes.c_ubyte * 256)]


def _red_muestra():
    """(bytes_entrada, bytes_salida, instante, contadores_32bits) o None."""
    try:
        if ES_WINDOWS:
            iphlp = ctypes.WinDLL("iphlpapi", use_last_error=True)
            iphlp.GetIfTable.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.ULONG)]
            iphlp.GetIfTable.restype = wintypes.DWORD
            tam = wintypes.ULONG(0)
            iphlp.GetIfTable(None, ctypes.byref(tam))
            if not tam.value:
                return None
            buf = ctypes.create_string_buffer(tam.value)
            if iphlp.GetIfTable(buf, ctypes.byref(tam)) != 0:
                return None
            n = ctypes.cast(buf, ctypes.POINTER(wintypes.DWORD)).contents.value
            base = ctypes.addressof(buf) + ctypes.sizeof(wintypes.DWORD)
            tam_fila = ctypes.sizeof(_MIB_IFROW)
            ent = sal = 0
            for i in range(n):
                fila = _MIB_IFROW.from_address(base + i * tam_fila)
                # Solo interfaces operativas y que no sean loopback (24).
                if fila.dwOperStatus != 1 or fila.dwType == 24:
                    continue
                ent += fila.dwInOctets
                sal += fila.dwOutOctets
            return ent, sal, time.time(), True
        ent = sal = 0
        with open("/proc/net/dev", "r", encoding="utf-8") as f:
            for linea in f:
                if ":" not in linea:
                    continue
                nombre, resto = linea.split(":", 1)
                if nombre.strip() == "lo":
                    continue
                campos = resto.split()
                if len(campos) >= 9:
                    ent += int(campos[0])
                    sal += int(campos[8])
        return ent, sal, time.time(), False
    except Exception:
        return None


def _bateria():
    """(porcentaje, cargando, con_corriente) o (None, None, None)."""
    try:
        if ES_WINDOWS:
            class SPS(ctypes.Structure):
                _fields_ = [("ACLineStatus", ctypes.c_ubyte),
                            ("BatteryFlag", ctypes.c_ubyte),
                            ("BatteryLifePercent", ctypes.c_ubyte),
                            ("SystemStatusFlag", ctypes.c_ubyte),
                            ("BatteryLifeTime", wintypes.DWORD),
                            ("BatteryFullLifeTime", wintypes.DWORD)]
            k = _kernel32()
            k.GetSystemPowerStatus.argtypes = [ctypes.POINTER(SPS)]
            k.GetSystemPowerStatus.restype = wintypes.BOOL
            s = SPS()
            if not k.GetSystemPowerStatus(ctypes.byref(s)):
                return None, None, None
            if s.BatteryLifePercent == 255 or s.BatteryFlag == 255:
                return None, None, None
            ac = True if s.ACLineStatus == 1 else (False if s.ACLineStatus == 0 else None)
            cargando = bool(s.BatteryFlag & 8)
            return int(s.BatteryLifePercent), cargando, ac
        base = "/sys/class/power_supply"
        pct = cargando = ac = None
        for nombre in sorted(os.listdir(base)):
            ruta = os.path.join(base, nombre)
            try:
                if nombre.startswith("BAT"):
                    with open(os.path.join(ruta, "capacity"), "r", encoding="utf-8") as f:
                        pct = int(f.read().strip())
                    with open(os.path.join(ruta, "status"), "r", encoding="utf-8") as f:
                        cargando = f.read().strip() == "Charging"
                elif nombre.startswith(("AC", "ADP", "Mains")):
                    with open(os.path.join(ruta, "online"), "r", encoding="utf-8") as f:
                        ac = f.read().strip() == "1"
            except Exception:
                continue
        return pct, cargando, ac
    except Exception:
        return None, None, None


def _num_o_none(texto):
    """Un número de texto, o None si no lo es («N/A», vacío, basura).
    nvidia-smi escribe «N/A» cuando la tarjeta no da ese dato (por
    ejemplo, el ventilador en una gráfica pasiva): eso es un null,
    nunca un 0 inventado."""
    try:
        if texto is None:
            return None
        t = str(texto).strip()
        if not t or t.upper() in ("N/A", "[N/A]", "NAN", "NONE"):
            return None
        return float(t)
    except Exception:
        return None


def _gpu_nvidia():
    """(uso_%, temp_C, mem_usada_GB, mem_total_GB) por nvidia-smi,
    o None. 1.9.10-1.9.11: la consulta traía además reloj, consumo,
    límite y ventilador; 1.9.12 los quita (esas cifras se retiraron)
    y vuelve a las 4 columnas de siempre, en la MISMA llamada
    cacheada de siempre (5 s)."""
    ahora = time.time()
    if _stats_gpu["t"] and ahora - _stats_gpu["t"] < 5.0:
        return _stats_gpu["v"]
    v = None
    try:
        candidatos = ["nvidia-smi"]
        if ES_WINDOWS:
            candidatos.append(os.path.join(os.environ.get("SystemRoot", r"C:\\Windows"),
                                           "System32", "nvidia-smi.exe"))
        for exe in candidatos:
            try:
                r = subprocess.run([exe, "--query-gpu=utilization.gpu,temperature.gpu,memory.used,memory.total",
                                    "--format=csv,noheader,nounits"],
                                   capture_output=True, text=True, timeout=10,
                                   creationflags=SIN_VENTANA)
            except Exception:
                continue
            if r.returncode != 0 or not (r.stdout or "").strip():
                continue
            partes = [p.strip() for p in r.stdout.strip().splitlines()[0].split(",")]
            if len(partes) < 4:
                continue
            uso = _num_o_none(partes[0])
            temp = _num_o_none(partes[1])
            mem_usada = _num_o_none(partes[2])
            mem_total = _num_o_none(partes[3])
            v = (int(uso) if uso is not None else None,
                 int(temp) if temp is not None else None,
                 round(mem_usada / 1024, 1) if mem_usada is not None else None,
                 round(mem_total / 1024, 1) if mem_total is not None else None)
            break
    except Exception:
        v = None
    _stats_gpu.update({"t": ahora, "v": v})
    return v


# ------------------------------------------- Discos y E/S (1.9.10)
# Los lectores de discos (todos los fijos) y de E/S de disco viven
# aquí, junto a los lectores viejos, con las mismas reglas: solo
# librería estándar + ctypes/subprocess, cada lectura en su propio
# try en leer_stats() (si una falla, esa va como null y las demás
# salen) y ningún número inventado. Lo que solo existe en Windows
# (discos por ctypes, E/S por wmic) sale como null o [] en Linux.
# 1.9.12: las cifras de rendimiento fácil (GHz, tiempo encendida,
# Wi-Fi, Top 3, temperaturas de CPU/placa) y sus lectores se
# retiraron; quedan solo los discos y su E/S.
_stats_lento_clave = {}


def _lento_cacheado(clave, segundos, funcion):
    """Caché genérica de 5 s para las lecturas que cuestan un proceso
    hijo (wmic, netsh, GHz): el panel sondea cada 2 s y un wmic puede
    tardar medio segundo; sin caché, cada sondeo pagaría ese coste.
    Cada clave tiene su propio hueco; un None también se cachea (que
    no haya Wi-Fi no se vuelve a preguntar cada 2 s)."""
    ahora = time.time()
    hueco = _stats_lento_clave.get(clave)
    if hueco is not None and ahora - hueco["t"] < segundos:
        return hueco["v"]
    v = None
    try:
        v = funcion()
    except Exception:
        v = None
    _stats_lento_clave[clave] = {"t": ahora, "v": v}
    return v


def _discos():
    """TODOS los discos fijos: [{letter, label, free_gb, total_gb,
    used_gb}]. 1.9.13: «used_gb» es total − libre (lo enseña el widget
    de disco como cifra grande). Windows: GetLogicalDrives + GetDriveTypeW (solo DRIVE_FIXED=3:
    ni CD/DVD ni USB ni red) + GetDiskFreeSpaceExW para el espacio +
    GetVolumeInformationW para el nombre del volumen (si no se puede
    leer, la etiqueta es la letra). Linux: /proc/mounts + os.statvfs
    (solo sistemas de archivos de disco: ext4, xfs, btrfs, ntfs,
    vfat, exfat, fuseblk y overlay; sin duplicar el mismo
    dispositivo); «letter» es el punto de montaje («/») y «label»
    queda «» porque el nombre del volumen no se lee sin blkid."""
    discos = []
    try:
        if ES_WINDOWS:
            k = _kernel32()
            mascara = k.GetLogicalDrives()
            for i in range(26):
                if not (mascara >> i) & 1:
                    continue
                letra = chr(65 + i) + ":"
                raiz = letra + "\\"
                try:
                    if k.GetDriveTypeW(raiz) != 3:  # DRIVE_FIXED
                        continue
                except Exception:
                    continue
                libre = ctypes.c_ulonglong(0)
                total = ctypes.c_ulonglong(0)
                try:
                    if not k.GetDiskFreeSpaceExW(raiz, ctypes.byref(libre),
                                                 ctypes.byref(total), None):
                        continue
                except Exception:
                    continue
                etiqueta = ""
                try:
                    buf = ctypes.create_unicode_buffer(261)
                    if k.GetVolumeInformationW(raiz, buf, 261, None, None,
                                               None, None, 0):
                        etiqueta = buf.value or ""
                except Exception:
                    etiqueta = ""
                discos.append({"letter": letra,
                               "label": etiqueta or letra,
                               "free_gb": round(libre.value / 1e9, 1),
                               "total_gb": round(total.value / 1e9, 1),
                               # 1.9.13: el usado (total − libre) lo
                               # enseña el widget de disco como cifra
                               # grande, con su barra de % usado.
                               "used_gb": round((total.value - libre.value) / 1e9, 1)})
            discos.sort(key=lambda d: d["letter"])
            return discos
        vistos = set()
        permitidos = {"ext4", "xfs", "btrfs", "ntfs", "ntfs3", "vfat",
                      "exfat", "fuseblk", "overlay"}
        with open("/proc/mounts", "r", encoding="utf-8") as f:
            for linea in f:
                partes = linea.split()
                if len(partes) < 3:
                    continue
                dispositivo, punto, tipo = partes[0], partes[1], partes[2]
                if tipo not in permitidos or dispositivo in vistos:
                    continue
                if punto.startswith(("/sys", "/proc", "/dev", "/run", "/snap")):
                    continue
                try:
                    st = os.statvfs(punto)
                except Exception:
                    continue
                vistos.add(dispositivo)
                discos.append({"letter": punto, "label": "",
                               "free_gb": round(st.f_bavail * st.f_frsize / 1e9, 1),
                               "total_gb": round(st.f_blocks * st.f_frsize / 1e9, 1),
                               # 1.9.13: el usado (total − libre), como
                               # en Windows.
                               "used_gb": round((st.f_blocks - st.f_bavail) * st.f_frsize / 1e9, 1)})
        discos.sort(key=lambda d: d["letter"])
    except Exception:
        pass
    return discos


def _wmic_tabla(clase, campos):
    """Una tabla de wmic «path <clase> get <campos> /value» como lista
    de dicts (un dict por bloque, separados por líneas en blanco).
    Vía única para top y E/S de disco: sin «where» (la cláusula
    where con comillas es frágil sin shell; se filtra en Python).
    Si wmic no está (Windows 11 nuevos), lista vacía y el llamante
    pone nulls. Caché de 5 s por clase+campos."""
    def _lee():
        if not ES_WINDOWS:
            return []
        try:
            r = subprocess.run(["wmic", "path", clase, "get",
                                ",".join(campos), "/value"],
                               capture_output=True, text=True, timeout=10,
                               creationflags=SIN_VENTANA)
        except Exception:
            return []
        if r.returncode != 0:
            return []
        filas = []
        actual = {}
        for linea in (r.stdout or "").splitlines():
            t = linea.strip()
            if not t:
                if actual:
                    filas.append(actual)
                    actual = {}
                continue
            if "=" in t:
                clave, valor = t.split("=", 1)
                actual[clave.strip()] = valor.strip()
        if actual:
            filas.append(actual)
        return filas
    return _lento_cacheado("wmic:" + clase + ":" + ",".join(campos), 5.0, _lee)


_disk_io_prev = {"t": 0.0, "lectura": 0, "escritura": 0, "ms": 0}


def _disk_io():
    """{busy_pct, read_mbs, write_mbs} del disco (todos number|null).
    Windows: contadores ya formateados de
    Win32_PerfFormattedData_PerfDisk_PhysicalDisk, instancia «_Total»
    (PercentDiskTime = % de tiempo ocupado; DiskReadBytesPerSec y
    DiskWriteBytesPerSec ya son tasas, sin necesitar dos muestras).
    Se eligió wmic frente a PDH por ctypes: PDH exige abrir la
    consulta, añadir contadores y recoger DOS veces con su espera
    entre medias (o el primer valor sale 0), mientras que WMI ya
    trae el valor formateado en una sola llamada; el precio es que
    wmic tarda ~0,5 s y por eso va con caché de 5 s. Si wmic no
    está, nulls. Linux: /proc/diskstats, suma de los discos físicos
    (sd*, nvme*, hd*, vd*; sin particiones ni loop/ram): tasas por
    diferencia entre lecturas (sectores de 512 B) y ocupación por el
    campo de ms de E/S entre lecturas; la primera lectura no tiene
    con qué comparar y da nulls."""
    try:
        if ES_WINDOWS:
            for fila in _wmic_tabla("Win32_PerfFormattedData_PerfDisk_PhysicalDisk",
                                    ["Name", "DiskReadBytesPerSec",
                                     "DiskWriteBytesPerSec", "PercentDiskTime"]):
                if (fila.get("Name") or "") == "_Total":
                    lectura = _num_o_none(fila.get("DiskReadBytesPerSec"))
                    escritura = _num_o_none(fila.get("DiskWriteBytesPerSec"))
                    ocupado = _num_o_none(fila.get("PercentDiskTime"))
                    return {"busy_pct": round(ocupado, 1) if ocupado is not None else None,
                            "read_mbs": round(lectura / 1e6, 2) if lectura is not None else None,
                            "write_mbs": round(escritura / 1e6, 2) if escritura is not None else None}
            return {"busy_pct": None, "read_mbs": None, "write_mbs": None}
        lectura = escritura = ms = 0
        with open("/proc/diskstats", "r", encoding="utf-8") as f:
            for linea in f:
                partes = linea.split()
                if len(partes) < 14:
                    continue
                nombre = partes[2]
                es_fisico = (nombre.startswith(("sd", "hd", "vd")) and nombre[-1].isalpha()) or \
                            nombre.startswith("nvme")
                # nvme0n1 es disco; nvme0n1p1 es partición (termina en
                # «p<número>»): se excluye por el sufijo.
                if nombre.startswith("nvme") and "p" in nombre[4:]:
                    es_fisico = False
                if not es_fisico:
                    continue
                lectura += int(partes[5])
                escritura += int(partes[9])
                ms += int(partes[12])
        ahora = time.time()
        prev = _disk_io_prev
        if prev["t"] == 0.0:
            _disk_io_prev.update({"t": ahora, "lectura": lectura,
                                  "escritura": escritura, "ms": ms})
            return {"busy_pct": None, "read_mbs": None, "write_mbs": None}
        dt = ahora - prev["t"]
        if dt <= 0:
            return {"busy_pct": None, "read_mbs": None, "write_mbs": None}
        # OJO: «prev» ES el mismo dict que _disk_io_prev: los deltas
        # se sacan a variables ANTES de actualizarlo, porque si no
        # la lectura/escritura salen siempre 0,0 (mismo fallo de
        # alias que en _top: el dict ya trae los valores nuevos
        # cuando se evalúa el return).
        d_lectura = max(0, lectura - prev["lectura"])
        d_escritura = max(0, escritura - prev["escritura"])
        ocupado = min(100.0, max(0.0, (ms - prev["ms"]) / (dt * 1000.0) * 100.0))
        _disk_io_prev.update({"t": ahora, "lectura": lectura,
                              "escritura": escritura, "ms": ms})
        return {"busy_pct": round(ocupado, 1),
                "read_mbs": round(d_lectura * 512 / dt / 1e6, 2),
                "write_mbs": round(d_escritura * 512 / dt / 1e6, 2)}
    except Exception:
        return {"busy_pct": None, "read_mbs": None, "write_mbs": None}


_disk_io_disco_prev = {}  # nombre en diskstats -> {"t", "lectura", "escritura", "ms"}


def _disco_a_nombre_diskstats(dispositivo, nombres_diskstats):
    """Nombre en /proc/diskstats de un dispositivo de /proc/mounts
    (Linux). /dev/sda1 -> «sda1» (tal cual, si está en diskstats);
    /dev/mapper/rv -> «dm-0»: el nombre del mapa sale de
    /sys/class/block/dm-*/dm/name, porque en contenedores el nodo
    /dev/mapper/rv no existe como enlace (su basename «rv» no está
    en diskstats). None si no es un dispositivo de bloques con
    contadores (overlay, tmpfs, loop, ram...)."""
    try:
        if not dispositivo or not dispositivo.startswith("/dev/"):
            return None
        base = os.path.basename(dispositivo)
        if not base or base.startswith(("loop", "ram")):
            return None
        if base in nombres_diskstats:
            return base
        # Mapa de dispositivo (p. ej. /dev/mapper/rv -> dm-0).
        if dispositivo.startswith("/dev/mapper/"):
            try:
                candidatos = os.listdir("/sys/class/block")
            except Exception:
                candidatos = []
            for candidato in candidatos:
                if not candidato.startswith("dm-"):
                    continue
                try:
                    with open("/sys/class/block/%s/dm/name" % candidato,
                              "r", encoding="utf-8") as f:
                        if f.read().strip() == base and \
                                candidato in nombres_diskstats:
                            return candidato
                except Exception:
                    continue
        return None
    except Exception:
        return None


def _disk_io_por_disco():
    """{letra: {read_mbs, write_mbs, busy_pct}} por disco (1.9.12).
    Hacía falta porque disk_io es GLOBAL (toda la actividad junta)
    y repetir sus cifras en cada fila de disco habría enseñado lo
    mismo en C: que en D:, como si cada disco leyera lo mismo. La
    letra es la de _discos() (C: en Windows, punto de montaje en
    Linux). Windows: LogicalDisk por letra, contadores ya formateados
    (tasa por segundo, sin necesitar dos muestras). Linux: contadores
    de /proc/diskstats del dispositivo de cada montaje (misma pasada
    que _discos: solo fs de disco, sin duplicar dispositivo); tasas
    por diferencia entre lecturas, como _disk_io. Si un disco no se
    puede medir (overlay sin dispositivo propio, p. ej. «/» en el
    entorno de pruebas) no sale en el dict y el panel enseña «—»:
    nunca un número inventado. La primera lectura no tiene con qué
    comparar y da nulls."""
    try:
        if ES_WINDOWS:
            salida = {}
            for fila in _wmic_tabla("Win32_PerfFormattedData_PerfDisk_LogicalDisk",
                                    ["Name", "DiskReadBytesPerSec",
                                     "DiskWriteBytesPerSec", "PercentDiskTime"]):
                nombre = (fila.get("Name") or "").strip()
                if not nombre or nombre == "_Total":
                    continue
                lectura = _num_o_none(fila.get("DiskReadBytesPerSec"))
                escritura = _num_o_none(fila.get("DiskWriteBytesPerSec"))
                ocupado = _num_o_none(fila.get("PercentDiskTime"))
                salida[nombre] = {
                    "read_mbs": round(lectura / 1e6, 2) if lectura is not None else None,
                    "write_mbs": round(escritura / 1e6, 2) if escritura is not None else None,
                    "busy_pct": round(ocupado, 1) if ocupado is not None else None}
            return salida
        permitidos = {"ext4", "xfs", "btrfs", "ntfs", "ntfs3", "vfat",
                      "exfat", "fuseblk", "overlay"}
        # Contadores actuales de todos los discos (sus nombres
        # también sirven para resolver el nombre en diskstats de
        # cada dispositivo de montaje).
        actual = {}
        with open("/proc/diskstats", "r", encoding="utf-8") as f:
            for linea in f:
                partes = linea.split()
                if len(partes) < 14:
                    continue
                actual[partes[2]] = (int(partes[5]), int(partes[9]),
                                     int(partes[12]))
        mapa = {}  # punto de montaje -> nombre en diskstats
        vistos = set()
        with open("/proc/mounts", "r", encoding="utf-8") as f:
            for linea in f:
                partes = linea.split()
                if len(partes) < 3:
                    continue
                dispositivo, punto, tipo = partes[0], partes[1], partes[2]
                if tipo not in permitidos or dispositivo in vistos:
                    continue
                if punto.startswith(("/sys", "/proc", "/dev", "/run", "/snap")):
                    continue
                vistos.add(dispositivo)
                nombre = _disco_a_nombre_diskstats(dispositivo, actual)
                if nombre:
                    mapa[punto] = nombre
        if not mapa:
            return {}
        ahora = time.time()
        salida = {}
        for punto, nombre in mapa.items():
            if nombre not in actual:
                continue
            lectura, escritura, ms = actual[nombre]
            prev = _disk_io_disco_prev.get(nombre)
            if prev is None:
                _disk_io_disco_prev[nombre] = {"t": ahora, "lectura": lectura,
                                               "escritura": escritura, "ms": ms}
                salida[punto] = {"read_mbs": None, "write_mbs": None,
                                 "busy_pct": None}
                continue
            dt = ahora - prev["t"]
            if dt <= 0:
                salida[punto] = {"read_mbs": None, "write_mbs": None,
                                 "busy_pct": None}
            else:
                d_lectura = max(0, lectura - prev["lectura"])
                d_escritura = max(0, escritura - prev["escritura"])
                ocupado = min(100.0, max(0.0, (ms - prev["ms"]) / (dt * 1000.0) * 100.0))
                salida[punto] = {"read_mbs": round(d_lectura * 512 / dt / 1e6, 2),
                                 "write_mbs": round(d_escritura * 512 / dt / 1e6, 2),
                                 "busy_pct": round(ocupado, 1)}
            _disk_io_disco_prev[nombre] = {"t": ahora, "lectura": lectura,
                                           "escritura": escritura, "ms": ms}
        return salida
    except Exception:
        return {}


_top_prev = {"t": 0.0, "procs": {}, "total": 0}


def leer_stats():
    """El cuerpo de GET /api/stats (con caché de 2 s). Cada lectura va en
    su propio try: si una falla, esa va como null y las demás salen.
    1.9.10: a los campos de siempre se suman disks (TODOS los discos
    fijos: letra, etiqueta, libre/total) y disk_io (actividad y
    lectura/escritura en MB/s). 1.9.12: las cifras de rendimiento
    fácil (reloj/consumo/ventilador de GPU, GHz, tiempo encendida,
    % de RAM, Wi-Fi, Top 3, temperaturas de CPU y de placa) se
    retiraron; los campos viejos no cambian ni de nombre ni de
    forma, y disks/disk_io siguen iguales. 1.9.12 (fila de disco):
    disk_io suma «por_disco» {letra: {read_mbs, write_mbs, busy_pct}}
    con la lectura/escritura de CADA disco, porque el disk_io global
    no sirve para enseñar una fila por disco (repetiría lo mismo en
    todos). 1.9.13: cada disco de «disks» gana «used_gb» (total −
    libre), que el widget de disco enseña como cifra grande con su
    barra de % usado; busy_pct sigue midiéndose pero no se enseña."""
    ahora = time.time()
    if _stats_cache["v"] is not None and ahora - _stats_cache["t"] < 2.0:
        return _stats_cache["v"]
    v = {"ok": True, "cpu_pct": None,
         "cpu_hilos": os.cpu_count() or None,
         "gpu_pct": None, "gpu_temp_c": None,
         "gpu_mem_used_gb": None, "gpu_mem_total_gb": None,
         "ram_used_gb": None, "ram_total_gb": None,
         "net_down_mbps": None, "net_up_mbps": None,
         "disk_free_gb": None, "disk_total_gb": None,
         "battery_pct": None, "battery_charging": None, "battery_ac": None,
         "time": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime()),
         # 1.9.10 (discos): los nombres son el contrato con el
         # panel — no cambiarlos.
         "disks": [], "disk_io": {"busy_pct": None, "read_mbs": None,
                                  "write_mbs": None}}
    try:
        muestra = _cpu_muestra()
        prev = _stats_prev.get("cpu")
        if muestra is not None and prev is not None:
            d_total = muestra[1] - prev[1]
            d_idle = muestra[0] - prev[0]
            dt = muestra[2] - prev[2]
            if dt > 0 and d_total > 0 and d_idle >= 0:
                v["cpu_pct"] = round(100.0 * (1.0 - d_idle / d_total), 1)
        if muestra is not None:
            _stats_prev["cpu"] = muestra
    except Exception:
        pass
    try:
        usada, total = _ram_gb()
        v["ram_used_gb"], v["ram_total_gb"] = usada, total
    except Exception:
        pass
    try:
        muestra = _red_muestra()
        prev = _stats_prev.get("red")
        if muestra is not None and prev is not None:
            dt = muestra[2] - prev[2]
            if dt > 0:
                if muestra[3]:
                    d_ent = (muestra[0] - prev[0]) % (2 ** 32)
                    d_sal = (muestra[1] - prev[1]) % (2 ** 32)
                else:
                    d_ent = muestra[0] - prev[0]
                    d_sal = muestra[1] - prev[1]
                if d_ent >= 0 and d_sal >= 0:
                    v["net_down_mbps"] = round(d_ent * 8 / dt / 1e6, 1)
                    v["net_up_mbps"] = round(d_sal * 8 / dt / 1e6, 1)
        if muestra is not None:
            _stats_prev["red"] = muestra
    except Exception:
        pass
    try:
        unidad = os.path.splitdrive(os.path.abspath(__file__))[0] or os.sep
        uso = shutil.disk_usage(unidad + os.sep if ES_WINDOWS else os.sep)
        v["disk_free_gb"] = round(uso.free / 1e9, 1)
        v["disk_total_gb"] = round(uso.total / 1e9, 1)
    except Exception:
        pass
    try:
        pct, cargando, ac = _bateria()
        v["battery_pct"], v["battery_charging"], v["battery_ac"] = pct, cargando, ac
    except Exception:
        pass
    try:
        gpu = _gpu_nvidia()
        if gpu is not None:
            v["gpu_pct"], v["gpu_temp_c"], v["gpu_mem_used_gb"], v["gpu_mem_total_gb"] = gpu
    except Exception:
        pass
    try:
        v["disks"] = _discos()
    except Exception:
        v["disks"] = []
    try:
        v["disk_io"] = _disk_io()
        v["disk_io"]["por_disco"] = _disk_io_por_disco()
    except Exception:
        pass
    _stats_cache.update({"t": ahora, "v": v})
    return v


def config_para_enviar():
    salida = dict(CONFIG)
    # 1.9.3 (punto 1): la _rev que el panel usa en sus referencias es
    # la que va aquí; se normaliza al mismo valor por defecto (1) que
    # usa accion_por_referencia, para que una configuración sin _rev
    # guardada no deje los toques en un 409 eterno.
    salida["_rev"] = int(CONFIG.get("_rev", 1))
    salida["_fg"] = programa_en_primer_plano()
    # v1.6.1: sin barras deslizantes — tampoco salen si la configuración
    # que hubiera guardada aún las trajera.
    # Etapa 1 (v200): las páginas viajan con sus «subs» y cada botón
    # con sus campos nuevos («size», «widget», «fav», «stat»,
    # «channel»), y la página con su «app» y sus «columns»: aquí solo
    # se quitan las barras heredadas, nada más.
    paginas = []
    for pg in salida.get("pages", []):
        copia = dict(pg)
        copia.pop("sliders", None)
        paginas.append(copia)
    salida["pages"] = paginas
    return salida

# ---------------------------------------------------------------- ejecución
registro = []          # últimos movimientos, para verlos en el editor

_candado_registro = threading.Lock()

def anota(texto):
    # 1.9.1 (punto 7 de la revisión): el registro se muta desde
    # muchos hilos (HTTP, Bluetooth, el puente); con candado.
    with _candado_registro:
        registro.insert(0, {"hora": time.strftime("%H:%M:%S"), "texto": texto})
        del registro[40:]
    print("[iMandro]", texto, flush=True)

VK_ESPECIAL = {
    "SPACE": 0x20, "ENTER": 0x0D, "ESC": 0x1B, "ESCAPE": 0x1B, "TAB": 0x09,
    "BACKSPACE": 0x08, "DELETE": 0x2E, "SUPR": 0x2E, "INSERT": 0x2D,
    "HOME": 0x24, "END": 0x23, "PGUP": 0x21, "PGDN": 0x22,
    # 1.9.15: alias en español, por si el atajo se escribe a mano o
    # viene de una configuración vieja (el editor ya guarda Shift y
    # Space; esto es solo la red del servidor). SUPR ya existía.
    "ESPACIO": 0x20, "MAYÚS": 0x10, "MAYUS": 0x10,
    "LEFT": 0x25, "UP": 0x26, "RIGHT": 0x27, "DOWN": 0x28,
    "[": 0xDB, "]": 0xDD, ";": 0xBA, "'": 0xDE, ",": 0xBC, ".": 0xBE,
    "/": 0xBF, "-": 0xBD, "=": 0xBB, "`": 0xC0, "\\": 0xDC, "+": 0xBB,
}
VK_MEDIA = {"volup": 0xAF, "voldn": 0xAE, "mute": 0xAD, "playpause": 0xB3,
            "next": 0xB0, "prev": 0xB1, "stop": 0xB2}

def vk_de(tecla):
    t = tecla.strip().upper()
    if t in VK_ESPECIAL: return VK_ESPECIAL[t]
    if t.startswith("F") and t[1:].isdigit(): return 0x70 + int(t[1:]) - 1
    if len(t) == 1: return ord(t)
    return None

def pulsa(vk, bajar):
    # 1.9.1 (punto 8): SendInput en vez del keybd_event de siempre,
    # con la misma semántica (bajar/subir; los tiempos los ponen los
    # llamantes). En las pruebas vale también fuera de Windows si
    # hay un SendInput falso que capturar (SEND_INPUT_PRUEBA).
    if ES_WINDOWS or SEND_INPUT_PRUEBA is not None:
        _envia_tecla(vk, bajar)

# ---------- 1.7.7: caracteres sueltos con VkKeyScanW ----------
# En la 1.7.6, un carácter suelto se traducía con ord() (en vk_de),
# que solo acierta con A-Z y 0-9: la «Ñ» salía como VK 0xD1, que no
# es la tecla de la Ñ en el teclado español (la real es 0xBA), y no
# pasaba nada aunque el servidor contestara «ok». Y la tecla «+»
# metía un Shift que no se había pedido: en el teclado español el
# «+» es la tecla 0xBB SIN Shift (con Shift esa tecla da «*»), así
# que «Ctrl+Shift++» llegaba como otra cosa. Desde la 1.7.7, un
# carácter fuera del conjunto seguro se traduce con VkKeyScanW del
# diseño de teclado activo: devuelve el código de tecla real y si
# ESE carácter necesita las mayúsculas en ese diseño.
def _vk_key_scan_windows(caracter):
    """VkKeyScanW real (Windows). Devuelve (vk, necesita_shift) o None
    si el carácter no se puede teclear en este diseño.
    1.9.1 (el arreglo de la «Ñ»): la llamada va por _user32(), que
    declara VkKeyScanW con argtypes [c_wchar] y restype c_short.
    Antes se llamaba a pelo por ctypes.windll, sin prototipo: ctypes
    convertía el carácter a ANSI (un byte), Windows no lo reconocía
    y devolvía -1, y resolver_caracter caía en su red de seguridad
    ord('Ñ') = 0xD1 — que NO es la tecla de la Ñ en el teclado
    español (la real es 0xBA). El «+» sí funcionaba porque está en
    la tabla fija VK_ESPECIAL y nunca pasaba por esta llamada."""
    try:
        r = _user32().VkKeyScanW(caracter)
    except Exception:
        return None
    if r == -1 or (r & 0xFF) == 0xFF:
        return None
    return (r & 0xFF), bool(r & 0x100)

# El resolvedor activo: en Windows, VkKeyScanW. Las pruebas lo
# sustituyen por uno falso con el diseño español.
VK_KEY_SCAN = _vk_key_scan_windows if ES_WINDOWS else None

def resolver_caracter(caracter, vk_key_scan=None):
    """Traduce UN carácter suelto a (vk, necesita_shift):
    - A-Z y 0-9: como siempre (ord del carácter en mayúscula, sin
      Shift: las mayúsculas las ponen los modificadores pedidos).
    - Los caracteres de la tabla VK_ESPECIAL: la tecla de siempre,
      sin Shift.
    - Todo lo demás: VkKeyScanW, que conoce el diseño real del
      teclado. Si tampoco sabe (o no es Windows), queda el ord() de
      siempre como red de seguridad.
    «vk_key_scan» es inyectable para poder probarlo sin Windows."""
    if len(caracter) == 1 and ("A" <= caracter <= "Z" or "0" <= caracter <= "9"):
        return (ord(caracter), False)
    if caracter in VK_ESPECIAL:
        return (VK_ESPECIAL[caracter], False)
    if len(caracter) != 1:
        return (None, False)
    if vk_key_scan is None:
        vk_key_scan = VK_KEY_SCAN
    if vk_key_scan is not None:
        r = vk_key_scan(caracter)
        if r:
            return r
    return (ord(caracter.upper()), False)

def _dividir_atajo(combo):
    """Trocea una combinación («Ctrl+Shift+Ñ»): las partes son los
    modificadores y, al final, la tecla. Es el troceo de siempre,
    con su misma regla: una combinación que termina en «+» lleva la
    tecla «+» al final («Ctrl++» es Ctrl y la tecla «+»), porque al
    trocear el separador se la come."""
    partes = [p.strip() for p in (combo or "").split("+") if p.strip() != ""]
    if (combo or "").rstrip().endswith("+"):
        partes.append("+")
    return partes

def enviar_atajo(combo):
    """combo tipo 'Ctrl+Shift+Z'. Las combinaciones de siempre
    (letras, dígitos, F1-F12, caracteres de la tabla) producen
    exactamente las mismas pulsaciones que en la 1.7.6; solo cambia
    la tecla final cuando es UN carácter fuera del conjunto seguro,
    que pasa por VkKeyScanW (1.7.7), y la tecla «+», que ya no mete
    un Shift que no se pidió."""
    partes = _dividir_atajo(combo)
    if not partes: return False, "atajo vacío"
    mods = {"CTRL": 0x11, "CONTROL": 0x11, "ALT": 0x12, "SHIFT": 0x10,
            "MAYÚS": 0x10, "MAYUS": 0x10,
            "WIN": 0x5B, "CMD": 0x5B}
    bajados = []
    try:
        for p in partes[:-1]:
            vk = mods.get(p.upper())
            if vk is None: return False, "modificador no válido: " + p
            pulsa(vk, True); bajados.append(vk)
        ultima = partes[-1]
        if len(ultima) == 1 and ultima not in VK_ESPECIAL and \
                not ("A" <= ultima.upper() <= "Z" or ultima.isdigit()):
            # Carácter suelto fuera del conjunto seguro: VkKeyScanW.
            vk, necesita_shift = resolver_caracter(ultima)
            if vk is None: return False, "tecla no válida: " + ultima
            if necesita_shift and 0x10 not in bajados:
                pulsa(0x10, True); bajados.append(0x10)
        else:
            vk = vk_de(ultima)
            if vk is None: return False, "tecla no válida: " + ultima
        pulsa(vk, True); time.sleep(0.03); pulsa(vk, False)
        return True, ""
    finally:
        for vk in reversed(bajados):
            pulsa(vk, False)

def enviar_tecla_media(clave):
    vk = VK_MEDIA.get(clave)
    if vk is None: return False, "tecla multimedia no válida"
    pulsa(vk, True); time.sleep(0.03); pulsa(vk, False)
    return True, ""

def _clave_version(texto):
    """La versión como números: «28.0» → (28, 0); «Adobe Photoshop 9»
    → (9,). Comparar tuplas así elige 28 sobre 9, cosa que el orden
    de texto hacía al revés («9» gana a «28» como letra)."""
    nums = []
    for trozo in str(texto or "").replace(",", ".").split("."):
        digitos = ""
        for ch in trozo:
            if ch.isdigit():
                digitos += ch
            elif digitos:
                break
        if digitos:
            nums.append(int(digitos))
    return tuple(nums)

def _elegir_por_version(candidatos):
    """De [(versión, ruta)] devuelve la ruta de la versión
    numéricamente mayor; a igual versión, la última de la lista."""
    mejor, mejor_clave = "", ()
    for ver, ruta in candidatos:
        if not ruta:
            continue
        clave = _clave_version(ver)
        if not mejor or clave >= mejor_clave:
            mejor, mejor_clave = ruta, clave
    return mejor

def _rutas_desde_registro(nombre_exe, texto_producto):
    """Busca un programa de Adobe en el registro de Windows (1.9.2,
    punto 6): la ruta de App Paths y las claves de desinstalación
    (DisplayName + DisplayVersion + InstallLocation). Devuelve
    [(versión, ruta)]. Solo Windows; ante cualquier problema, lista
    vacía — la búsqueda sigue por las rutas conocidas. Los bancos la
    sustituyen por un registro falso inyectado."""
    if not ES_WINDOWS:
        return []
    try:
        import winreg
    except Exception:
        return []
    encontradas = []
    for raiz in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(raiz, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths" + "\\" + nombre_exe) as k:
                ruta, _ = winreg.QueryValueEx(k, None)
            if ruta:
                encontradas.append(("", str(ruta)))
        except Exception:
            pass
    claves = (r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
              r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall")
    for raiz in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for clave in claves:
            try:
                with winreg.OpenKey(raiz, clave) as k:
                    i = 0
                    while True:
                        try:
                            sub = winreg.EnumKey(k, i)
                        except OSError:
                            break
                        i += 1
                        try:
                            with winreg.OpenKey(k, sub) as sk:
                                nombre, _ = winreg.QueryValueEx(sk, "DisplayName")
                                if texto_producto.lower() not in str(nombre).lower():
                                    continue
                                version, _ = winreg.QueryValueEx(sk, "DisplayVersion")
                                carpeta, _ = winreg.QueryValueEx(sk, "InstallLocation")
                        except Exception:
                            continue
                        if carpeta:
                            encontradas.append((str(version or ""),
                                                os.path.join(str(carpeta), nombre_exe)))
            except Exception:
                pass
    return encontradas

def _ruta_programa_adobe(nombre_exe, texto_producto, patron_glob, clave_config):
    """La ruta de un programa de Adobe, por este orden (1.9.2,
    punto 6): 1) la ruta propia guardada en la configuración, si
    existe de verdad; 2) el registro de Windows, eligiendo por
    número de versión; 3) las carpetas conocidas de siempre, también
    por número (ya no por orden de texto)."""
    cfg = globals().get("CONFIG") or {}
    propia = str(cfg.get(clave_config) or "").strip()
    if propia and os.path.exists(propia):
        return propia
    del_registro = _rutas_desde_registro(nombre_exe, texto_producto)
    if del_registro:
        elegida = _elegir_por_version(del_registro)
        if elegida:
            return elegida
    conocidas = []
    for ruta in glob.glob(patron_glob):
        partes = ruta.replace("/", "\\").split("\\")
        version = partes[-2] if len(partes) >= 2 else ""
        conocidas.append((version, ruta))
    return _elegir_por_version(conocidas)

def ruta_photoshop():
    return _ruta_programa_adobe("Photoshop.exe", "Photoshop",
                                r"C:\Program Files\Adobe\Adobe Photoshop *\Photoshop.exe",
                                "rutaPhotoshop")

def ruta_lightroom():
    return _ruta_programa_adobe("Lightroom.exe", "Lightroom",
                                r"C:\Program Files\Adobe\Adobe Lightroom Classic\Lightroom.exe",
                                "rutaLightroom")

def _ruta_powershell():
    raiz = os.environ.get("SystemRoot", r"C:\Windows")
    return os.path.join(raiz, "System32", "WindowsPowerShell", "v1.0", "powershell.exe")

CARPETA_PS = os.path.join(tempfile.gettempdir(), "iMandro")

# Cola de Photoshop (1.7): todas las ejecuciones JSX pasan por este candado,
# de una en una y en orden de llegada, para que dos toques a la vez (dos
# teléfonos, o teléfono + «Probar ahora») no se pisen. El resto del servidor
# no se bloquea: cada petición espera en su propio hilo.
class _ColaPhotoshop:
    """Cola de Photoshop con prioridad (Touch).

    Antes era un threading.Lock en orden de llegada. Ahora los
    botones (todo lo que ya existía, vía «with cola_photoshop») van
    primero y en su orden de llegada de siempre, y las lecturas del
    monitor solo entran si la cola está libre y no hay ningún botón
    esperando: un botón nunca espera a una lectura que aún no ha
    empezado. Una lectura que encuentra la cola ocupada espera un
    instante corto y abandona (el monitor sirve su caché marcada
    ocupado), para no ponerse delante de nadie ni quedarse colgada
    detrás de un diálogo modal. Una lectura ya dentro de Photoshop
    no se puede interrumpir: por eso son cortas y con plazo."""

    def __init__(self):
        self._cond = threading.Condition()
        self._ocupada = False
        self._botones = []

    def __enter__(self):
        self.adquirir_boton()
        return self

    def __exit__(self, *exc):
        self.liberar()
        return False

    def adquirir_boton(self):
        ticket = object()
        with self._cond:
            self._botones.append(ticket)
            while self._ocupada or self._botones[0] is not ticket:
                self._cond.wait()
            self._botones.pop(0)
            self._ocupada = True

    def adquirir_lectura(self, espera=0.35):
        limite = time.time() + espera
        with self._cond:
            while True:
                if not self._ocupada and not self._botones:
                    self._ocupada = True
                    return True
                if self._botones:
                    return False
                quedan = limite - time.time()
                if quedan <= 0:
                    return False
                self._cond.wait(quedan)

    def liberar(self):
        with self._cond:
            self._ocupada = False
            self._cond.notify_all()

    def estado(self):
        with self._cond:
            return self._ocupada, len(self._botones)


cola_photoshop = _ColaPhotoshop()
_contador_jsx = [0]
_candado_contador_jsx = threading.Lock()
# Anti-doble-ejecución (v4, etapa 2): guiones que pueden seguir en curso
# en Photoshop, por su huella SHA-256. Si un guion idéntico llega mientras
# el anterior no dejó papelito (sin veredicto) y su proceso de Photoshop
# sigue vivo, no se vuelve a mandar: la acción se haría dos veces (es lo
# que pasaba con las acciones que abren un diálogo de filtro: el guion se
# queda esperando a que se cierre el diálogo, no escribe el papelito, la
# ruta por archivo vencía y la reserva por PowerShell lo reenviaba).
# Solo cubre el mismo guion; otra acción distinta pasa normal por la cola.
# «pid» es el Photoshop.exe lanzado por la ruta del archivo (None si la
# ejecución fue por el puente COM, donde no hay proceso que vigilar y manda
# la ventana de tiempo). El bloqueo caduca a los 10 minutos con proceso
# vivo (5 minutos sin proceso conocido) para no bloquear nunca un botón
# para siempre si algo quedó colgado.
_jsx_en_curso = {}
_jsx_pid_vivo = [0]


def _proceso_vivo(pid):
    """True si el proceso `pid` sigue vivo (Windows y Linux)."""
    if not pid:
        return False
    try:
        if ES_WINDOWS:
            kernel32 = _kernel32()
            handle = kernel32.OpenProcess(0x1000, False, int(pid))  # QUERY_LIMITED_INFORMATION
            if not handle:
                return False
            try:
                return True
            finally:
                kernel32.CloseHandle(handle)
        os.kill(int(pid), 0)
        return True
    except Exception:
        return False

def _sufijo_jsx_unico():
    with _candado_contador_jsx:
        _contador_jsx[0] += 1
        n = _contador_jsx[0]
    return "-%d-%d-%d" % (os.getpid(), int(time.time() * 1000), n)

def _limpia_jsx_viejos():
    """Borra los .jsx temporales y los papelitos de resultado de hace más
    de una hora (los de esta ejecución no se tocan: Photoshop puede estar
    leyéndolos o escribiéndolos)."""
    try:
        limite = time.time() - 3600
        for nombre in os.listdir(CARPETA_PS):
            if (nombre.startswith("imandro-script") and nombre.endswith(".jsx")) or \
               (nombre.startswith("imandro-resultado") and nombre.endswith(".txt")):
                p = os.path.join(CARPETA_PS, nombre)
                try:
                    if os.path.getmtime(p) < limite:
                        os.remove(p)
                except Exception:
                    pass
    except Exception:
        pass

def _envuelve_jsx(jsx, ruta_resultado):
    """El «papelito de resultado» (1.7.6): envuelve el script que va a
    Photoshop SIN tocarlo — va entero dentro de un try — y al final el
    propio Photoshop escribe en un archivo si salió bien ('OK') o el
    error real ('ERROR: ...'). Hace falta porque Photoshop.exe, en la PC
    de Liesky, ejecuta el script pero devuelve un código de salida de
    error: el puente se lo creía, repetía la orden por la otra ruta y
    las acciones de Photoshop se hacían DOS veces. Desde la 1.7.6 el
    puente cree el papelito, no el código del lanzador."""
    ruta_js = ruta_resultado.replace("\\", "\\\\")
    return ("var __imandroRes='OK';try{\n" + jsx +
            "\n}catch(__imandroE){__imandroRes='ERROR: '+((__imandroE&&__imandroE.message)?__imandroE.message:__imandroE);}"
            "try{var __imandroF=new File('" + ruta_js + "');__imandroF.open('w');"
            "__imandroF.write(__imandroRes);__imandroF.close();}catch(__imandroE2){}")

def _lee_papelito(ruta_resultado, segundos):
    """Espera hasta `segundos` a que aparezca el papelito de resultado y
    devuelve su contenido ('OK' o 'ERROR: ...'); None si no aparece."""
    limite = time.time() + segundos
    while True:
        try:
            with open(ruta_resultado, "r", encoding="utf-8", errors="replace") as f:
                texto = f.read().strip()
            if texto:
                return texto
        except Exception:
            pass
        if time.time() >= limite:
            return None
        time.sleep(0.3)

def _veredicto_papelito(texto):
    """(hecho, mensaje) según el papelito: 'OK' es éxito y 'ERROR: x' es
    el fallo con las palabras del propio Photoshop."""
    if texto.startswith("OK"):
        return True, ""
    if texto.startswith("ERROR:"):
        return False, texto[len("ERROR:"):].strip() or "Photoshop devolvió un error"
    return False, texto[:200]

def _limpia_error_powershell(texto):
    """El error de PowerShell llega a veces «serializado» (CLIXML: la
    primera línea es '#< CLIXML' y el resto, palabrería XML ilegible —
    eso era lo que enseñaba el aviso en el teléfono). Se devuelve la
    primera línea legible; si no hay ninguna, se intenta sacar el texto
    del propio CLIXML quitándole las etiquetas."""
    lineas = [l.strip() for l in texto.splitlines()]
    # Legible = ni la cabecera del CLIXML ('#< ...') ni etiquetas XML
    # sueltas ('<Objs ...'): un error de verdad nunca empieza así.
    utiles = [l for l in lineas if l and not l.startswith("#<") and not l.startswith("<")]
    if utiles:
        return utiles[0][:200]
    import re
    trozos = re.findall(r'<S S="Error">(.*?)</S>', texto, re.S) or \
             re.findall(r"<S[^>]*>(.*?)</S>", texto, re.S)
    plano = " ".join(trozos)
    plano = plano.replace("_x000D_", " ").replace("_x000A_", " ").replace("_x0009_", " ")
    plano = (plano.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
                  .replace("&apos;", "'").replace("&amp;", "&"))
    plano = " ".join(plano.split())
    return plano[:200] if plano else "error sin detalle"

def _jsx_por_archivo(jsx, sufijo="", timeout=25, ruta_resultado="",
                     papelito_json=False, espera_papelito=None):
    """Ruta principal desde la v1.6: el script viaja como archivo .jsx
    directo a Photoshop.exe. No depende de PowerShell ni del registro COM.
    Desde la 1.7 el archivo es ÚNICO por ejecución (sufijo con pid, hora
    y contador): dos ejecuciones nunca comparten archivo.
    Devuelve (hecho, mensaje, contesto, en_curso). El caso bueno NO cambia:
    si Photoshop.exe sale con código 0, éxito inmediato, como siempre.
    Solo cuando el código es de error (o la espera vence) se consulta el
    papelito (1.7.6): si Photoshop lo dejó, su veredicto manda y
    «contesto» es True — la orden ya se hizo o ya falló dentro de
    Photoshop y NO se repite por la otra ruta.
    «en_curso» es True solo cuando la espera venció y el proceso de
    Photoshop sigue vivo: el guion puede estar esperando un diálogo de la
    propia acción abierto (un filtro, por ejemplo) y NO ha terminado; en
    ese caso NO se dispara la reserva (v4, etapa 2): reenviar el mismo
    guion por PowerShell haría la acción dos veces. El proceso vivo queda
    en _jsx_pid_vivo para que la guarda anti-doble lo vigile."""
    ps = ruta_photoshop()
    if not ps:
        return False, "no encontré Photoshop en la ruta habitual (C:\\Program Files\\Adobe)", False, False
    try:
        os.makedirs(CARPETA_PS, exist_ok=True)
        _limpia_jsx_viejos()
        ruta = os.path.join(CARPETA_PS, "imandro-script%s.jsx" % (sufijo or _sufijo_jsx_unico()))
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(jsx)
        proceso = subprocess.Popen([ps, ruta], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, creationflags=SIN_VENTANA)
        _jsx_pid_vivo[0] = proceso.pid
        try:
            _, errb = proceso.communicate(timeout=timeout)
            codigo = proceso.returncode
        except subprocess.TimeoutExpired:
            # Sigue vivo y NO se mata: Photoshop puede estar arrancando
            # en frío o con un diálogo de la propia acción abierto.
            codigo, errb = None, b""
        if codigo is not None:
            _jsx_pid_vivo[0] = 0
        if codigo == 0:
            return True, "", False, False
        if ruta_resultado:
            # Tras un timeout se espera más: el arranque en frío es lento
            # y una acción pesada también; 60 s en vez de 15 (v4).
            papelito = _lee_papelito(
                ruta_resultado,
                espera_papelito if espera_papelito is not None
                else (60 if codigo is None else 6))
            if papelito is not None:
                if papelito_json and papelito.lstrip().startswith("{"):
                    # Papelito con datos (Touch): contestó; quien
                    # llama lo lee y lo interpreta.
                    return True, "", True, False
                ok, msg = _veredicto_papelito(papelito)
                return ok, msg, True, False
        if codigo is None:
            # Photoshop sigue vivo y el guion no dejó papelito: puede
            # estar esperando un diálogo abierto. NO es un fallo: es una
            # ejecución en curso y no se reenvía por ninguna otra ruta.
            return False, "Photoshop sigue trabajando en esa acción (puede tener un diálogo abierto)", False, True
        err = (errb or b"").decode("utf-8", "replace").strip()
        return False, "Photoshop devolvió un error" + ((": " + err[:200]) if err else ""), False, False
    except Exception as e:
        _jsx_pid_vivo[0] = 0
        return False, str(e), False, False

def _jsx_por_powershell(jsx, ruta_resultado="", papelito_json=False):
    """Ruta de reserva: PowerShell llamado por su ruta completa (la búsqueda
    por el nombre corto fallaba en la PC de Liesky con WinError 2) y el script
    codificado en Base64, para que las comillas no lo corten.
    Manda la MISMA envoltura que la ruta del archivo: al volver, si hay
    papelito, su veredicto manda también aquí (1.7.6). Sin papelito vale
    lo de siempre: código 0 es éxito y si no, el error — ya limpio del
    CLIXML — como mensaje. Devuelve (hecho, mensaje, contesto, en_curso):
    «en_curso» es True cuando venció su espera sin papelito y la llamada
    COM puede completar un segundo después (v4): en ese caso tampoco se
    reenvía el guion por ningún lado."""
    try:
        b64jsx = base64.b64encode(jsx.encode("utf-8")).decode("ascii")
        orden = ("$jsx=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('%s'));"
                 "$ps=New-Object -ComObject Photoshop.Application;$ps.DoJavaScript($jsx)") % b64jsx
        codificado = base64.b64encode(orden.encode("utf-16-le")).decode("ascii")
        r = subprocess.run([_ruta_powershell(), "-NoProfile", "-EncodedCommand", codificado],
                           capture_output=True, timeout=25, creationflags=SIN_VENTANA)
        if ruta_resultado:
            papelito = _lee_papelito(ruta_resultado, 3)
            if papelito is not None:
                if papelito_json and papelito.lstrip().startswith("{"):
                    return True, "", True, False
                ok, msg = _veredicto_papelito(papelito)
                return ok, msg, True, False
        if r.returncode == 0:
            return True, "", False, False
        err = _limpia_error_powershell((r.stderr or b"").decode("utf-8", "replace"))
        return False, "PowerShell: " + err, False, False
    except subprocess.TimeoutExpired:
        # 1.7.9 (auditoría C2): esta era la única vía del puente que no
        # consultaba el papelito al vencer su espera: Photoshop podía
        # completar la orden por COM un segundo después y el aviso
        # decía «falló» con la acción ya hecha. Ahora lo consulta unos
        # segundos, como las demás vías, antes de declarar el fallo.
        if ruta_resultado:
            papelito = _lee_papelito(ruta_resultado, 5)
            if papelito is not None:
                if papelito_json and papelito.lstrip().startswith("{"):
                    return True, "", True, False
                ok, msg = _veredicto_papelito(papelito)
                return ok, msg, True, False
        return False, "PowerShell no contestó a tiempo", False, True
    except Exception as e:
        return False, str(e), False, False

def ejecutar_jsx(jsx):
    """Manda un script (JSX) a Photoshop por la ruta del archivo y, solo
    si esa ruta no obtiene respuesta, por el puente de PowerShell con
    ruta completa.
    Desde la 1.7 todas las ejecuciones pasan por la cola (cola_photoshop):
    se hacen de una en una, en orden de llegada.
    Desde la 1.7.6 el script viaja envuelto con el papelito de resultado
    y con un sufijo único compartido por el .jsx y el papelito: si
    Photoshop ya contestó por el papelito (bien o mal), la orden NO se
    repite por la otra ruta.
    Desde la v4 (etapa 2) la reserva por PowerShell SOLO se dispara cuando
    la ruta por archivo falló de verdad (código distinto de cero o
    excepción): si la espera venció y Photoshop sigue vivo (un diálogo de
    la propia acción abierto, o una acción lenta), NO se reenvía el guion
    y se devuelve que Photoshop sigue trabajando. Además, un guion idéntico
    no se vuelve a mandar mientras el anterior puede seguir en curso
    (guarda _jsx_en_curso): un solo toque nunca ejecuta una acción dos
    veces, aunque Photoshop tarde o abra un diálogo."""
    if not jsx or not jsx.strip():
        return False, "el script está vacío"
    huella = hashlib.sha256(jsx.encode("utf-8")).hexdigest()
    with cola_photoshop:
        ahora = time.time()
        # Poda de guardas viejas (por si alguna quedó colgada).
        for _h, _r in list(_jsx_en_curso.items()):
            if ahora - (_r.get("t") or 0) > 600:
                del _jsx_en_curso[_h]
        reg = _jsx_en_curso.get(huella)
        if reg is not None:
            edad = ahora - (reg.get("t") or 0)
            pid = reg.get("pid")
            if pid:
                vivo = _proceso_vivo(pid)
                tope = 600
            else:
                vivo = edad < 300
                tope = 300
            if vivo and edad < tope:
                return False, "esa acción ya está en curso en Photoshop (puede tener un diálogo abierto); no se vuelve a mandar"
            del _jsx_en_curso[huella]
        _jsx_en_curso[huella] = {"t": ahora, "pid": None}
        sufijo = _sufijo_jsx_unico()
        ruta_resultado = os.path.join(CARPETA_PS, "imandro-resultado%s.txt" % sufijo)
        envuelto = _envuelve_jsx(jsx, ruta_resultado)
        try:
            try:
                os.makedirs(CARPETA_PS, exist_ok=True)
                if os.path.exists(ruta_resultado):
                    os.remove(ruta_resultado)
            except Exception:
                pass
            ok, msg, contesto, en_curso = _jsx_por_archivo(envuelto, sufijo=sufijo,
                                                           ruta_resultado=ruta_resultado)
            if ok:
                _jsx_en_curso.pop(huella, None)
                return True, ""
            if contesto:
                _jsx_en_curso.pop(huella, None)
                return False, msg
            if en_curso:
                # Photoshop sigue vivo con el guion dentro (diálogo
                # abierto o acción lenta): NO se dispara la reserva.
                _jsx_en_curso[huella] = {"t": ahora, "pid": _jsx_pid_vivo[0] or None}
                return False, "Photoshop sigue trabajando en esa acción (puede tener un diálogo abierto). No se vuelve a mandar: se hará una sola vez."
            ok2, msg2, contesto2, en_curso2 = _jsx_por_powershell(envuelto, ruta_resultado=ruta_resultado)
            if ok2:
                _jsx_en_curso.pop(huella, None)
                return True, ""
            if contesto2:
                _jsx_en_curso.pop(huella, None)
                return False, msg2
            if en_curso2:
                # La llamada COM puede completar un segundo después de
                # vencer su espera: tampoco se reenvía.
                _jsx_en_curso[huella] = {"t": ahora, "pid": None}
                return False, msg2
            _jsx_en_curso.pop(huella, None)
            return False, "Photoshop no respondió. Por archivo: %s · Por el puente: %s" % (msg, msg2)
        finally:
            try:
                os.remove(ruta_resultado)
            except Exception:
                pass

# --------------------- transporte con datos para Touch (1.0)
# Extensión de lectura del puente JSX: mismo archivo único, mismo
# papelito (ahora con JSON dentro), misma reserva PowerShell y misma
# guarda anti-doble-ejecución que ejecutar_jsx(). Lo que cambia: el
# cuerpo JSX devuelve datos, lleva plazo de caducidad (si queda tras
# un diálogo modal, al ejecutarse tarde no hace nada), las lecturas
# entran con prioridad baja y abandonan si la cola no está libre, y
# si Photoshop no está abierto NO se lanza: Touch informa, no abre.
_ps_abierto_cache = [0.0, False]


def photoshop_abierto():
    """True si hay un Photoshop.exe en marcha (sin tocar nada).
    Caché de 2 s: el estado de Touch no debe lanzar tasklist en
    cada petición. Fuera de Windows, False."""
    ahora = time.time()
    if ahora - _ps_abierto_cache[0] < 2:
        return _ps_abierto_cache[1]
    abierto = False
    if ES_WINDOWS:
        try:
            r = subprocess.run(
                ["tasklist", "/FI", "IMAGENAME eq Photoshop.exe", "/NH"],
                capture_output=True, timeout=5, creationflags=SIN_VENTANA)
            abierto = "Photoshop.exe" in (r.stdout or b"").decode(
                "utf-8", "replace")
        except Exception:
            abierto = False
    _ps_abierto_cache[0] = ahora
    _ps_abierto_cache[1] = abierto
    return abierto


_ps_minimizado_cache = [0.0, False]


def _ventanas_photoshop():
    """[(título, clase, visible, minimizada)] de las ventanas de
    Photoshop.exe (por el ejecutable del proceso, como las de
    AIMP). Solo se pregunta: EnumWindows/IsWindowVisible/IsIconic
    no activan ni traen al frente ninguna ventana. Solo Windows;
    ante cualquier problema, lista vacía."""
    if not ES_WINDOWS:
        return []
    encontradas = []
    try:
        user32 = _user32()
        kernel32 = _kernel32()

        def _exe_de(hwnd):
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if not pid.value:
                return ""
            handle = kernel32.OpenProcess(0x1000, False, pid.value)
            if not handle:
                return ""
            try:
                buf = ctypes.create_unicode_buffer(1024)
                tam = wintypes.DWORD(1024)
                if kernel32.QueryFullProcessImageNameW(
                        handle, 0, buf, ctypes.byref(tam)):
                    return os.path.basename(buf.value).lower()
                return ""
            finally:
                kernel32.CloseHandle(handle)

        def _cb(hwnd, _lparam):
            try:
                if _exe_de(hwnd) != "photoshop.exe":
                    return True
                largo = user32.GetWindowTextLengthW(hwnd)
                titulo = ""
                if largo > 0:
                    buf = ctypes.create_unicode_buffer(largo + 1)
                    user32.GetWindowTextW(hwnd, buf, largo + 1)
                    titulo = buf.value.strip()
                cbuf = ctypes.create_unicode_buffer(256)
                user32.GetClassNameW(hwnd, cbuf, 256)
                encontradas.append((
                    titulo, cbuf.value or "",
                    bool(user32.IsWindowVisible(hwnd)),
                    bool(user32.IsIconic(hwnd))))
            except Exception:
                pass
            return True

        user32.EnumWindows(_WNDENUMPROC(_cb), 0)
    except Exception:
        return []
    return encontradas


def _minimizado_desde_ventanas(ventanas):
    """True si Photoshop está abierto pero ninguna ventana suya con
    título está visible sin minimizar. Sin ventanas (cerrado o no
    se pudo mirar) False: de eso ya informa photoshop_abierto() y
    no se bloquea una lectura por no saber."""
    if not ventanas:
        return False
    con_titulo = [v for v in ventanas if v[0]]
    candidatas = con_titulo or list(ventanas)
    for _titulo, _clase, visible, minimizada in candidatas:
        if visible and not minimizada:
            return False
    return True


def ventana_minimizada_photoshop():
    """True si la ventana de Photoshop está minimizada o no visible
    (caché de 1 s, como photoshop_abierto). No la toca: preguntar
    no lo despierta. Fuera de Windows, False. En la VM se inyecta
    con IMANDRO_PS_MIN_SIM=1/0, como IMANDRO_REPRO_SIM: solo lo
    puede poner quien arranca el servidor."""
    sim = os.environ.get("IMANDRO_PS_MIN_SIM")
    if sim is not None:
        return sim.strip() in ("1", "true", "si", "sí")
    ahora = time.time()
    if ahora - _ps_minimizado_cache[0] < 1:
        return _ps_minimizado_cache[1]
    minimizado = _minimizado_desde_ventanas(_ventanas_photoshop())
    _ps_minimizado_cache[0] = ahora
    _ps_minimizado_cache[1] = minimizado
    return minimizado


def _lee_papelito_json(ruta_resultado, segundos):
    texto = _lee_papelito(ruta_resultado, segundos)
    if texto is None:
        return None
    try:
        datos = json.loads(texto)
    except Exception:
        return None
    return datos if isinstance(datos, dict) else None


def ejecutar_jsx_con_datos(cuerpo, lectura=False, plazo_s=15):
    """Manda un cuerpo JSX del monitor (sentencias con «return») y
    devuelve (estado, datos): 'ok' con el dict devuelto por
    Photoshop, 'ocupado', 'sin_photoshop', 'caducado' o 'error' con
    el mensaje. Las lecturas (lectura=True) abandonan si la cola no
    está libre o hay botones esperando; las operaciones esperan como
    un botón. Nunca se reintenta en bucle: un intento por petición,
    con la reserva PowerShell solo si la ruta por archivo falló de
    verdad, igual que ejecutar_jsx()."""
    if photoshop_monitor is None:
        return "error", "el monitor de Photoshop no está disponible"
    if not cuerpo or not cuerpo.strip():
        return "error", "el script está vacío"
    if not photoshop_abierto():
        return "sin_photoshop", "Photoshop no está abierto"
    huella = hashlib.sha256(cuerpo.encode("utf-8")).hexdigest()
    if lectura:
        if not cola_photoshop.adquirir_lectura():
            return "ocupado", "Photoshop está ocupado"
    else:
        cola_photoshop.adquirir_boton()
    try:
        ahora = time.time()
        for _h, _r in list(_jsx_en_curso.items()):
            if ahora - (_r.get("t") or 0) > 600:
                del _jsx_en_curso[_h]
        reg = _jsx_en_curso.get(huella)
        if reg is not None:
            edad = ahora - (reg.get("t") or 0)
            pid = reg.get("pid")
            vivo = _proceso_vivo(pid) if pid else edad < 300
            if vivo and edad < (600 if pid else 300):
                return "ocupado", ("esa petición ya está en curso en "
                                   "Photoshop; no se vuelve a mandar")
            del _jsx_en_curso[huella]
        _jsx_en_curso[huella] = {"t": ahora, "pid": None}
        sufijo = _sufijo_jsx_unico()
        ruta_resultado = os.path.join(
            CARPETA_PS, "imandro-resultado%s.txt" % sufijo)
        envuelto = photoshop_monitor.envolver_jsx_datos(
            cuerpo, ruta_resultado,
            int((ahora + plazo_s) * 1000))
        try:
            os.makedirs(CARPETA_PS, exist_ok=True)
            if os.path.exists(ruta_resultado):
                os.remove(ruta_resultado)
        except Exception:
            pass
        # Esperas cortas para lecturas: si Photoshop tiene un diálogo
        # modal, se contesta «ocupado» enseguida y la cola queda libre
        # para los botones; el script caduca solo al vencer su plazo.
        # La miniatura se reconoce por su marcador, no solo por el
        # plazo: cuando espera en la cola del monitor, el plazo que le
        # queda puede ser corto y no debe caer en la espera de
        # estado/capas. Su espera se acota a ese plazo restante.
        es_miniatura = cuerpo.lstrip().startswith(
            "//imandro-touch:miniatura")
        if lectura and (plazo_s > 30 or es_miniatura):
            timeout_archivo = min(55, max(5, plazo_s))
            espera = 5                           # miniatura
        elif lectura:
            timeout_archivo, espera = 5, 2       # estado / capas
        else:
            timeout_archivo, espera = 12, 3      # operación
        try:
            ok, msg, contesto, en_curso = _jsx_por_archivo(
                envuelto, sufijo=sufijo, timeout=timeout_archivo,
                ruta_resultado=ruta_resultado, papelito_json=True,
                espera_papelito=espera)
            if ok or contesto:
                papelito = _lee_papelito_json(ruta_resultado, 3)
                if papelito is not None:
                    _jsx_en_curso.pop(huella, None)
                    if papelito.get("ok"):
                        return "ok", papelito.get("datos") or {}
                    if papelito.get("caducado"):
                        return "caducado", papelito.get("error") or ""
                    return "error", papelito.get("error") or \
                        "Photoshop devolvió un error"
                if contesto:
                    _jsx_en_curso.pop(huella, None)
                    return "error", msg or "Photoshop devolvió un error"
                # Código 0 sin papelito legible: no se repite por la
                # otra ruta (podría hacerse dos veces).
                _jsx_en_curso.pop(huella, None)
                return "error", "Photoshop no dejó los datos pedidos"
            if en_curso:
                _jsx_en_curso[huella] = {"t": ahora,
                                         "pid": _jsx_pid_vivo[0] or None}
                return "ocupado", ("Photoshop sigue trabajando "
                                   "(puede tener un diálogo abierto)")
            ok2, msg2, contesto2, en_curso2 = _jsx_por_powershell(
                envuelto, ruta_resultado=ruta_resultado,
                papelito_json=True)
            if ok2 or contesto2:
                papelito = _lee_papelito_json(ruta_resultado, 3)
                if papelito is not None:
                    _jsx_en_curso.pop(huella, None)
                    if papelito.get("ok"):
                        return "ok", papelito.get("datos") or {}
                    if papelito.get("caducado"):
                        return "caducado", papelito.get("error") or ""
                    return "error", papelito.get("error") or \
                        "Photoshop devolvió un error"
                _jsx_en_curso.pop(huella, None)
                return "error", msg2 or "Photoshop no dejó los datos"
            if en_curso2:
                _jsx_en_curso[huella] = {"t": ahora, "pid": None}
                return "ocupado", msg2
            _jsx_en_curso.pop(huella, None)
            return "error", ("Photoshop no respondió. Por archivo: %s "
                             "· Por el puente: %s" % (msg, msg2))
        finally:
            try:
                os.remove(ruta_resultado)
            except Exception:
                pass
    finally:
        cola_photoshop.liberar()


_monitor_touch = [None]


def monitor_touch():
    """El monitor de Touch, creado la primera vez que se pide con el
    transporte y el camino de herramientas ya existentes. None si el
    módulo no cargó (las rutas contestan 503 y lo demás sigue)."""
    if photoshop_monitor is None:
        return None
    if _monitor_touch[0] is None:
        _monitor_touch[0] = photoshop_monitor.MonitorPhotoshop(
            transporte=ejecutar_jsx_con_datos,
            ejecutar_herramienta=lambda tid: ejecutar_jsx(
                jsx_herramienta(tid)),
            ventana_minimizada=ventana_minimizada_photoshop)
    return _monitor_touch[0]


def touch_config_actual():
    if photoshop_monitor is None:
        return {}
    return photoshop_monitor.normalizar_config_touch(
        CONFIG.get("touch"), CONFIG.get("touch"))


def guardar_touch_config(datos):
    """Guarda la personalización de Touch en la clave «touch» de la
    configuración (con su .bak y subida de _rev para que los demás
    dispositivos se enteren, como cualquier cambio de configuración)."""
    with candado_config:
        nueva = photoshop_monitor.normalizar_config_touch(
            datos, CONFIG.get("touch"))
        CONFIG["touch"] = nueva
        guardar_config(subir_rev=True)
        return nueva


def _guid(hexs):
    import uuid as _u
    class GUID(ctypes.Structure):
        _fields_ = [("d", ctypes.c_ubyte * 16)]
    g = GUID()
    ctypes.memmove(ctypes.byref(g), _u.UUID(hexs).bytes_le, 16)
    return g

def _com_release(obj):
    """Release (vtable 2) de un puntero COM, sin lanzar nunca."""
    if not obj:
        return
    try:
        fn = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
        _llama_vtbl(obj, 2, fn)(obj)
    except Exception:
        pass

# Diagnóstico de audio (v6): cada lectura de audio que falla deja su
# motivo en _fallo_audio (con el HRESULT de Windows cuando lo hay);
# leer_audio lo anota en el registro de actividad (visible en el
# editor) solo cuando el motivo cambia, para no inundar el registro
# con el sondeo de cada 2 s. En Linux no se anota nada (todo es null
# por diseño, no un fallo).
_fallo_audio = {}
_fallo_audio_anotado = {}

def _falla_audio(clave, motivo):
    """Guarda el motivo del último fallo de esa lectura."""
    _fallo_audio[clave] = motivo

def _anota_fallo_audio(clave, motivo=None):
    """Anota el motivo en el registro solo si cambió desde la
    última vez que se anotó (o si es la primera)."""
    texto = motivo or _fallo_audio.get(clave) or "no se pudo leer"
    if _fallo_audio_anotado.get(clave) != texto:
        _fallo_audio_anotado[clave] = texto
        anota("Audio: %s" % texto)

def _motivo_endpoint():
    """El motivo más concreto guardado del camino al endpoint
    (Activate, dispositivo por defecto, enumerador), o uno genérico."""
    for k in ("endpoint", "defecto", "enum"):
        if _fallo_audio.get(k):
            return _fallo_audio[k]
    return "no se pudo abrir el endpoint de audio"

def _mm_enumerador():
    """IMMDeviceEnumerator (CoCreateInstance), o None. CoInitialize
    por llamada, como hacía _volumen_endpoint: el servidor es
    multihilo y COM funciona por apartamentos."""
    ole32 = ctypes.windll.ole32
    ole32.CoInitialize(None)
    enum = ctypes.c_void_p()
    rc = ole32.CoCreateInstance(ctypes.byref(_guid("BCDE0395-E52F-467C-8E3D-C4579291692E")), None, 23,
                              ctypes.byref(_guid("A95664D2-9614-4F35-A746-DE8DB63617E6")),
                              ctypes.byref(enum))
    if rc != 0 or not enum:
        _falla_audio("enum", "no se pudo crear el enumerador de audio (0x%08X)"
                     % (rc & 0xFFFFFFFF))
        return None
    _fallo_audio.pop("enum", None)
    return enum

def _dispositivo_por_defecto(enum, flujo=0):
    """IMMDevice por defecto: flujo 0 = altavoz, 1 = micrófono, o None."""
    dev = ctypes.c_void_p()
    fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_int, ctypes.c_int,
                            ctypes.POINTER(ctypes.c_void_p))
    rc = _llama_vtbl(enum, 4, fn)(enum, flujo, 0, ctypes.byref(dev))
    if rc != 0 or not dev:
        _falla_audio("defecto", "no hay dispositivo de audio por defecto "
                     "(flujo %d, 0x%08X)" % (flujo, rc & 0xFFFFFFFF))
        return None
    _fallo_audio.pop("defecto", None)
    return dev

def _volumen_endpoint(flujo=0):
    """IAudioEndpointVolume del altavoz por defecto (flujo 0) o del
    micrófono por defecto (flujo 1), o None. Se crea en cada
    llamada: el servidor es multihilo y COM funciona por apartamentos.
    Etapa 3: el flujo es parámetro nuevo; sin él sigue siendo el
    altavoz, como siempre."""
    if not ES_WINDOWS:
        return None
    try:
        enum = _mm_enumerador()
        if not enum:
            return None
        dev = _dispositivo_por_defecto(enum, flujo)
        if not dev:
            return None
        vol = ctypes.c_void_p()
        fn2 = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong,
                                 ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))
        act = _llama_vtbl(dev, 3, fn2)
        rc = act(dev, ctypes.byref(_guid("5CDF2C82-841E-4546-9722-0CF74078229A")), 23, None,
               ctypes.byref(vol))
        if rc != 0 or not vol:
            _falla_audio("endpoint", "no se pudo activar el volumen del "
                         "dispositivo (0x%08X)" % (rc & 0xFFFFFFFF))
            return None
        _fallo_audio.pop("endpoint", None)
        return vol
    except Exception as e:
        _falla_audio("endpoint", "error abriendo el endpoint de audio: %s" % e)
        return None

def _silencio_endpoint(vol):
    """True si ese endpoint está silenciado, False si no, None si no se lee."""
    try:
        fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(wintypes.BOOL))
        m = wintypes.BOOL()
        rc = _llama_vtbl(vol, 15, fn)(vol, ctypes.byref(m))
        if rc != 0:
            _falla_audio("silencio", "el dispositivo no devolvió su silencio "
                         "(0x%08X)" % (rc & 0xFFFFFFFF))
            return None
        return bool(m.value)
    except Exception as e:
        _falla_audio("silencio", "error leyendo el silencio: %s" % e)
        return None

def _fijar_silencio_endpoint(vol, valor):
    """Silencia (True) o devuelve el sonido (False) en ese endpoint."""
    try:
        fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.BOOL, ctypes.c_void_p)
        return _llama_vtbl(vol, 14, fn)(vol, bool(valor), None) == 0
    except Exception:
        return False

def _nivel_endpoint(vol):
    """Volumen de ese endpoint (0-100), o None si no se lee."""
    try:
        fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(ctypes.c_float))
        nivel = ctypes.c_float()
        rc = _llama_vtbl(vol, 9, fn)(vol, ctypes.byref(nivel))
        if rc != 0:
            _falla_audio("nivel", "el dispositivo no devolvió su volumen "
                         "(0x%08X)" % (rc & 0xFFFFFFFF))
            return None
        return round(nivel.value * 100)
    except Exception as e:
        _falla_audio("nivel", "error leyendo el volumen: %s" % e)
        return None

def _fijar_nivel_endpoint(vol, v):
    """Fija el volumen de ese endpoint (0-100)."""
    try:
        fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_float, ctypes.c_void_p)
        return _llama_vtbl(vol, 7, fn)(vol, max(0.0, min(1.0, v / 100.0)), None) == 0
    except Exception:
        return False

def valor_silencio():
    """True si el sonido general está silenciado, False si no, None
    si no se puede leer (etapa 3: IAudioEndpointVolume GetMute, 15)."""
    if not ES_WINDOWS:
        return None
    vol = _volumen_endpoint()
    if not vol:
        _falla_audio("master_mute", _motivo_endpoint())
        return None
    v = _silencio_endpoint(vol)
    if v is None:
        _falla_audio("master_mute", _fallo_audio.get("silencio")
                     or _motivo_endpoint())
    else:
        _fallo_audio.pop("master_mute", None)
    return v

def fijar_silencio(valor):
    """Silencia (True) o devuelve el sonido general (False).
    Etapa 3: IAudioEndpointVolume SetMute, 14."""
    if not ES_WINDOWS:
        return False
    vol = _volumen_endpoint()
    if not vol:
        return False
    return _fijar_silencio_endpoint(vol, valor)

def valor_micro():
    """Volumen del micrófono por defecto (0-100), o None si no se
    puede leer (sin micrófono, o sin permiso). Es el endpoint de
    captura (flujo 1), no el altavoz."""
    if not ES_WINDOWS:
        return None
    vol = _volumen_endpoint(1)
    if not vol:
        _falla_audio("mic_vol", _motivo_endpoint())
        return None
    v = _nivel_endpoint(vol)
    if v is None:
        _falla_audio("mic_vol", _fallo_audio.get("nivel") or _motivo_endpoint())
    else:
        _fallo_audio.pop("mic_vol", None)
    return v

def fijar_micro(v):
    """Fija el volumen del micrófono por defecto (0-100)."""
    if not ES_WINDOWS:
        return False
    vol = _volumen_endpoint(1)
    if not vol:
        return False
    return _fijar_nivel_endpoint(vol, v)

def silencio_micro():
    """True si el micrófono está silenciado, False si no, None si
    no se puede leer."""
    if not ES_WINDOWS:
        return None
    vol = _volumen_endpoint(1)
    if not vol:
        _falla_audio("mic_mute", _motivo_endpoint())
        return None
    v = _silencio_endpoint(vol)
    if v is None:
        _falla_audio("mic_mute", _fallo_audio.get("silencio")
                     or _motivo_endpoint())
    else:
        _fallo_audio.pop("mic_mute", None)
    return v

def fijar_silencio_micro(valor):
    """Silencia (True) o devuelve el micrófono (False)."""
    if not ES_WINDOWS:
        return False
    vol = _volumen_endpoint(1)
    if not vol:
        return False
    return _fijar_silencio_endpoint(vol, valor)

def _llama_vtbl(obj, idx, prototipo):
    vtbl = ctypes.cast(obj, ctypes.POINTER(ctypes.c_void_p))[0]
    return ctypes.cast(ctypes.cast(vtbl, ctypes.POINTER(ctypes.c_void_p))[idx], prototipo)

# ---------------------------- volumen general por winmm (respaldo, v6)
# La vía clásica (waveOutGetVolume/waveOutSetVolume) cuando Core Audio
# no responde: en Windows Vista y posteriores va al mismo volumen
# general del dispositivo de salida. El primer dispositivo waveOut
# que responde manda; si el predeterminado no es el primero, el valor
# puede ser el de otro dispositivo (limitación conocida del respaldo).
_winmm_declarado = None
def _winmm():
    global _winmm_declarado
    if _winmm_declarado is None:
        w = ctypes.WinDLL("winmm", use_last_error=True)
        w.waveOutGetNumDevs.argtypes = []
        w.waveOutGetNumDevs.restype = wintypes.UINT
        w.waveOutGetVolume.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD)]
        w.waveOutGetVolume.restype = wintypes.UINT
        w.waveOutSetVolume.argtypes = [ctypes.c_void_p, wintypes.DWORD]
        w.waveOutSetVolume.restype = wintypes.UINT
        _winmm_declarado = w
    return _winmm_declarado

def _disp_winmm():
    """El primer dispositivo waveOut que responde a waveOutGetVolume,
    o None (sin dispositivos de salida)."""
    if not ES_WINDOWS:
        return None
    try:
        w = _winmm()
        for disp in range(max(0, w.waveOutGetNumDevs())):
            vol = wintypes.DWORD()
            if w.waveOutGetVolume(disp, ctypes.byref(vol)) == 0:
                return disp
        return None
    except Exception:
        return None

def _volumen_winmm():
    """Volumen general por winmm (0-100), o None si no se lee."""
    if not ES_WINDOWS:
        return None
    try:
        disp = _disp_winmm()
        if disp is None:
            return None
        w = _winmm()
        vol = wintypes.DWORD()
        if w.waveOutGetVolume(disp, ctypes.byref(vol)) != 0:
            return None
        return round((vol.value & 0xFFFF) * 100 / 0xFFFF)
    except Exception:
        return None

def _fijar_volumen_winmm(v):
    """Fija el volumen general por winmm (0-100)."""
    if not ES_WINDOWS:
        return False
    try:
        disp = _disp_winmm()
        if disp is None:
            return False
        w = _winmm()
        n = max(0, min(0xFFFF, round(v * 0xFFFF / 100.0)))
        return w.waveOutSetVolume(disp, n | (n << 16)) == 0
    except Exception:
        return False

def valor_volumen():
    """Volumen general real de Windows (0-100), o None si no se puede leer.
    Primero Core Audio; si falla, el respaldo clásico winmm. El motivo
    del fallo de Core Audio queda en _fallo_audio (lo anota leer_audio)
    y, si winmm rescata, se anota una sola vez en el registro."""
    if not ES_WINDOWS:
        return None
    motivo_com = None
    try:
        vol = _volumen_endpoint()
        if vol:
            fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(ctypes.c_float))
            nivel = ctypes.c_float()
            rc = _llama_vtbl(vol, 9, fn)(vol, ctypes.byref(nivel))
            if rc == 0:
                _fallo_audio.pop("master_vol", None)
                return round(nivel.value * 100)
            motivo_com = ("el altavoz no devolvió su volumen (0x%08X)"
                          % (rc & 0xFFFFFFFF))
        else:
            motivo_com = _motivo_endpoint()
    except Exception as e:
        motivo_com = "error leyendo el volumen: %s" % e
    v = _volumen_winmm()
    if v is not None:
        _anota_fallo_audio("master_vol", "volumen general por winmm "
                           "(Core Audio no respondió: %s)" % motivo_com)
        return v
    _falla_audio("master_vol", motivo_com or "no se pudo leer el volumen")
    return None

def fijar_volumen(v):
    """Fija el volumen general de Windows al valor exacto (0-100).
    Primero Core Audio; si falla, el respaldo clásico winmm."""
    try:
        vol = _volumen_endpoint()
        if vol:
            fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_float, ctypes.c_void_p)
            if _llama_vtbl(vol, 7, fn)(vol, max(0.0, min(1.0, v / 100.0)), None) == 0:
                return True
    except Exception:
        pass
    if _fijar_volumen_winmm(v):
        _anota_fallo_audio("master_vol", "volumen fijado por winmm "
                           "(Core Audio no respondió)")
        return True
    return False

# --------------------------------------------- audio real (etapa 3)
# GET/POST /api/audio: volumen y silencio generales, volumen por
# aplicación (mezclador), micrófono, dispositivos de salida,
# brillo de la pantalla y No molestar. Solo librería estándar +
# ctypes, como el resto del servidor. En Linux cada función
# devuelve None/False sin tocar nada: GET contesta la forma
# completa con nulls y POST contesta ok False («solo en Windows»).
# Índices de vtable verificados contra la documentación pública
# antes de escribirlos; los de la tarea que no cuadraban se
# corrigieron (se anotan en cada sitio):
# - IAudioEndpointVolume: SetMasterVolumeLevelScalar 7,
#   GetMasterVolumeLevelScalar 9, SetMute 14, GetMute 15.
# - IAudioSessionManager2 hereda de IAudioSessionManager
#   (GetAudioSessionControl 3, GetSimpleAudioVolume 4) y su
#   primer método propio es GetSessionEnumerator, 5 — NO 3.
# - IAudioSessionEnumerator: GetCount 3, GetSession 4.
# - IAudioSessionControl2: GetProcessId 14, IsSystemSoundsSession 15.
# - ISimpleAudioVolume: SetMasterVolume 3, GetMasterVolume 4,
#   SetMute 5, GetMute 6 — los pares Set/Get NO van al revés.
# - IMMDevice: Activate 3, OpenPropertyStore 4, GetId 5, GetState 6
#   (mmdeviceapi.idl; GetId NO es 3).
# - IMMDeviceEnumerator: EnumAudioEndpoints 3, GetDefaultAudioEndpoint 4.
# - IMMDeviceCollection: GetCount 3, Item 4.
# - IPropertyStore: GetCount 3, GetAt 4, GetValue 5, SetValue 6.
# - IPolicyConfig (sin documentar): hay DOS variantes y el hueco
#   cambia con la variante (verificado en zenn.dev, medido en
#   Windows 11 25H2): la de Windows 7 tiene ResetDeviceFormat en
#   el 5 y SetDefaultEndpoint en el 13; la vieja que circula en
#   otros ejemplos NO lo tiene y SetDefaultEndpoint es el 12.
#   Por eso se prueban las dos PAREJAS (IID, hueco), nunca un IID
#   con el hueco de la otra: {F8679F50-850A-41CF-9C72-430F290290C8}
#   con 13 (PolicyConfig.h de los ejemplos del SDK / EarTrumpet)
#   y {F8679F50-850A-4CF5-9C72-2EB5C9F1B0F4} con 12
#   (AudioDeviceCmdlets y otros ejemplos). Mezclarlas llamaría a
#   SetPropertyValue o a SetEndpointVisibility (escondería el
#   altavoz) en vez de cambiar el dispositivo.
# - WMI (MS-WMI, opnum = hueco de vtable): IWbemLocator
#   ConnectServer 3; IWbemServices OpenNamespace 3, GetObject 6,
#   ExecQuery 20, ExecMethod 24; IEnumWbemClassObject Next 4;
#   IWbemClassObject Get 4, Put 5, SpawnInstance 15, GetMethod 19.
# - No molestar: QUNS_QUIET_TIME es 6 — NO 5 (5 es
#   QUNS_ACCEPTS_NOTIFICATIONS, o sea, No molestar APAGADO).

_IID_SESION_MGR2 = "77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"
_IID_SESION_ENUM = "E2F5BB11-0570-40CA-ACDD-3AA01277DEE8"
_IID_SESION_CTRL2 = "BFB7FF88-7239-4FC9-8FA2-07F1D9D1E5B1"
_IID_VOL_SIMPLE = "87CE5498-68D6-44E5-9215-6DA47EF883D8"
_APLICACIONES_AUDIO = {"photoshop.exe": "photoshop", "spotify.exe": "spotify",
                       "chrome.exe": "chrome"}
_NOMBRES_APP = {"photoshop": "Photoshop", "spotify": "Spotify",
                "chrome": "Chrome", "sistema": "Sistema"}

def _exe_de_pid(pid):
    """Nombre del ejecutable de un PID (p. ej. «chrome.exe»), o ""."""
    if not pid:
        return ""
    try:
        kernel32 = _kernel32()
        handle = kernel32.OpenProcess(0x1000, False, pid)  # QUERY_LIMITED_INFORMATION
        if not handle:
            return ""
        try:
            buf = ctypes.create_unicode_buffer(1024)
            tam = wintypes.DWORD(1024)
            if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(tam)):
                return os.path.basename(buf.value)
        finally:
            kernel32.CloseHandle(handle)
    except Exception:
        pass
    return ""

def _app_de_sesion(info):
    """El canal fijo («photoshop»/«spotify»/«chrome»/«sistema»)
    de una sesión, o None si es de otra aplicación."""
    if info.get("sistema") or not info.get("pid"):
        return "sistema"
    return _APLICACIONES_AUDIO.get((info.get("exe") or "").lower())

def _recorre_sesiones(visita):
    """Llama a visita(info, sav) por cada sesión de audio del
    altavoz por defecto. «info» lleva exe, pid, sistema, vol y
    mute; «sav» es el ISimpleAudioVolume, válido solo durante la
    llamada. visita devuelve True para parar. Devuelve True si
    una visita paró, False si se recorrieron todas, None si no
    se pudo ni abrir el mezclador."""
    if not ES_WINDOWS:
        return None
    try:
        enum = _mm_enumerador()
        if not enum:
            _falla_audio("sesiones", _motivo_endpoint())
            return None
        dev = _dispositivo_por_defecto(enum, 0)
        if not dev:
            _falla_audio("sesiones", _motivo_endpoint())
            return None
        mgr = ctypes.c_void_p()
        fn_act = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                    ctypes.c_ulong, ctypes.c_void_p,
                                    ctypes.POINTER(ctypes.c_void_p))
        rc = _llama_vtbl(dev, 3, fn_act)(dev, ctypes.byref(_guid(_IID_SESION_MGR2)), 23,
                                       None, ctypes.byref(mgr))
        if rc != 0 or not mgr:
            _falla_audio("sesiones", "no se pudo abrir el mezclador de audio "
                         "(0x%08X)" % (rc & 0xFFFFFFFF))
            return None
        enumerador = ctypes.c_void_p()
        fn_enum = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                     ctypes.POINTER(ctypes.c_void_p))
        rc = _llama_vtbl(mgr, 5, fn_enum)(mgr, ctypes.byref(enumerador))
        if rc != 0 or not enumerador:
            _falla_audio("sesiones", "no se pudo enumerar las sesiones de audio "
                         "(0x%08X)" % (rc & 0xFFFFFFFF))
            return None
        total = ctypes.c_int()
        fn_count = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                      ctypes.POINTER(ctypes.c_int))
        rc = _llama_vtbl(enumerador, 3, fn_count)(enumerador, ctypes.byref(total))
        if rc != 0:
            _falla_audio("sesiones", "no se pudo contar las sesiones de audio "
                         "(0x%08X)" % (rc & 0xFFFFFFFF))
            return None
        fn_qi = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                   ctypes.POINTER(ctypes.c_void_p))
        for i in range(max(0, total.value)):
            sesion = ctypes.c_void_p()
            fn_get = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_int,
                                        ctypes.POINTER(ctypes.c_void_p))
            if _llama_vtbl(enumerador, 4, fn_get)(enumerador, i, ctypes.byref(sesion)) != 0 \
                    or not sesion:
                continue
            try:
                ctrl2 = ctypes.c_void_p()
                if _llama_vtbl(sesion, 0, fn_qi)(sesion, ctypes.byref(_guid(_IID_SESION_CTRL2)),
                                                 ctypes.byref(ctrl2)) != 0 or not ctrl2:
                    continue
                try:
                    pid = wintypes.DWORD()
                    fn_pid = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                                ctypes.POINTER(wintypes.DWORD))
                    if _llama_vtbl(ctrl2, 14, fn_pid)(ctrl2, ctypes.byref(pid)) != 0:
                        continue
                    es_sistema = wintypes.BOOL()
                    fn_sis = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                                ctypes.POINTER(wintypes.BOOL))
                    if _llama_vtbl(ctrl2, 15, fn_sis)(ctrl2, ctypes.byref(es_sistema)) != 0:
                        es_sistema.value = False
                finally:
                    _com_release(ctrl2)
                sav = ctypes.c_void_p()
                if _llama_vtbl(sesion, 0, fn_qi)(sesion, ctypes.byref(_guid(_IID_VOL_SIMPLE)),
                                                 ctypes.byref(sav)) != 0 or not sav:
                    continue
                try:
                    vol = None
                    nivel = ctypes.c_float()
                    fn_gv = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                               ctypes.POINTER(ctypes.c_float))
                    if _llama_vtbl(sav, 4, fn_gv)(sav, ctypes.byref(nivel)) == 0:
                        vol = round(nivel.value * 100)
                    mute = None
                    m = wintypes.BOOL()
                    fn_gm = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                               ctypes.POINTER(wintypes.BOOL))
                    if _llama_vtbl(sav, 6, fn_gm)(sav, ctypes.byref(m)) == 0:
                        mute = bool(m.value)
                    info = {"exe": _exe_de_pid(pid.value), "pid": pid.value,
                            "sistema": bool(es_sistema.value), "vol": vol, "mute": mute}
                    if visita(info, sav):
                        _fallo_audio.pop("sesiones", None)
                        return True
                finally:
                    _com_release(sav)
            finally:
                _com_release(sesion)
        _fallo_audio.pop("sesiones", None)
        return False
    except Exception as e:
        _falla_audio("sesiones", "error recorriendo las sesiones de audio: %s" % e)
        return None

def _sesiones_audio():
    """Los 4 canales fijos con su volumen y silencio reales, o
    null si la aplicación no tiene sesión de audio ahora mismo."""
    canales = {}
    for app, exe, nombre in (("photoshop", "photoshop.exe", "Photoshop"),
                             ("spotify", "spotify.exe", "Spotify"),
                             ("chrome", "chrome.exe", "Chrome"),
                             ("sistema", "", "Sistema")):
        canales[app] = {"app": app, "exe": exe, "name": nombre,
                        "vol": None, "mute": None}

    def visita(info, _sav):
        app = _app_de_sesion(info)
        if app is None:
            return False
        canal = canales[app]
        if canal["vol"] is None and info["vol"] is not None:
            canal["vol"] = info["vol"]
        if canal["mute"] is None and info["mute"] is not None:
            canal["mute"] = info["mute"]
        if info["exe"]:
            canal["exe"] = info["exe"]
        return False

    _recorre_sesiones(visita)
    return [canales[a] for a in ("photoshop", "spotify", "chrome", "sistema")]

def _fijar_volumen_app(app, valor):
    """(ok, mensaje): fija el volumen de un canal fijo (0-100)."""
    if not ES_WINDOWS:
        return False, "el volumen por aplicación solo funciona en Windows"
    hecho = []

    def visita(info, sav):
        if _app_de_sesion(info) != app:
            return False
        fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_float,
                                ctypes.c_void_p)
        hecho.append(_llama_vtbl(sav, 3, fn)(sav, valor / 100.0, None) == 0)
        return True

    if _recorre_sesiones(visita) is None:
        return False, "no se pudo leer el mezclador de Windows"
    if not hecho:
        return False, ("«%s» no tiene sesión de audio ahora mismo "
                       "(no está sonando o no corre)" % _NOMBRES_APP.get(app, app))
    if not hecho[0]:
        return False, "Windows no dejó cambiar el volumen de %s" % _NOMBRES_APP.get(app, app)
    return True, ""

# ---------------------------- dispositivos de salida
class _PROPERTYKEY(ctypes.Structure):
    _fields_ = [("fmtid", ctypes.c_ubyte * 16),
                ("pid", ctypes.c_ulong)]

class _PROPVARIANT(ctypes.Structure):
    _fields_ = [("vt", ctypes.c_ushort), ("r1", ctypes.c_ushort),
                ("r2", ctypes.c_ushort), ("r3", ctypes.c_ushort),
                ("p", ctypes.c_void_p)]

def _pkey(guid_hex, pid):
    """Una PROPERTYKEY por su GUID y su pid."""
    import uuid as _u
    k = _PROPERTYKEY()
    ctypes.memmove(ctypes.addressof(k), _u.UUID(guid_hex).bytes_le, 16)
    k.pid = pid
    return k

def _id_dispositivo(dev):
    """El id de un IMMDevice (GetId, vtable 5), o None."""
    try:
        fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                ctypes.POINTER(ctypes.c_void_p))
        sal = ctypes.c_void_p()
        if _llama_vtbl(dev, 5, fn)(dev, ctypes.byref(sal)) != 0 or not sal:
            return None
        try:
            return ctypes.wstring_at(sal.value)
        finally:
            ctypes.windll.ole32.CoTaskMemFree(sal)
    except Exception:
        return None

def _nombre_dispositivo(dev):
    """El nombre visible de un IMMDevice por su almacén de
    propiedades (PKEY_Device_FriendlyName, vt 31 = VT_LPWSTR), o None."""
    try:
        tienda = ctypes.c_void_p()
        fn_abre = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_uint32,
                                     ctypes.POINTER(ctypes.c_void_p))
        if _llama_vtbl(dev, 4, fn_abre)(dev, 0, ctypes.byref(tienda)) != 0 or not tienda:
            return None
        try:
            fn_valor = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                          ctypes.POINTER(_PROPERTYKEY),
                                          ctypes.POINTER(_PROPVARIANT))
            clave = _pkey("A45C254E-DF1C-4EFD-8020-67D146A850E0", 14)
            pv = _PROPVARIANT()
            if _llama_vtbl(tienda, 5, fn_valor)(tienda, ctypes.byref(clave),
                                                ctypes.byref(pv)) != 0:
                return None
            try:
                if pv.vt != 31 or not pv.p:
                    return None
                return ctypes.wstring_at(pv.p)
            finally:
                ctypes.windll.ole32.PropVariantClear(ctypes.byref(pv))
        finally:
            _com_release(tienda)
    except Exception:
        return None

def _dispositivos_audio():
    """(lista, id_por_defecto): los altavoces activos con su id,
    su nombre y si es el de por defecto. ([], None) si no se lee."""
    if not ES_WINDOWS:
        return [], None
    try:
        enum = _mm_enumerador()
        if not enum:
            _falla_audio("devices", _motivo_endpoint())
            return [], None
        id_def = None
        dev_def = _dispositivo_por_defecto(enum, 0)
        if dev_def:
            id_def = _id_dispositivo(dev_def)
        coleccion = ctypes.c_void_p()
        fn_enum = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_int,
                                     ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))
        rc = _llama_vtbl(enum, 3, fn_enum)(enum, 0, 1, ctypes.byref(coleccion))
        if rc != 0 or not coleccion:
            _falla_audio("devices", "no se pudo listar los dispositivos de "
                         "audio (0x%08X)" % (rc & 0xFFFFFFFF))
            return [], id_def
        total = ctypes.c_uint()
        fn_count = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                      ctypes.POINTER(ctypes.c_uint))
        rc = _llama_vtbl(coleccion, 3, fn_count)(coleccion, ctypes.byref(total))
        if rc != 0:
            _falla_audio("devices", "no se pudo contar los dispositivos de "
                         "audio (0x%08X)" % (rc & 0xFFFFFFFF))
            return [], id_def
        lista = []
        for i in range(total.value):
            dev = ctypes.c_void_p()
            fn_item = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_uint,
                                         ctypes.POINTER(ctypes.c_void_p))
            if _llama_vtbl(coleccion, 4, fn_item)(coleccion, i, ctypes.byref(dev)) != 0 \
                    or not dev:
                continue
            try:
                ident = _id_dispositivo(dev)
                if not ident:
                    continue
                lista.append({"id": ident, "name": _nombre_dispositivo(dev) or ident,
                              "default": ident == id_def})
            finally:
                _com_release(dev)
        _fallo_audio.pop("devices", None)
        return lista, id_def
    except Exception as e:
        _falla_audio("devices", "error listando los dispositivos de audio: %s" % e)
        return [], None

def _fijar_dispositivo_por_defecto(ident):
    """Cambia el altavoz por defecto (los 3 roles: consola,
    multimedia y comunicaciones). IPolicyConfig no está
    documentada: se prueban sus dos variantes como PAREJAS
    (IID, hueco) — 41CF con 13 y 4CF5 con 12 (ver la nota de
    arriba); nunca un IID con el hueco de la otra variante."""
    if not ES_WINDOWS:
        return False
    try:
        ole32 = ctypes.windll.ole32
        ole32.CoInitialize(None)
        cliente = ctypes.c_void_p()
        if ole32.CoCreateInstance(ctypes.byref(_guid("870AF99C-171D-4F9E-AF0D-E63DF40C2BC9")),
                                  None, 23,
                                  ctypes.byref(_guid("00000000-0000-0000-C000-000000000046")),
                                  ctypes.byref(cliente)) != 0 or not cliente:
            return False
        try:
            fn_qi = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                       ctypes.POINTER(ctypes.c_void_p))
            politica = None
            hueco = 13
            for iid, h in (("F8679F50-850A-41CF-9C72-430F290290C8", 13),
                           ("F8679F50-850A-4CF5-9C72-2EB5C9F1B0F4", 12)):
                cand = ctypes.c_void_p()
                if _llama_vtbl(cliente, 0, fn_qi)(cliente, ctypes.byref(_guid(iid)),
                                                  ctypes.byref(cand)) == 0 and cand:
                    politica = cand
                    hueco = h
                    break
            if not politica:
                return False
            try:
                fn_set = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p,
                                            ctypes.c_wchar_p, ctypes.c_int)
                ok = True
                for rol in (0, 1, 2):
                    if _llama_vtbl(politica, hueco, fn_set)(politica, ident, rol) != 0:
                        ok = False
                return ok
            finally:
                _com_release(politica)
        finally:
            _com_release(cliente)
    except Exception:
        return False

# ---------------------------- brillo por WMI (sin procesos extra)
class _VARIANT(ctypes.Structure):
    class _UNION(ctypes.Union):
        _fields_ = [("bVal", ctypes.c_ubyte),
                    ("ulVal", ctypes.c_ulong),
                    ("bstrVal", ctypes.c_void_p)]
    _fields_ = [("vt", ctypes.c_ushort),
                ("r1", ctypes.c_ushort),
                ("r2", ctypes.c_ushort),
                ("r3", ctypes.c_ushort),
                ("u", _UNION)]

_oleaut32_declarado = None
def _oleaut32():
    global _oleaut32_declarado
    if _oleaut32_declarado is None:
        o = ctypes.windll.oleaut32
        o.SysAllocString.argtypes = [ctypes.c_wchar_p]
        o.SysAllocString.restype = ctypes.c_void_p
        o.SysFreeString.argtypes = [ctypes.c_void_p]
        o.SysFreeString.restype = None
        o.VariantClear.argtypes = [ctypes.POINTER(_VARIANT)]
        o.VariantClear.restype = ctypes.c_long
        _oleaut32_declarado = o
    return _oleaut32_declarado

def _bstr(texto):
    """Un BSTR (hay que liberarlo con _libera_bstr)."""
    return _oleaut32().SysAllocString(texto)

def _libera_bstr(b):
    if b:
        try:
            _oleaut32().SysFreeString(b)
        except Exception:
            pass

_seguridad_com = False
def _seguridad_wmi():
    """CoInitializeSecurity una sola vez por proceso (WMI local):
    si otro componente ya la puso, devuelve RPC_E_TOO_LATE y no
    pasa nada — se ignora."""
    global _seguridad_com
    if _seguridad_com:
        return
    _seguridad_com = True
    try:
        ole32 = ctypes.windll.ole32
        ole32.CoInitializeSecurity(None, -1, None, None, 0, 3, None, 0, None)
    except Exception:
        pass

def _wmi_servicio():
    """IWbemServices de root\\WMI, o None."""
    if not ES_WINDOWS:
        return None
    try:
        ole32 = ctypes.windll.ole32
        ole32.CoInitialize(None)
        _seguridad_wmi()
        locator = ctypes.c_void_p()
        if ole32.CoCreateInstance(ctypes.byref(_guid("4590F811-1D3A-11D0-891F-00AA004B2E24")),
                                  None, 23,
                                  ctypes.byref(_guid("DC12A687-737F-11CF-884D-00AA004B2E24")),
                                  ctypes.byref(locator)) != 0 or not locator:
            return None
        svc = ctypes.c_void_p()
        fn_conn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                     ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long,
                                     ctypes.c_void_p, ctypes.c_void_p,
                                     ctypes.POINTER(ctypes.c_void_p))
        ns = _bstr("root\\WMI")
        try:
            if _llama_vtbl(locator, 3, fn_conn)(locator, ns, None, None, None, 0,
                                                None, None, ctypes.byref(svc)) != 0 or not svc:
                return None
        finally:
            _libera_bstr(ns)
            _com_release(locator)
        return svc
    except Exception:
        return None

def _brillo_wmi():
    """Brillo actual por WMI (0-100), o None si no se lee (sin
    monitor WMI, o sin permiso). Primera instancia de
    WmiMonitorBrightness. Solo existe en pantallas internas de
    laptop: un monitor externo de escritorio nunca lo expone (v6:
    para esos va DDC/CI, ver _brillo_dxva2)."""
    if not ES_WINDOWS:
        return None
    svc = _wmi_servicio()
    if not svc:
        return None
    try:
        enum = ctypes.c_void_p()
        fn_q = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                  ctypes.c_void_p, ctypes.c_long, ctypes.c_void_p,
                                  ctypes.POINTER(ctypes.c_void_p))
        ql = _bstr("WQL")
        q = _bstr("SELECT CurrentBrightness FROM WmiMonitorBrightness")
        try:
            if _llama_vtbl(svc, 20, fn_q)(svc, ql, q, 0, None, ctypes.byref(enum)) != 0 \
                    or not enum:
                return None
        finally:
            _libera_bstr(ql)
            _libera_bstr(q)
        try:
            obj = ctypes.c_void_p()
            devueltos = ctypes.c_ulong()
            fn_next = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_long,
                                         ctypes.c_ulong, ctypes.POINTER(ctypes.c_void_p),
                                         ctypes.POINTER(ctypes.c_ulong))
            if _llama_vtbl(enum, 4, fn_next)(enum, -1, 1, ctypes.byref(obj),
                                             ctypes.byref(devueltos)) != 0 \
                    or not obj or not devueltos.value:
                return None
            try:
                var = _VARIANT()
                fn_get = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                            ctypes.c_long, ctypes.POINTER(_VARIANT),
                                            ctypes.POINTER(ctypes.c_int),
                                            ctypes.POINTER(ctypes.c_long))
                nombre = _bstr("CurrentBrightness")
                try:
                    if _llama_vtbl(obj, 4, fn_get)(obj, nombre, 0, ctypes.byref(var),
                                                   None, None) != 0:
                        return None
                    if var.vt != 17:  # VT_UI1
                        return None
                    return int(var.u.bVal)
                finally:
                    _libera_bstr(nombre)
                    try:
                        _oleaut32().VariantClear(ctypes.byref(var))
                    except Exception:
                        pass
            finally:
                _com_release(obj)
        finally:
            _com_release(enum)
    except Exception:
        return None
    finally:
        _com_release(svc)

def _fijar_brillo_wmi(nivel):
    """Fija el brillo (0-100) con WmiSetBrightness: se sigue el
    ejemplo documentado de llamar a un método WMI (GetObject de
    la clase → GetMethod → SpawnInstance → Put de Timeout=1 y
    Brightness=nivel → ExecMethod con la ruta de la clase)."""
    if not ES_WINDOWS:
        return False
    svc = _wmi_servicio()
    if not svc:
        return False
    try:
        clase = ctypes.c_void_p()
        fn_getobj = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                       ctypes.c_long, ctypes.c_void_p,
                                       ctypes.POINTER(ctypes.c_void_p),
                                       ctypes.POINTER(ctypes.c_void_p))
        ruta = _bstr("WmiMonitorBrightnessMethods")
        try:
            if _llama_vtbl(svc, 6, fn_getobj)(svc, ruta, 0, None, ctypes.byref(clase),
                                              None) != 0 or not clase:
                return False
        finally:
            _libera_bstr(ruta)
        try:
            firma_in = ctypes.c_void_p()
            fn_metodo = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                           ctypes.c_long, ctypes.POINTER(ctypes.c_void_p),
                                           ctypes.POINTER(ctypes.c_void_p))
            nombre = _bstr("WmiSetBrightness")
            try:
                if _llama_vtbl(clase, 19, fn_metodo)(clase, nombre, 0, ctypes.byref(firma_in),
                                                     None) != 0 or not firma_in:
                    return False
            finally:
                _libera_bstr(nombre)
            try:
                inst = ctypes.c_void_p()
                fn_spawn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_long,
                                              ctypes.POINTER(ctypes.c_void_p))
                if _llama_vtbl(firma_in, 15, fn_spawn)(firma_in, 0,
                                                       ctypes.byref(inst)) != 0 or not inst:
                    return False
                try:
                    fn_put = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                                ctypes.c_long, ctypes.POINTER(_VARIANT),
                                                ctypes.c_int)
                    for prop, vt, val in (("Timeout", 19, 1), ("Brightness", 17, nivel)):
                        var = _VARIANT()
                        var.vt = vt
                        if vt == 19:
                            var.u.ulVal = val
                        else:
                            var.u.bVal = val
                        n = _bstr(prop)
                        try:
                            if _llama_vtbl(inst, 5, fn_put)(inst, n, 0, ctypes.byref(var),
                                                           0) != 0:
                                return False
                        finally:
                            _libera_bstr(n)
                    fn_exec = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p,
                                                 ctypes.c_void_p, ctypes.c_long, ctypes.c_void_p,
                                                 ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p),
                                                 ctypes.POINTER(ctypes.c_void_p))
                    ruta2 = _bstr("WmiMonitorBrightnessMethods")
                    metodo = _bstr("WmiSetBrightness")
                    try:
                        return _llama_vtbl(svc, 24, fn_exec)(svc, ruta2, metodo, 0, None,
                                                             inst, None, None) == 0
                    finally:
                        _libera_bstr(ruta2)
                        _libera_bstr(metodo)
                finally:
                    _com_release(inst)
            finally:
                _com_release(firma_in)
        finally:
            _com_release(clase)
    except Exception:
        return False
    finally:
        _com_release(svc)

# ---------------------------- brillo por DDC/CI (monitores físicos, v6)
# WMI solo existe en pantallas internas de laptop: un monitor externo
# de escritorio (el Dell 27" de Liesky) nunca expone
# WmiMonitorBrightness, así que el brillo salía siempre en null y la
# baldosa quedaba opaca. La vía para esos monitores es la API de
# monitores físicos (dxva2.dll, DDC/CI): se enumeran las pantallas
# con EnumDisplayMonitors, se abren sus monitores físicos y se lee
# y se fija el brillo con Get/SetMonitorBrightness. El rango que da
# cada monitor (mínimo..máximo) se normaliza a 0-100. Si ningún
# monitor físico da brillo (no lo permite por DDC/CI), se cae a WMI.
class _RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

class _MONITOR_FISICO(ctypes.Structure):
    """PHYSICAL_MONITOR: handle + descripción de 128 WCHAR."""
    _fields_ = [("h", wintypes.HANDLE),
                ("desc", wintypes.WCHAR * 128)]

if ES_WINDOWS:
    _MONITORENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR,
                                          wintypes.HDC, ctypes.POINTER(_RECT),
                                          wintypes.LPARAM)
else:
    # En Linux no existe WINFUNCTYPE (stdcall es cosa de Windows);
    # el tipo nunca se usa fuera de Windows, solo evita que la
    # importación del módulo falle aquí.
    _MONITORENUMPROC = ctypes.CFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR,
                                        wintypes.HDC, ctypes.POINTER(_RECT),
                                        wintypes.LPARAM)

_dxva2_declarado = None
def _dxva2():
    global _dxva2_declarado
    if _dxva2_declarado is None:
        d = ctypes.WinDLL("dxva2", use_last_error=True)
        d.GetNumberOfPhysicalMonitorsFromHMONITOR.argtypes = [wintypes.HMONITOR,
                                                              ctypes.POINTER(wintypes.DWORD)]
        d.GetNumberOfPhysicalMonitorsFromHMONITOR.restype = wintypes.BOOL
        d.GetPhysicalMonitorsFromHMONITOR.argtypes = [wintypes.HMONITOR, wintypes.DWORD,
                                                      ctypes.POINTER(_MONITOR_FISICO)]
        d.GetPhysicalMonitorsFromHMONITOR.restype = wintypes.BOOL
        d.GetMonitorBrightness.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD),
                                           ctypes.POINTER(wintypes.DWORD),
                                           ctypes.POINTER(wintypes.DWORD)]
        d.GetMonitorBrightness.restype = wintypes.BOOL
        d.SetMonitorBrightness.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        d.SetMonitorBrightness.restype = wintypes.BOOL
        d.DestroyPhysicalMonitors.argtypes = [wintypes.DWORD,
                                              ctypes.POINTER(_MONITOR_FISICO)]
        d.DestroyPhysicalMonitors.restype = wintypes.BOOL
        _dxva2_declarado = d
    return _dxva2_declarado

def _abrir_monitores_fisicos():
    """(arrays, handles): abre los monitores físicos de todas las
    pantallas. Después hay que llamar a _cerrar_monitores_fisicos
    con los arrays. Vacío si no hay ninguno o no se puede."""
    if not ES_WINDOWS:
        return [], []
    try:
        pantallas = []

        def _enumera(hmon, _hdc, _rect, _dato):
            pantallas.append(hmon)
            return True

        cb = _MONITORENUMPROC(_enumera)
        if not _user32().EnumDisplayMonitors(None, None, cb, 0):
            return [], []
        d = _dxva2()
        arrays, handles = [], []
        for hmon in pantallas:
            n = wintypes.DWORD()
            if not d.GetNumberOfPhysicalMonitorsFromHMONITOR(hmon, ctypes.byref(n)) \
                    or not n.value:
                continue
            arr = (_MONITOR_FISICO * n.value)()
            if not d.GetPhysicalMonitorsFromHMONITOR(hmon, n.value, arr):
                continue
            arrays.append(arr)
            for m in arr:
                handles.append(m.h)
        return arrays, handles
    except Exception:
        return [], []

def _cerrar_monitores_fisicos(arrays):
    """Cierra los monitores físicos abiertos por _abrir_monitores_fisicos."""
    try:
        d = _dxva2()
        for arr in arrays:
            d.DestroyPhysicalMonitors(len(arr), arr)
    except Exception:
        pass

def _brillo_dxva2():
    """Brillo actual (0-100) por DDC/CI del primer monitor físico
    que lo dé, o None si ninguno lo permite."""
    if not ES_WINDOWS:
        return None
    try:
        arrays, handles = _abrir_monitores_fisicos()
        if not handles:
            return None
        try:
            d = _dxva2()
            for h in handles:
                mn, cur, mx = wintypes.DWORD(), wintypes.DWORD(), wintypes.DWORD()
                if not d.GetMonitorBrightness(h, ctypes.byref(mn), ctypes.byref(cur),
                                             ctypes.byref(mx)):
                    continue
                if mx.value > mn.value:
                    return max(0, min(100, round((cur.value - mn.value) * 100.0
                                                  / (mx.value - mn.value))))
                if 0 <= cur.value <= 100:
                    return int(cur.value)
            return None
        finally:
            _cerrar_monitores_fisicos(arrays)
    except Exception:
        return None

def _fijar_brillo_dxva2(nivel):
    """Fija el brillo (0-100) por DDC/CI en todos los monitores
    físicos que lo admitan. True si al menos uno cambió."""
    if not ES_WINDOWS:
        return False
    try:
        arrays, handles = _abrir_monitores_fisicos()
        if not handles:
            return False
        try:
            d = _dxva2()
            cambiado = False
            for h in handles:
                mn, cur, mx = wintypes.DWORD(), wintypes.DWORD(), wintypes.DWORD()
                if not d.GetMonitorBrightness(h, ctypes.byref(mn), ctypes.byref(cur),
                                             ctypes.byref(mx)):
                    continue
                if mx.value > mn.value:
                    valor = mn.value + round(nivel * (mx.value - mn.value) / 100.0)
                else:
                    valor = nivel
                if d.SetMonitorBrightness(h, max(0, min(100, valor))):
                    cambiado = True
            return cambiado
        finally:
            _cerrar_monitores_fisicos(arrays)
    except Exception:
        return False

def _brillo_actual():
    """Brillo actual de la pantalla (0-100), o None si no se lee.
    Primero DDC/CI (monitores externos de escritorio) y después
    WMI (pantallas internas de laptop)."""
    if not ES_WINDOWS:
        return None
    v = _brillo_dxva2()
    if v is not None:
        return v
    return _brillo_wmi()

def _fijar_brillo(nivel):
    """Fija el brillo (0-100): primero DDC/CI y, si ningún monitor
    lo admite, WMI."""
    if not ES_WINDOWS:
        return False
    if _fijar_brillo_dxva2(nivel):
        return True
    return _fijar_brillo_wmi(nivel)

# ---------------------------- No molestar
class _WNF(ctypes.Structure):
    """WNF_STATE_NAME: dos ULONG."""
    _fields_ = [("d0", ctypes.c_ulong),
                ("d1", ctypes.c_ulong)]

def _no_molestar_estado():
    """True si No molestar está activo, False si no, None si no
    se puede leer. SHQueryUserNotificationState (documentado):
    QUNS_QUIET_TIME es 6; 5 es «acepta notificaciones»."""
    if not ES_WINDOWS:
        return None
    try:
        shell32 = ctypes.windll.shell32
        estado = ctypes.c_int()
        if shell32.SHQueryUserNotificationState(ctypes.byref(estado)) != 0:
            return None
        return estado.value == 6
    except Exception:
        return None

def _fijar_no_molestar(valor):
    """Activa (True) o apaga (False) No molestar con ntdll
    ZwUpdateWnfStateData sobre el estado WNF
    WNF_SHEL_QUIET_MOMENT_SHELL_MODE_CHANGED
    ({0xA3BF5075, 0xD83063EA}), buffer de 4 bytes (0x02 activar,
    0x00 desactivar): se escribe 0x00 primero, se esperan ~50 ms
    y luego el objetivo, como en la implementación pública en
    Rust. MECANISMO NO DOCUMENTADO por Microsoft: activa el modo
    que el usuario tenga configurado (solo prioridad o solo
    alarmas; si los dos están apagados puede no tener efecto) y
    puede cambiar en una actualización de Windows."""
    if not ES_WINDOWS:
        return False
    try:
        ntdll = ctypes.windll.ntdll
        ntdll.ZwUpdateWnfStateData.argtypes = [ctypes.POINTER(_WNF), ctypes.c_void_p,
                                               ctypes.c_ulong, ctypes.c_void_p,
                                               ctypes.c_void_p, ctypes.c_ulonglong,
                                               ctypes.c_ulong]
        ntdll.ZwUpdateWnfStateData.restype = ctypes.c_long
        nombre = _WNF(0xA3BF5075, 0xD83063EA)

        def escribe(v):
            buf = ctypes.create_string_buffer(4)
            buf[0] = v
            return ntdll.ZwUpdateWnfStateData(ctypes.byref(nombre), buf, 4,
                                              None, None, 0, 0) == 0

        if not escribe(0x00):
            return False
        time.sleep(0.05)
        return escribe(0x02 if valor else 0x00)
    except Exception:
        return False

def _alternar_no_molestar():
    """(ok, mensaje): alterna No molestar según el estado actual
    leído; si el estado no se lee, no alterna a ciegas."""
    actual = _no_molestar_estado()
    if actual is None:
        return False, "no se pudo leer si No molestar está activo"
    if _fijar_no_molestar(not actual):
        anota("No molestar " + ("activado" if not actual else "desactivado"))
        return True, ""
    return False, "Windows no dejó cambiar No molestar"

# ---------------------------- GET/POST /api/audio
def leer_audio():
    """El cuerpo de GET /api/audio. Cada lectura va en su propio
    try: si una falla, esa va como null y las demás salen. Fuera
    de Windows, todo null y devices []."""
    v = {"ok": True, "master_vol": None, "master_mute": None,
         "brightness": None, "dnd": None, "devices": [],
         "sessions": [{"app": a, "exe": e, "name": n, "vol": None, "mute": None}
                      for a, e, n in (("photoshop", "photoshop.exe", "Photoshop"),
                                      ("spotify", "spotify.exe", "Spotify"),
                                      ("chrome", "chrome.exe", "Chrome"),
                                      ("sistema", "", "Sistema"))],
         "mic_vol": None, "mic_mute": None}
    try:
        v["master_vol"] = valor_volumen()
    except Exception:
        pass
    try:
        v["master_mute"] = valor_silencio()
    except Exception:
        pass
    try:
        v["brightness"] = _brillo_actual()
    except Exception:
        pass
    try:
        v["dnd"] = _no_molestar_estado()
    except Exception:
        pass
    try:
        v["devices"] = _dispositivos_audio()[0]
    except Exception:
        pass
    try:
        v["sessions"] = _sesiones_audio()
    except Exception:
        pass
    try:
        v["mic_vol"] = valor_micro()
    except Exception:
        pass
    try:
        v["mic_mute"] = silencio_micro()
    except Exception:
        pass
    if ES_WINDOWS:
        # v6: cada lectura de audio que quedó en null anota su motivo
        # en el registro de actividad (visible en el editor), solo
        # cuando el motivo cambia. En Linux no se anota nada: los
        # nulls son por diseño, no un fallo. Las sesiones con vol
        # null son normales (la app no suena ahora); solo se anota
        # si no se pudo ni abrir el mezclador (hay motivo guardado).
        for clave in ("master_vol", "master_mute", "mic_vol", "mic_mute"):
            if v[clave] is None and _fallo_audio.get(clave):
                _anota_fallo_audio(clave)
        if _fallo_audio.get("devices"):
            _anota_fallo_audio("devices")
        if _fallo_audio.get("sesiones"):
            _anota_fallo_audio("sesiones")
    return v

def _entero_0_100(v):
    """int 0-100, o None si no lo es (los bool no valen)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if v < 0 or v > 100:
        return None
    return int(round(v))

def _audio_accion(datos):
    """Valida y ejecuta una acción de POST /api/audio. Devuelve
    (código_http, cuerpo). La validación va antes que la puerta
    de Windows: una acción desconocida o un valor malo es 400 en
    cualquier plataforma (también un id de dispositivo que no
    existe, que fuera de Windows es cualquiera, porque no hay
    ninguno); una acción válida fuera de Windows es 200 con
    ok False. Si aplica, el cuerpo lleva el estado fresco de
    leer_audio()."""
    accion = datos.get("accion")
    conocidas = ("volumen", "silencio", "app", "micro", "dispositivo",
                 "brillo", "nomolestar", "tecla")
    if accion not in conocidas:
        return 400, {"ok": False, "msg": "acción de audio no válida"}
    disp_lista = None
    if accion == "volumen":
        valor = _entero_0_100(datos.get("valor"))
        if valor is None:
            return 400, {"ok": False, "msg": "el volumen tiene que ser un número de 0 a 100"}
    elif accion == "silencio":
        if "valor" in datos and not isinstance(datos.get("valor"), bool):
            return 400, {"ok": False, "msg": "«silencio» tiene que ser verdadero o falso"}
    elif accion == "app":
        if datos.get("app") not in ("photoshop", "spotify", "chrome", "sistema"):
            return 400, {"ok": False, "msg": "aplicación de audio no válida"}
        valor = _entero_0_100(datos.get("valor"))
        if valor is None:
            return 400, {"ok": False, "msg": "el volumen tiene que ser un número de 0 a 100"}
    elif accion == "micro":
        if "valor" not in datos and "silencio" not in datos:
            return 400, {"ok": False, "msg": "«micro» necesita un volumen o un silencio"}
        if "valor" in datos and _entero_0_100(datos.get("valor")) is None:
            return 400, {"ok": False, "msg": "el volumen del micrófono tiene que ser un número de 0 a 100"}
        if "silencio" in datos and not isinstance(datos.get("silencio"), bool):
            return 400, {"ok": False, "msg": "el silencio del micrófono tiene que ser verdadero o falso"}
    elif accion == "dispositivo":
        if not isinstance(datos.get("id"), str) or not datos.get("id"):
            return 400, {"ok": False, "msg": "falta el identificador del dispositivo"}
        disp_lista = _dispositivos_audio()[0]
        if datos.get("id") not in [d["id"] for d in disp_lista]:
            return 400, {"ok": False, "msg": "ese dispositivo de sonido no existe"}
    elif accion == "brillo":
        valor = _entero_0_100(datos.get("valor"))
        if valor is None:
            return 400, {"ok": False, "msg": "el brillo tiene que ser un número de 0 a 100"}
    elif accion == "nomolestar":
        if "valor" in datos and not isinstance(datos.get("valor"), bool):
            return 400, {"ok": False, "msg": "«nomolestar» tiene que ser verdadero o falso"}
    elif accion == "tecla":
        if datos.get("key") not in ("playpause", "prev", "next", "mute"):
            return 400, {"ok": False, "msg": "tecla multimedia no válida"}
    if not ES_WINDOWS:
        return 200, {"ok": False,
                     "msg": "el audio, el brillo y No molestar solo funcionan en Windows"}
    msg = ""
    if accion == "volumen":
        if not fijar_volumen(valor):
            motivo = _fallo_audio.get("master_vol")
            return 200, {"ok": False, "msg": "Windows no dejó cambiar el volumen"
                         + (" (%s)" % motivo if motivo else "")}
        msg = "Volumen al %d%%" % valor
    elif accion == "silencio":
        objetivo = datos.get("valor")
        if objetivo is None:
            actual = valor_silencio()
            if actual is None:
                return 200, {"ok": False, "msg": "no se pudo leer si el sonido está silenciado"}
            objetivo = not actual
        if not fijar_silencio(objetivo):
            return 200, {"ok": False, "msg": "Windows no dejó cambiar el silencio"}
        msg = "Sonido silenciado" if objetivo else "Sonido con volumen"
    elif accion == "app":
        ok, m = _fijar_volumen_app(datos.get("app"), valor)
        if not ok:
            return 200, {"ok": False, "msg": m}
        msg = "Volumen de %s al %d%%" % (_NOMBRES_APP.get(datos.get("app")), valor)
    elif accion == "micro":
        if "valor" in datos:
            if not fijar_micro(_entero_0_100(datos.get("valor"))):
                return 200, {"ok": False,
                             "msg": "no se pudo cambiar el volumen del micrófono (¿hay micrófono?)"}
        if "silencio" in datos:
            if not fijar_silencio_micro(datos.get("silencio")):
                return 200, {"ok": False,
                             "msg": "no se pudo cambiar el silencio del micrófono"}
        msg = "Micrófono actualizado"
    elif accion == "dispositivo":
        if not _fijar_dispositivo_por_defecto(datos.get("id")):
            return 200, {"ok": False, "msg": "Windows no dejó cambiar el dispositivo de salida"}
        nombre = ""
        for d in (disp_lista or []):
            if d["id"] == datos.get("id"):
                nombre = d["name"]
        msg = "Sonido por «%s»" % (nombre or datos.get("id"))
    elif accion == "brillo":
        if not _fijar_brillo(valor):
            return 200, {"ok": False,
                         "msg": "no se pudo cambiar el brillo (¿la pantalla lo permite por DDC/CI o WMI?)"}
        msg = "Brillo al %d%%" % valor
    elif accion == "nomolestar":
        objetivo = datos.get("valor")
        if objetivo is None:
            actual = _no_molestar_estado()
            if actual is None:
                return 200, {"ok": False, "msg": "no se pudo leer si No molestar está activo"}
            objetivo = not actual
        if not _fijar_no_molestar(objetivo):
            return 200, {"ok": False, "msg": "Windows no dejó cambiar No molestar"}
        msg = "No molestar activado" if objetivo else "No molestar desactivado"
    elif accion == "tecla":
        ok, m = enviar_tecla_media(datos.get("key"))
        if not ok:
            return 200, {"ok": False, "msg": m}
        msg = ""
    cuerpo = {"ok": True, "msg": msg}
    cuerpo.update(leer_audio())
    return 200, cuerpo

# ---------------------------- GET /api/reproduciendo (1.9.15)
# «Sonando ahora» de verdad. Endpoint NUEVO, no una extensión de
# /api/audio: la reproducción cambia a su ritmo (título, progreso) y
# su lectura en Windows es cara (un PowerShell con WinRT), así que
# lleva su propia caché de 2 s — la misma cadencia con la que el
# panel sondea stats/audio — sin frenar ni engordar el audio, y un
# panel viejo contra este servidor simplemente no lo pide.
#
# Fuente principal: la sesión multimedia de Windows (SMTC,
# GlobalSystemMediaTransportControlsSessionManager), leída por un
# puente PowerShell/WinRT como el de Photoshop (subprocess a
# PowerShell por su ruta completa, guion codificado). De todas las
# sesiones se prefiere una que esté sonando; si ninguna suena, la
# actual de Windows; si esa no trae título, otra en pausa con
# título. Lo que la sesión no dé va como null, nunca inventado.
#
# Respaldo AIMP: AIMP solo no reporta a SMTC (necesita un plugin),
# y es el reproductor de Liesky. Si no hay sesión SMTC con datos
# (sin título ni artista), se busca la ventana de AIMP
# (EnumWindows por ctypes, como las demás lecturas de ventana) y se
# lee su título («Artista - Canción»). De ahí no salen ni progreso
# ni álbum ni estado: el título no los dice y no se inventan. Si
# hay sesión SMTC con datos, manda SMTC, aunque esté en pausa.
#
# Por Bluetooth no hay ruta para esto (como stats/audio): el panel
# no sondea y el widget enseña «Sin datos».
import re as _re

_repro_cache = {"t": 0.0, "v": None}
_repro_candado = threading.Lock()
_fallo_repro = {"msg": ""}


def _repro_vacio():
    return {"ok": True, "hay": False, "fuente": None, "titulo": None,
            "artista": None, "album": None, "aplicacion": None,
            "estado": None, "posicion_s": None, "duracion_s": None,
            "caratula": None}


def _texto_repro(v):
    if not isinstance(v, str):
        return None
    v = v.strip()
    return v[:300] if v else None


def _numero_repro(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if v != v or v < 0 or v > 86400 * 7:
        return None
    return round(float(v), 1)


# Nombres legibles para los SourceAppUserModelId conocidos; el resto
# se limpia sin inventar (fuera el «!...», la ruta y el «.exe»).
_APPS_REPRO = (
    ("spotify", "Spotify"), ("chrome", "Chrome"),
    ("msedge", "Microsoft Edge"), ("microsoftedge", "Microsoft Edge"),
    ("firefox", "Firefox"), ("vlc", "VLC"), ("aimp", "AIMP"),
    ("foobar", "foobar2000"), ("winamp", "Winamp"),
    ("musicbee", "MusicBee"), ("itunes", "iTunes"),
    ("applemusic", "Apple Music"), ("deezer", "Deezer"),
    ("tidal", "TIDAL"), ("amazonmusic", "Amazon Music"),
    ("youtubemusic", "YouTube Music"), ("brave", "Brave"),
    ("opera", "Opera"), ("plex", "Plex"), ("kodi", "Kodi"),
    ("potplayer", "PotPlayer"), ("mpc-hc", "MPC-HC"),
    ("mpcbe", "MPC-BE"), ("zunemusic", "Reproductor multimedia"),
    ("wmplayer", "Reproductor multimedia"),
    ("mediaplayer", "Reproductor multimedia"),
)


def _nombre_aplicacion_repro(app_id):
    s = _texto_repro(app_id)
    if not s:
        return None
    bajo = s.lower()
    for clave, nombre in _APPS_REPRO:
        if clave in bajo:
            return nombre
    s = s.split("!")[0].replace("\\", "/").rsplit("/", 1)[-1]
    if s.lower().endswith(".exe"):
        s = s[:-4]
    if "." in s and " " not in s:
        # AUMID de tienda («Editor.Aplicación_hash»): vale el último
        # tramo con letras, sin el hash del final.
        tramos = [t for t in s.replace("_", ".").split(".")
                  if len(t) >= 3 and any(c.isalpha() for c in t)
                  and not (len(t) >= 8 and any(c.isdigit() for c in t)
                           and any(c.isalpha() for c in t))]
        if tramos:
            s = tramos[-1]
    s = _re.sub(r"[_-]+", " ", s).strip()
    if not s or s.lower() in ("application", "app"):
        return None
    return s[:60]


def _estado_repro(v):
    # SMTC PlaybackStatus: Closed 0, Opened 1, Changing 2, Stopped 3,
    # Playing 4, Paused 5. También se acepta ya traducido (simulación).
    if isinstance(v, str):
        v = v.strip().lower()
        if v in ("sonando", "pausado", "detenido"):
            return v
        v = {"playing": 4, "paused": 5, "stopped": 3}.get(v)
    return {4: "sonando", 5: "pausado", 3: "detenido"}.get(v)


def _caratula_repro(v):
    """La carátula que trae la sesión (SMTC Thumbnail) como imagen
    de datos, o None. Solo jpeg/png/webp en base64 y con tope de
    tamaño: cualquier otra cosa se descarta y el widget enseña el
    degradado aurora de la casa (AIMP no trae carátula)."""
    if not isinstance(v, str) or len(v) > 600000:
        return None
    if not _re.match(r"data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$",
                     v):
        return None
    return v


def _normalizar_repro(datos, fuente):
    """Un dict crudo (del puente, de AIMP o de la simulación) a la
    forma del endpoint. Sin título ni artista no hay reproducción
    que enseñar: «hay» False y todo null, aunque hubiera sesión."""
    v = _repro_vacio()
    if not isinstance(datos, dict):
        return v
    titulo = _texto_repro(datos.get("titulo"))
    artista = _texto_repro(datos.get("artista"))
    if not titulo and not artista:
        return v
    v.update({"hay": True, "fuente": fuente, "titulo": titulo,
              "artista": artista,
              "album": _texto_repro(datos.get("album")),
              "aplicacion": _nombre_aplicacion_repro(
                  datos.get("aplicacion")),
              "estado": _estado_repro(datos.get("estado")),
              "posicion_s": _numero_repro(datos.get("posicion_s")),
              "duracion_s": _numero_repro(datos.get("duracion_s")),
              "caratula": _caratula_repro(datos.get("caratula"))})
    if v["duracion_s"] is not None and v["duracion_s"] <= 0:
        v["duracion_s"] = None
    if (v["posicion_s"] is not None and v["duracion_s"] is not None
            and v["posicion_s"] > v["duracion_s"]):
        v["posicion_s"] = v["duracion_s"]
    return v


def _parsear_smtc(texto):
    """La salida JSON del puente PowerShell -> forma del endpoint.
    Cualquier salida que no sea ese JSON (error de PowerShell, vacío)
    es «sin sesión con datos»: el respaldo AIMP decide después."""
    try:
        datos = json.loads((texto or "").strip())
    except Exception:
        return _repro_vacio()
    if not isinstance(datos, dict) or not datos.get("hay"):
        return _repro_vacio()
    return _normalizar_repro(datos, "smtc")


# El guion del puente. Windows PowerShell 5.1 + WinRT: las llamadas
# asíncronas se esperan con AsTask (System.Runtime.WindowsRuntime).
# Cada sesión y cada lectura van en su try: una sesión rota no tumba
# a las demás. La posición se corrige con la edad de la línea de
# tiempo solo si está sonando (algunas aplicaciones la dejan quieta
# entre cambios de canción). Sale UN JSON por stdout; ante cualquier
# fallo, {"hay":false} y el detalle por stderr para el registro.
_GUION_SMTC = r"""
$ErrorActionPreference = 'Stop'
try {
  [Console]::OutputEncoding = [Text.Encoding]::UTF8
  Add-Type -AssemblyName System.Runtime.WindowsRuntime
  $null = [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager, Windows.Media.Control, ContentType = WindowsRuntime]
  $metodo = [System.WindowsRuntimeSystemExtensions].GetMethods() |
    Where-Object { $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and
      $_.GetParameters().Count -eq 1 -and
      $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } |
    Select-Object -First 1
  function Esperar($op, $tipo) {
    $t = $metodo.MakeGenericMethod($tipo).Invoke($null, @($op))
    $t.Wait()
    return $t.Result
  }
  $mgr = Esperar ([Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager]::RequestAsync()) ([Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager])
  $actual = $null
  try { $actual = $mgr.GetCurrentSession() } catch {}
  $candidatas = @()
  foreach ($s in @($mgr.GetSessions())) {
    $estado = 0
    try { $estado = [int]$s.GetPlaybackInfo().PlaybackStatus } catch {}
    $candidatas += [pscustomobject]@{ Sesion = $s; Estado = $estado;
      Actual = ($null -ne $actual -and $s.SourceAppUserModelId -eq $actual.SourceAppUserModelId) }
  }
  if ($candidatas.Count -eq 0 -and $null -ne $actual) {
    $estado = 0
    try { $estado = [int]$actual.GetPlaybackInfo().PlaybackStatus } catch {}
    $candidatas = @([pscustomobject]@{ Sesion = $actual; Estado = $estado; Actual = $true })
  }
  # Primero la que suena; después la actual; después una en pausa.
  $orden = $candidatas | Sort-Object @{ Expression = {
      if ($_.Estado -eq 4) { 0 } elseif ($_.Actual) { 1 }
      elseif ($_.Estado -eq 5) { 2 } else { 3 } } }
  $elegida = $null
  $reserva = $null
  foreach ($c in $orden) {
    try {
      $p = Esperar ($c.Sesion.TryGetMediaPropertiesAsync()) ([Windows.Media.Control.GlobalSystemMediaTransportControlsSessionMediaProperties])
    } catch { continue }
    $datos = @{ Sesion = $c.Sesion; Estado = $c.Estado; Props = $p }
    if ($p -and ($p.Title -or $p.Artist)) { $elegida = $datos; break }
    if (-not $reserva -and ($c.Estado -eq 4 -or $c.Estado -eq 5)) { $reserva = $datos }
  }
  if (-not $elegida) { $elegida = $reserva }
  if (-not $elegida) { '{"hay":false}'; exit 0 }
  $s = $elegida.Sesion; $p = $elegida.Props
  $pos = $null; $dur = $null
  try {
    $tl = $s.GetTimelineProperties()
    if ($tl) {
      $inicio = $tl.StartTime.TotalSeconds
      $fin = $tl.EndTime.TotalSeconds
      if ($fin -gt $inicio) { $dur = $fin - $inicio }
      $pos = $tl.Position.TotalSeconds - $inicio
      if ($elegida.Estado -eq 4) {
        try {
          $edad = ([DateTime]::UtcNow - $tl.LastUpdatedTime.UtcDateTime).TotalSeconds
          if ($edad -gt 0 -and $edad -lt 86400) { $pos += $edad }
        } catch {}
      }
      if ($pos -lt 0) { $pos = 0 }
      if ($dur -and $pos -gt $dur) { $pos = $dur }
      if (-not $dur -and $pos -eq 0) { $pos = $null }
    }
  } catch {}
  $caratula = $null
  try {
    if ($p -and $p.Thumbnail) {
      $flujo = Esperar ($p.Thumbnail.OpenReadAsync()) ([Windows.Storage.Streams.IRandomAccessStreamWithContentType])
      if ($flujo -and $flujo.Size -gt 0 -and $flujo.Size -lt 4000000) {
        $lector = [Windows.Storage.Streams.DataReader]::new($flujo)
        $null = Esperar ($lector.LoadAsync([uint32]$flujo.Size)) ([uint32])
        $bytes = New-Object byte[] $flujo.Size
        $lector.ReadBytes($bytes)
        try {
          Add-Type -AssemblyName System.Drawing
          $ms = New-Object System.IO.MemoryStream(, $bytes)
          $img = [System.Drawing.Image]::FromStream($ms)
          $lado = 360
          $esc = [Math]::Min(1.0, $lado / [Math]::Max($img.Width, $img.Height))
          $ancho = [Math]::Max(1, [int]($img.Width * $esc))
          $alto = [Math]::Max(1, [int]($img.Height * $esc))
          $mini = New-Object System.Drawing.Bitmap($ancho, $alto)
          $g = [System.Drawing.Graphics]::FromImage($mini)
          $g.DrawImage($img, 0, 0, $ancho, $alto)
          $salidaMs = New-Object System.IO.MemoryStream
          $mini.Save($salidaMs, [System.Drawing.Imaging.ImageFormat]::Jpeg)
          $bytes = $salidaMs.ToArray()
          $g.Dispose(); $mini.Dispose(); $img.Dispose(); $ms.Dispose(); $salidaMs.Dispose()
        } catch {}
        if ($bytes.Length -lt 450000) {
          $caratula = 'data:image/jpeg;base64,' + [Convert]::ToBase64String($bytes)
        }
      }
    }
  } catch {}
  $salida = [ordered]@{
    hay = $true
    titulo = $(if ($p) { $p.Title } else { $null })
    artista = $(if ($p) { $p.Artist } else { $null })
    album = $(if ($p) { $p.AlbumTitle } else { $null })
    aplicacion = $s.SourceAppUserModelId
    estado = $elegida.Estado
    posicion_s = $pos
    duracion_s = $dur
    caratula = $caratula
  }
  $salida | ConvertTo-Json -Compress
} catch {
  [Console]::Error.WriteLine($_.Exception.Message)
  '{"hay":false}'
}
"""


def _leer_smtc_powershell():
    """El texto que devuelve el puente, o None si no contestó. El
    motivo de un fallo queda en servidor.log una sola vez por
    motivo (como los fallos de audio), sin repetirlo cada 2 s."""
    try:
        codificado = base64.b64encode(
            _GUION_SMTC.encode("utf-16-le")).decode("ascii")
        r = subprocess.run(
            [_ruta_powershell(), "-NoProfile", "-EncodedCommand",
             codificado],
            capture_output=True, timeout=6, creationflags=SIN_VENTANA)
        texto = (r.stdout or b"").decode("utf-8", "replace").strip()
        if texto:
            if _fallo_repro["msg"]:
                _fallo_repro["msg"] = ""
            return texto
        motivo = _limpia_error_powershell(
            (r.stderr or b"").decode("utf-8", "replace"))
    except subprocess.TimeoutExpired:
        motivo = "PowerShell no contestó a tiempo leyendo la reproducción"
    except Exception as e:
        motivo = str(e)
    if motivo and motivo != _fallo_repro["msg"]:
        _fallo_repro["msg"] = motivo
        registra_servidor("Reproducción (SMTC): " + motivo)
    return None


# Títulos de ventana de AIMP que no son una canción: la ventana
# principal parada («AIMP») y las ventanas auxiliares.
_TITULOS_AIMP_SIN_CANCION = {
    "aimp", "aimp2", "aimp3", "aimp4", "aimp5", "playlist",
    "lista de reproducción", "ecualizador", "equalizer",
    "aimp playlist", "biblioteca", "music library",
}


def _parsear_titulo_aimp(titulo):
    """El título de la ventana de AIMP -> forma del endpoint, o el
    vacío si no trae canción. Formato típico «Artista - Canción»,
    a veces con sufijo («- AIMP»), número de pista delante
    («03. Artista - Canción») o el nombre del archivo. Sin un
    « - » claro NO se inventa artista: todo es el título. Ni
    progreso ni álbum ni estado: el título no los dice (salvo un
    «(Paused)»/«(Pausado)» final, que sí se respeta)."""
    t = _texto_repro(titulo)
    if not t:
        return _repro_vacio()
    estado = None
    m = _re.search(r"\s*[\(\[](paused|pausado|pause|pausa)[\)\]]\s*$",
                   t, _re.I)
    if m:
        estado = "pausado"
        t = t[:m.start()].strip()
    # Sufijo de la aplicación: «- AIMP», «| AIMP», «[AIMP]»…
    t = _re.sub(r"\s*[-–—|]\s*AIMP\d*\s*$", "", t, flags=_re.I).strip()
    t = _re.sub(r"\s*\[AIMP[^\]]*\]\s*$", "", t, flags=_re.I).strip()
    if not t or t.lower() in _TITULOS_AIMP_SIN_CANCION:
        return _repro_vacio()
    # Número de pista delante: «03. …», «[03] …», «03 - Artista - …»
    # o «03 - Canción». Un número de 1 a 3 cifras delante de un guion
    # es la pista, no el artista (un artista numérico de 4 cifras,
    # como «1975», no se toca).
    t = _re.sub(r"^\[\d{1,3}\]\s*", "", t)
    t = _re.sub(r"^\d{1,3}\s*[.)]\s+", "", t)
    m = _re.match(r"^\d{1,3}\s*[-–—]\s+(.+)$", t)
    if m:
        t = m.group(1).strip()
    if not _re.search(r"[0-9A-Za-zÀ-ÿ]", t):
        return _repro_vacio()
    if not t or t.lower() in _TITULOS_AIMP_SIN_CANCION:
        return _repro_vacio()
    # Nombre de archivo suelto («C:\...\canción.mp3»): título sin
    # ruta ni extensión, sin artista inventado.
    if _re.search(r"\.(mp3|flac|ogg|opus|m4a|aac|wav|wma|ape|alac)$",
                  t, _re.I) and " - " not in t:
        t = t.replace("\\", "/").rsplit("/", 1)[-1]
        t = _re.sub(r"\.[^.]+$", "", t).strip()
        if not t:
            return _repro_vacio()
        return _normalizar_repro(
            {"titulo": t, "aplicacion": "AIMP", "estado": estado},
            "aimp")
    partes = _re.split(r"\s+[-–—]\s+", t, maxsplit=1)
    if len(partes) == 2 and partes[0].strip() and partes[1].strip():
        artista, cancion = partes[0].strip(), partes[1].strip()
        cancion = _re.sub(
            r"\.(mp3|flac|ogg|opus|m4a|aac|wav|wma|ape|alac)$", "",
            cancion, flags=_re.I).strip()
        if not cancion:
            return _repro_vacio()
        return _normalizar_repro(
            {"titulo": cancion, "artista": artista,
             "aplicacion": "AIMP", "estado": estado}, "aimp")
    return _normalizar_repro(
        {"titulo": t, "aplicacion": "AIMP", "estado": estado}, "aimp")


def _ventanas_aimp():
    """[(título, clase, visible)] de las ventanas de AIMP.exe (por
    el ejecutable del proceso, como programa_en_primer_plano; si el
    proceso no se puede leer, vale una clase que lleve «aimp»).
    2.0: también las OCULTAS — minimizado a la bandeja del sistema,
    AIMP esconde su ventana principal pero el título con la canción
    sigue ahí (confirmado en su PC: en primer plano salía, en la
    bandeja no). Si AIMP está cerrado no hay ventana y no sale
    nada: «Nada sonando» sigue siendo honesto. Solo Windows; ante
    cualquier problema, lista vacía."""
    if not ES_WINDOWS:
        return []
    encontradas = []
    try:
        user32 = _user32()
        kernel32 = _kernel32()

        def _exe_de(hwnd):
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if not pid.value:
                return ""
            handle = kernel32.OpenProcess(0x1000, False, pid.value)
            if not handle:
                return ""
            try:
                buf = ctypes.create_unicode_buffer(1024)
                tam = wintypes.DWORD(1024)
                if kernel32.QueryFullProcessImageNameW(
                        handle, 0, buf, ctypes.byref(tam)):
                    return os.path.basename(buf.value).lower()
                return ""
            finally:
                kernel32.CloseHandle(handle)

        def _cb(hwnd, _lparam):
            try:
                visible = bool(user32.IsWindowVisible(hwnd))
                largo = user32.GetWindowTextLengthW(hwnd)
                if largo <= 0:
                    return True
                buf = ctypes.create_unicode_buffer(largo + 1)
                user32.GetWindowTextW(hwnd, buf, largo + 1)
                titulo = buf.value.strip()
                if not titulo:
                    return True
                cbuf = ctypes.create_unicode_buffer(256)
                user32.GetClassNameW(hwnd, cbuf, 256)
                clase = cbuf.value or ""
                if _exe_de(hwnd) == "aimp.exe" or "aimp" in clase.lower():
                    encontradas.append((titulo, clase, visible))
            except Exception:
                pass
            return True

        user32.EnumWindows(_WNDENUMPROC(_cb), 0)
    except Exception:
        return []
    return encontradas


def _titulo_aimp(ventanas=None):
    """La mejor ventana de AIMP como reproducción: la que trae
    artista y canción gana a un título suelto, y la ventana
    principal (clase con «mainform»/«aimp2») a una auxiliar."""
    mejor, mejor_puntos = _repro_vacio(), -1
    for ventana in (ventanas if ventanas is not None
                    else _ventanas_aimp()):
        titulo, clase = ventana[0], ventana[1]
        visible = ventana[2] if len(ventana) > 2 else True
        datos = _parsear_titulo_aimp(titulo)
        if not datos["hay"]:
            continue
        puntos = 0
        if visible:
            puntos += 3   # la visible manda sobre una oculta vieja
        if datos["artista"]:
            puntos += 4
        clase_baja = (clase or "").lower()
        if "mainform" in clase_baja or "aimp2" in clase_baja:
            puntos += 2
        if _re.search(r"AIMP\d*\s*$", titulo or "", _re.I):
            puntos += 1
        puntos += min(len(titulo or ""), 80) / 100.0
        if puntos > mejor_puntos:
            mejor, mejor_puntos = datos, puntos
    return mejor


def leer_reproduciendo():
    """El cuerpo de GET /api/reproduciendo (caché de 2 s, como
    /api/stats). SMTC manda; AIMP solo si SMTC no trae datos; si
    no hay nada, «hay» False con todo null. Fuera de Windows, nada
    (en la VM se inyecta con IMANDRO_REPRO_SIM, un JSON con la
    forma del endpoint, como IMANDRO_FG_SIM para el programa en
    primer plano: solo lo puede poner quien arranca el servidor)."""
    sim = os.environ.get("IMANDRO_REPRO_SIM")
    if sim is not None:
        try:
            datos = json.loads(sim)
        except Exception:
            return _repro_vacio()
        if isinstance(datos, dict) and datos.get("hay"):
            return _normalizar_repro(
                datos, datos.get("fuente") or "smtc")
        return _repro_vacio()
    with _repro_candado:
        ahora = time.time()
        if (_repro_cache["v"] is not None
                and ahora - _repro_cache["t"] < 2.0):
            return _repro_cache["v"]
        v = _repro_vacio()
        if ES_WINDOWS:
            texto = _leer_smtc_powershell()
            if texto is not None:
                v = _parsear_smtc(texto)
            if not v["hay"]:
                v = _titulo_aimp()
        _repro_cache.update({"t": time.time(), "v": v})
        return v


def ejecutar_raton(btn, mods=""):
    """Clics y rueda del ratón donde esté el puntero (nuevo en la v1.6).
    «mods» puede traer teclas especiales («Ctrl+Alt») que se mantienen
    pulsadas durante el clic: Alt+clic del tampón de clonar, Ctrl+clic, etc."""
    u = ctypes.windll.user32
    ABAJO = {"left": 0x0002, "right": 0x0008, "middle": 0x0020}
    ARRIBA = {"left": 0x0004, "right": 0x0010, "middle": 0x0040}
    VK_MODS = {"CTRL": 0x11, "CONTROL": 0x11, "ALT": 0x12, "SHIFT": 0x10,
               "MAYÚS": 0x10, "MAYUS": 0x10,
               "WIN": 0x5B, "CMD": 0x5B}
    def clic(b):
        u.mouse_event(ABAJO[b], 0, 0, 0, 0); time.sleep(0.05); u.mouse_event(ARRIBA[b], 0, 0, 0, 0)
    bajados = []
    try:
        for m in (mods or "").split("+"):
            vk = VK_MODS.get(m.strip().upper())
            if vk:
                pulsa(vk, True); bajados.append(vk)
        if bajados:
            time.sleep(0.03)
        if btn in ABAJO:
            clic(btn); return True, ""
        if btn == "dblclick":
            clic("left"); time.sleep(0.08); clic("left"); return True, ""
        if btn in ("wheelup", "wheeldown"):
            dato = 120 if btn == "wheelup" else -120
            u.mouse_event(0x0800, 0, 0, ctypes.c_ulong(dato & 0xFFFFFFFF), 0); return True, ""
        return False, "botón del ratón no válido"
    finally:
        for vk in reversed(bajados):
            pulsa(vk, False)

# ------------------------------------- selector de archivos (ctypes)
# 1.9.2 (punto 17 de la revisión): el selector de archivos deja de
# lanzarse con PowerShell -EncodedCommand (la vía de la 1.6.1) y pasa
# a ser el diálogo propio de Windows llamado por ctypes desde este
# mismo proceso: GetOpenFileNameW para programas y SHBrowseForFolderW
# para carpetas, con las estructuras declaradas enteras. El Python
# embebido del instalador sí trae ctypes y comdlg32/shell32 son DLL
# del sistema, así que la vía es viable sin tkinter (que era el
# muerto de la v1.6) y sin procesos extra. Los bancos sustituyen los
# cargadores de DLL por falsos y ejercitan la construcción real de
# las llamadas.

# Las estructuras van con tipos de tamaño fijo (no con wintypes, que
# en el ctypes de Linux cuenta DWORD como 8 bytes): así la
# disposición es la de Win64 en cualquier plataforma — OPENFILENAMEW
# 152 bytes y BROWSEINFOW 64 — y el banco lo puede asertar aquí igual
# que en Windows.
class _OPENFILENAMEW(ctypes.Structure):
    _fields_ = [("lStructSize", ctypes.c_uint32),
                ("hwndOwner", ctypes.c_void_p),
                ("hInstance", ctypes.c_void_p),
                ("lpstrFilter", ctypes.c_wchar_p),
                ("lpstrCustomFilter", ctypes.c_wchar_p),
                ("nMaxCustFilter", ctypes.c_uint32),
                ("nFilterIndex", ctypes.c_uint32),
                ("lpstrFile", ctypes.c_wchar_p),
                ("nMaxFile", ctypes.c_uint32),
                ("lpstrFileTitle", ctypes.c_wchar_p),
                ("nMaxFileTitle", ctypes.c_uint32),
                ("lpstrInitialDir", ctypes.c_wchar_p),
                ("lpstrTitle", ctypes.c_wchar_p),
                ("Flags", ctypes.c_uint32),
                ("nFileOffset", ctypes.c_uint16),
                ("nFileExtension", ctypes.c_uint16),
                ("lpstrDefExt", ctypes.c_wchar_p),
                ("lCustData", ctypes.c_ssize_t),
                ("lpfnHook", ctypes.c_void_p),
                ("lpTemplateName", ctypes.c_wchar_p),
                ("pvReserved", ctypes.c_void_p),
                ("dwReserved", ctypes.c_uint32),
                ("FlagsEx", ctypes.c_uint32)]

class _BROWSEINFOW(ctypes.Structure):
    _fields_ = [("hwndOwner", ctypes.c_void_p),
                ("pidlRoot", ctypes.c_void_p),
                ("pszDisplayName", ctypes.c_wchar_p),
                ("lpszTitle", ctypes.c_wchar_p),
                ("ulFlags", ctypes.c_uint32),
                ("lpfn", ctypes.c_void_p),
                ("lParam", ctypes.c_ssize_t),
                ("iImage", ctypes.c_int32)]

_comdlg32_c = None
def _comdlg32():
    global _comdlg32_c
    if _comdlg32_c is None:
        d = ctypes.WinDLL("comdlg32", use_last_error=True)
        d.GetOpenFileNameW.argtypes = [ctypes.POINTER(_OPENFILENAMEW)]
        d.GetOpenFileNameW.restype = ctypes.c_int
        _comdlg32_c = d
    return _comdlg32_c

_shell32_c = None
def _shell32():
    global _shell32_c
    if _shell32_c is None:
        d = ctypes.WinDLL("shell32", use_last_error=True)
        d.SHBrowseForFolderW.argtypes = [ctypes.POINTER(_BROWSEINFOW)]
        d.SHBrowseForFolderW.restype = ctypes.c_void_p
        d.SHGetPathFromIDListW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
        d.SHGetPathFromIDListW.restype = ctypes.c_int
        _shell32_c = d
    return _shell32_c

_ole32_c = None
def _ole32():
    global _ole32_c
    if _ole32_c is None:
        d = ctypes.WinDLL("ole32", use_last_error=True)
        d.CoInitialize.argtypes = [ctypes.c_void_p]
        d.CoInitialize.restype = ctypes.c_int32
        d.CoTaskMemFree.argtypes = [ctypes.c_void_p]
        d.CoTaskMemFree.restype = None
        _ole32_c = d
    return _ole32_c

def _dialogo_programa_ctypes():
    """GetOpenFileNameW con el filtro de programas de siempre.
    Devuelve la ruta escogida o «» si se canceló."""
    buf = ctypes.create_unicode_buffer(32768)
    ofn = _OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(_OPENFILENAMEW)
    ofn.lpstrFilter = "Programas (*.exe)\0*.exe\0Todos los archivos (*.*)\0*.*\0\0"
    # El campo es un puntero a texto: va un c_wchar_p con la
    # dirección del búfer (asignar el array a pelo lanza TypeError
    # en ctypes, y el entero suelto se lee como texto al volver).
    ofn.lpstrFile = ctypes.c_wchar_p(ctypes.addressof(buf))
    ofn.nMaxFile = 32768
    ofn.lpstrTitle = "Escoge el programa"
    # OFN_EXPLORER | OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_NOCHANGEDIR
    ofn.Flags = 0x00080000 | 0x00001000 | 0x00000800 | 0x00000008
    if _comdlg32().GetOpenFileNameW(ctypes.byref(ofn)):
        return buf.value
    return ""

def _dialogo_carpeta_ctypes():
    """SHBrowseForFolderW con el estilo nuevo de diálogo. Devuelve la
    carpeta escogida o «» si se canceló."""
    try:
        _ole32().CoInitialize(None)
    except Exception:
        pass
    nombre = ctypes.create_unicode_buffer(32768)
    bi = _BROWSEINFOW()
    bi.pszDisplayName = ctypes.c_wchar_p(ctypes.addressof(nombre))
    bi.lpszTitle = "Escoge la carpeta"
    # BIF_RETURNONLYFSDIRS | BIF_NEWDIALOGSTYLE
    bi.ulFlags = 0x0001 | 0x0040
    pidl = _shell32().SHBrowseForFolderW(ctypes.byref(bi))
    if not pidl:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(32768)
        if _shell32().SHGetPathFromIDListW(pidl, buf):
            return buf.value
        return ""
    finally:
        try:
            _ole32().CoTaskMemFree(pidl)
        except Exception:
            pass

def buscar_ruta(modo):
    """Abre el selector de archivos de Windows en esta PC (para los botones
    «Buscar…» del editor) y devuelve la ruta escogida.

    Historia: la v1.6 lo hacía con tkinter (el Python embebido no lo
    trae y el selector moría antes de abrirse); la v1.6.1 pasó al
    diálogo de Windows lanzado con PowerShell; la 1.9.2 (punto 17)
    llama al mismo diálogo por ctypes, sin procesos extra."""
    if not ES_WINDOWS:
        return False, "", "el selector de archivos solo funciona en la PC de Windows"
    # 1.7.4: UN SOLO diálogo por clic. Antes el modo «ruta» abría un
    # selector de archivos y, solo si se cancelaba, el de carpetas:
    # para escoger una carpeta había que cancelar el primero, y Liesky
    # lo reportó como «un explorador que no funciona y al cancelar
    # sale otro». El editor ahora manda «programa» o «carpeta» según
    # el botón que se toque; cualquier otro modo es un error.
    if modo not in ("programa", "carpeta"):
        return False, "", "modo de selector no válido: «%s»" % modo
    try:
        ruta = (_dialogo_programa_ctypes() if modo == "programa"
                else _dialogo_carpeta_ctypes())
    except Exception as e:
        return False, "", str(e)
    if ruta:
        return True, ruta, ""
    return False, "", "no escogiste nada"

def _escapa_jsx(texto):
    """Escapa un texto para meterlo entre comillas dobles en un script JSX:
    un nombre de acción con comillas o barras ya no puede romper el script."""
    return (texto or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").replace("\r", " ")

def ejecutar_accion_ps(nombre, conjunto):
    if not nombre: return False, "la acción no tiene nombre"
    if not conjunto:
        return False, "a esta acción le falta el conjunto: escríbelo en el editor de la PC"
    return ejecutar_jsx('app.doAction("%s", "%s");' % (_escapa_jsx(nombre), _escapa_jsx(conjunto)))

def abrir_destino(destino):
    if not destino: return False, "este botón no tiene programa ni carpeta todavía"
    try:
        if destino.startswith("appid:"):
            # Aplicación de Microsoft Store (1.7.4): no tiene una ruta
            # que abrir; Windows la lanza por su identificador con
            # explorer.exe shell:AppsFolder\<AppID>.
            appid = destino[len("appid:"):].strip()
            if not appid: return False, "a este botón le falta el identificador de la aplicación"
            if not ES_WINDOWS: return False, "las aplicaciones de la Store solo se abren en Windows"
            subprocess.Popen(["explorer.exe", "shell:AppsFolder\\" + appid],
                             creationflags=SIN_VENTANA)
            return True, ""
        if destino == "fotos":
            destino = os.path.join(os.path.expanduser("~"), "Pictures")
        if destino == "photoshop":
            destino = ruta_photoshop()
            if not destino: return False, "no encontré Photoshop en la ruta habitual"
        elif destino == "lightroom":
            destino = ruta_lightroom()
            if not destino: return False, "no encontré Lightroom Classic en la ruta habitual"
        if ES_WINDOWS:
            os.startfile(destino)  # noqa: S606 - destino elegido por el propio usuario
        else:
            subprocess.Popen(["xdg-open", destino], creationflags=SIN_VENTANA)
        return True, ""
    except Exception as e:
        return False, str(e)

# ------------------------------------------------- aplicaciones instaladas
# «Elegir aplicación…» (1.7.4): el editor enseña la lista de aplicaciones
# de ESTA PC y el botón guarda la ruta del .exe (programas de siempre) o
# «appid:<AppID>» (aplicaciones de Microsoft Store, que abrir_destino
# lanza con explorer.exe shell:AppsFolder\<AppID>). La lista se lee una
# vez y se guarda en caché unos minutos: juntar Get-StartApps, el
# registro de programas instalados y los accesos del menú Inicio lleva
# unos segundos en una PC normal.
_cache_apps = {"t": 0.0, "lista": None}

def _apps_fuentes():
    """Los datos crudos de Windows, en un solo viaje de PowerShell:
    {start: [{Name, AppID}], uninst: [{DisplayName, DisplayIcon,
    InstallLocation}], lnks: [{Nombre, Destino}]} con los .lnk del menú
    Inicio ya resueltos a su destino. En pruebas se puede inyectar la
    misma forma con la variable IMANDRO_APPS_SIM (ruta a un JSON)."""
    sim = os.environ.get("IMANDRO_APPS_SIM")
    if sim:
        with open(sim, encoding="utf-8") as f:
            return json.load(f)
    if not ES_WINDOWS:
        return {"start": [], "uninst": [], "lnks": []}
    script = (
        "$ErrorActionPreference = 'SilentlyContinue'\n"
        "$start = @(Get-StartApps | ForEach-Object { [PSCustomObject]@{ Name = $_.Name; AppID = $_.AppID } })\n"
        "$uninst = @()\n"
        "foreach ($k in @('HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*',"
        "'HKLM:\\SOFTWARE\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*',"
        "'HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*')) {\n"
        "  $uninst += @(Get-ItemProperty $k | Where-Object { $_.DisplayName } | "
        "ForEach-Object { [PSCustomObject]@{ DisplayName = $_.DisplayName; DisplayIcon = $_.DisplayIcon; InstallLocation = $_.InstallLocation } })\n"
        "}\n"
        "$lnks = @()\n"
        "$sh = New-Object -ComObject WScript.Shell\n"
        "foreach ($dir in @(\"$env:ProgramData\\Microsoft\\Windows\\Start Menu\\Programs\", \"$env:APPDATA\\Microsoft\\Windows\\Start Menu\\Programs\")) {\n"
        "  foreach ($f in @(Get-ChildItem -Path $dir -Recurse -Filter *.lnk)) {\n"
        "    try { $t = $sh.CreateShortcut($f.FullName).TargetPath; if ($t) { $lnks += [PSCustomObject]@{ Nombre = $f.BaseName; Destino = $t } } } catch {}\n"
        "  }\n"
        "}\n"
        "[Console]::Out.Write(([PSCustomObject]@{ start = $start; uninst = $uninst; lnks = $lnks } | ConvertTo-Json -Depth 4 -Compress))\n"
    )
    codificado = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    r = subprocess.run([_ruta_powershell(), "-NoProfile", "-STA", "-WindowStyle", "Hidden",
                        "-EncodedCommand", codificado],
                       capture_output=True, text=True, timeout=120,
                       creationflags=SIN_VENTANA)
    salida = (r.stdout or "").strip()
    if not salida:
        raise ValueError("PowerShell no devolvió la lista de aplicaciones")
    return json.loads(salida)

def _fusiona_apps(fuentes):
    """Junta las tres fuentes en una lista limpia: una entrada por
    nombre (si un programa se puede abrir por su .exe, esa forma gana a
    la de la tienda), ordenada por nombre."""
    por_nombre = {}
    def mete(nombre, tipo, ruta="", appid=""):
        nombre = (nombre or "").strip()
        if not nombre:
            return
        clave = nombre.casefold()
        nuevo = {"nombre": nombre, "tipo": tipo, "ruta": ruta, "appid": appid,
                 "exe": ruta.replace("\\", "/").rsplit("/", 1)[-1] if ruta else ""}
        viejo = por_nombre.get(clave)
        if viejo is None or (viejo["tipo"] != "exe" and tipo == "exe"):
            por_nombre[clave] = nuevo
    # 1) Accesos del menú Inicio ya resueltos: la ruta .exe más fiable.
    for l in fuentes.get("lnks", []):
        destino = (l.get("Destino") or "").strip()
        if destino.lower().endswith(".exe"):
            mete(l.get("Nombre"), "exe", ruta=destino)
    # 2) Registro de programas instalados: su icono suele apuntar al .exe.
    for u in fuentes.get("uninst", []):
        icono = (u.get("DisplayIcon") or "").strip()
        if "," in icono:
            icono = icono.rsplit(",", 1)[0].strip()
        icono = icono.strip('"')
        if icono.lower().endswith(".exe"):
            mete(u.get("DisplayName"), "exe", ruta=icono)
    # 3) Get-StartApps: lo que falte; las de la Store entran por su AppID.
    for s in fuentes.get("start", []):
        appid = (s.get("AppID") or "").strip()
        if appid.lower().endswith(".exe"):
            mete(s.get("Name"), "exe", ruta=appid)
        elif appid:
            mete(s.get("Name"), "store", appid=appid)
    return sorted(por_nombre.values(), key=lambda a: a["nombre"].casefold())

def lista_aplicaciones(forzar=False):
    """(lista, mensaje_de_error). Con caché de 3 minutos."""
    ahora = time.time()
    if not forzar and _cache_apps["lista"] is not None and ahora - _cache_apps["t"] < 180:
        return _cache_apps["lista"], ""
    try:
        lista = _fusiona_apps(_apps_fuentes())
    except Exception as e:
        if _cache_apps["lista"] is not None:
            return _cache_apps["lista"], ""
        return [], "no se pudo leer la lista de aplicaciones: %s" % e
    _cache_apps.update({"t": ahora, "lista": lista})
    return lista, ""

# ------------------------------------------- expulsar USB (etapa 3)
# SetupDi + cfgmgr32 por ctypes, sin procesos extra. El camino:
# unidad extraíble (GetLogicalDrives + GetDriveTypeW) → GUID del
# volumen (GetVolumeNameForVolumeMountPointW) → devinst del
# volumen (SetupDi con GUID_DEVINTERFACE_VOLUME, casando por el
# GUID que lleva la ruta de la interfaz) → subir con CM_Get_Parent
# hasta el dispositivo USB → CM_Request_Device_EjectW.
# SP_DEVICE_INTERFACE_DETAIL_DATA: cbSize es 8 en 64 bits y 6 en
# 32 bits, y la ruta empieza 4 bytes después de cbSize (la
# confusión clásica de SetupDi, documentada por Simon Mourier y
# en OSHI). Nunca se expulsa un disco que no sea USB extraíble:
# solo se expulsa el primer antepasado USBSTOR\ o USB\ del volumen.
class _SP_DEVINFO_DATA(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint32),
                ("ClassGuid", ctypes.c_ubyte * 16),
                ("DevInst", ctypes.c_uint32),
                ("Reserved", ctypes.c_void_p)]

class _SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint32),
                ("InterfaceClassGuid", ctypes.c_ubyte * 16),
                ("Flags", ctypes.c_uint32),
                ("Reserved", ctypes.c_void_p)]

_setupapi_c = None
def _setupapi():
    global _setupapi_c
    if _setupapi_c is None:
        s = ctypes.WinDLL("setupapi", use_last_error=True)
        s.SetupDiGetClassDevsW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR,
                                           ctypes.c_void_p, wintypes.DWORD]
        s.SetupDiGetClassDevsW.restype = ctypes.c_void_p
        s.SetupDiEnumDeviceInterfaces.argtypes = [ctypes.c_void_p, ctypes.c_void_p,
                                                  ctypes.c_void_p, wintypes.DWORD,
                                                  ctypes.POINTER(_SP_DEVICE_INTERFACE_DATA)]
        s.SetupDiEnumDeviceInterfaces.restype = wintypes.BOOL
        s.SetupDiGetDeviceInterfaceDetailW.argtypes = [ctypes.c_void_p,
                                                       ctypes.POINTER(_SP_DEVICE_INTERFACE_DATA),
                                                       ctypes.c_void_p, wintypes.DWORD,
                                                       ctypes.POINTER(wintypes.DWORD),
                                                       ctypes.POINTER(_SP_DEVINFO_DATA)]
        s.SetupDiGetDeviceInterfaceDetailW.restype = wintypes.BOOL
        s.SetupDiDestroyDeviceInfoList.argtypes = [ctypes.c_void_p]
        s.SetupDiDestroyDeviceInfoList.restype = wintypes.BOOL
        _setupapi_c = s
    return _setupapi_c

_cfgmgr32_c = None
def _cfgmgr32():
    global _cfgmgr32_c
    if _cfgmgr32_c is None:
        c = ctypes.WinDLL("cfgmgr32", use_last_error=True)
        c.CM_Get_Device_IDW.argtypes = [wintypes.DWORD, wintypes.LPWSTR,
                                        wintypes.ULONG, wintypes.ULONG]
        c.CM_Get_Device_IDW.restype = wintypes.ULONG
        c.CM_Get_Parent.argtypes = [ctypes.POINTER(wintypes.DWORD), wintypes.DWORD,
                                    wintypes.ULONG]
        c.CM_Get_Parent.restype = wintypes.ULONG
        c.CM_Request_Device_EjectW.argtypes = [wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
                                               wintypes.LPWSTR, wintypes.ULONG, wintypes.ULONG]
        c.CM_Request_Device_EjectW.restype = wintypes.ULONG
        _cfgmgr32_c = c
    return _cfgmgr32_c

# PNP_VETO_TYPE (cfgmgr32.h): el motivo por el que Windows veta una expulsión.
_VETOS_USB = {0: "motivo desconocido",
              1: "un dispositivo heredado lo impide",
              2: "una aplicación tiene archivos abiertos",
              3: "una aplicación de Windows lo está usando",
              4: "un servicio de Windows lo está usando",
              5: "hay archivos abiertos en el USB",
              6: "el propio dispositivo lo impide",
              7: "el controlador lo impide",
              8: "la petición no es válida",
              9: "hay poca energía",
              10: "el dispositivo no se puede desactivar",
              11: "un controlador heredado lo impide",
              12: "faltan permisos para expulsarlo"}

def _id_dispositivo_nodo(devinst):
    """El id de dispositivo («USBSTOR\\DISK&...») de un devinst, o None."""
    try:
        cfg = _cfgmgr32()
        buf = ctypes.create_unicode_buffer(256)
        if cfg.CM_Get_Device_IDW(devinst, buf, 256, 0) != 0:
            return None
        return buf.value
    except Exception:
        return None

def _padre_nodo(devinst):
    """El devinst padre, o None."""
    try:
        cfg = _cfgmgr32()
        padre = wintypes.DWORD()
        if cfg.CM_Get_Parent(ctypes.byref(padre), devinst, 0) != 0:
            return None
        return padre.value
    except Exception:
        return None

def _devinst_de_volumen(guid_volumen):
    """El devinst del volumen con ese GUID (de
    GetVolumeNameForVolumeMountPointW), o None. Se enumeran las
    interfaces de volumen y se casa por el GUID que lleva la ruta
    de la interfaz (\\\\?\\STORAGE#Volume#{GUID}#...)."""
    try:
        setup = _setupapi()
        guid_iface = _guid("53F5630D-B6BF-11D0-94F2-00A0C91EFB8B")  # GUID_DEVINTERFACE_VOLUME
        h = setup.SetupDiGetClassDevsW(ctypes.byref(guid_iface), None, None, 0x12)
        if not h or h == ctypes.c_void_p(-1).value:
            return None
        try:
            buscado = guid_volumen.strip("{}").lower()
            i = 0
            while True:
                datos = _SP_DEVICE_INTERFACE_DATA()
                datos.cbSize = ctypes.sizeof(_SP_DEVICE_INTERFACE_DATA)
                if not setup.SetupDiEnumDeviceInterfaces(h, None, ctypes.byref(guid_iface),
                                                         i, ctypes.byref(datos)):
                    break
                i += 1
                tam = wintypes.DWORD()
                info = _SP_DEVINFO_DATA()
                info.cbSize = ctypes.sizeof(_SP_DEVINFO_DATA)
                setup.SetupDiGetDeviceInterfaceDetailW(h, ctypes.byref(datos), None, 0,
                                                       ctypes.byref(tam), ctypes.byref(info))
                if not tam.value:
                    continue
                buf = ctypes.create_string_buffer(tam.value)
                ctypes.cast(buf, ctypes.POINTER(ctypes.c_uint32)).contents.value = \
                    8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6
                info2 = _SP_DEVINFO_DATA()
                info2.cbSize = ctypes.sizeof(_SP_DEVINFO_DATA)
                if not setup.SetupDiGetDeviceInterfaceDetailW(h, ctypes.byref(datos), buf,
                                                              tam.value, None,
                                                              ctypes.byref(info2)):
                    continue
                ruta = ctypes.wstring_at(ctypes.addressof(buf) + 4)
                if buscado and buscado in ruta.lower():
                    return info2.DevInst
        finally:
            setup.SetupDiDestroyDeviceInfoList(h)
    except Exception:
        pass
    return None

def _unidades_candidatas():
    """[(letra, tipo)] de las unidades presentes: primero las
    extraíbles (DRIVE_REMOVABLE) y luego las fijas (DRIVE_FIXED).
    Las fijas importan porque algunas memorias USB se ven como
    disco fijo; la cadena de padres decide si es USB o no."""
    if not ES_WINDOWS:
        return []
    try:
        kernel32 = _kernel32()
        unidades = kernel32.GetLogicalDrives()
        extraibles, fijas = [], []
        for i in range(26):
            if unidades & (1 << i):
                letra = chr(ord("A") + i)
                try:
                    tipo = kernel32.GetDriveTypeW(letra + ":\\")
                except Exception:
                    continue
                if tipo == 2:  # DRIVE_REMOVABLE
                    extraibles.append(letra)
                elif tipo == 3:  # DRIVE_FIXED
                    fijas.append(letra)
        return [(l, 2) for l in extraibles] + [(l, 3) for l in fijas]
    except Exception:
        return []

def _bus_tipo(letra):
    """El tipo de bus (STORAGE_BUS_TYPE) del disco de esa letra, o None
    si no se puede saber. Vía principal (1.9.9): IOCTL_STORAGE_QUERY_PROPERTY
    (0x2D1400, StorageDeviceProperty) sobre el volumen (\\\\.\\X:), que no
    depende del árbol de dispositivos: la cadena de padres de la v6 no
    veía la memoria de Liesky aunque estaba puesta. BusTypeUsb = 7. Sin
    medio (lector de tarjetas vacío) la apertura o la consulta fallan y
    se devuelve None sin hacer ruido. Solo se llama con ES_WINDOWS."""
    if not ES_WINDOWS:
        return None
    try:
        kernel32 = _kernel32()
        h = kernel32.CreateFileW("\\\\.\\%s:" % letra, 0,
                                 0x00000001 | 0x00000002, None, 3, 0, None)
        if not h or h == ctypes.c_void_p(-1).value:
            return None
        try:
            # STORAGE_PROPERTY_QUERY: PropertyId=0 (StorageDeviceProperty),
            # QueryType=0 (PropertyStandardQuery).
            entrada = (ctypes.c_uint32 * 2)(0, 0)
            salida = ctypes.create_string_buffer(1024)
            devueltos = wintypes.DWORD()
            ok = kernel32.DeviceIoControl(h, 0x2D1400, entrada, ctypes.sizeof(entrada),
                                          salida, 1024, ctypes.byref(devueltos), None)
            if not ok or devueltos.value < 32:
                return None
            # STORAGE_DEVICE_DESCRIPTOR: BusType es un DWORD en el
            # desplazamiento 28 (tras Version, Size, 4 bytes y 4 offsets).
            return ctypes.cast(salida, ctypes.POINTER(ctypes.c_uint32))[7]
        finally:
            kernel32.CloseHandle(h)
    except Exception:
        return None

def _usb_de_letra(letra, tipo=2):
    """El devinst del dispositivo USB de esa letra, o None (sin
    medio, sin volumen o no es USB). Las letras sin medio
    (lector de tarjetas vacío) se saltan sin hacer ruido.
    1.9.9: la vía principal es el tipo de bus (_bus_tipo, BusTypeUsb = 7),
    que no depende del árbol de dispositivos; la cadena de padres de la
    v6 queda como respaldo cuando el bus no se puede leer. Si el bus dice
    USB pero la cadena no llega al antepasado USB (el fallo de su PC),
    se expulsa el disco (padre del volumen). Cada letra deja su
    diagnóstico en el registro del servidor, para saber por qué falló
    si vuelve a pasar."""
    try:
        kernel32 = _kernel32()
        bus = _bus_tipo(letra)
        if bus is not None and bus != 7:
            anota("USB %s (%s): bus %d, no es USB" % (letra, "extraíble" if tipo == 2 else "fija", bus))
            return None
        nombre = ctypes.create_unicode_buffer(256)
        if not kernel32.GetVolumeNameForVolumeMountPointW(letra + ":\\", nombre, 256):
            anota("USB %s: sin volumen (sin medio)" % letra)
            return None
        devinst = _devinst_de_volumen(nombre.value)
        if devinst is None:
            anota("USB %s: bus %s, no se encontró el volumen en SetupDi" % (letra, "USB" if bus == 7 else "desconocido"))
            return None
        # Sube hasta el dispositivo USB: el padre del volumen es
        # el disco, su padre el USBSTOR y, encima, el USB.
        visto = set()
        actual = devinst
        disco = None
        for _ in range(10):
            if actual in visto:
                break
            visto.add(actual)
            ident = _id_dispositivo_nodo(actual)
            if ident and ident.upper().startswith(("USBSTOR\\", "USB\\")):
                return actual
            padre = _padre_nodo(actual)
            if padre is None:
                break
            if disco is None:
                disco = padre  # el primer padre del volumen es el disco
            actual = padre
        # 1.9.9: el bus dice USB pero la cadena no llegó al antepasado
        # USB (el fallo de su PC): se expulsa el disco mismo.
        if bus == 7 and disco is not None:
            anota("USB %s: bus USB, la cadena no llegó al antepasado USB; se expulsa el disco" % letra)
            return disco
        anota("USB %s: bus %s, sin antepasado USB" % (letra, "USB" if bus == 7 else "desconocido"))
        return None
    except Exception:
        return None

def _expulsar_usb():
    """(ok, mensaje): expulsa de verdad la primera memoria USB
    (extraíble primero, luego fija que sea USB, por letra, la más
    baja primero) y dice qué letra fue. Si no hay ninguna memoria
    USB puesta (lector vacío o nada conectado), lo dice así, sin el
    mensaje confuso de antes; si Windows veta la expulsión, dice el
    motivo (y quién lo veta, si Windows lo dice). 1.9.9: si una letra
    es USB se sabe por su tipo de bus (IOCTL, BusTypeUsb = 7), no
    solo por la cadena de padres; lo que se encontró por letra queda
    en el registro del servidor."""
    if not ES_WINDOWS:
        return False, "expulsar USB solo funciona en Windows"
    try:
        for letra, _tipo in _unidades_candidatas():
            objetivo = _usb_de_letra(letra, _tipo)
            if objetivo is None:
                continue
            veto = wintypes.DWORD()
            nombre_veto = ctypes.create_unicode_buffer(256)
            rc = _cfgmgr32().CM_Request_Device_EjectW(objetivo, ctypes.byref(veto),
                                                      nombre_veto, 256, 0)
            if rc == 0:
                anota("USB %s: expulsado" % letra)
                return True, "USB %s: expulsado, ya se puede quitar" % letra
            motivo = _VETOS_USB.get(veto.value, "motivo desconocido")
            quien = nombre_veto.value or ""
            detalle = (" (%s)" % quien) if quien else ""
            anota("USB %s: no se pudo expulsar (%s)" % (letra, motivo))
            return False, ("Windows no dejó expulsar el USB %s: %s%s"
                           % (letra, motivo, detalle))
        return False, "No hay ninguna memoria USB puesta"
    except Exception:
        return False, "no se pudo expulsar el USB"

def _ejecutar_sistema(cmd):
    """Una orden del sistema en Windows (etapa 1, v200): lock,
    screenshot y explorer (de siempre) más suspend, shutdown,
    restart, monitoroff, emptyrecycle, taskmgr, ejectusb y
    donotdisturb (botones nuevos de Sistema). Solo se llama con
    ES_WINDOWS verdadero: fuera de Windows, ejecutar() y
    _ejecutar_multi() simulan sin llegar aquí, así que ni ctypes
    ni subprocess tocan nada en Linux. Devuelve (ok, mensaje) y
    anota cada orden en el registro. Solo librería estándar +
    ctypes/subprocess, con los patrones que ya usa el archivo
    (ctypes.windll, subprocess, enviar_atajo, os.startfile).
    OJO: estas órdenes actúan sobre la PC REAL (apagan, suspenden,
    reinician): no se prueban en Windows sin avisar a Liesky.
    - suspend: rundll32 powrprof SetSuspendState, con Popen para
      no dejar el hilo esperando a que la PC despierte.
    - shutdown / restart: shutdown.exe /s|/r /t 0.
    - monitoroff: SendMessage(HWND_BROADCAST, WM_SYSCOMMAND,
      SC_MONITORPOWER, 2) — apaga la pantalla, no el equipo.
    - emptyrecycle: SHEmptyRecycleBinW con 0x7 (sin confirmación,
      sin progreso, sin sonido): con 0, Windows abriría el diálogo
      de confirmación en la PC y el botón del teléfono parecería
      no hacer nada.
    - taskmgr: Popen de taskmgr.exe.
    - ejectusb: eyección de verdad (etapa 3, _expulsar_usb):
      enumera las unidades extraíbles, localiza su dispositivo
      USB (SetupDi + CM_Get_Parent) y lo expulsa con
      CM_Request_Device_EjectW. Expulsa la primera por letra e
      informa qué letra fue; si no hay ninguna, lo dice; si
      Windows veta la expulsión, dice el motivo. Nunca expulsa
      un disco que no sea USB extraíble.
    - donotdisturb: alterna No molestar de verdad (etapa 3,
      _alternar_no_molestar): lee el estado con
      SHQueryUserNotificationState (QUNS_QUIET_TIME = 6) y lo
      escribe con ntdll ZwUpdateWnfStateData sobre el estado WNF
      WNF_SHEL_QUIET_MOMENT_SHELL_MODE_CHANGED. Ese mecanismo
      NO está documentado por Microsoft: activa el modo que el
      usuario tenga configurado (solo prioridad o solo alarmas;
      si los dos están apagados puede no tener efecto) y puede
      cambiar en una actualización de Windows. Si la escritura
      falla, devuelve el error — ya no abre Configuración.
    Volumen, brillo y «Cambiar sonido» NO se tocan aquí: van por
    GET/POST /api/audio (etapa 3) y los botones del panel siguen
    con acción «none» hasta que el panel se escriba contra él."""
    if cmd == "lock":
        ctypes.windll.user32.LockWorkStation()
        anota("PC bloqueada")
        return True, ""
    if cmd == "screenshot":
        ok, msg = enviar_atajo("Win+Shift+S")
        anota("Captura de pantalla" if ok else ("Fallo: " + msg))
        return ok, msg
    if cmd == "explorer":
        ok, msg = enviar_atajo("Win+E")
        anota("Explorador abierto" if ok else ("Fallo: " + msg))
        return ok, msg
    if cmd == "suspend":
        subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState 0,1,0"],
                         creationflags=SIN_VENTANA)
        anota("PC suspendida")
        return True, ""
    if cmd == "shutdown":
        subprocess.run(["shutdown.exe", "/s", "/t", "0"], creationflags=SIN_VENTANA)
        anota("PC apagándose")
        return True, ""
    if cmd == "restart":
        subprocess.run(["shutdown.exe", "/r", "/t", "0"], creationflags=SIN_VENTANA)
        anota("PC reiniciándose")
        return True, ""
    if cmd == "monitoroff":
        ctypes.windll.user32.SendMessageW(0xFFFF, 0x0112, 0xF170, 2)
        anota("Pantalla apagada")
        return True, ""
    if cmd == "emptyrecycle":
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x7)
        anota("Papelera vaciada")
        return True, ""
    if cmd == "taskmgr":
        subprocess.Popen(["taskmgr.exe"], creationflags=SIN_VENTANA)
        anota("Administrador de tareas abierto")
        return True, ""
    if cmd == "ejectusb":
        # Etapa 3: expulsión de verdad (ver _expulsar_usb).
        return _expulsar_usb()
    if cmd == "donotdisturb":
        # Etapa 3: alterna No molestar de verdad (ver el docstring
        # y _alternar_no_molestar); ya no abre Configuración.
        return _alternar_no_molestar()
    return False, "orden del sistema no válida"

def _ejecutar_multi(accion):
    # 1.9.1 (punto 5 de la revisión): cada paso se despacha por
    # LA MISMA lógica que un botón suelto — antes solo salían la
    # espera, los atajos y las acciones de Photoshop, y cualquier
    # otro paso (una herramienta, un script, abrir algo,
    # multimedia, el ratón, el sistema) se ignoraba EN SILENCIO y
    # la secuencia decía «ok» igual. Por eso ejecutar() despacha
    # el «multi» ANTES de su guarda de simulación: el despacho
    # aquí es explícito, tipo a tipo, llamando a la misma función
    # ejecutora de cada uno. Fuera de Windows, los pasos con
    # efectos reales (Photoshop, ratón, abrir) se simulan como
    # hace la guarda con un botón suelto, y atajos y multimedia
    # pasan por pulsa(), que fuera de Windows no actúa. Además:
    # - el atajo suelto {keys: …} es una acción hotkey;
    # - un paso que no se reconoce devuelve ERROR, en cualquier
    #   plataforma.
    for paso in accion.get("steps", []):
        if not isinstance(paso, dict):
            return False, ("un paso de la secuencia no se reconoce: "
                           "«%s»" % (paso,))
        # Etapa 1 (v200): un paso puede ser también una espera con la
        # palabra del editor nuevo («espera»: N) o con su tipo
        # ({"type": "espera", "ms": N}); la forma vieja («delay»: N)
        # sigue valiendo. En los tres casos se acota a 0–5 000 ms.
        if "delay" in paso or "espera" in paso or paso.get("type") == "espera":
            # 1.7.9 (auditoría C1): la espera se convierte con red
            # de seguridad y se acota entre 0 y 5 000 ms. Antes,
            # una espera no numérica o negativa lanzaba un error
            # dentro del manejador y la petición moría sin
            # respuesta: el teléfono enseñaba un fallo sin mensaje.
            try:
                espera = int(paso.get("delay", paso.get("espera", paso.get("ms", 0))))
            except (TypeError, ValueError):
                return False, ("un paso de la secuencia lleva una "
                               "espera no válida: «%s»" % (paso.get("delay", paso.get("espera", paso.get("ms"))),))
            time.sleep(max(0, min(espera, 5000)) / 1000.0)
            continue
        ptipo = paso.get("type") or ("hotkey" if paso.get("keys") else "")
        if ptipo == "hotkey":
            ok, msg = enviar_atajo(paso.get("keys", ""))
            anota(("Atajo " + paso.get("keys", "")) if ok else ("Fallo: " + msg))
        elif ptipo == "media":
            ok, msg = enviar_tecla_media(paso.get("key", ""))
            anota("Multimedia " + paso.get("key", "") if ok else "Fallo: " + msg)
        elif ptipo == "mouse":
            if not ES_WINDOWS:
                anota("SIMULADO (paso de ratón)"); ok, msg = True, ""
            else:
                ok, msg = ejecutar_raton(paso.get("btn", "left"), paso.get("mods", ""))
                anota(("Ratón: " + paso.get("btn", "left")) if ok else ("Fallo: " + msg))
        elif ptipo == "pstool":
            if not ES_WINDOWS:
                anota("SIMULADO (paso de herramienta de Photoshop)"); ok, msg = True, ""
            else:
                ok, msg = ejecutar_jsx(jsx_herramienta(paso.get("tool", "")))
                anota("Herramienta de Photoshop" if ok else ("Fallo: " + msg))
        elif ptipo == "psscript":
            if not ES_WINDOWS:
                anota("SIMULADO (paso de script de Photoshop)"); ok, msg = True, ""
            else:
                ok, msg = ejecutar_jsx(paso.get("script", ""))
                anota("Script de Photoshop" if ok else ("Fallo: " + msg))
        elif ptipo == "psaction":
            ok, msg = ejecutar_accion_ps(paso.get("name", ""), paso.get("set", ""))
            anota(("Acción de Photoshop: " + paso.get("name", "")) if ok else ("Fallo: " + msg))
        elif ptipo == "open":
            if not ES_WINDOWS:
                anota("SIMULADO (paso de abrir)"); ok, msg = True, ""
            else:
                ok, msg = abrir_destino(paso.get("target", ""))
                anota(("Abrir " + paso.get("target", "")) if ok else ("Fallo: " + msg))
        elif ptipo == "system":
            # La rama «system» de ejecutar() vive tras la guarda
            # de simulación, así que en un no-Windows se simula
            # aquí sin tocar nada (cualquier cmd, como hace la
            # guarda con un botón suelto); en Windows se despacha
            # por _ejecutar_sistema(), la misma función que usa
            # ejecutar() para un botón suelto.
            cmd_s = paso.get("cmd", "")
            if not ES_WINDOWS:
                anota("SIMULADO (paso del sistema: %s)" % cmd_s)
                ok, msg = True, ""
            else:
                ok, msg = _ejecutar_sistema(cmd_s)
        elif ptipo == "multi":
            ok, msg = ejecutar(paso)
        elif ptipo == "page":
            ok, msg = True, ""  # el cambio de página lo hace el teléfono
        elif ptipo == "none":
            ok, msg = False, "este botón todavía no tiene función: asígnala en el editor de la PC"
        else:
            return False, ("un paso de la secuencia no se reconoce: "
                           "«%s»" % (json.dumps(paso, ensure_ascii=False)[:80],))
        if not ok: return ok, msg
    anota("Varios pasos seguidos")
    return True, ""

def ejecutar(accion):
    """Devuelve (ok, mensaje). En máquinas que no son Windows se simula."""
    tipo = (accion or {}).get("type", "none")
    if tipo == "none":
        return False, "este botón todavía no tiene función: asígnala en el editor de la PC"
    if tipo == "page":
        return True, ""  # el cambio de página lo hace el propio teléfono
    if tipo == "multi":
        return _ejecutar_multi(accion)
    if not ES_WINDOWS:
        anota("SIMULADO (esta no es la PC de Windows): " + json.dumps(accion, ensure_ascii=False))
        return True, ""
    if tipo == "hotkey":
        ok, msg = enviar_atajo(accion.get("keys", ""))
        anota(("Atajo " + accion.get("keys", "")) if ok else ("Fallo: " + msg))
        return ok, msg
    if tipo == "media":
        ok, msg = enviar_tecla_media(accion.get("key", ""))
        anota("Multimedia " + accion.get("key", "") if ok else "Fallo: " + msg)
        return ok, msg
    if tipo == "mouse":
        ok, msg = ejecutar_raton(accion.get("btn", "left"), accion.get("mods", ""))
        etq = "Ratón: " + accion.get("btn", "left") + ((" con " + accion.get("mods")) if accion.get("mods") else "")
        anota(etq if ok else ("Fallo: " + msg))
        return ok, msg
    if tipo == "pstool":
        ok, msg = ejecutar_jsx(jsx_herramienta(accion.get("tool", "")))
        anota("Herramienta de Photoshop" if ok else ("Fallo: " + msg))
        return ok, msg
    if tipo == "psscript":
        ok, msg = ejecutar_jsx(accion.get("script", ""))
        anota("Script de Photoshop" if ok else ("Fallo: " + msg))
        return ok, msg
    if tipo == "psaction":
        ok, msg = ejecutar_accion_ps(accion.get("name", ""), accion.get("set", ""))
        anota(("Acción de Photoshop: " + accion.get("name", "")) if ok else ("Fallo: " + msg))
        return ok, msg
    if tipo == "open":
        ok, msg = abrir_destino(accion.get("target", ""))
        anota(("Abrir " + accion.get("target", "")) if ok else ("Fallo: " + msg))
        return ok, msg
    if tipo == "system":
        # Etapa 1 (v200): las órdenes nuevas de Sistema
        # (suspend, shutdown, restart, monitoroff, emptyrecycle,
        # taskmgr, ejectusb, donotdisturb) se despachan en
        # _ejecutar_sistema(), que también usa _ejecutar_multi().
        return _ejecutar_sistema(accion.get("cmd", ""))
    return False, "tipo de acción no válido"

# ------------------------------------- acción por referencia (1.9.3, punto 1)
# El aviso que recibe un panel de la 1.9.2 (que manda la acción
# entera con su token de emparejamiento) contra este servidor: un
# rechazo claro que su aviso puede enseñar, no un fallo mudo.
MSG_TAP_VERSION = ("Este teléfono tiene una versión anterior de iMandro: "
                   "actualiza el teléfono y la PC a la " + VERSION +
                   " para seguir usando los botones")

def accion_por_referencia(datos):
    """Busca la acción de un botón en la configuración GUARDADA del
    servidor a partir de la referencia {pagina, sub, boton} (etapa 1,
    v200) y el _rev que el teléfono usó al enseñar ese botón. La
    referencia vieja {pagina, boton} sigue valiendo: se busca en
    todas las subs de la página. Devuelve (accion, None) o
    (None, (codigo_http, cuerpo)). Si el _rev no coincide con el de
    la configuración actual, no se devuelve acción alguna: 409, y el
    panel refresca su configuración sin ejecutar nada. La misma
    función sirve a HTTP (Wi-Fi y cable USB) y a Bluetooth."""
    rev_actual = int(CONFIG.get("_rev", 1))
    try:
        rev = int(datos.get("_rev"))
    except (TypeError, ValueError):
        rev = None
    if rev is None or rev != rev_actual:
        return None, (409, {"ok": False, "conflicto": True, "rev": rev_actual,
                            "msg": "La configuración cambió en la PC: el "
                                   "teléfono la actualiza y este toque "
                                   "no se ejecuta"})
    pagina = None
    for pg in CONFIG.get("pages", []):
        if pg.get("id") == datos.get("pagina"):
            pagina = pg
            break
    if pagina is None:
        return None, (404, {"ok": False,
                            "msg": "Esa página ya no está en la "
                                   "configuración de la PC"})
    # Etapa 1 (v200): la referencia nueva trae {pagina, sub, boton}.
    # La vieja {pagina, boton} sigue valiendo: se busca en todas las
    # subs de la página. Una página plana vieja (sin subs) se lee
    # igual que antes, por compatibilidad.
    subs = pagina.get("subs")
    if datos.get("sub") and subs:
        botones = None
        for s in subs:
            if s.get("id") == datos.get("sub"):
                botones = s.get("buttons", [])
                break
        if botones is None:
            return None, (404, {"ok": False,
                                "msg": "Esa subpágina ya no está en la "
                                       "configuración de la PC"})
    elif subs:
        botones = []
        for s in subs:
            botones.extend(s.get("buttons", []))
    else:
        botones = pagina.get("buttons", [])
    for b in botones:
        if b.get("id") and b.get("id") == datos.get("boton"):
            return b.get("action") or {"type": "none"}, None
    return None, (404, {"ok": False,
                        "msg": "Ese botón ya no está en la "
                               "configuración de la PC"})

# ------------------------------------------------------- Bluetooth y cable USB
estado_bt = {"activo": False, "conectados": 0}
estado_usb = {"estado": "nodisponible", "detalle": "sin comprobar"}

# Tope de línea Bluetooth (1.7.9, auditoría D4): 8 MB, el triple de la
# configuración más pesada conocida (la que viaja por este canal con
# muchos iconos propios). Espejo del tope que pone el teléfono.
TOPE_LINEA_BT = 8 * 1024 * 1024

def atender_bt(conn):
    """Canal Bluetooth (1.7): igual que por HTTP, nadie ejecuta nada sin
    emparejarse. La conexión empieza sin autorizar: primero tiene que
    llegar un mensaje «auth» con el token del dispositivo (o «emparejar»
    con el código de 6 dígitos, que devuelve el token). El emparejamiento
    Bluetooth de Windows sigue existiendo, pero ya no es la única barrera.

    1.7.9: tres cuidados de la auditoría, sin tocar el protocolo.
    El emparejamiento por este canal comparte el freno de intentos
    con el de HTTP (B1). El token de la conexión se REVALIDA en cada
    mensaje: si el editor lo revoca con el Bluetooth conectado, la
    conexión recibe el «sinpermiso» de siempre y vuelve a emparejar
    (B2; por HTTP la revocación ya era inmediata). Y las líneas
    tienen el tope de arriba: una línea mayor se descarta entera
    como mensaje malformado y la conexión sigue escuchando (D4)."""
    estado_bt["conectados"] += 1
    anota("Bluetooth: un teléfono se conectó")
    token_conexion = ""
    try:
        f = conn.makefile("rb")
        while True:
            linea = f.readline(TOPE_LINEA_BT + 2)
            if not linea:
                break
            if len(linea) > TOPE_LINEA_BT and not linea.endswith(b"\n"):
                # Línea que pasa del tope: se vacía hasta su salto de
                # línea y se descarta como mensaje malformado.
                while linea and not linea.endswith(b"\n"):
                    linea = f.readline(TOPE_LINEA_BT + 2)
                continue
            try:
                pet = json.loads(linea.decode("utf-8"))
            except Exception:
                continue
            rid = pet.get("id", 0)
            tipo = pet.get("tipo", "")
            if tipo == "auth":
                if token_valido(pet.get("token", "")):
                    token_conexion = pet.get("token", "")
                    resp = {"id": rid, "ok": True, "msg": "", "protocolo": PROTOCOLO}
                else:
                    resp = {"id": rid, "ok": False, "msg": "hay que emparejar este teléfono primero"}
            elif tipo == "emparejar":
                if emparejar_quedan() <= 0:
                    # 1.9.2 (punto 2): sin ventana abierta desde el
                    # editor, emparejar está pausado también por aquí.
                    resp = {"id": rid, "ok": False, "pausado": True,
                            "msg": MSG_EMPAREJAR_PAUSADO}
                elif freno_activo() > 0:
                    resp = {"id": rid, "ok": False, "msg": msg_pausa_emparejar(freno_activo())}
                elif secrets.compare_digest(str(pet.get("codigo", "")).strip(),
                                            str(DISPOSITIVOS.get("codigo", ""))):
                    token = crear_token(pet.get("nombre", "Teléfono"))
                    token_conexion = token
                    freno_registra_acierto()
                    resp = {"id": rid, "ok": True, "token": token, "msg": ""}
                else:
                    freno_registra_fallo()
                    resp = {"id": rid, "ok": False, "msg": "código de emparejamiento incorrecto"}
            elif not token_conexion or not token_valido(token_conexion):
                if token_conexion:
                    token_conexion = ""
                    anota("Bluetooth: un permiso revocado dejó de valer con la conexión abierta")
                resp = {"id": rid, "ok": False, "sinpermiso": True,
                        "msg": "hay que emparejar este teléfono primero"}
            elif tipo == "config":
                resp = {"id": rid, "ok": True, "protocolo": PROTOCOLO, "config": config_para_enviar()}
            elif tipo == "tap":
                # 1.9.3 (punto 1): la misma semántica que por HTTP.
                # La acción cruda se rechaza (por Bluetooth nunca hay
                # token del editor); la referencia se busca en la
                # configuración guardada, con su control de _rev.
                if pet.get("action"):
                    resp = {"id": rid, "ok": False, "msg": MSG_TAP_VERSION}
                else:
                    accion, error = accion_por_referencia(pet)
                    if error is not None:
                        resp = dict(error[1])
                        resp["id"] = rid
                    else:
                        ok, msg = ejecutar(accion)
                        resp = {"id": rid, "ok": ok, "msg": msg}
            elif tipo == "abrir-editor":
                # 1.9.3 (punto 1): «Editar en la PC» del menú del
                # teléfono: la orden no lleva ninguna acción; el
                # servidor abre SU editor, como hace la bandeja.
                abrir_editor()
                anota("Editor abierto a petición de un teléfono (Bluetooth)")
                resp = {"id": rid, "ok": True, "msg": ""}
            else:
                resp = {"id": rid, "ok": True, "msg": ""}
            conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8"))
    except Exception:
        pass
    finally:
        estado_bt["conectados"] = max(0, estado_bt["conectados"] - 1)
        try: conn.close()
        except Exception: pass

def hilo_bluetooth():
    """Servidor Bluetooth clásico (SPP, canal 5) para el panel de Android."""
    try:
        import socket as _s
        familia = getattr(_s, "AF_BTH", None)
        proto = getattr(_s, "BTHPROTO_RFCOMM", None)
        if familia is None or proto is None or not ES_WINDOWS:
            return
        srv = _s.socket(familia, _s.SOCK_STREAM, proto)
        srv.bind((_s.BDADDR_ANY, 5))
        srv.listen(2)
        estado_bt["activo"] = True
        anota("Bluetooth: escuchando (canal 5)")
        while True:
            conn, _ = srv.accept()
            threading.Thread(target=atender_bt, args=(conn,), daemon=True).start()
    except Exception as e:
        estado_bt["activo"] = False
        print("[iMandro] Bluetooth no disponible:", e, flush=True)

def ruta_adb():
    p = os.path.join(BASE, "adb", "adb.exe")
    return p if os.path.exists(p) else None

def hilo_usb():
    """Si hay un Android con depuración USB, redirige el puerto por el cable."""
    adb = ruta_adb()
    if not ES_WINDOWS or not adb:
        estado_usb.update({"estado": "nodisponible",
                           "detalle": "la herramienta del cable no está en esta PC"})
        return
    while True:
        try:
            r = subprocess.run([adb, "devices"], capture_output=True, timeout=10,
                               creationflags=0x08000000)
            salida = r.stdout.decode("utf-8", "ignore")
            hay = any(l.strip().endswith("\tdevice") for l in salida.splitlines())
            if hay:
                subprocess.run([adb, "reverse", "tcp:%d" % PUERTO, "tcp:%d" % PUERTO],
                               capture_output=True, timeout=10, creationflags=0x08000000)
                estado_usb.update({"estado": "detectado",
                                   "detalle": "teléfono por cable listo"})
            else:
                estado_usb.update({"estado": "sin",
                                   "detalle": "ningún teléfono con depuración USB"})
        except Exception:
            estado_usb.update({"estado": "sin", "detalle": "sin respuesta del cable"})
        time.sleep(5)

# ---------------------------------------------------------------- red local
_ips_cache = {"t": 0.0, "v": []}
_candado_ips = threading.Lock()
IPS_TTL = 5.0  # segundos de caché de las IPs locales (1.9.1, punto 7)

def ips_locales():
    """Las IPv4 locales de esta PC. 1.9.1 (punto 7): con caché de
    unos segundos — antes cada llamada resolvía el nombre y abría
    un socket UDP, y la piden el sondeo, el descubrimiento (que
    anuncia cada 4 s), la lista blanca del token y la IP principal.
    Devuelve una COPIA: quien la recibe no puede mutar la caché."""
    ahora = time.time()
    with _candado_ips:
        if ahora - _ips_cache["t"] < IPS_TTL and _ips_cache["v"]:
            return list(_ips_cache["v"])
    ips = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127."): ips.add(ip)
    except Exception:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80)); ips.add(s.getsockname()[0]); s.close()
    except Exception:
        pass
    valor = sorted(ips)
    with _candado_ips:
        _ips_cache["t"] = ahora
        _ips_cache["v"] = valor
    return list(valor)

def ip_principal():
    """La IPv4 principal de esta PC en la red local: la que los
    teléfonos usan para encontrarla, y la que el editor enseña en
    su tarjeta CONEXIÓN («Dirección en tu red · IP y puerto»).
    Entre las de ips_locales() prefiere 192.168.*, luego 10.*,
    luego 172.16-31.*; si no hay ninguna privada, None (el editor
    enseña «sin red local»)."""
    def rango(ip):
        if ip.startswith("192.168."):
            return 0
        if ip.startswith("10."):
            return 1
        partes = ip.split(".")
        if len(partes) == 4 and partes[0] == "172":
            try:
                if 16 <= int(partes[1]) <= 31:
                    return 2
            except ValueError:
                pass
        return 3
    candidatas = [(rango(ip), ip) for ip in ips_locales()]
    candidatas = [c for c in candidatas if c[0] < 3]
    if not candidatas:
        return None
    return sorted(candidatas)[0][1]

def hilo_descubrimiento():
    """Responde a los teléfonos que buscan la PC y anuncia la PC cada 4 s."""
    try:
        srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("", PUERTO_DESCUBRIR)); srv.settimeout(1.0)
    except Exception:
        srv = None
    aviso = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    aviso.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    nombre = (CONFIG or {}).get("pcName", socket.gethostname())
    ultimo_aviso = 0
    while True:
        ahora = time.time()
        if ahora - ultimo_aviso > 4:
            ultimo_aviso = ahora
            for ip in ips_locales():
                msg = ("IMANDRO_PC %s %d %s" % (ip, PUERTO, nombre)).encode("utf-8")
                try: aviso.sendto(msg, ("255.255.255.255", PUERTO_AVISO))
                except Exception: pass
        if srv is not None:
            try:
                datos, destino = srv.recvfrom(256)
                if datos.startswith(b"IMANDRO_BUSCA"):
                    for ip in ips_locales():
                        msg = ("IMANDRO_PC %s %d %s" % (ip, PUERTO, nombre)).encode("utf-8")
                        srv.sendto(msg, destino)
            except socket.timeout:
                pass
            except Exception:
                pass
        time.sleep(0.05)

# ---------------------------------------------------------------- HTTP
MAX_CUERPO = 16 * 1024 * 1024  # una configuración con iconos propios cabe de sobra

def accion_touch_por_id(datos):
    """Acción existente para Touch (POST /api/photoshop/accion): el
    cliente manda solo la referencia a un botón guardado, por su id
    (con pagina/sub/_rev si los tiene, como /api/tap; o solo el id,
    que es único en la configuración). Nunca una acción cruda ni JSX:
    eso se rechaza. Devuelve (accion, None) o (None, (codigo, cuerpo))
    igual que accion_por_referencia()."""
    if datos.get("action") or datos.get("script") or datos.get("jsx"):
        return None, (400, {"ok": False,
                            "msg": "Touch solo puede pedir botones "
                                   "guardados, por su id"})
    boton = datos.get("boton") or datos.get("id")
    if not boton:
        return None, (400, {"ok": False,
                            "msg": "hace falta el id del botón"})
    referencia = {"boton": boton,
                  "_rev": datos.get("_rev", CONFIG.get("_rev", 1))}
    if datos.get("pagina"):
        referencia["pagina"] = datos["pagina"]
        if datos.get("sub"):
            referencia["sub"] = datos["sub"]
        return accion_por_referencia(referencia)
    for pg in CONFIG.get("pages", []):
        subs = pg.get("subs") or [{"buttons": pg.get("buttons", [])}]
        for sub in subs:
            for b in sub.get("buttons", []):
                if b.get("id") and b.get("id") == boton:
                    referencia["pagina"] = pg.get("id")
                    if sub.get("id"):
                        referencia["sub"] = sub["id"]
                    return accion_por_referencia(referencia)
    return None, (404, {"ok": False,
                        "msg": "Ese botón ya no está en la "
                               "configuración de la PC"})



# ---------------- Actualización y reporte de errores (2.7) ----------------
# Único dueño en la PC de comprobar si hay versión nueva y de
# descargar el instalador. La fuente es la última Release pública de
# GitHub (li8898/iMandro): se comprueba sola como mucho cada 6 horas
# (hilo de fondo y al abrir el editor si toca), sin molestar y sin
# gastar de más: una petición pequeña a la API pública, sin cuenta
# ni llave. Nada se descarga sin el toque de «Descargar ahora».
# Sin internet la comprobación falla en silencio para el aviso
# automático (queda anotado el error para enseñarlo si él busca a
# mano) y la aplicación sigue igual que siempre.
REPO_GITHUB = "li8898/iMandro"
URL_ULTIMA_RELEASE = ("https://api.github.com/repos/" + REPO_GITHUB +
                      "/releases/latest")
URL_REPO = "https://github.com/" + REPO_GITHUB
ARCHIVO_ACTUALIZACION = os.path.join(BASE, "imandro-actualizacion.json")
CARPETA_DESCARGAS = os.path.join(BASE, "actualizaciones")
INTERVALO_COMPROBAR = 6 * 3600
# Reentrante: comprobar/descargar devuelven el estado ya con el
# candado cogido, y _act_estado lo vuelve a coger.
_candado_act = threading.RLock()
# Estado en memoria; lo que debe sobrevivir a un reinicio (última
# comprobación, versión vista y «Ahora no») vive en
# ARCHIVO_ACTUALIZACION, junto a la configuración.
_act = {"comprobando": False, "descargando": False, "progreso": None,
        "error": "", "ultima": 0, "nueva": None, "descartada": "",
        "descargado": ""}

def _version_tupla(texto):
    """«v2.7» / «2.7.1» -> (2, 7, 1); lo que no se entiende, ()."""
    limpio = str(texto or "").strip().lstrip("vV")
    partes = []
    for trozo in limpio.split("."):
        if not trozo.isdigit():
            return ()
        partes.append(int(trozo))
    return tuple(partes)

def _act_cargar():
    try:
        with open(ARCHIVO_ACTUALIZACION, encoding="utf-8") as f:
            datos = json.load(f)
        if isinstance(datos, dict):
            with _candado_act:
                _act["ultima"] = float(datos.get("ultima") or 0)
                _act["descartada"] = str(datos.get("descartada") or "")
                nueva = datos.get("nueva")
                if isinstance(nueva, dict) and nueva.get("version"):
                    _act["nueva"] = nueva
    except Exception:
        pass

def _act_guardar():
    try:
        with _candado_act:
            datos = {"ultima": _act["ultima"],
                     "descartada": _act["descartada"],
                     "nueva": _act["nueva"]}
        tmp = ARCHIVO_ACTUALIZACION + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False)
        os.replace(tmp, ARCHIVO_ACTUALIZACION)
    except Exception:
        pass

def _act_estado():
    """Lo que el editor enseña: versión propia, si hay una nueva, si
    el aviso fue descartado con «Ahora no» (queda el punto ámbar) y
    el estado de la descarga. Nunca inventa: sin comprobación buena
    no hay «nueva» que valga."""
    with _candado_act:
        nueva = dict(_act["nueva"]) if _act["nueva"] else None
        estado = {"ok": True, "version": VERSION,
                  "comprobando": _act["comprobando"],
                  "descargando": _act["descargando"],
                  "progreso": _act["progreso"],
                  "error": _act["error"],
                  "ultima": _act["ultima"],
                  "descartada": _act["descartada"],
                  "descargado": _act["descargado"],
                  "repo": URL_REPO}
    hay = bool(nueva and _version_tupla(nueva.get("version")) >
               _version_tupla(VERSION))
    estado["hay_nueva"] = hay
    estado["nueva"] = nueva if hay else None
    estado["avisar"] = bool(hay and estado["descartada"] !=
                            nueva.get("version"))
    return estado

def _act_pedir_release():
    """La última Release de GitHub como dict, o lanza con el motivo
    en claro. Solo se acepta la respuesta de la API de GitHub."""
    peticion = urllib.request.Request(URL_ULTIMA_RELEASE, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "iMandro/" + VERSION})
    with urllib.request.urlopen(peticion, timeout=15) as resp:
        datos = json.loads(resp.read(1024 * 1024).decode("utf-8"))
    if not isinstance(datos, dict) or not datos.get("tag_name"):
        raise ValueError("GitHub contestó algo que no se entiende")
    version = str(datos["tag_name"]).strip().lstrip("vV")
    if not _version_tupla(version):
        raise ValueError("la etiqueta de la Release no es una versión")
    instalador = ""
    nombre_instalador = ""
    for activo in datos.get("assets") or []:
        if not isinstance(activo, dict):
            continue
        nombre = str(activo.get("name") or "")
        url = str(activo.get("browser_download_url") or "")
        if re.fullmatch(r"Instalar-iMandro-v[0-9.]+\.exe", nombre) and \
                url.startswith("https://github.com/" + REPO_GITHUB + "/"):
            instalador = url
            nombre_instalador = nombre
    notas = str(datos.get("body") or "").strip()
    return {"version": version,
            "titulo": str(datos.get("name") or ("iMandro " + version)),
            "notas": notas[:600],
            "url": str(datos.get("html_url") or (URL_REPO + "/releases")),
            "instalador": instalador,
            "nombre_instalador": nombre_instalador}

def _act_comprobar(forzar=False):
    """Comprueba si toca (o si él lo pide a mano) y actualiza el
    estado. Devuelve el estado ya listo para el editor."""
    ahora = time.time()
    with _candado_act:
        if _act["comprobando"]:
            return _act_estado()
        if not forzar and ahora - _act["ultima"] < INTERVALO_COMPROBAR:
            return _act_estado()
        _act["comprobando"] = True
    try:
        nueva = _act_pedir_release()
        with _candado_act:
            _act["nueva"] = nueva
            _act["error"] = ""
            _act["ultima"] = ahora
    except Exception as e:
        with _candado_act:
            # Sin internet (o GitHub caído): se dice claro y no se
            # borra lo último bueno que se supiera.
            _act["error"] = ("No se pudo comprobar: parece que no hay "
                             "internet. iMandro sigue igual; inténtalo "
                             "cuando haya conexión.")
            if forzar:
                _act["ultima"] = ahora
        anota("Actualización: no se pudo comprobar (%s)" % type(e).__name__)
    finally:
        with _candado_act:
            _act["comprobando"] = False
    _act_guardar()
    return _act_estado()

def _act_descargar():
    """Descarga el instalador de la Release vista y lo abre para
    instalar encima. Solo corre tras su toque de «Descargar ahora»:
    la URL sale de la Release comprobada, nunca de lo que mande el
    navegador. Progreso real según los bytes que llegan."""
    with _candado_act:
        if _act["descargando"]:
            return _act_estado()
        nueva = dict(_act["nueva"]) if _act["nueva"] else None
        _act["descargando"] = True
        _act["progreso"] = 0
        _act["error"] = ""
        _act["descargado"] = ""
    def trabajo():
        try:
            if not nueva or not nueva.get("instalador"):
                raise ValueError("la Release no trae instalador para la PC")
            os.makedirs(CARPETA_DESCARGAS, exist_ok=True)
            destino = os.path.join(CARPETA_DESCARGAS,
                                   nueva["nombre_instalador"])
            temporal = destino + ".parte"
            peticion = urllib.request.Request(nueva["instalador"], headers={
                "User-Agent": "iMandro/" + VERSION})
            with urllib.request.urlopen(peticion, timeout=30) as resp:
                total = int(resp.headers.get("Content-Length") or 0)
                leidos = 0
                with open(temporal, "wb") as f:
                    while True:
                        trozo = resp.read(256 * 1024)
                        if not trozo:
                            break
                        f.write(trozo)
                        leidos += len(trozo)
                        with _candado_act:
                            _act["progreso"] = (int(leidos * 100 / total)
                                                if total else None)
            if total and leidos < total:
                raise IOError("la descarga quedó a medias")
            os.replace(temporal, destino)
            with _candado_act:
                _act["descargado"] = destino
                _act["progreso"] = 100
            anota("Actualización descargada: " + nueva["nombre_instalador"])
            # Abrir el instalador para que él instale encima; el
            # instalador cierra solo los procesos de su carpeta.
            if os.name == "nt":
                os.startfile(destino)  # noqa: S606 - instalador de la Release
        except Exception as e:
            with _candado_act:
                _act["error"] = ("No se pudo descargar la actualización. "
                                 "Revisa la conexión e inténtalo de nuevo; "
                                 "iMandro sigue igual.")
            anota("Actualización: descarga fallida (%s)" % type(e).__name__)
        finally:
            with _candado_act:
                _act["descargando"] = False
    threading.Thread(target=trabajo, daemon=True,
                     name="imandro-actualizacion").start()
    return _act_estado()

def _act_ahora_no():
    """«Ahora no»: el aviso se va y queda el punto ámbar en la fila
    hasta que actualice o salga otra versión más nueva."""
    with _candado_act:
        if _act["nueva"]:
            _act["descartada"] = str(_act["nueva"].get("version") or "")
    _act_guardar()
    return _act_estado()

def hilo_actualizacion():
    """Comprobación automática discreta: al poco de arrancar y
    después cada pocas horas, solo si toca por el intervalo. Sin
    internet falla en silencio y se reintenta en la siguiente."""
    _act_cargar()
    time.sleep(20)
    while True:
        try:
            _act_comprobar()
        except Exception:
            pass
        time.sleep(3600)

def info_reporte():
    """Lo que se añade solo al reporte de errores de la PC: versión
    de iMandro, Windows y Photoshop si se detecta. Nada de
    configuración ni datos personales; lo no detectado se dice."""
    sistema = ""
    try:
        if os.name == "nt":
            sistema = "Windows " + platform.release()
            edicion = platform.win32_edition()
            if edicion:
                sistema += " " + edicion
        else:
            sistema = platform.system() + " " + platform.release()
    except Exception:
        sistema = ""
    photoshop = ""
    try:
        ruta = ruta_photoshop()
        if ruta:
            carpeta = os.path.basename(os.path.dirname(ruta))
            m = re.search(r"(\d{4}|\d+\.\d+)", carpeta)
            photoshop = "Photoshop " + (m.group(1) if m else carpeta)
    except Exception:
        photoshop = ""
    return {"ok": True, "version": VERSION, "sistema": sistema.strip(),
            "photoshop": photoshop, "repo": URL_REPO}

# ---------------- Aviso de Photoshop (2.7 corregida) ----------------
# Photoshop 28 pregunta antes de ejecutar cada script que le manda
# iMandro («Va a ejecutar la secuencia de comandos…»). El propio
# aviso dice cómo quitarlo: «WarnRunningScripts 0» en
# PSUserConfig.txt, en la carpeta de ajustes del usuario
# (%APPDATA% / Adobe / Adobe Photoshop <año> / Adobe Photoshop <año>
# Settings). Único dueño aquí: detectar qué Photoshop hay, decir
# si ya está puesto y escribirlo conservando el resto del archivo
# con copia de seguridad. Nada se escribe sin el toque del botón
# en el editor, y hay que reiniciar Photoshop para que lo coja.
def _appdata():
    return (os.environ.get("APPDATA") or
            os.path.join(os.path.expanduser("~"), "AppData", "Roaming"))

def _warn_running_scripts(archivo):
    """True si la última línea WarnRunningScripts del archivo es 0
    (la última manda, como lo lee Photoshop)."""
    try:
        with open(archivo, "rb") as f:
            texto = f.read().decode("latin-1")
    except Exception:
        return False
    puesto = False
    for linea in texto.splitlines():
        m = re.match(r"\s*WarnRunningScripts\s+(\S+)\s*$", linea,
                     re.IGNORECASE)
        if m:
            puesto = (m.group(1) == "0")
    return puesto

def _ajustes_photoshop(raiz=None):
    """[(nombre, carpeta de ajustes)] de cada Photoshop que se
    encuentra: las carpetas «Adobe Photoshop *» de %APPDATA% de Adobe
    con su carpeta «… Settings», y —solo en la PC real, sin raíz
    sintética— la derivada del Photoshop instalado aunque todavía
    no tenga carpeta de ajustes (se crea al escribir). Orden: la
    versión mayor primero. Sin inventar: si no hay nada, lista
    vacía."""
    base = os.path.join(raiz or _appdata(), "Adobe")
    encontradas = []
    try:
        nombres = sorted(os.listdir(base))
    except Exception:
        nombres = []
    for nombre in nombres:
        if not nombre.lower().startswith("adobe photoshop"):
            continue
        ruta = os.path.join(base, nombre)
        if not os.path.isdir(ruta):
            continue
        preferida = os.path.join(ruta, nombre + " Settings")
        candidatas = [preferida] if os.path.isdir(preferida) else []
        try:
            for sub in sorted(os.listdir(ruta)):
                p = os.path.join(ruta, sub)
                if (os.path.isdir(p) and sub.lower().endswith("settings")
                        and p not in candidatas):
                    candidatas.append(p)
        except Exception:
            pass
        for carpeta in candidatas:
            encontradas.append((nombre, carpeta))
    if raiz is None:
        try:
            exe = ruta_photoshop()
        except Exception:
            exe = ""
        if exe:
            nombre = os.path.basename(os.path.dirname(exe))
            if nombre.lower().startswith("adobe photoshop"):
                carpeta = os.path.join(base, nombre,
                                       nombre + " Settings")
                if carpeta not in [c for _n, c in encontradas]:
                    encontradas.append((nombre, carpeta))
    encontradas.sort(key=lambda par: _clave_version(par[0]),
                     reverse=True)
    return encontradas

def estado_aviso_photoshop(raiz=None):
    """Lo que el editor enseña: qué Photoshop hay y si el aviso ya
    está quitado en cada uno. Sin rutas personales, solo nombres."""
    versiones = []
    for nombre, carpeta in _ajustes_photoshop(raiz):
        archivo = os.path.join(carpeta, "PSUserConfig.txt")
        versiones.append({
            "nombre": nombre,
            "puesto": bool(os.path.isfile(archivo)
                           and _warn_running_scripts(archivo))})
    puesto = bool(versiones) and all(v["puesto"] for v in versiones)
    if not versiones:
        msg = ("No encontré Photoshop en esta PC, así que no hay "
               "aviso que quitar. Si lo instalas, vuelve aquí.")
    elif puesto:
        msg = ("El aviso ya está quitado en " +
               ", ".join(v["nombre"] for v in versiones) +
               ". Si Photoshop sigue preguntando, ciérralo y "
               "ábrelo de nuevo.")
    else:
        faltan = [v["nombre"] for v in versiones if not v["puesto"]]
        msg = ("Photoshop preguntará antes de cada orden del "
               "teléfono y la tablet en " + ", ".join(faltan) +
               ". Toca «Quitar aviso de Photoshop» y después "
               "reinicia Photoshop.")
    return {"ok": True, "encontrado": bool(versiones),
            "puesto": puesto, "versiones": versiones, "msg": msg}

def quitar_aviso_photoshop(raiz=None):
    """Escribe «WarnRunningScripts 0» en el PSUserConfig.txt de
    cada Photoshop detectado: conserva el resto del archivo tal
    cual (otras líneas intactas, una sola línea WarnRunningScripts
    al final de su sitio), copia de seguridad antes de tocar un
    archivo que ya existía, y escritura atómica. Si ya estaba
    puesto no se toca nada. Devuelve el estado ya actualizado."""
    ajustes = _ajustes_photoshop(raiz)
    if not ajustes:
        estado = estado_aviso_photoshop(raiz)
        estado["ok"] = False
        return estado
    errores = []
    escritos = 0
    for nombre, carpeta in ajustes:
        archivo = os.path.join(carpeta, "PSUserConfig.txt")
        if os.path.isfile(archivo) and _warn_running_scripts(archivo):
            continue
        try:
            os.makedirs(carpeta, exist_ok=True)
            original = b""
            if os.path.isfile(archivo):
                with open(archivo, "rb") as f:
                    original = f.read()
                copia = archivo + ".copia-imandro"
                if os.path.exists(copia):
                    copia += "-" + time.strftime("%Y%m%d-%H%M%S")
                shutil.copy2(archivo, copia)
            texto = original.decode("latin-1")
            salto = "\r\n" if "\r\n" in texto else "\n"
            lineas = []
            puesta = False
            for linea in texto.splitlines():
                if re.match(r"\s*WarnRunningScripts\s+\S+\s*$",
                            linea, re.IGNORECASE):
                    if not puesta:
                        lineas.append("WarnRunningScripts 0")
                        puesta = True
                    continue
                lineas.append(linea)
            if not puesta:
                lineas.append("WarnRunningScripts 0")
            nuevo = (salto.join(lineas) + salto).encode("latin-1")
            temporal = archivo + ".tmp-imandro"
            with open(temporal, "wb") as f:
                f.write(nuevo)
            os.replace(temporal, archivo)
            escritos += 1
        except Exception as e:
            errores.append(nombre)
            anota("Aviso de Photoshop: no se pudo escribir en %s (%s)"
                  % (nombre, type(e).__name__))
    estado = estado_aviso_photoshop(raiz)
    if errores:
        estado["ok"] = False
        estado["msg"] = ("No se pudo escribir en " +
                         ", ".join(errores) +
                         ". Cierra Photoshop e inténtalo de nuevo.")
    elif estado["puesto"] and escritos:
        estado["msg"] = ("Listo: el aviso quedó quitado en " +
                         ", ".join(v["nombre"]
                                   for v in estado["versiones"]) +
                         ". Cierra Photoshop y ábrelo de nuevo "
                         "para que deje de preguntar.")
        anota("Aviso de Photoshop quitado (WarnRunningScripts 0)")
    return estado

class Manejador(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def setup(self):
        super().setup()
        # Robustez (1.7.9, auditoría A3): el socket de cada conexión
        # aceptada tiene 60 s de paciencia: un cliente que abre la
        # conexión y no termina de hablar ya no deja su hilo colgado
        # para siempre. No afecta a /api/buscar-ruta (su espera de
        # hasta 300 s es del propio servidor, sin tráfico de red de
        # por medio) ni al sondeo del panel (peticiones cortas que ya
        # traen su propio límite).
        try:
            self.connection.settimeout(60)
        except Exception:
            pass

    def log_message(self, *a):  # silencio
        pass

    # ------------------------------------------------ seguridad (1.7)
    def _origen_permitido(self):
        """CORS cerrado: ya no hay «*». Solo se refleja el origen cuando es
        el propio servidor (el editor o el panel abiertos desde esta PC o
        desde el teléfono contra esta misma dirección) o cuando no hay
        origen (programas que no son navegadores). Una web cualquiera
        abierta en el navegador no recibe cabecera CORS y no puede leer
        las respuestas.
        Desde la 1.7.9 el origen «null» ya NO se refleja (auditoría
        A1): es el origen de cualquier iframe sandbox de cualquier web
        y de cualquier archivo HTML local, y reflejarlo era una de las
        dos mitades de la fuga del token del editor. Ningún cliente
        legítimo lo necesita: el panel servido por esta PC es del
        mismo origen, y el panel dentro de la aplicación Android lee
        las respuestas gracias al acceso universal desde archivos de
        su WebView, no a esta cabecera."""
        origen = self.headers.get("Origin")
        if not origen:
            return True
        if origen == "null":
            return False
        host = self.headers.get("Host") or ""
        return origen.split("://", 1)[-1].rstrip("/") == host

    def _es_propia_pc(self):
        """True si la petición viene de ESTA PC: bucle local (127.0.0.1,
        que es también como llega el cable USB por adb reverse) o una de
        las direcciones IP de la propia máquina."""
        ip = self.client_address[0] if self.client_address else ""
        return ip in ("127.0.0.1", "::1") or ip in ips_locales()

    def _token_local_permitido(self):
        """Lista blanca literal para /api/token-local (1.7.9): sin
        cabecera Origin pasa (no es un navegador: la ventana propia,
        un programa local); con Origin, este y el Host tienen que ser
        literalmente «localhost», «127.0.0.1» o una IP de esta PC, con
        el puerto del servidor — escrito así en la cabecera, sin
        comparar dos datos del visitante entre sí, que era lo que un
        dominio con DNS rebinding podía hacer coincidir. El origen
        «null» no pasa nunca: es indistinguible entre un panel por
        cable y una página hostil."""
        origen = self.headers.get("Origin")
        if not origen:
            return True
        if origen == "null":
            return False
        permitidos = {"localhost:%d" % PUERTO, "127.0.0.1:%d" % PUERTO}
        permitidos.update("%s:%d" % (ip, PUERTO) for ip in ips_locales())
        host = (self.headers.get("Host") or "").strip().lower()
        if host not in permitidos:
            return False
        destino = origen.split("://", 1)[-1].rstrip("/").strip().lower()
        return destino in permitidos

    def _autorizado(self):
        return token_valido(self.headers.get("X-iMandro-Token") or "") is not None

    def _es_editor(self):
        """True si el token de la petición es el del editor de esta PC
        (1.7.9, auditoría A2): los endpoints de administración exigen
        este token; un teléfono emparejado ya no puede usarlos. El
        panel nunca llama a esos endpoints (verificado en la
        auditoría): los teléfonos ni lo notan."""
        disp = token_valido(self.headers.get("X-iMandro-Token") or "")
        return disp is not None and bool(disp.get("editor"))

    def _sin_permiso(self):
        return self._envia_json(401, {"ok": False, "sinpermiso": True,
                                      "msg": "hay que emparejar este teléfono primero"})

    def _envia(self, codigo, cuerpo, tipo="application/json; charset=utf-8", etag=None):
        datos = cuerpo if isinstance(cuerpo, bytes) else cuerpo.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        origen = self.headers.get("Origin")
        if origen and self._origen_permitido():
            self.send_header("Access-Control-Allow-Origin", origen)
            self.send_header("Vary", "Origin")
        if etag is not None:
            # 1.9.1 (punto 11): los estáticos se cachean con ETag y
            # must-revalidate — el navegador pregunta antes de usar
            # su copia, así que una actualización llega al instante
            # (304 si no cambió, el archivo nuevo si cambió) sin
            # descargar megabytes en cada apertura. Todo lo demás
            # (las respuestas /api/*) sigue con no-store.
            self.send_header("Cache-Control", "must-revalidate")
            self.send_header("ETag", etag)
        else:
            self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(datos)

    def _envia_304(self, etag):
        """Respuesta «sin cambios» para un estático revalidado."""
        self.send_response(304)
        self.send_header("Cache-Control", "must-revalidate")
        self.send_header("ETag", etag)
        self.send_header("Content-Length", "0")
        origen = self.headers.get("Origin")
        if origen and self._origen_permitido():
            self.send_header("Access-Control-Allow-Origin", origen)
            self.send_header("Vary", "Origin")
        self.end_headers()

    def _envia_json(self, codigo, obj):
        self._envia(codigo, json.dumps(obj, ensure_ascii=False))

    def _lee_json(self):
        """Lee el cuerpo JSON de un POST con las reglas de la 1.7:
        Content-Type application/json obligatorio (si no, error 415) y
        tamaño máximo. Devuelve (datos, codigo_error, mensaje_error);
        si todo va bien, codigo_error es None."""
        tipo = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if tipo != "application/json":
            return None, 415, "esta petición tiene que venir en formato JSON"
        try:
            largo = int(self.headers.get("Content-Length") or 0)
        except Exception:
            largo = 0
        if largo <= 0:
            return {}, None, ""
        if largo > MAX_CUERPO:
            return None, 413, "la petición es demasiado grande"
        try:
            datos = json.loads(self.rfile.read(largo).decode("utf-8"))
        except Exception:
            return None, 400, "el cuerpo de la petición no es un JSON válido"
        if not isinstance(datos, dict):
            return None, 400, "el cuerpo de la petición no es un JSON válido"
        return datos, None, ""

    def do_OPTIONS(self):
        self.send_response(204)
        origen = self.headers.get("Origin")
        if origen and self._origen_permitido():
            self.send_header("Access-Control-Allow-Origin", origen)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-iMandro-Token")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        ruta = urlparse(self.path).path
        if ruta == "/api/ping":
            # Abierto a propósito: es lo que el teléfono mira para encontrar
            # la PC antes de emparejarse. Solo lleva nombre y versión.
            return self._envia_json(200, {"ok": True, "app": "iMandro", "version": VERSION,
                                          "protocolo": PROTOCOLO,
                                          "pcName": CONFIG.get("pcName", ""), "rev": CONFIG.get("_rev", 1)})
        if ruta == "/api/token-local":
            # El editor de ESTA PC recibe aquí su token automáticamente.
            # 1.7.9 (auditoría A1, el hallazgo alto): la entrega queda
            # blindada. Hasta la 1.7.8 bastaba con que la petición
            # viniera de esta PC y el CORS reflejaba el origen «null»:
            # cualquier iframe sandbox de cualquier página web, o un
            # HTML local abierto en el navegador, podía leer el token
            # permanente del editor y tomar el control entero. Ahora
            # se exige, además de venir de esta PC, que no haya
            # cabecera Origin (la ventana propia y los programas
            # locales no la mandan) o que Origin y Host sean de la
            # lista blanca literal (localhost, 127.0.0.1, IPs propias
            # con su puerto). El editor no lo nota: se sirve desde
            # este mismo servidor y su origen es uno de los de la
            # lista. Quien sí lo nota es el panel por cable USB: llega
            # con origen «null», indistinguible de una página hostil,
            # así que por cable se escribe el código de
            # emparejamiento la primera vez, como por Wi-Fi, y el
            # token queda guardado en el teléfono.
            if not self._es_propia_pc():
                return self._envia_json(403, {"ok": False, "msg": "el token del editor solo se entrega en esta PC"})
            if not self._token_local_permitido():
                return self._envia_json(403, {"ok": False, "msg": "el token del editor no se entrega a este origen"})
            return self._envia_json(200, {"ok": True, "token": token_del_editor()})
        if ruta == "/api/dispositivos":
            # Administración (1.7.9): solo el editor ve la lista y el código.
            if not self._es_editor():
                return self._sin_permiso()
            lista = [{"id": d.get("id"), "nombre": d.get("nombre"),
                      "creado": d.get("creado"), "ultimo": d.get("ultimo"),
                      "editor": bool(d.get("editor"))}
                     for d in DISPOSITIVOS.get("lista", [])]
            return self._envia_json(200, {"ok": True, "codigo": DISPOSITIVOS.get("codigo", ""), "dispositivos": lista})
        if ruta == "/api/config":
            if not self._autorizado():
                return self._sin_permiso()
            return self._envia_json(200, config_para_enviar())
        if ruta == "/api/bt":
            # Estado interno (1.7.9): solo el editor.
            if not self._es_editor():
                return self._sin_permiso()
            return self._envia_json(200, estado_bt)
        if ruta == "/api/usb":
            if not self._es_editor():
                return self._sin_permiso()
            return self._envia_json(200, estado_usb)
        if ruta == "/api/registro":
            if not self._es_editor():
                return self._sin_permiso()
            with _candado_registro:
                copia = list(registro)
            return self._envia_json(200, {"registro": copia})
        if ruta == "/api/aplicaciones":
            if not self._es_editor():
                return self._sin_permiso()
            qs = parse_qs(urlparse(self.path).query)
            lista, msg = lista_aplicaciones(forzar=qs.get("forzar", [""])[0] == "1")
            if msg:
                return self._envia_json(500, {"ok": False, "msg": msg})
            return self._envia_json(200, {"ok": True, "aplicaciones": lista})
        if ruta == "/api/bandeja":
            if not self._es_editor():
                return self._sin_permiso()
            return self._envia_json(200, estado_bandeja())
        if ruta == "/api/stats":
            # Etapa 2: estadísticas en vivo de la PC para los widgets de
            # Estado en vivo del panel (CPU, GPU, RAM, red, disco, batería,
            # reloj). Mismo control de token que /api/estado: el panel lo
            # pide con su token y el editor, con el suyo. Caché de 2 s en
            # el servidor; lo que no se puede leer va como null, nunca
            # inventado.
            if not self._autorizado():
                return self._sin_permiso()
            return self._envia_json(200, leer_stats())
        if ruta == "/api/audio":
            # Etapa 3: estado de audio, brillo y No molestar para los
            # widgets de Mezcla y los deslizadores del panel. Mismo
            # control de token que /api/stats. Lo que no se puede
            # leer va como null, nunca inventado; fuera de Windows,
            # todo null y devices [].
            if not self._autorizado():
                return self._sin_permiso()
            return self._envia_json(200, leer_audio())
        if ruta == "/api/reproduciendo":
            # 1.9.15: «Sonando ahora» real (SMTC, con respaldo del
            # título de AIMP; ver leer_reproduciendo). Mismo control
            # de token que /api/stats y /api/audio; caché de 2 s en
            # el servidor y sondeo de 2 s en el panel. Sin nada que
            # suene: «hay» False y todo null, nunca inventado.
            if not self._autorizado():
                return self._sin_permiso()
            return self._envia_json(200, leer_reproduciendo())
        if ruta == "/api/estado":
            # Sondeo ligero del panel (1.7.7): solo la versión, la
            # revisión de la configuración y el programa en primer
            # plano — menos de 1 KB. La configuración entera (que con
            # los iconos propios en base64 puede pesar megabytes) solo
            # viaja cuando su _rev cambia. Mismo control de token que
            # /api/config.
            if not self._autorizado():
                return self._sin_permiso()
            return self._envia_json(200, {"ok": True, "version": VERSION,
                                          "protocolo": PROTOCOLO,
                                          # v6: versión del panel que
                                          # sirve este servidor (ver
                                          # PANEL_VERSION arriba); el
                                          # panel del teléfono la
                                          # compara con la suya.
                                          "panel": PANEL_VERSION,
                                          "_rev": int(CONFIG.get("_rev", 1)),
                                          "_fg": programa_en_primer_plano(),
                                          # 1.9.1: True si ese programa
                                          # corre como administrador y
                                          # los atajos no le llegarán;
                                          # el editor avisa junto a
                                          # «Ahora tienes delante».
                                          "_fgElevado": fg_elevado(),
                                          # La dirección de esta PC en la
                                          # red (IP principal y el puerto
                                          # propio): la enseña el editor en
                                          # su tarjeta CONEXIÓN.
                                          "ip": ip_principal(),
                                          "puerto": PUERTO,
                                          # 1.9.2 (punto 2): segundos
                                          # de ventana de emparejamiento
                                          # que quedan (0 = pausado); el
                                          # editor lo enseña en su
                                          # tarjeta EMPAREJAMIENTO.
                                          "_empQuedan": int(round(emparejar_quedan()))})
        if ruta == "/api/actualizacion":
            # 2.7: estado de la actualización para el editor. Al
            # abrirlo se comprueba sola si toca por el intervalo;
            # el aviso y el punto ámbar salen de aquí.
            if not self._es_editor():
                return self._sin_permiso()
            return self._envia_json(200, _act_comprobar())
        if ruta == "/api/reporte-info":
            # 2.7: versión, Windows y Photoshop para el reporte de
            # errores del editor. Sin datos personales.
            if not self._es_editor():
                return self._sin_permiso()
            return self._envia_json(200, info_reporte())
        if ruta == "/api/aviso-photoshop":
            # 2.7 corregida: estado del aviso de Photoshop para el
            # botón del editor. Solo editor.
            if not self._es_editor():
                return self._sin_permiso()
            return self._envia_json(200, estado_aviso_photoshop())
        if ruta == "/api/autoinicio":
            if not self._autorizado():
                return self._sin_permiso()
            # 1.9.3: junto al estado del autoinicio viaja el ajuste
            # «Iniciar minimizado en la bandeja».
            return self._envia_json(200, {"ok": True, "activo": autoinicio_estado(),
                                          "minimizado": arranque_minimizado()})
        if ruta.startswith("/api/photoshop/") or \
                ruta == "/api/touch/config":
            # iMandro Touch: mismo token que el resto del panel.
            if not self._autorizado():
                return self._sin_permiso()
            monitor = monitor_touch()
            if monitor is None:
                return self._envia_json(503, {
                    "ok": False,
                    "msg": "el monitor de Photoshop no está disponible "
                           "en esta instalación"})
            qs = parse_qs(urlparse(self.path).query)
            if ruta == "/api/touch/config":
                cfg_touch = touch_config_actual()
                cuerpo = {"ok": True, "touch": cfg_touch}
                cuerpo.update(cfg_touch)
                return self._envia_json(200, cuerpo)
            if ruta == "/api/photoshop/estado":
                codigo, cuerpo = monitor.estado(
                    fresco=qs.get("fresco", [""])[0] == "1",
                    despertar=qs.get("despertar", [""])[0] == "1")
                return self._envia_json(codigo, cuerpo)
            if ruta == "/api/photoshop/capas":
                codigo, cuerpo = monitor.capas(
                    qs.get("doc", [""])[0],
                    fresco=qs.get("fresco", [""])[0] == "1",
                    despertar=qs.get("despertar", [""])[0] == "1")
                return self._envia_json(codigo, cuerpo)
            if ruta == "/api/photoshop/refresco":
                # 2.2: estado y capas en una sola entrada JSX.
                codigo, cuerpo = monitor.refresco(
                    qs.get("doc", [""])[0] or None,
                    fresco=qs.get("fresco", [""])[0] == "1",
                    despertar=qs.get("despertar", [""])[0] == "1",
                    actualizar=qs.get("actualizar", [""])[0] == "1")
                return self._envia_json(codigo, cuerpo)
            if ruta in ("/api/photoshop/miniatura",
                        "/api/photoshop/miniatura-capa",
                        "/api/photoshop/miniatura-mascara"):
                capa = qs.get("capa", [None])[0] \
                    if ruta.endswith(("-capa", "-mascara")) else None
                codigo, cuerpo, etag = monitor.miniatura(
                    qs.get("doc", [""])[0],
                    tam=qs.get("tam", ["480" if capa is None
                                        else "240"])[0],
                    capa_id=capa,
                    mascara=ruta.endswith("-mascara"),
                    despertar=qs.get("despertar", [""])[0] == "1",
                    solo_cache=qs.get("soloCache", [""])[0] == "1")
                if codigo == 200 and isinstance(cuerpo, bytes):
                    if etag and (self.headers.get("If-None-Match")
                                 or "").strip() == etag:
                        return self._envia_304(etag)
                    return self._envia(200, cuerpo, "image/jpeg",
                                       etag=etag)
                return self._envia_json(codigo, cuerpo)
            return self._envia_json(404, {"ok": False,
                                          "msg": "no encontrado"})
        if ruta in ("/", "/editor"):
            return self._archivo("editor.html", "text/html; charset=utf-8")
        if ruta == "/panel":
            return self._archivo("panel.html", "text/html; charset=utf-8")
        if ruta == "/icons.js":
            return self._archivo("icons.js", "text/javascript; charset=utf-8")
        if ruta == "/iconos-nuevos.js":
            return self._archivo("iconos-nuevos.js",
                                 "text/javascript; charset=utf-8")
        if ruta.startswith("/static/"):
            nombre = os.path.basename(ruta)
            tipo = "text/javascript; charset=utf-8" if nombre.endswith(".js") else "text/plain"
            return self._archivo(nombre, tipo)
        return self._envia_json(404, {"ok": False, "msg": "no encontrado"})

    def _archivo(self, nombre, tipo):
        p = os.path.join(STATIC, nombre)
        if not os.path.exists(p):
            return self._envia_json(404, {"ok": False, "msg": "falta " + nombre})
        # 1.9.1 (punto 11): ETag fuerte = SHA-256 del contenido; si
        # el navegador revalida con el mismo, 304 sin cuerpo.
        with open(p, "rb") as f:
            contenido = f.read()
        etag = '"%s"' % hashlib.sha256(contenido).hexdigest()
        if (self.headers.get("If-None-Match") or "").strip() == etag:
            return self._envia_304(etag)
        return self._envia(200, contenido, tipo, etag=etag)

    # Endpoints de administración (1.7.9): exigen el token del editor.
    RUTAS_ADMIN = ("/api/dispositivos/revocar", "/api/dispositivos/regenerar-codigo",
                   "/api/autoinicio", "/api/config", "/api/buscar-ruta",
                   "/api/emparejar-ventana",
                   "/api/actualizacion/buscar",
                   "/api/actualizacion/descargar",
                   "/api/actualizacion/ahora-no",
                   "/api/aviso-photoshop/quitar")

    def do_POST(self):
        ruta = urlparse(self.path).path
        if ruta == "/api/emparejar":
            datos, err, msg_err = self._lee_json()
            if err is not None:
                return self._envia_json(err, {"ok": False, "msg": msg_err})
            # La única puerta de entrada: el código de 6 dígitos que el
            # editor de la PC enseña. Desde la 1.7.9 (auditoría B1)
            # hay freno, compartido con el emparejamiento por
            # Bluetooth: a los 10 códigos fallidos seguidos, pausa de
            # 60 s que se dobla en cada ronda (durante la pausa ni el
            # código bueno entra). El código sigue siendo permanente:
            # ni caduca ni se regenera solo, y el editor puede
            # regenerarlo a mano cuando quiera, como siempre.
            # 1.9.2 (punto 2, modo emparejar): sin la ventana abierta
            # desde el editor, ni se mira el código: «pausado» claro.
            if emparejar_quedan() <= 0:
                return self._envia_json(403, {"ok": False, "pausado": True,
                                              "msg": MSG_EMPAREJAR_PAUSADO})
            quedan = freno_activo()
            if quedan > 0:
                return self._envia_json(403, {"ok": False, "msg": msg_pausa_emparejar(quedan)})
            # 1.9.1 (punto 2, solo esto): la comparación del código
            # va con compare_digest, como ya iban los hash de token;
            # por Bluetooth, lo mismo (en atender_bt).
            if not secrets.compare_digest(str(datos.get("codigo", "")).strip(),
                                          str(DISPOSITIVOS.get("codigo", ""))):
                freno_registra_fallo()
                return self._envia_json(403, {"ok": False, "msg": "código de emparejamiento incorrecto"})
            freno_registra_acierto()
            token = crear_token(datos.get("nombre", "Teléfono"))
            anota("Teléfono emparejado: " + str(datos.get("nombre", "Teléfono")))
            return self._envia_json(200, {"ok": True, "token": token})
        # 1.7.9 (auditoría A4): en las rutas con token, la autorización
        # se comprueba ANTES de leer el cuerpo: nadie sin permiso hace
        # que el servidor lea y descarte hasta 16 MB por petición.
        # Como el cuerpo no se consume en estos dos rechazos, la
        # conexión se cierra tras la respuesta para que los bytes que
        # queden no ensucien la siguiente petición de la misma
        # conexión.
        if not self._autorizado():
            self.close_connection = True
            return self._sin_permiso()
        if ruta in self.RUTAS_ADMIN and not self._es_editor():
            self.close_connection = True
            return self._envia_json(403, {"ok": False,
                                          "msg": "esa operación es solo del editor de esta PC"})
        datos, err, msg_err = self._lee_json()
        if err is not None:
            return self._envia_json(err, {"ok": False, "msg": msg_err})
        if ruta == "/api/actualizacion/buscar":
            # «Buscar actualización» a mano: comprueba ahora mismo.
            return self._envia_json(200, _act_comprobar(forzar=True))
        if ruta == "/api/actualizacion/descargar":
            # Su toque de «Descargar ahora»: baja el instalador de
            # la Release comprobada y lo abre. Nada sin este toque.
            return self._envia_json(200, _act_descargar())
        if ruta == "/api/actualizacion/ahora-no":
            return self._envia_json(200, _act_ahora_no())
        if ruta == "/api/aviso-photoshop/quitar":
            # Su toque de «Quitar aviso de Photoshop»: escribe
            # WarnRunningScripts 0 con copia de seguridad. Solo
            # editor (RUTAS_ADMIN).
            return self._envia_json(200, quitar_aviso_photoshop())
        if ruta == "/api/dispositivos/revocar":
            objetivo = str(datos.get("id", ""))
            # 1.9.1 (punto 7): la sustitución de la lista también va
            # con el candado de dispositivos.
            with candado_dispositivos:
                antes = len(DISPOSITIVOS.get("lista", []))
                DISPOSITIVOS["lista"] = [d for d in DISPOSITIVOS.get("lista", [])
                                         if str(d.get("id")) != objetivo or d.get("editor")]
                cambio = len(DISPOSITIVOS["lista"]) != antes
            if cambio:
                guardar_dispositivos()
                anota("Dispositivo revocado desde el editor")
            return self._envia_json(200, {"ok": True})
        if ruta == "/api/dispositivos/regenerar-codigo":
            with candado_dispositivos:
                DISPOSITIVOS["codigo"] = "%06d" % secrets.randbelow(1000000)
            guardar_dispositivos()
            anota("Código de emparejamiento regenerado")
            return self._envia_json(200, {"ok": True, "codigo": DISPOSITIVOS["codigo"]})
        if ruta == "/api/emparejar-ventana":
            # 1.9.2 (punto 2): el botón «Permitir emparejar» del
            # editor abre la ventana (120 s por omisión); se cierra
            # sola al pasar el tiempo. Solo editor (RUTAS_ADMIN).
            quedan = abrir_ventana_emparejar(datos.get("segundos", VENTANA_EMPAREJAR_S))
            anota("Ventana de emparejamiento abierta desde el editor")
            return self._envia_json(200, {"ok": True, "quedan": quedan})
        if ruta == "/api/autoinicio":
            # Inicio con Windows (1.7.7): crea o quita el acceso
            # directo de la carpeta de Inicio. El estado que se
            # contesta es el real (si el acceso directo existe).
            # 1.9.3: el mismo endpoint guarda además el ajuste
            # «Iniciar minimizado en la bandeja» (campo «minimizado»),
            # que persiste en su archivo aunque el autoinicio no se
            # toque. Cada campo se aplica solo si viene en el cuerpo.
            hecho, msg = True, ""
            if "minimizado" in datos:
                fijar_arranque_minimizado(bool(datos.get("minimizado")))
                registra_servidor("Iniciar minimizado en la bandeja %s" % (
                    "activado" if arranque_minimizado() else "desactivado"))
            if "activo" in datos:
                activo = bool(datos.get("activo"))
                hecho, msg = autoinicio_fijar(activo)
                registra_servidor("Inicio con Windows %s%s" % (
                    "activado" if activo else "desactivado",
                    "" if hecho else " — no se pudo: " + msg))
            elif autoinicio_estado():
                # 1.9.3: si el autoinicio ya estaba puesto por una
                # versión anterior, su acceso directo no trae la
                # marca de arranque y «minimizado» no podría
                # funcionar: se renueva solo, sin que Liesky tenga
                # que apagar y encender el ajuste.
                autoinicio_fijar(True)
            return self._envia_json(200, {"ok": hecho, "activo": autoinicio_estado(),
                                          "minimizado": arranque_minimizado(), "msg": msg})
        if ruta == "/api/config":
            global CONFIG
            nueva = datos.get("config") or datos
            if not isinstance(nueva, dict) or "pages" not in nueva:
                return self._envia_json(400, {"ok": False, "msg": "configuración no válida"})
            nueva.pop("_fg", None)  # dato en vivo, no se guarda
            migrar_iconos_pack(nueva)  # 2.0: claves pack: viejas fuera
            nueva.pop("_vals", None)  # idem
            # Touch: si quien guarda no conoce la clave «touch»
            # (un editor anterior), la personalización de Touch se
            # conserva; si la trae, se normaliza antes de guardar.
            if photoshop_monitor is not None:
                if "touch" in nueva:
                    nueva["touch"] = \
                        photoshop_monitor.normalizar_config_touch(
                            nueva.get("touch"), CONFIG.get("touch"))
                elif isinstance(CONFIG.get("touch"), dict):
                    nueva["touch"] = CONFIG["touch"]
            # 1.9.3 (punto 1): todo botón guardado lleva su «id»
            # estable: los que el editor acaba de crear y las copias
            # de otros botones reciben el suyo aquí, para que el
            # teléfono pueda referirse a ellos al tocarlos.
            asegurar_ids_botones(nueva)
            with candado_config:
                # Control de versiones (1.7): si quien guarda trae una _rev
                # más vieja que la del servidor, otro editor ya cambió la
                # configuración: se avisa con 409 en vez de pisarla en silencio.
                # Quien no manda _rev (una copia restaurada, un cliente viejo)
                # se acepta como hasta ahora.
                rev_cliente = nueva.get("_rev")
                rev_servidor = int(CONFIG.get("_rev", 1))
                if rev_cliente is not None:
                    try:
                        rev_cliente = int(rev_cliente)
                    except Exception:
                        rev_cliente = rev_servidor
                    if rev_cliente < rev_servidor:
                        return self._envia_json(409, {"ok": False, "conflicto": True, "rev": rev_servidor,
                                                      "msg": "otro editor cambió la configuración (rev %d); se recarga para no pisar su trabajo" % rev_servidor})
                CONFIG = nueva
                guardar_config(subir_rev=True)
                anota("Configuración guardada desde el editor (rev %d)" % CONFIG["_rev"])
                return self._envia_json(200, {"ok": True, "rev": CONFIG["_rev"]})
        if ruta.startswith("/api/photoshop/") or \
                ruta == "/api/touch/config":
            # iMandro Touch: la autorización ya se comprobó arriba
            # (mismo token que /api/tap). Operaciones identificadas;
            # el servidor construye el JSX, nunca viene del cliente.
            monitor = monitor_touch()
            if monitor is None:
                return self._envia_json(503, {
                    "ok": False,
                    "msg": "el monitor de Photoshop no está disponible "
                           "en esta instalación"})
            if ruta == "/api/touch/config":
                cfg_touch = guardar_touch_config(
                    datos.get("touch") or datos)
                anota("Personalización de Touch guardada")
                cuerpo = {"ok": True, "touch": cfg_touch}
                cuerpo.update(cfg_touch)
                return self._envia_json(200, cuerpo)
            operaciones = {
                "/api/photoshop/seleccionar": monitor.seleccionar,
                "/api/photoshop/visibilidad": monitor.visibilidad,
                "/api/photoshop/eliminar": monitor.eliminar,
                "/api/photoshop/capa": monitor.capa_propiedades,
                "/api/photoshop/mascara": monitor.mascara_accion,
                "/api/photoshop/deshacer": monitor.deshacer,
                "/api/photoshop/colores": monitor.colores,
                "/api/photoshop/herramienta": monitor.herramienta,
            }
            if ruta in operaciones:
                codigo, cuerpo = operaciones[ruta](datos)
                return self._envia_json(codigo, cuerpo)
            if ruta == "/api/photoshop/accion":
                # 2.1: un acceso rápido de Touch tampoco despierta
                # Photoshop minimizado sin avisar antes en la
                # tablet (los botones del teléfono, /api/tap, no
                # cambian: él los toca a propósito).
                if ventana_minimizada_photoshop() \
                        and not datos.get("despertar"):
                    return self._envia_json(409, {
                        "ok": False, "minimizado": True,
                        "msg": "Photoshop está minimizado; no se "
                               "ha hecho nada para no traerlo al "
                               "frente sin avisar"})
                accion, error = accion_touch_por_id(datos)
                if error is not None:
                    return self._envia_json(error[0], error[1])
                ok, msg = ejecutar(accion)
                monitor.tras_accion_existente()
                return self._envia_json(200, {"ok": ok, "msg": msg})
            return self._envia_json(404, {"ok": False,
                                          "msg": "no encontrado"})
        if ruta == "/api/tap":
            # 1.9.3 (punto 1): el teléfono manda solo la referencia
            # del botón {pagina, boton} y el _rev de la configuración
            # que usó; la acción la busca el servidor en la suya. La
            # acción cruda solo se acepta con el token del editor (el
            # «Probar ahora» del editor sigue como siempre); con un
            # token de emparejamiento se rechaza con el aviso de
            # versión, que es lo que recibe un panel de la 1.9.2
            # contra este servidor: un rechazo claro, no un fallo mudo.
            if datos.get("action"):
                if not self._es_editor():
                    return self._envia_json(403, {"ok": False, "msg": MSG_TAP_VERSION})
                ok, msg = ejecutar(datos.get("action") or {})
                return self._envia_json(200, {"ok": ok, "msg": msg})
            accion, error = accion_por_referencia(datos)
            if error is not None:
                return self._envia_json(error[0], error[1])
            ok, msg = ejecutar(accion)
            return self._envia_json(200, {"ok": ok, "msg": msg})
        if ruta == "/api/audio":
            # Etapa 3: acciones de audio, brillo y No molestar (ver
            # _audio_accion). La autorización ya se comprobó arriba,
            # como en /api/tap: vale cualquier token autorizado.
            codigo, cuerpo = _audio_accion(datos)
            return self._envia_json(codigo, cuerpo)
        if ruta == "/api/abrir-editor":
            # 1.9.3 (punto 1): «Editar en la PC» del menú del teléfono.
            # La orden no lleva ninguna acción: el servidor abre SU
            # editor, como hace la bandeja. Vale para cualquier token
            # autorizado (no es una ruta de administración).
            abrir_editor()
            anota("Editor abierto a petición de un teléfono")
            return self._envia_json(200, {"ok": True, "msg": ""})
        if ruta == "/api/buscar-ruta":
            ok, elegida, msg = buscar_ruta(datos.get("modo", "programa"))
            return self._envia_json(200, {"ok": ok, "ruta": elegida, "msg": msg})
        return self._envia_json(404, {"ok": False, "msg": "no encontrado"})


# ------------------------------------- sesión, cierre y vigilante (2.5 corr.)
def _escribir_json_seguro(ruta, datos):
    try:
        tmp = ruta + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False)
        os.replace(tmp, ruta)
        return True
    except Exception:
        return False


def _leer_json_seguro(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
        return datos if isinstance(datos, dict) else None
    except Exception:
        return None


def marcar_cierre_querido(motivo, pid=None):
    """Deja la marca de que este cierre lo pidió el usuario (bandeja)
    o el instalador: el vigilante no levanta nada tras ella."""
    _escribir_json_seguro(ARCHIVO_CIERRE_QUERIDO, {
        "pid": os.getpid() if pid is None else pid,
        "motivo": motivo,
        "cuando": time.strftime("%Y-%m-%d %H:%M:%S")})


def _cierre_querido_para(pid):
    marca = _leer_json_seguro(ARCHIVO_CIERRE_QUERIDO)
    if not marca:
        return None
    if marca.get("pid") in (0, pid):
        return marca
    return None


def _pid_vivo(pid):
    if not pid:
        return False
    if ES_WINDOWS:
        try:
            kernel32 = _kernel32()
            handle = kernel32.OpenProcess(0x1000, False, int(pid))
            if not handle:
                return False
            kernel32.CloseHandle(handle)
            return True
        except Exception:
            return False
    try:
        os.kill(int(pid), 0)
        return True
    except Exception:
        return False


def _anotar_sesion_y_revisar_anterior():
    """Al arrancar: si la sesión anterior quedó sin cierre querido
    y su proceso ya no vive, queda escrito en servidor.log (con su
    hora de arranque) que terminó desde fuera o se cayó. Después
    se anota esta sesión y se retira la marca de cierre querido
    vieja, para que el vigilante de ESTA sesión no la confunda."""
    anterior = _leer_json_seguro(ARCHIVO_SESION)
    if anterior and anterior.get("pid") not in (None, os.getpid()):
        if not _cierre_querido_para(anterior.get("pid")) and \
                not _pid_vivo(anterior.get("pid")):
            registra_servidor(
                "La sesión anterior (pid %s, arrancó %s) terminó SIN "
                "cierre querido: la cerraron desde fuera (otro "
                "instalador, Administrador de tareas…) o se cayó. "
                "Si coincide con instalar otra aplicación, fue eso."
                % (anterior.get("pid"), anterior.get("inicio", "?")))
    try:
        os.remove(ARCHIVO_CIERRE_QUERIDO)
    except Exception:
        pass
    _escribir_json_seguro(ARCHIVO_SESION, {
        "pid": os.getpid(), "version": VERSION,
        "inicio": time.strftime("%Y-%m-%d %H:%M:%S")})


def _lanzar_vigilante():
    """Levanta el vigilante de esta sesión (proceso aparte, mismo
    servidor.py con --vigilante <pid>). Solo Windows: es donde el
    servidor vive en la bandeja y donde lo pueden cerrar desde
    fuera. Si no arranca, el servidor sigue como siempre."""
    if not ES_WINDOWS:
        return
    if os.environ.get("IMANDRO_SIN_VIGILANTE") == "1":
        return
    try:
        subprocess.Popen(
            [sys.executable, os.path.abspath(__file__),
             "--vigilante", str(os.getpid())],
            cwd=BASE, env=dict(os.environ, IMANDRO_NO_ABRIR="1"),
            creationflags=SIN_VENTANA)
    except Exception as e:
        registra_servidor("Vigilante no arrancó (%s); el servidor "
                          "sigue sin él." % e)


def _modo_vigilante(pid):
    """Vigila al servidor <pid>: si muere sin cierre querido, lo
    levanta solo (con espera creciente y tope de levantadas por
    hora, para no entrar en bucle si algo lo mata siempre). Si el
    cierre fue querido (bandeja o instalador), se retira en
    silencio. Cada levantada queda en servidor.log."""
    esperas = [5, 15, 30, 60, 120]
    levantadas = []
    actual = pid
    while True:
        while _pid_vivo(actual):
            if _cierre_querido_para(actual):
                return 0
            time.sleep(2)
        marca = _cierre_querido_para(actual)
        if marca:
            registra_servidor(
                "Vigilante: cierre querido (%s); no levanto nada."
                % marca.get("motivo", "sin motivo"))
            return 0
        ahora = time.time()
        levantadas = [t for t in levantadas if ahora - t < 3600]
        if len(levantadas) >= len(esperas):
            registra_servidor(
                "Vigilante: el servidor murió %d veces en una hora "
                "sin cierre querido; dejo de levantarlo para no "
                "pelear con lo que lo cierra. Ábrelo a mano y mira "
                "servidor.log." % len(levantadas))
            return 0
        espera = esperas[len(levantadas)]
        registra_servidor(
            "Vigilante: el servidor (pid %s) murió sin cierre "
            "querido; lo levanto solo en %d s." % (actual, espera))
        time.sleep(espera)
        if _cierre_querido_para(actual):
            return 0
        try:
            proc = subprocess.Popen(
                [sys.executable, os.path.abspath(__file__)],
                cwd=BASE, env=dict(os.environ, IMANDRO_NO_ABRIR="1"),
                creationflags=SIN_VENTANA if ES_WINDOWS else 0)
        except Exception as e:
            registra_servidor("Vigilante: no pude levantarlo (%s)." % e)
            return 0
        levantadas.append(time.time())
        actual = proc.pid
        registra_servidor(
            "Vigilante: servidor levantado (pid %s)." % actual)

# ------------------------------------------------- control del servidor
# Desde la 1.7 el servidor HTTP se puede detener, iniciar y reiniciar sin
# cerrar el programa: lo pide la bandeja del sistema («Detener el
# servidor» deja iMandro en la bandeja sin servir; «Iniciar» lo levanta
# otra vez). El bucle supervisor vive en el hilo principal y el servidor
# en un hilo hijo; fuera de la bandeja nadie nota la diferencia.
estado_srv = {"servidor": None, "corriendo": False, "quiero": True, "salir": False,
              # 1.9.1: True solo cuando la salida la pidió «Cerrar
              # iMandro» de la bandeja (srv_cerrar): entonces, al
              # terminar el bucle, se cierra también la ventana del
              # editor. El puerto ocupado pone «salir» sin esto.
              "cerrar_todo": False}

def _bucle_servidor():
    while not estado_srv["salir"]:
        if estado_srv["quiero"]:
            try:
                srv = ThreadingHTTPServer(("0.0.0.0", PUERTO), Manejador)
            except OSError:
                # El puerto ya está ocupado: casi seguro hay otro iMandro
                # corriendo en esta PC. No se levanta un segundo servidor.
                print("[iMandro] El puerto %d ya está en uso: parece que iMandro "
                      "ya está abierto. No se abre otra copia." % PUERTO, flush=True)
                registra_servidor("El puerto %d ya está en uso; no se levanta "
                                  "un segundo servidor." % PUERTO)
                estado_srv["salir"] = True
                # 1.9.1 (punto 9a): la bandeja retira su icono
                # (NIM_DELETE) antes de que el proceso salga: no
                # queda un icono fantasma señalando a un iMandro
                # que no llegó a arrancar. La ventana del editor
                # NO se toca: puede ser de la copia que sigue viva.
                try:
                    import bandeja as _bandeja_mod
                    if _bandeja_mod.retirar_icono():
                        registra_servidor("Bandeja: el icono se retiró "
                                          "al terminar por el puerto ocupado.")
                except Exception:
                    pass
                break
            estado_srv["servidor"] = srv
            estado_srv["corriendo"] = True
            t = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.25}, daemon=True)
            t.start()
            while not estado_srv["salir"] and estado_srv["quiero"]:
                if not t.is_alive():
                    registra_servidor(
                        "El servidor HTTP se cayó solo; lo levanto "
                        "otra vez en el mismo puerto.")
                    break
                time.sleep(0.2)
            try: srv.shutdown()
            except Exception: pass
            try: srv.server_close()
            except Exception: pass
            estado_srv["servidor"] = None
            estado_srv["corriendo"] = False
        else:
            time.sleep(0.2)

def srv_detener():
    registra_servidor("Bandeja: «Detener el servidor» (cierre "
                      "querido del servidor; iMandro queda en la "
                      "bandeja).")
    estado_srv["quiero"] = False

def srv_iniciar():
    registra_servidor("Bandeja: «Iniciar el servidor».")
    estado_srv["quiero"] = True

def srv_reiniciar():
    """Detiene y vuelve a levantar el servidor, sin bloquear a quien llama
    (la bandeja sigue atendiendo su menú mientras tanto)."""
    registra_servidor("Bandeja: «Reiniciar el servidor».")
    def pasos():
        estado_srv["quiero"] = False
        for _ in range(50):
            if estado_srv["servidor"] is None:
                break
            time.sleep(0.1)
        if not estado_srv["salir"]:
            estado_srv["quiero"] = True
    threading.Thread(target=pasos, daemon=True).start()

def srv_cerrar():
    registra_servidor("Bandeja: «Cerrar iMandro» (cierre querido; "
                      "el vigilante no lo levanta).")
    marcar_cierre_querido("bandeja: Cerrar iMandro")
    estado_srv["quiero"] = False
    estado_srv["salir"] = True
    # 1.9.1 (punto 9b): esta salida es «Cerrar iMandro» de la bandeja:
    # al terminar el bucle se cierra también la ventana del editor.
    estado_srv["cerrar_todo"] = True

_mutex_unico = None  # se guarda para que Windows no lo libere al salir

def _instancia_unica():
    """Instancia única (1.7, solo Windows): un mutex con nombre hace de
    candado. Si ya existe, hay otro iMandro corriendo: se abre su editor
    en el navegador y esta copia se cierra sin levantar un segundo
    servidor en el mismo puerto. Fuera de Windows devuelve True siempre
    (el propio puerto ocupado hace de segunda barrera en el bucle).
    1.9.1 (punto 4 de la revisión): el kernel32 sale de _kernel32()
    (WinDLL con use_last_error=True y el prototipo de CreateMutexW
    declarado, con restype HANDLE de 64 bits). Antes era
    ctypes.windll sin firma: el error 183 se leía de un canal que no
    era fiable y el handle volvía como int de 32 bits. «Se abre su
    editor»: abrir_editor() enseña el editor DE LA COPIA QUE YA
    CORRE — esta copia no levanta servidor, así que la ventana o el
    navegador que se abren hablan con la primera."""
    global _mutex_unico
    if not ES_WINDOWS:
        return True
    try:
        kernel32 = _kernel32()
        kernel32.SetLastError(0)
        _mutex_unico = kernel32.CreateMutexW(None, False, "iMandro-Servidor-Unico")
        if not _mutex_unico:
            return True
        if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
            print("[iMandro] Ya hay un iMandro abierto en esta PC: se abre su editor.", flush=True)
            abrir_editor()
            return False
    except Exception:
        return True
    return True

def abrir_editor_navegador():
    try:
        if ES_WINDOWS: os.startfile("http://localhost:%d" % PUERTO)  # noqa: S606
    except Exception:
        pass

def abrir_editor():
    """Abre el editor en la VENTANA PROPIA de iMandro (aplicacion.py,
    1.7.4); si el lanzador no está o no arranca, cae al navegador de
    siempre. Lo usan el arranque, la instancia única y la bandeja
    («Abrir» y el doble clic)."""
    if ES_WINDOWS:
        lanzador = os.path.join(BASE, "aplicacion.py")
        if os.path.exists(lanzador):
            try:
                subprocess.Popen([sys.executable, lanzador], cwd=BASE,
                                 env=dict(os.environ, IMANDRO_DESDE_SERVIDOR="1"),
                                 creationflags=SIN_VENTANA)
                return
            except Exception:
                pass
    abrir_editor_navegador()

def estado_bandeja():
    """El estado real de la bandeja del sistema, que lleva bandeja.py:
    el editor lo enseña tal cual («Bandeja: activa» / «Bandeja: no
    disponible») en vez de prometerla a ciegas."""
    try:
        import bandeja
        estado = dict(bandeja.ESTADO)
        if not ES_WINDOWS and estado["detalle"] == "sin iniciar":
            estado["detalle"] = "la bandeja solo existe en Windows"
        return estado
    except Exception as e:
        return {"activa": False, "detalle": "no disponible (%s)" % e, "actualizado": ""}

# ---------- Inicio con Windows (1.7.7, opcional y apagado de fábrica) ----------
def _ruta_acceso_inicio():
    """El acceso directo «iMandro.lnk» en la carpeta de Inicio del
    usuario, o None fuera de Windows."""
    if not ES_WINDOWS:
        return None
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, "Microsoft", "Windows", "Start Menu",
                        "Programs", "Startup", "iMandro.lnk")

def autoinicio_estado():
    """El estado real: si el acceso directo existe o no. En no-Windows
    siempre apagado."""
    ruta = _ruta_acceso_inicio()
    return bool(ruta and os.path.isfile(ruta))

def _acceso_inicio_apunta_servidor():
    """True si el acceso directo de Inicio existe y aún apunta a
    servidor.py (el de antes de la 1.9.8): hay que reescribirlo para
    que el arranque de Windows abra la ventana propia
    (aplicacion.py). Se mira el .lnk como bytes: el destino va en
    UTF-16LE. Nunca lanza."""
    ruta = _ruta_acceso_inicio()
    if not ruta or not os.path.isfile(ruta):
        return False
    try:
        with open(ruta, "rb") as f:
            texto = f.read().decode("utf-16-le", errors="ignore")
        return "servidor.py" in texto and "aplicacion.py" not in texto
    except Exception:
        return False

def autoinicio_fijar(activo):
    """Crea o quita el acceso directo de la carpeta de Inicio: lanza
    «pythonw.exe aplicacion.py --inicio-windows» de ESTA instalación,
    para que iMandro se abra SOLO en su ventana propia al arrancar
    Windows, nada de navegador (1.9.8: antes apuntaba a servidor.py,
    que no abre nada y dejaba al usuario escribiendo la dirección a
    mano en el navegador). Con «Iniciar minimizado» activado,
    aplicacion.py no abre la ventana y el servidor queda en la
    bandeja. El .lnk se crea con PowerShell por su ruta completa y el
    script en Base64, como el resto del proyecto (WScript.Shell).
    Devuelve (hecho, mensaje). Fuera de Windows es un no-op seguro
    que contesta el estado como apagado."""
    if not ES_WINDOWS:
        return False, "solo funciona en Windows"
    ruta = _ruta_acceso_inicio()
    try:
        if not activo:
            if os.path.isfile(ruta):
                os.remove(ruta)
            return True, ""
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        pythonw = os.path.join(BASE, "python", "pythonw.exe")
        if not os.path.isfile(pythonw):
            pythonw = sys.executable
        # 1.9.8: el acceso directo apunta a la ventana propia
        # (aplicacion.py), nunca a servidor.py: la aplicación debe
        # abrirse SOLA en su ventana al arrancar Windows.
        aplicacion = os.path.join(BASE, "aplicacion.py")

        def esc(s):
            return s.replace("'", "''")
        # 1.9.3: el acceso directo trae la marca «--inicio-windows»
        # en los argumentos: es como aplicacion.py distingue, al
        # arrancar, que viene del arranque de Windows y no de un
        # doble clic a mano (para «Iniciar minimizado»).
        script = ("$s = New-Object -ComObject WScript.Shell; "
                  "$l = $s.CreateShortcut('%s'); "
                  "$l.TargetPath = '%s'; "
                  "$l.Arguments = '\"%s\" --inicio-windows'; "
                  "$l.WorkingDirectory = '%s'; "
                  "$l.Description = 'iMandro (arranque con Windows)'; "
                  "$l.Save()") % (esc(ruta), esc(pythonw), esc(aplicacion), esc(BASE))
        codificado = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
        r = subprocess.run([_ruta_powershell(), "-NoProfile", "-EncodedCommand", codificado],
                           capture_output=True, timeout=20, creationflags=SIN_VENTANA)
        if r.returncode != 0:
            return False, "Windows no creó el acceso directo"
        if not os.path.isfile(ruta):
            return False, "no se creó el acceso directo"
        return True, ""
    except Exception as e:
        return False, str(e)

# ---------- Iniciar minimizado en la bandeja (1.9.3) ----------
_arranque = {"minimizado": False}

def cargar_arranque():
    """Lee imandro-arranque.json (el ajuste «Iniciar minimizado»).
    Con la red de siempre: si el archivo está dañado se conserva
    renombrado «.corrupta-<fecha>», se avisa en servidor.log y se
    sigue con el valor de fábrica (apagado). Sin archivo, apagado."""
    global _arranque
    _arranque = {"minimizado": False}
    if not os.path.exists(ARCHIVO_ARRANQUE):
        return
    try:
        with open(ARCHIVO_ARRANQUE, encoding="utf-8") as f:
            datos = json.load(f)
        if isinstance(datos, dict):
            _arranque["minimizado"] = bool(datos.get("minimizado"))
    except Exception as e:
        try:
            os.replace(ARCHIVO_ARRANQUE,
                       ARCHIVO_ARRANQUE + ".corrupta-" + time.strftime("%Y%m%d-%H%M%S"))
        except Exception:
            pass
        registra_servidor("AVISO: el archivo de arranque estaba dañado "
                          "(%s); se sigue con «Iniciar minimizado» "
                          "apagado." % e)

def guardar_arranque():
    """Guardado atómico (temporal + renombrar) con copia .bak, como
    la configuración."""
    if os.path.exists(ARCHIVO_ARRANQUE):
        try:
            shutil.copyfile(ARCHIVO_ARRANQUE, ARCHIVO_ARRANQUE + ".bak")
        except Exception:
            pass
    tmp = ARCHIVO_ARRANQUE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(_arranque, f, ensure_ascii=False)
        f.flush()
        try:
            os.fsync(f.fileno())
        except Exception:
            pass
    os.replace(tmp, ARCHIVO_ARRANQUE)

def arranque_minimizado():
    return bool(_arranque.get("minimizado"))

def fijar_arranque_minimizado(valor):
    _arranque["minimizado"] = bool(valor)
    guardar_arranque()
    return arranque_minimizado()

def debe_abrir_editor_al_arrancar(argv=None, entorno=None):
    """La decisión de abrir el editor al arrancar el servidor,
    separada para poder probarla sin Windows: se abre como siempre
    SALVO que el arranque sea el de Windows (la marca
    «--inicio-windows» del acceso directo de Inicio) con «Iniciar
    minimizado» activado y el autoinicio puesto — entonces iMandro
    se queda en la bandeja, con el servidor funcionando. El arranque
    a mano (la ventana, el acceso directo del escritorio) no trae la
    marca y se comporta como siempre; IMANDRO_NO_ABRIR (la ventana
    propia ya abierta manda ella) sigue mandando sobre todo."""
    argv = sys.argv if argv is None else argv
    entorno = os.environ if entorno is None else entorno
    if entorno.get("IMANDRO_NO_ABRIR") == "1":
        return False
    if "--inicio-windows" in argv and arranque_minimizado() and autoinicio_estado():
        return False
    return True

def _anotar_bandeja():
    """Escribe en servidor.log cómo quedó la bandeja al arrancar: es
    el dato que faltaba cuando el icono no aparecía y nadie sabía por
    qué (1.7.7). La bandeja corre en su propio hilo; se le dan unos
    segundos y se anota su estado real."""
    time.sleep(3)
    try:
        est = estado_bandeja()
        registra_servidor("Bandeja al arrancar: %s (%s)" % (
            "activa" if est.get("activa") else "no disponible",
            est.get("detalle", "")))
    except Exception:
        pass

def _acciones_bandeja():
    """Lo que la bandeja del sistema (bandeja.py) puede pedir y mirar."""
    def estado():
        detalle = "protocolo %d" % PROTOCOLO
        if estado_bt.get("activo"):
            detalle += " · Bluetooth: %d conectado(s)" % estado_bt.get("conectados", 0)
        return {"corriendo": bool(estado_srv["corriendo"]), "detalle": detalle}
    def dispositivos():
        salida = []
        ahora = time.time()
        # 1.9.1 (punto 7): foto de la lista bajo el candado; el bucle
        # de abajo lee campos que token_valido puede estar tocando.
        with candado_dispositivos:
            lista = list(DISPOSITIVOS.get("lista", []))
        for d in lista:
            if d.get("editor"):
                continue
            activo = False
            try:
                ult = time.mktime(time.strptime(d.get("ultimo", ""), "%Y-%m-%d %H:%M"))
                activo = (ahora - ult) < 600
            except Exception:
                pass
            salida.append({"nombre": d.get("nombre", "Teléfono"),
                           "detalle": "activo hace poco" if activo else ("último uso: " + (d.get("ultimo") or "—"))})
        return salida
    return {"abrir_editor": abrir_editor, "estado": estado,
            "dispositivos": dispositivos, "reiniciar": srv_reiniciar,
            "detener": srv_detener, "iniciar": srv_iniciar, "cerrar": srv_cerrar}

def main():
    if not _instancia_unica():
        registra_servidor("Arranque cancelado: ya hay un iMandro abierto "
                          "en esta PC.")
        return
    registra_servidor("Servidor iMandro v%s arrancando (puerto %d, "
                      "pid %d)." % (VERSION, PUERTO, os.getpid()))
    _anotar_sesion_y_revisar_anterior()
    # 1.7.9: si los datos son de una versión anterior, antes de
    # cargarlos y migrarlos queda su copia con sello «pre-<versión>».
    _copias_previas_actualizacion()
    cargar_config()
    cargar_dispositivos()
    cargar_arranque()
    # 1.9.8: el autoinicio ya no apunta a servidor.py (que no abre
    # nada) sino a la ventana propia (aplicacion.py). Si el acceso
    # directo es de antes y aún apunta al servidor, se reescribe una
    # sola vez para que el arranque de Windows abra la ventana.
    if ES_WINDOWS and autoinicio_estado() and _acceso_inicio_apunta_servidor():
        hecho, msg = autoinicio_fijar(True)
        registra_servidor("Autoinicio migrado a la ventana propia: %s"
                          % ("sí" if hecho else "no (%s)" % msg))
    threading.Thread(target=hilo_descubrimiento, daemon=True).start()
    threading.Thread(target=hilo_actualizacion, daemon=True).start()
    threading.Thread(target=hilo_bluetooth, daemon=True).start()
    threading.Thread(target=hilo_usb, daemon=True).start()
    ips = ips_locales()
    print("iMandro v%s · Creador: %s" % (VERSION, CREADOR), flush=True)
    print("Editor: http://localhost:%d  ·  En tu red: %s" %
          (PUERTO, ", ".join("http://%s:%d" % (ip, PUERTO) for ip in ips) or "—"), flush=True)
    if ES_WINDOWS:
        # Bandeja del sistema (1.7): si algo falla al crearla, el servidor
        # sigue igual; la bandeja nunca puede tumbar a iMandro.
        # 1.7.7: el import va DESPUÉS de meter BASE en sys.path (arriba):
        # con el Python embebido antes moría aquí en silencio.
        try:
            import bandeja
            # 1.9.1 (punto 9b): al salir del bucle por «Cerrar
            # iMandro», la bandeja dispara esta función registrada:
            # cerrar también la ventana del editor. La ventana es
            # otro proceso (aplicacion.py); se le pide que se cierre
            # mandándole WM_CLOSE a su ventana por el título. El
            # arranque normal no cambia: sin «Cerrar iMandro» esta
            # función nunca se invoca.
            def _al_cerrar_bandeja():
                if not estado_srv.get("cerrar_todo"):
                    return
                try:
                    user32 = _user32()
                    user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
                    user32.FindWindowW.restype = wintypes.HWND
                    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT,
                                                    wintypes.WPARAM, wintypes.LPARAM]
                    user32.PostMessageW.restype = wintypes.BOOL
                    hwnd_ventana = user32.FindWindowW(None, "iMandro — Editor")
                    if hwnd_ventana:
                        user32.PostMessageW(hwnd_ventana, 0x0010, 0, 0)  # WM_CLOSE
                        registra_servidor("Bandeja: «Cerrar iMandro» cerró "
                                          "también la ventana del editor.")
                except Exception:
                    pass
            bandeja.registrar_al_cerrar(_al_cerrar_bandeja)
            threading.Thread(target=bandeja.iniciar, args=(_acciones_bandeja(),),
                             kwargs={"icono": os.path.join(BASE, "icono.ico")}, daemon=True).start()
            threading.Thread(target=_anotar_bandeja, daemon=True).start()
        except Exception as e:
            print("[iMandro] Bandeja no disponible:", e, flush=True)
            registra_servidor("Bandeja: el módulo no cargó: %s" % e)
    if debe_abrir_editor_al_arrancar():
        def abre():
            time.sleep(1.0)
            abrir_editor()
        threading.Thread(target=abre, daemon=True).start()
    elif "--inicio-windows" in sys.argv and arranque_minimizado():
        # 1.9.3: arranque de Windows en modo minimizado: el servidor
        # queda funcionando y el icono en la bandeja, sin ventana.
        registra_servidor("Arranque con Windows en modo minimizado: "
                          "el editor no se abre; iMandro queda en la "
                          "bandeja.")
    registra_servidor("Servidor en marcha; editor en http://localhost:%d." % PUERTO)
    _lanzar_vigilante()
    try:
        _bucle_servidor()
    except KeyboardInterrupt:
        registra_servidor("Cierre por teclado (Ctrl+C).")
        marcar_cierre_querido("teclado: Ctrl+C")
        srv_cerrar()
    if estado_srv.get("cerrar_todo"):
        registra_servidor("Servidor cerrado por orden de la bandeja.")
    elif estado_srv.get("salir"):
        registra_servidor("Servidor terminado (puerto ocupado u "
                          "otra salida registrada arriba).")

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--vigilante":
        sys.exit(_modo_vigilante(int(sys.argv[2])))
    try:
        main()
    except Exception as e:
        registra_servidor("Fallo al arrancar: %r" % (e,))
        raise
