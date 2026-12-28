# -*- coding: utf-8 -*-
"""Monitor de Photoshop para iMandro Touch (2.5).

Responsabilidad única: construir los JSX clásicos de lectura y de las
operaciones permitidas, interpretar el JSON que Photoshop devuelve en
el «papelito con datos», mantener la caché en memoria (estado, capas,
miniaturas en disco) y validar los identificadores de sesión contra la
última lectura. No abre puertos ni conoce tokens: servidor.py enruta,
autoriza y le pasa el transporte JSX ya existente (extendido con
lectura JSON y cola con prioridad; ver ejecutar_jsx_con_datos()).

Reglas que cumple, de la especificación de Touch:
- JSX clásico solamente: nada de batchPlay, executeAsModal ni ratón.
- El cliente nunca manda JSX: pide operaciones identificadas y los
  scripts se construyen aquí, con los valores escapados.
- Sin sondeo continuo: se lee bajo demanda, con una caché corta que
  fusiona peticiones iguales y como máximo una lectura en curso; si
  Photoshop está ocupado (diálogo modal o un botón trabajando) el
  estado y las capas sirven su caché marcada «ocupado». Las
  miniaturas, en cambio, esperan su turno en cola (con plazo) en vez
  de fallar al instante, reintentan unas pocas veces si el transporte
  devuelve ocupado (los botones del teléfono mantienen la prioridad)
  y, si aun así no se pueden generar, sirven la última miniatura
  buena de ese documento y tamaño en vez de un hueco.
- Datos honestos: sin Photoshop, photoshop=False y listas vacías.
- Photoshop minimizado no se despierta (2.1): antes de mandar
  cualquier JSX se comprueba su ventana (ventana_minimizada, sin
  tocarla); si está minimizado y la petición no trae «despertar»
  (acción explícita confirmada en la tablet), no se manda nada: se
  sirve lo último leído con su hora y minimizado=True, y las
  operaciones contestan 409 minimizado para que Touch avise antes
  de traerlo al frente. Los botones del teléfono no pasan por
  aquí y no cambian.
- Refresco agrupado (2.2): estado y capas en UNA sola entrada JSX
  (jsx_refresco), para que entrar en Capas o tocar Actualizar no
  haga entrar dos veces a Photoshop. Las capas se leen sin activar
  nada cuando el documento pedido es el activo (el caso normal en
  Touch); si es otro, se activa y se vuelve al original dentro de
  la misma llamada y solo si cambió, porque los descriptores por
  índice (layerID, hasUserMask) son del documento activo y sin
  ellos las capas no tendrían id ni marca de máscara fiables. La
  selección capa a capa solo ocurre si la alineación por
  descriptores falla, y restaura la capa activa.
- Miniaturas sin parpadeo (2.2): la clave de máscara/capa ya no
  depende de la huella (historial) del documento entero, sino de
  la capa y su generación propia; editar en Photoshop no invalida
  todas las máscaras. Si una máscara se pinta en Photoshop, su
  miniatura puede quedar vieja hasta el Actualizar manual, que sí
  invalida las máscaras cuya huella registrada cambió. La
  miniatura de documento con soloCache sirve la última buena sin
  generar nada (navegar no duplica documentos); generar queda
  para Actualizar o para cuando no hay ninguna guardada.
- Capas como el panel de Photoshop (2.3): la lectura trae también
  el relleno (fillOpacity) y si la máscara de usuario está activa y
  enlazada (userMaskEnabled/userMaskLinked por descriptores, en la
  misma entrada JSX del refresco, sin entradas extra). El relleno
  se edita de verdad (capa.fillOpacity) y la respuesta devuelve el
  valor leído de vuelta. Activar/desactivar la máscara va por
  descriptor dirigido por layerID (sin cambiar la selección) y se
  verifica leyendo userMaskEnabled después: si Photoshop no lo
  aplica, se contesta el fallo y Touch conserva el valor anterior.
  Seleccionar la máscara selecciona su canal. Añadir máscara NO se
  intenta: esa vía por descriptor falló en el Photoshop real en el
  kit de viabilidad, así que se contesta 422 honesto sin mandar JSX.
- Actualizar ligero y cambios por capa (2.4, pedido de Liesky:
  «cada Actualizar parpadea porque lee todas las capas, y al
  cambiar el modo de fusión también parpadea por todas»): el
  refresco es una sola lectura corta de huella (documento activo,
  capas con id, nombre, visibilidad, opacidad/relleno/fusión,
  bloqueos, límites y máscara sí/no y su estado, sin miniaturas y
  sin seleccionar capa a capa salvo las que queden sin id). El
  servidor compara esa huella con lo último leído y contesta qué
  filas cambiaron, cuáles son nuevas y de cuáles hay que
  regenerar miniatura (solo esas); si nada cambió, sinCambios y
  Touch no rehace la lista ni pide ninguna miniatura. Cambiar
  fusión/opacidad/relleno/ojo/bloqueos/máscara aplica y confirma
  solo esa capa en la misma entrada JSX: ya no se invalida la
  lista entera ni las miniaturas de todas las capas (antes un
  cambio de fusión regeneraba cada miniatura visible, un
  duplicado y un parpadeo por capa). Si el historial del
  documento cambió pero ningún dato de capa cambió (pintó dentro
  de una capa), solo se regenera la miniatura de la capa activa
  y su máscara, que es donde se pinta; el resto se queda.
- Capas solo lista (2.5): Touch ya no pide miniaturas de capa ni
  de máscara ni enseña controles de máscara; entrar en Capas es
  una sola mirada corta (refresco) con 0 duplicados y 0
  miniaturas, y cambiar la fusión es 1 entrada que confirma solo
  esa capa. Los endpoints de miniatura de capa/máscara y de
  máscara se conservan por compatibilidad y regresión, sin uso
  en la cara Touch. Nada se instala dentro de Photoshop.
- Pincel solo lectura. Miniatura de máscara (2.1): duplicando la
  capa con su máscara a un documento temporal y copiando allí el
  canal máscara (la selección y los canales del original no se
  tocan); alternativa del kit de viabilidad solo si eso falla,
  guardando y restaurando la selección.
- Las recetas JSX (unidades en píxeles guardando y restaurando,
  layerID por descriptores, miniatura por duplicado fusionado,
  miniatura de capa duplicando a un temporal activando el origen,
  colores por DOM y pincel por currentToolOptions) son las probadas
  en el Photoshop real con el kit de viabilidad.
"""

import hashlib
import json
import os
import re
import threading
import time

# ------------------------------------------------------------------ JSX común
# Preludio de todos los cuerpos JSX del monitor. ExtendScript no trae
# JSON: el serializador propio (esc/J) es el del kit de viabilidad.
JSX_PRELUDIO = r"""
function esc(s){s=String(s);var o='';for(var i=0;i<s.length;i++){var c=s.charAt(i);
 if(c=='"')o+='\\"';else if(c=='\\')o+='\\\\';else if(c=='\n')o+='\\n';
 else if(c=='\r')o+='\\r';else if(c=='\t')o+='\\t';
 else if(s.charCodeAt(i)<32){var h=s.charCodeAt(i).toString(16);
  o+='\\u'+('0000'+h).substring(h.length);}else o+=c;}return o;}
function J(v){if(v===null||v===undefined)return 'null';
 var t=typeof v;
 if(t=='number'){if(v!=v||v==Infinity||v==-Infinity)return 'null';return String(v);}
 if(t=='boolean')return v?'true':'false';
 if(t=='string')return '"'+esc(v)+'"';
 if(v instanceof Array){var p=[];for(var i=0;i<v.length;i++)p.push(J(v[i]));
  return '['+p.join(',')+']';}
 var q=[];for(var k in v){if(v.hasOwnProperty(k))q.push('"'+esc(k)+'":'+J(v[k]));}
 return '{'+q.join(',')+'}';}
function intento(f){try{return f();}catch(e){return null;}}
function datoDesc(d,clave){try{var id=stringIDToTypeID(clave);
 if(!d.hasKey(id))return null;var t=d.getType(id);
 if(t==DescValueType.BOOLEANTYPE)return d.getBoolean(id);
 if(t==DescValueType.INTEGERTYPE)return d.getInteger(id);
 if(t==DescValueType.DOUBLETYPE)return d.getDouble(id);
 if(t==DescValueType.STRINGTYPE)return d.getString(id);
 if(t==DescValueType.UNITDOUBLE)return d.getUnitDoubleValue(id);
 if(t==DescValueType.ENUMERATEDTYPE)return typeIDToStringID(
  d.getEnumerationValue(id));
 return null;}catch(e){return null;}}
function docActivo(){try{return app.activeDocument;}catch(e){return null;}}
function indiceDeDoc(doc){for(var i=0;i<app.documents.length;i++){
 if(app.documents[i]==doc)return i;}return -1;}
function buscarDoc(indice,nombre){
 if(indice>=0&&indice<app.documents.length&&
    app.documents[indice].name==nombre)return app.documents[indice];
 var hallado=null,cuantos=0;
 for(var i=0;i<app.documents.length;i++){
  if(app.documents[i].name==nombre){hallado=app.documents[i];cuantos++;}}
 return cuantos==1?hallado:null;}
function idCapaActiva(){try{var r=new ActionReference();
 r.putProperty(charIDToTypeID('Prpr'),stringIDToTypeID('layerID'));
 r.putEnumerated(charIDToTypeID('Lyr '),charIDToTypeID('Ordn'),
  charIDToTypeID('Trgt'));
 return executeActionGet(r).getInteger(stringIDToTypeID('layerID'));}
 catch(e){return null;}}
function seleccionarCapaPorId(id){var r=new ActionReference();
 r.putIdentifier(charIDToTypeID('Lyr '),id);
 var d=new ActionDescriptor();
 d.putReference(charIDToTypeID('null'),r);
 d.putBoolean(charIDToTypeID('MkVs'),false);
 executeAction(charIDToTypeID('slct'),d,DialogModes.NO);
 return idCapaActiva()==id;}
function datosDocumento(doc,indice,activo){
 return {indice:indice,nombre:doc.name,
  ancho:intento(function(){return Math.round(doc.width.as('px'));}) ,
  alto:intento(function(){return Math.round(doc.height.as('px'));}) ,
  dpi:intento(function(){return doc.resolution;}),
  modo:intento(function(){return String(doc.mode);}),
  bits:intento(function(){return String(doc.bitsPerChannel);}),
  perfil:intento(function(){return doc.colorProfileName;}),
  guardado:intento(function(){return !!doc.saved;}),
  historial:intento(function(){return doc.historyStates.length;}),
  historialActivo:intento(function(){var hs=doc.historyStates;
   for(var i=0;i<hs.length;i++){if(hs[i]==doc.activeHistoryState)return i;}
   return -1;}),
  historialNombre:intento(function(){
   return doc.activeHistoryState.name;}),
  activo:!!activo};}
function leerColor(c){return intento(function(){
 var r=Math.round(c.rgb.red),g=Math.round(c.rgb.green),
     b=Math.round(c.rgb.blue);
 function hx(n){var s=n.toString(16);return s.length<2?'0'+s:s;}
 return '#'+hx(r)+hx(g)+hx(b);});}
function ponerColor(hex){var c=new SolidColor();
 c.rgb.red=parseInt(hex.substring(1,3),16);
 c.rgb.green=parseInt(hex.substring(3,5),16);
 c.rgb.blue=parseInt(hex.substring(5,7),16);return c;}
function leerPincel(){try{
 var r=new ActionReference();
 r.putProperty(charIDToTypeID('Prpr'),
  stringIDToTypeID('currentToolOptions'));
 r.putEnumerated(charIDToTypeID('capp'),charIDToTypeID('Ordn'),
  charIDToTypeID('Trgt'));
 var op=executeActionGet(r).getObjectValue(
  stringIDToTypeID('currentToolOptions'));
 var salida={diametro:null,dureza:null,
  opacidad:datoDesc(op,'opacity'),flujo:datoDesc(op,'flow')};
 try{var br=op.getObjectValue(stringIDToTypeID('brush'));
  salida.diametro=datoDesc(br,'diameter');
  salida.dureza=datoDesc(br,'hardness');}catch(e){}
 if(salida.diametro===null||!(salida.diametro>0))return null;
 return salida;}catch(e){return null;}}
function exportarJPEG(doc,ruta,anchoPx){
 if(anchoPx&&doc.width.as('px')>anchoPx){doc.resizeImage(
  UnitValue(anchoPx,'px'),null,72,ResampleMethod.BICUBIC);}
 var op=new JPEGSaveOptions();op.quality=8;
 op.embedColorProfile=false;
 op.formatOptions=FormatOptions.STANDARDBASELINE;
 doc.saveAs(new File(ruta),op,true,Extension.LOWERCASE);}
"""


def envolver_jsx_datos(cuerpo, ruta_papelito, plazo_ms):
    """Envuelve un cuerpo JSX del monitor (sentencias con «return»)
    para que Photoshop deje un papelito JSON {ok, datos|error} en
    ruta_papelito. Es la extensión de lectura del transporte: el
    papelito OK/ERROR de las acciones de siempre no se toca.

    - Unidades en píxeles y diálogos apagados durante el cuerpo,
      restaurando lo que hubiera (receta del kit de viabilidad).
    - Plazo de caducidad: si el script queda esperando detrás de un
      diálogo modal y Photoshop lo ejecuta tarde, al arrancar ve que
      su plazo venció y NO hace nada (deja {ok:false, caducado:true}).
      Así una operación pedida hace rato nunca se aplica de sorpresa
      al cerrar el diálogo."""
    ruta_js = ruta_papelito.replace("\\", "/").replace("'", "\\'")
    return (JSX_PRELUDIO +
            "\nvar __salida;"
            "if(new Date().getTime()>%d){"
            "__salida={ok:false,caducado:true,"
            "error:'Photoshop estaba ocupado y la petición caducó'};}"
            "else{"
            "var __uAntes=null,__tAntes=null,__dAntes=null;"
            "try{__uAntes=app.preferences.rulerUnits;"
            "app.preferences.rulerUnits=Units.PIXELS;}catch(__eU){}"
            "try{__tAntes=app.preferences.typeUnits;"
            "app.preferences.typeUnits=TypeUnits.POINTS;}catch(__eT){}"
            "try{__dAntes=app.displayDialogs;"
            "app.displayDialogs=DialogModes.NO;}catch(__eD){}"
            "try{var __datos=(function(){\n" % int(plazo_ms) +
            cuerpo +
            "\n})();__salida={ok:true,datos:__datos};}"
            "catch(__e){__salida={ok:false,"
            "error:String((__e&&__e.message)?__e.message:__e)};}"
            "try{if(__uAntes!==null)"
            "app.preferences.rulerUnits=__uAntes;}catch(__eU2){}"
            "try{if(__tAntes!==null)"
            "app.preferences.typeUnits=__tAntes;}catch(__eT2){}"
            "try{if(__dAntes!==null)"
            "app.displayDialogs=__dAntes;}catch(__eD2){}}"
            "try{var __f=new File('" + ruta_js + "');"
            "__f.encoding='UTF-8';__f.open('w');"
            "__f.write(J(__salida));__f.close();}catch(__e2){}\n")


def _lit(valor):
    """Literal JavaScript seguro para incrustar un valor en un JSX."""
    return json.dumps(valor, ensure_ascii=True)


def _ruta_js(ruta):
    return ruta.replace("\\", "/").replace("'", "\\'")


# --------------------------------------------------------------- cuerpos JSX
def _js_estado():
    """Sentencias JSX que dejan el estado en «estadoDatos» (sin
    return): la pieza que comparten jsx_estado y jsx_refresco."""
    return r"""var activo=docActivo(),docs=[];
for(var i=0;i<app.documents.length;i++){
 docs.push(datosDocumento(app.documents[i],i,app.documents[i]==activo));}
var estadoDatos={documentos:docs,
 colores:{frontal:leerColor(app.foregroundColor),
          fondo:leerColor(app.backgroundColor)},
 pincel:leerPincel(),
 herramienta:intento(function(){return String(app.currentTool);})};
"""


def jsx_estado():
    return "//imandro-touch:estado\n" + _js_estado() + \
        "return estadoDatos;\n"


def _js_capas(expresion_doc):
    """Sentencias JSX que dejan las capas de «expresion_doc» (un
    documento o null) en «capasDatos», sin return: la pieza que
    comparten jsx_capas y jsx_refresco. Sin activar nada si el
    documento ya es el activo; si es otro se activa y se restaura
    el original en el finally de la misma llamada (los
    descriptores por índice son del documento activo)."""
    return (r"""var doc=__DOC__;
var capasDatos=null;
if(!doc){capasDatos={caducado:true,
 msg:'ese documento ya no está abierto tal como se leyó'};}
else{
var activoAntes=docActivo();
if(activoAntes!=doc)app.activeDocument=doc;
try{""".replace("__DOC__", expresion_doc) + r"""
 var lista=[];
 function recorrer(cont,nivel){
  for(var i=0;i<cont.layers.length;i++){
   var l=cont.layers[i];
   var d={nombre:l.name,nivel:nivel,grupo:(l.typename=='LayerSet'),
    visible:!!l.visible,
    clase:intento(function(){return String(l.kind);}),
    fondo:intento(function(){return !!l.isBackgroundLayer;}),
    opacidad:intento(function(){return Math.round(l.opacity);}),
    relleno:intento(function(){return Math.round(l.fillOpacity);}),
    fusion:intento(function(){return String(l.blendMode);}),
    bloqueo:intento(function(){return {todo:!!l.allLocked,
     pixeles:!!l.pixelsLocked,posicion:!!l.positionLocked,
     transparencia:!!l.transparentPixelsLocked};}),
    limites:intento(function(){var b=l.bounds;return [
     Math.round(b[0].as('px')),Math.round(b[1].as('px')),
     Math.round(b[2].as('px')),Math.round(b[3].as('px'))];}),
    idPs:null,mascaraUsuario:null,mascaraVectorial:null,
    mascaraActiva:null,mascaraEnlazada:null};
   lista.push(d);
   if(l.typename=='LayerSet')recorrer(l,nivel+1);}}
 recorrer(doc,0);
 var numero=intento(function(){var r=new ActionReference();
  r.putProperty(charIDToTypeID('Prpr'),
   stringIDToTypeID('numberOfLayers'));
  r.putEnumerated(charIDToTypeID('Dcmn'),charIDToTypeID('Ordn'),
   charIDToTypeID('Trgt'));
  return executeActionGet(r).getInteger(
   stringIDToTypeID('numberOfLayers'));});
 var porIndice=[];
 var tope=(numero===null?lista.length+2:numero+2);
 for(var idx=0;idx<=tope;idx++){
  try{var r2=new ActionReference();
   r2.putIndex(charIDToTypeID('Lyr '),idx);
   var dd=executeActionGet(r2);
   porIndice.push({indice:idx,nombre:datoDesc(dd,'name'),
    idPs:datoDesc(dd,'layerID'),
    tipoNumero:datoDesc(dd,'layerKind'),
    mascaraUsuario:datoDesc(dd,'hasUserMask'),
    mascaraVectorial:datoDesc(dd,'hasVectorMask'),
    mascaraActiva:datoDesc(dd,'userMaskEnabled'),
    mascaraEnlazada:datoDesc(dd,'userMaskLinked')});}
  catch(e){}}
 var utiles=[];
 for(var j=0;j<porIndice.length;j++){
  var p=porIndice[j];
  if(p.tipoNumero==13)continue;
  if(p.nombre=='</Layer group>')continue;
  utiles.push(p);}
 var alineado=(utiles.length==lista.length);
 if(alineado){for(var k=0;k<lista.length;k++){
  if(utiles[utiles.length-1-k].nombre!=lista[k].nombre){
   alineado=false;break;}}}
 if(alineado){
  for(var m=0;m<lista.length;m++){
   var q=utiles[utiles.length-1-m];
   lista[m].idPs=q.idPs;
   lista[m].mascaraUsuario=q.mascaraUsuario;
   lista[m].mascaraVectorial=q.mascaraVectorial;
   lista[m].mascaraActiva=q.mascaraActiva;
   lista[m].mascaraEnlazada=q.mascaraEnlazada;}}
 else{
  /* 2.4: si los descriptores no alinean a la primera (cuentas
     distintas), se alinean por orden y nombre sin tocar la
     selección; solo las capas que queden sin id se seleccionan
     una a una (antes se seleccionaban TODAS y Photoshop
     parpadeaba capa a capa en cada Actualizar). */
  var ordenados=[];
  for(var u=utiles.length-1;u>=0;u--)ordenados.push(utiles[u]);
  var cursor=0;
  for(var v=0;v<lista.length;v++){
   for(var w=cursor;w<ordenados.length;w++){
    if(ordenados[w].nombre==lista[v].nombre){
     lista[v].idPs=ordenados[w].idPs;
     lista[v].mascaraUsuario=ordenados[w].mascaraUsuario;
     lista[v].mascaraVectorial=ordenados[w].mascaraVectorial;
     lista[v].mascaraActiva=ordenados[w].mascaraActiva;
     lista[v].mascaraEnlazada=ordenados[w].mascaraEnlazada;
     cursor=w+1;break;}}}
  var sinId=[];
  for(var x=0;x<lista.length;x++)
   if(lista[x].idPs===null||lista[x].idPs===undefined)sinId.push(x);
  if(sinId.length){
   var activaAntes=idCapaActiva();
   var objetos=[];
   function recoger(cont){for(var i=0;i<cont.layers.length;i++){
    objetos.push(cont.layers[i]);
    if(cont.layers[i].typename=='LayerSet')recoger(cont.layers[i]);}}
   recoger(doc);
   for(var y=0;y<sinId.length;y++){
    var n=sinId[y];
    if(n>=objetos.length)continue;
    try{doc.activeLayer=objetos[n];
     lista[n].idPs=idCapaActiva();
     var r3=new ActionReference();
     r3.putProperty(charIDToTypeID('Prpr'),
      stringIDToTypeID('hasUserMask'));
     r3.putEnumerated(charIDToTypeID('Lyr '),charIDToTypeID('Ordn'),
      charIDToTypeID('Trgt'));
     lista[n].mascaraUsuario=datoDesc(executeActionGet(r3),
      'hasUserMask');
     var r4=new ActionReference();
     r4.putProperty(charIDToTypeID('Prpr'),
      stringIDToTypeID('hasVectorMask'));
     r4.putEnumerated(charIDToTypeID('Lyr '),charIDToTypeID('Ordn'),
      charIDToTypeID('Trgt'));
     lista[n].mascaraVectorial=datoDesc(executeActionGet(r4),
      'hasVectorMask');
     var r5=new ActionReference();
     r5.putProperty(charIDToTypeID('Prpr'),
      stringIDToTypeID('userMaskEnabled'));
     r5.putEnumerated(charIDToTypeID('Lyr '),charIDToTypeID('Ordn'),
      charIDToTypeID('Trgt'));
     lista[n].mascaraActiva=datoDesc(executeActionGet(r5),
      'userMaskEnabled');
     var r6=new ActionReference();
     r6.putProperty(charIDToTypeID('Prpr'),
      stringIDToTypeID('userMaskLinked'));
     r6.putEnumerated(charIDToTypeID('Lyr '),charIDToTypeID('Ordn'),
      charIDToTypeID('Trgt'));
     lista[n].mascaraEnlazada=datoDesc(executeActionGet(r6),
      'userMaskLinked');}
    catch(e2){}}
   if(activaAntes!==null){
    intento(function(){seleccionarCapaPorId(activaAntes);});}}}
 capasDatos={indice:indiceDeDoc(doc),nombre:doc.name,capas:lista,
  activaIdPs:idCapaActiva()};
}finally{
 if(activoAntes&&activoAntes!=doc){
  intento(function(){app.activeDocument=activoAntes;});}}
}
""")


def jsx_capas(indice, nombre):
    return ("//imandro-touch:capas\n" +
            _js_capas("buscarDoc(%d,%s)" % (int(indice), _lit(nombre))) +
            "return capasDatos;\n")


def jsx_refresco(indice=None, nombre=None):
    """UNA sola entrada JSX: documentos, colores, pincel y
    herramienta, y las capas del documento pedido (indice/nombre)
    o del activo si no se pide ninguno. Entrar en Capas y
    Actualizar usan esto en vez de estado+capas por separado, que
    eran dos entradas a Photoshop y se veía parpadear."""
    if indice is None:
        expresion = "activo"
    else:
        expresion = "buscarDoc(%d,%s)" % (int(indice), _lit(nombre))
    return ("//imandro-touch:refresco\n" + _js_estado() +
            _js_capas(expresion) +
            "return {estado:estadoDatos,capas:capasDatos};\n")


def _jsx_con_capa(indice, nombre, id_ps, cuerpo_capa, restaurar=True):
    """Cuerpo JSX que valida documento y capa (por layerID), la
    selecciona, ejecuta cuerpo_capa (con «doc» y «capa» a mano, debe
    devolver el objeto resultado) y restaura documento y capa activa
    anteriores salvo que se pida lo contrario."""
    return (r"""var doc=buscarDoc(__INDICE__,__NOMBRE__);
if(!doc)return {caducado:true,
 msg:'ese documento ya no está abierto tal como se leyó'};
var activoAntes=docActivo();
if(activoAntes!=doc)app.activeDocument=doc;
var capaActivaAntes=idCapaActiva();
try{
 if(!seleccionarCapaPorId(__IDPS__))
  return {caducado:true,
   msg:'esa capa ya no está en el documento tal como se leyó'};
 var capa=doc.activeLayer;
 var resultado=(function(){
__CUERPO__
 })();
 if(resultado&&resultado.caducado)return resultado;
 return resultado||{hecho:true};
}finally{
__RESTAURAR__
 if(activoAntes&&activoAntes!=doc){
  intento(function(){app.activeDocument=activoAntes;});}}
""".replace("__INDICE__", str(int(indice)))
        .replace("__NOMBRE__", _lit(nombre))
        .replace("__IDPS__", str(int(id_ps)))
        .replace("__CUERPO__", cuerpo_capa)
        .replace("__RESTAURAR__",
                 (" if(capaActivaAntes!==null&&capaActivaAntes!=%d){"
                  "intento(function(){"
                  "seleccionarCapaPorId(capaActivaAntes);});}"
                  % int(id_ps)) if restaurar else ""))


def jsx_seleccionar_documento(indice, nombre):
    return r"""//imandro-touch:seleccionar-documento
var doc=buscarDoc(__INDICE__,__NOMBRE__);
if(!doc)return {caducado:true,
 msg:'ese documento ya no está abierto tal como se leyó'};
app.activeDocument=doc;
return {hecho:true,indice:indiceDeDoc(doc)};
""".replace("__INDICE__", str(int(indice))).replace(
        "__NOMBRE__", _lit(nombre))


def jsx_seleccionar_capa(indice, nombre, id_ps):
    # Seleccionar es el objetivo: no se restaura la capa anterior, pero
    # sí el documento activo si la capa vive en otro documento (la
    # selección queda hecha en su documento; activar el documento es
    # trabajo de seleccionar-documento). En la práctica Touch pide
    # capas del documento activo.
    return ("//imandro-touch:seleccionar-capa\n" +
            _jsx_con_capa(indice, nombre, id_ps,
                          "return {hecho:true};", restaurar=False))


def jsx_visibilidad(indice, nombre, id_ps, visible):
    return ("//imandro-touch:visibilidad\n" +
            _jsx_con_capa(indice, nombre, id_ps,
                          "capa.visible=%s;\n"
                          "return {hecho:true,visible:!!capa.visible};"
                          % ("true" if visible else "false")))


def jsx_eliminar(indice, nombre, id_ps):
    return ("//imandro-touch:eliminar\n" +
            _jsx_con_capa(indice, nombre, id_ps, r"""
if(intento(function(){return !!capa.isBackgroundLayer;}))
 return {caducado:true,msg:'la capa de fondo no se puede eliminar'};
capa.remove();
return {hecho:true};"""))


def jsx_capa_propiedades(indice, nombre, id_ps, opacidad, fusion,
                         bloqueo, relleno=None):
    pasos = []
    if opacidad is not None:
        pasos.append("capa.opacity=%s;" % _lit(float(opacidad)))
    if relleno is not None:
        # Relleno de verdad (2.3): fillOpacity del DOM clásico.
        pasos.append("capa.fillOpacity=%s;" % _lit(float(relleno)))
    if fusion is not None:
        pasos.append("capa.blendMode=BlendMode.%s;" % fusion)
    if bloqueo is not None:
        if isinstance(bloqueo, dict):
            mapa = {"todo": "allLocked", "pixeles": "pixelsLocked",
                    "posicion": "positionLocked",
                    "transparencia": "transparentPixelsLocked"}
            for clave, prop in mapa.items():
                if clave in bloqueo:
                    pasos.append("intento(function(){capa.%s=%s;});"
                                 % (prop, "true" if bloqueo[clave]
                                    else "false"))
        else:
            pasos.append("capa.allLocked=%s;"
                         % ("true" if bloqueo else "false"))
    pasos.append(
        "return {hecho:true,"
        "opacidad:intento(function(){return Math.round(capa.opacity);}),"
        "relleno:intento(function(){"
        "return Math.round(capa.fillOpacity);}),"
        "fusion:intento(function(){return String(capa.blendMode);}),"
        "bloqueo:intento(function(){return {todo:!!capa.allLocked,"
        "pixeles:!!capa.pixelsLocked,posicion:!!capa.positionLocked,"
        "transparencia:!!capa.transparentPixelsLocked};})};")
    return ("//imandro-touch:capa\n" +
            _jsx_con_capa(indice, nombre, id_ps, "\n".join(pasos)))


def jsx_mascara_activar(indice, nombre, id_ps, activa):
    """Activa o desactiva la máscara de usuario por descriptor
    dirigido por layerID, sin seleccionar la capa ni tocar el canal
    que esté delante, y verifica leyendo userMaskEnabled después:
    si Photoshop no lo aplica, caducado con el motivo y Touch
    conserva el valor anterior (nunca se finge)."""
    return r"""//imandro-touch:mascara-activar
var doc=buscarDoc(__INDICE__,__NOMBRE__);
if(!doc)return {caducado:true,
 msg:'ese documento ya no está abierto tal como se leyó'};
var activoAntes=docActivo();
if(activoAntes!=doc)app.activeDocument=doc;
try{
 var ref=new ActionReference();
 ref.putIdentifier(charIDToTypeID('Lyr '),__IDPS__);
 var antes=executeActionGet(ref);
 if(!datoDesc(antes,'hasUserMask'))
  return {caducado:true,
   msg:'esa capa ya no tiene máscara de usuario'};
 var desc=new ActionDescriptor();
 var ref2=new ActionReference();
 ref2.putIdentifier(charIDToTypeID('Lyr '),__IDPS__);
 desc.putReference(charIDToTypeID('null'),ref2);
 var cambios=new ActionDescriptor();
 cambios.putBoolean(stringIDToTypeID('userMaskEnabled'),__ACTIVA__);
 desc.putObject(charIDToTypeID('T   '),charIDToTypeID('Lyr '),cambios);
 executeAction(charIDToTypeID('setd'),desc,DialogModes.NO);
 var ref3=new ActionReference();
 ref3.putIdentifier(charIDToTypeID('Lyr '),__IDPS__);
 var despues=datoDesc(executeActionGet(ref3),'userMaskEnabled');
 if(despues!==__ACTIVA__)
  return {caducado:true,
   msg:'Photoshop no aplicó el cambio de la máscara; '
       +'queda como estaba'};
 return {hecho:true,mascaraActiva:despues};
}finally{
 if(activoAntes&&activoAntes!=doc){
  intento(function(){app.activeDocument=activoAntes;});}}
""".replace("__INDICE__", str(int(indice))).replace(
        "__NOMBRE__", _lit(nombre)).replace(
        "__IDPS__", str(int(id_ps))).replace(
        "__ACTIVA__", "true" if activa else "false")


def jsx_mascara_seleccionar(indice, nombre, id_ps):
    """Selecciona el canal máscara de la capa (como tocar su
    miniatura en Photoshop): la capa queda activa con su máscara
    delante para pintar en ella. No se restaura la selección
    anterior, porque seleccionar es el objetivo."""
    return ("//imandro-touch:mascara-seleccionar\n" +
            _jsx_con_capa(indice, nombre, id_ps, r"""
if(!intento(function(){
  var r=new ActionReference();
  r.putProperty(charIDToTypeID('Prpr'),
   stringIDToTypeID('hasUserMask'));
  r.putEnumerated(charIDToTypeID('Lyr '),charIDToTypeID('Ordn'),
   charIDToTypeID('Trgt'));
  return datoDesc(executeActionGet(r),'hasUserMask');}))
 return {caducado:true,
  msg:'esa capa ya no tiene máscara de usuario'};
var desc=new ActionDescriptor();
var ref=new ActionReference();
ref.putEnumerated(charIDToTypeID('Chnl'),charIDToTypeID('Chnl'),
 charIDToTypeID('Msk '));
desc.putReference(charIDToTypeID('null'),ref);
desc.putBoolean(charIDToTypeID('MkVs'),false);
executeAction(charIDToTypeID('slct'),desc,DialogModes.NO);
return {hecho:true,mascaraSeleccionada:true};""",
                          restaurar=False))


def jsx_deshacer():
    return r"""//imandro-touch:deshacer
if(!docActivo())return {caducado:true,
 msg:'no hay ningún documento abierto en Photoshop'};
executeAction(charIDToTypeID('undo'),undefined,DialogModes.NO);
return {hecho:true};
"""


def jsx_colores(frontal, fondo):
    pasos = ["//imandro-touch:colores"]
    if frontal is not None:
        pasos.append("app.foregroundColor=ponerColor(%s);" % _lit(frontal))
    if fondo is not None:
        pasos.append("app.backgroundColor=ponerColor(%s);" % _lit(fondo))
    pasos.append("return {hecho:true,colores:{"
                 "frontal:leerColor(app.foregroundColor),"
                 "fondo:leerColor(app.backgroundColor)}};")
    return "\n".join(pasos) + "\n"


def jsx_miniatura_documento(indice, nombre, ruta_salida, tam):
    return r"""//imandro-touch:miniatura
var doc=buscarDoc(__INDICE__,__NOMBRE__);
if(!doc)return {caducado:true,
 msg:'ese documento ya no está abierto tal como se leyó'};
var activoAntes=docActivo();
var dup=doc.duplicate('iMandroTouch-miniatura-temporal',true);
try{exportarJPEG(dup,__RUTA__,__TAM__);}
finally{dup.close(SaveOptions.DONOTSAVECHANGES);}
/* Restaurar el activo de inmediato tras cerrar el duplicado, y solo
   si no lo es ya (activar lo ya activo también parpadea). */
if(activoAntes&&docActivo()!=activoAntes)
 intento(function(){app.activeDocument=activoAntes;});
return {hecho:true};
""".replace("__INDICE__", str(int(indice))).replace(
        "__NOMBRE__", _lit(nombre)).replace(
        "__RUTA__", _lit(_ruta_js(ruta_salida))).replace(
        "__TAM__", str(int(tam)))


def jsx_miniatura_capa(indice, nombre, id_ps, ruta_salida, tam):
    cuerpo = r"""
var b=intento(function(){return capa.bounds;});
if(!b)return {vacia:true,msg:'esa capa no tiene contenido para miniatura'};
var x1=Math.round(b[0].as('px')),y1=Math.round(b[1].as('px'));
var x2=Math.round(b[2].as('px')),y2=Math.round(b[3].as('px'));
if(x2<=x1||y2<=y1)
 return {vacia:true,msg:'esa capa está vacía, sin miniatura'};
var temp=app.documents.add(UnitValue(Math.max(1,x2-x1),'px'),
 UnitValue(Math.max(1,y2-y1),'px'),72,'iMandroTouch-capa-temporal',
 NewDocumentMode.RGB,DocumentFill.TRANSPARENT,1,
 BitsPerChannelType.EIGHT);
try{app.activeDocument=doc;
 var copia=capa.duplicate(temp,ElementPlacement.PLACEATBEGINNING);
 app.activeDocument=temp;
 intento(function(){copia.visible=true;});
 var cb=copia.bounds;
 copia.translate(UnitValue(-cb[0].as('px'),'px'),
  UnitValue(-cb[1].as('px'),'px'));
 exportarJPEG(temp,__RUTA__,__TAM__);}
finally{temp.close(SaveOptions.DONOTSAVECHANGES);}
return {hecho:true,limites:[x1,y1,x2,y2]};""".replace(
        "__RUTA__", _lit(_ruta_js(ruta_salida))).replace(
        "__TAM__", str(int(tam)))
    return ("//imandro-touch:miniatura-capa\n" +
            _jsx_con_capa(indice, nombre, id_ps, cuerpo))



def jsx_miniatura_mascara(indice, nombre, id_ps, ruta_salida, tam):
    """Miniatura de la máscara de usuario de una capa.

    Vía principal: duplicar la capa (con su máscara) a un documento
    temporal del tamaño del documento y copiar/pegar allí el canal
    máscara a un temporal gris. El documento original solo ve
    cambiar la capa activa un instante (restaurada por
    _jsx_con_capa): su selección, sus canales y su historial no se
    tocan. Alternativa (la del kit de viabilidad) si la principal
    falla: cargar la máscara como selección en el original sobre
    una capa temporal, guardando antes la selección del usuario en
    un canal y restaurándola después. Cada paso lleva nombre para
    que el error diga exactamente dónde falló. Sin máscara de
    usuario (p. ej. solo vectorial) devuelve {sinMascara:true} sin
    inventar imagen."""
    cuerpo = r"""
var paso='comprobar la máscara de usuario';
function tieneMascaraUsuario(){try{var r=new ActionReference();
 r.putProperty(charIDToTypeID('Prpr'),
  stringIDToTypeID('hasUserMask'));
 r.putEnumerated(charIDToTypeID('Lyr '),charIDToTypeID('Ordn'),
  charIDToTypeID('Trgt'));
 var d=executeActionGet(r);
 return d.hasKey(stringIDToTypeID('hasUserMask'))&&
  d.getBoolean(stringIDToTypeID('hasUserMask'));}
 catch(e){return false;}}
if(!tieneMascaraUsuario())
 return {sinMascara:true,
  msg:'esa capa no tiene máscara de usuario (puede ser solo '+
      'vectorial); sin miniatura de máscara'};
var ancho=Math.max(1,Math.round(doc.width.as('px')));
var alto=Math.max(1,Math.round(doc.height.as('px')));
var temp=null,temp2=null,metodo=null,errorPrincipal=null;
function cerrarTemporal(d){if(d){try{d.close(
 SaveOptions.DONOTSAVECHANGES);}catch(e){}}}
try{
 paso='crear el documento temporal';
 temp=app.documents.add(UnitValue(ancho,'px'),
  UnitValue(alto,'px'),72,'iMandroTouch-mascara-temporal',
  NewDocumentMode.RGB,DocumentFill.TRANSPARENT,1,
  BitsPerChannelType.EIGHT);
 paso='duplicar la capa con su máscara al temporal';
 app.activeDocument=doc;
 var copia=capa.duplicate(temp,ElementPlacement.PLACEATBEGINNING);
 app.activeDocument=temp;
 temp.activeLayer=copia;
 intento(function(){copia.visible=true;});
 paso='seleccionar el canal de máscara en el temporal';
 var ds=new ActionDescriptor(),rs=new ActionReference();
 rs.putEnumerated(charIDToTypeID('Chnl'),charIDToTypeID('Chnl'),
  charIDToTypeID('Msk '));
 ds.putReference(charIDToTypeID('null'),rs);
 executeAction(charIDToTypeID('slct'),ds,DialogModes.NO);
 paso='copiar la máscara';
 temp.selection.selectAll();temp.selection.copy();
 paso='crear el documento temporal gris';
 temp2=app.documents.add(UnitValue(ancho,'px'),
  UnitValue(alto,'px'),72,'iMandroTouch-mascara-temporal',
  NewDocumentMode.GRAYSCALE,DocumentFill.WHITE,1,
  BitsPerChannelType.EIGHT);
 paso='pegar la máscara';
 temp2.paste();temp2.selection.deselect();
 paso='exportar el JPEG de la máscara';
 exportarJPEG(temp2,__RUTA__,__TAM__);
 metodo='duplicar capa al temporal + copiar/pegar canal máscara';
}catch(e){
 errorPrincipal='falló en «'+paso+'»: '+String(e.message||e);
 cerrarTemporal(temp2);temp2=null;
 cerrarTemporal(temp);temp=null;
 try{
  paso='alternativa: volver al documento y su capa';
  app.activeDocument=doc;
  if(!seleccionarCapaPorId(__IDPS__))
   throw new Error('la capa ya no se puede seleccionar');
  var canalSel=null,temporal=null;
  try{
   paso='alternativa: guardar la selección actual';
   try{canalSel=doc.channels.add();
    canalSel.name='iMandroTouch-seleccion-temporal';
    doc.selection.store(canalSel);}
   catch(eS){canalSel=null;}
   paso='alternativa: cargar la máscara como selección';
   var dl=new ActionDescriptor(),rl=new ActionReference();
   rl.putProperty(charIDToTypeID('Chnl'),charIDToTypeID('fsel'));
   dl.putReference(charIDToTypeID('null'),rl);
   var rm=new ActionReference();
   rm.putEnumerated(charIDToTypeID('Chnl'),charIDToTypeID('Chnl'),
    charIDToTypeID('Msk '));
   dl.putReference(charIDToTypeID('T   '),rm);
   executeAction(charIDToTypeID('setd'),dl,DialogModes.NO);
   paso='alternativa: capa temporal con la selección invertida';
   temporal=doc.artLayers.add();
   temporal.name='iMandroTouch-mascara-capa-temporal';
   doc.selection.invert();
   var negro=new SolidColor();
   negro.rgb.red=0;negro.rgb.green=0;negro.rgb.blue=0;
   doc.selection.fill(negro);
   doc.selection.deselect();
   paso='alternativa: duplicar la capa temporal a un gris';
   temp2=app.documents.add(UnitValue(ancho,'px'),
    UnitValue(alto,'px'),72,'iMandroTouch-mascara-temporal',
    NewDocumentMode.GRAYSCALE,DocumentFill.WHITE,1,
    BitsPerChannelType.EIGHT);
   app.activeDocument=doc;
   temporal.duplicate(temp2,ElementPlacement.PLACEATBEGINNING);
   app.activeDocument=temp2;
   paso='alternativa: exportar el JPEG de la máscara';
   exportarJPEG(temp2,__RUTA__,__TAM__);
   metodo='alternativa: máscara como selección sobre capa temporal';
  }finally{
   if(temporal){try{app.activeDocument=doc;temporal.remove();}
    catch(eT){}}
   try{app.activeDocument=doc;
    doc.activeChannels=doc.componentChannels;}catch(eC){}
   try{if(canalSel){doc.selection.load(canalSel);
     canalSel.remove();}
    else doc.selection.deselect();}catch(eR){}
  }
 }catch(e5){
  throw new Error(errorPrincipal+' || la alternativa falló en «'+
   paso+'»: '+String(e5.message||e5));
 }
}finally{
 cerrarTemporal(temp2);
 cerrarTemporal(temp);
 try{doc.activeChannels=doc.componentChannels;}catch(e6){}
}
return {hecho:true,metodo:metodo,errorPrincipal:errorPrincipal};
""".replace("__RUTA__", _lit(_ruta_js(ruta_salida))).replace(
        "__TAM__", str(int(tam))).replace(
        "__IDPS__", str(int(id_ps)))
    return ("//imandro-touch:miniatura-mascara\n" +
            _jsx_con_capa(indice, nombre, id_ps, cuerpo))


def jsx_para_revision():
    """Todos los JSX completos que el monitor puede generar, para
    pasarles node --check en las pruebas."""
    cuerpos = {
        "estado": jsx_estado(),
        "capas": jsx_capas(0, 'Foto "prueba" \\ 8x12.psd'),
        "refresco": jsx_refresco(0, 'Foto "prueba" \\ 8x12.psd'),
        "refresco-activo": jsx_refresco(),
        "seleccionar-documento": jsx_seleccionar_documento(1, "Foto.psd"),
        "seleccionar-capa": jsx_seleccionar_capa(0, "Foto.psd", 42),
        "visibilidad": jsx_visibilidad(0, "Foto.psd", 42, False),
        "eliminar": jsx_eliminar(0, "Foto.psd", 42),
        "capa": jsx_capa_propiedades(0, "Foto.psd", 42, 60, "MULTIPLY",
                                     {"todo": True, "pixeles": False}),
        "capa-relleno": jsx_capa_propiedades(
            0, "Foto.psd", 42, None, None, None, relleno=55),
        "mascara-activar": jsx_mascara_activar(0, "Foto.psd", 42, True),
        "mascara-desactivar": jsx_mascara_activar(
            0, "Foto.psd", 42, False),
        "mascara-seleccionar": jsx_mascara_seleccionar(
            0, "Foto.psd", 42),
        "deshacer": jsx_deshacer(),
        "colores": jsx_colores("#c81e5a", "#143cc8"),
        "miniatura": jsx_miniatura_documento(
            0, "Foto.psd", "C:/cache/mini.jpg", 480),
        "miniatura-capa": jsx_miniatura_capa(
            0, "Foto.psd", 42, "C:/cache/mini-capa.jpg", 240),
        "miniatura-mascara": jsx_miniatura_mascara(
            0, "Foto.psd", 42, "C:/cache/mini-mascara.jpg", 240),
    }
    return {nombre: envolver_jsx_datos(cuerpo, "C:/cache/papelito.json",
                                       9999999999999)
            for nombre, cuerpo in cuerpos.items()}


# ------------------------------------------------------------- normalización
_BITS = {"BitsPerChannelType.ONE": 1, "BitsPerChannelType.EIGHT": 8,
         "BitsPerChannelType.SIXTEEN": 16,
         "BitsPerChannelType.THIRTYTWO": 32}
_AJUSTE = {
    "BRIGHTNESSCONTRAST", "LEVELS", "CURVES", "EXPOSURE", "VIBRANCE",
    "HUESATURATION", "COLORBALANCE", "BLACKANDWHITE", "PHOTOFILTER",
    "CHANNELMIXER", "COLORLOOKUP", "INVERT", "POSTERIZE", "THRESHOLD",
    "GRADIENTMAP", "SELECTIVECOLOR",
}
_RELLENO = {"SOLIDFILL", "GRADIENTFILL", "PATTERNFILL"}


def _tipo_capa(capa):
    if capa.get("grupo"):
        return "grupo"
    clase = str(capa.get("clase") or "")
    corta = clase.split(".")[-1].upper()
    if corta == "TEXT":
        return "texto"
    if corta == "SMARTOBJECT":
        return "inteligente"
    if corta in _AJUSTE:
        return "ajuste"
    if corta in _RELLENO:
        return "relleno"
    if corta in ("NORMAL", ""):
        return "pixeles"
    return corta.lower()


def _fusion_corta(valor):
    if not valor:
        return None
    return str(valor).split(".")[-1].lower()


# Modos de fusión que Touch puede poner: nombre corto del cliente ->
# constante BlendMode del DOM clásico. Lista cerrada: lo que no está
# aquí se rechaza, nunca se interpola texto del cliente en el JSX.
FUSIONES = {
    "normal": "NORMAL", "dissolve": "DISSOLVE", "darken": "DARKEN",
    "multiply": "MULTIPLY", "colorburn": "COLORBURN",
    "linearburn": "LINEARBURN", "darkercolor": "DARKERCOLOR",
    "lighten": "LIGHTEN", "screen": "SCREEN", "colordodge": "COLORDODGE",
    "lineardodge": "LINEARDODGE", "lightercolor": "LIGHTERCOLOR",
    "overlay": "OVERLAY", "softlight": "SOFTLIGHT",
    "hardlight": "HARDLIGHT", "vividlight": "VIVIDLIGHT",
    "linearlight": "LINEARLIGHT", "pinlight": "PINLIGHT",
    "hardmix": "HARDMIX", "difference": "DIFFERENCE",
    "exclusion": "EXCLUSION", "subtract": "SUBTRACT",
    "divide": "DIVIDE", "hue": "HUE", "saturation": "SATURATION",
    "color": "COLOR", "luminosity": "LUMINOSITY",
    "passthrough": "PASSTHROUGH",
}

_RE_HERRAMIENTA = re.compile(r"^[A-Za-z][A-Za-z0-9]{1,40}Tool$")
# Dos herramientas reales de Photoshop no acaban en «Tool» (Parche y
# Mover contenido): se admiten solo esos dos nombres exactos.
_HERRAMIENTAS_SIN_TOOL = frozenset({"patchSelection",
                                    "recomposeSelection"})
_RE_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
_RE_SLUG = re.compile(r"^[a-z0-9][a-z0-9_-]{0,39}$")


def herramienta_valida(nombre):
    """Nombre interno de herramienta de Photoshop (moveTool,
    paintbrushTool...). Solo letras y dígitos acabando en «Tool»: con
    eso es imposible colar JSX en el script de la herramienta."""
    nombre = str(nombre or "")
    return (nombre in _HERRAMIENTAS_SIN_TOOL
            or bool(_RE_HERRAMIENTA.match(nombre)))


def color_valido(valor):
    """'#rrggbb' o {r,g,b} -> '#rrggbb' en minúsculas, o None."""
    if isinstance(valor, str) and _RE_HEX.match(valor.strip()):
        return valor.strip().lower()
    if isinstance(valor, dict):
        try:
            r = int(valor["r"]); g = int(valor["g"]); b = int(valor["b"])
        except Exception:
            return None
        if all(0 <= v <= 255 for v in (r, g, b)):
            return "#%02x%02x%02x" % (r, g, b)
    return None


# --------------------------------------------------- configuración de Touch
# Personalización guardada en la configuración del servidor bajo la
# clave nueva «touch», sin tocar el modelo v200: una configuración de
# una configuración anterior simplemente no la trae y la migración idempotente la añade
# con estos valores por defecto (guardar_config deja su .bak).
TOUCH_POR_DEFECTO = {
    "accesos": [],
    "favoritas": [],
    "secciones": [
        {"id": "inicio", "visible": True},
        {"id": "documentos", "visible": True},
        {"id": "capas", "visible": True},
        {"id": "herramientas", "visible": True},
        {"id": "vista-previa", "visible": True},
    ],
    "arranque": "inicio",
    "tamanoBotones": 1,
    "orientacion": "auto",
    "barraEstrecha": False,
}


def _lista_textos(valor, tope, patron=None):
    salida = []
    if not isinstance(valor, list):
        return salida
    for v in valor:
        if not isinstance(v, str):
            continue
        v = v.strip()
        if not v or len(v) > 80 or v in salida:
            continue
        if patron is not None and not patron(v):
            continue
        salida.append(v)
        if len(salida) >= tope:
            break
    return salida


def normalizar_config_touch(datos, actual=None):
    """Mezcla `datos` (lo que manda el cliente, parcial o completo)
    sobre `actual` (o los valores por defecto) validando cada campo.
    Devuelve siempre una configuración Touch completa y sana; lo que
    no se entiende se descarta y se conserva lo que hubiera."""
    base = dict(TOUCH_POR_DEFECTO)
    if isinstance(actual, dict):
        for clave in base:
            if clave in actual:
                base[clave] = actual[clave]
    if not isinstance(datos, dict):
        datos = {}
    salida = {}
    salida["accesos"] = _lista_textos(
        datos.get("accesos", base["accesos"]), 24)
    salida["favoritas"] = _lista_textos(
        datos.get("favoritas", base["favoritas"]), 32, herramienta_valida)
    secciones = datos.get("secciones", base["secciones"])
    lista_sec = []
    if isinstance(secciones, list):
        vistos = set()
        for s in secciones:
            if not isinstance(s, dict):
                continue
            sid = str(s.get("id") or "").strip().lower()
            # Forma canónica del servidor/tablet: «vista-previa».
            # El editor la llamaba «previa»: se acepta y se guarda
            # siempre en la forma canónica.
            if sid == "previa":
                sid = "vista-previa"
            if not _RE_SLUG.match(sid) or sid in vistos:
                continue
            vistos.add(sid)
            lista_sec.append({"id": sid,
                              "visible": bool(s.get("visible", True))})
            if len(lista_sec) >= 16:
                break
    salida["secciones"] = lista_sec or [dict(s) for s in
                                        TOUCH_POR_DEFECTO["secciones"]]
    arranque = datos.get("arranque", base["arranque"])
    if isinstance(arranque, bool):
        arranque = "inicio" if arranque else "documentos"
    arranque = str(arranque or "").strip().lower()
    if arranque == "previa":
        arranque = "vista-previa"
    salida["arranque"] = arranque if _RE_SLUG.match(arranque) else "inicio"
    tamano = datos.get("tamanoBotones", base["tamanoBotones"])
    if isinstance(tamano, (int, float)) and not isinstance(tamano, bool):
        salida["tamanoBotones"] = max(0.7, min(1.6, round(float(tamano), 2)))
    else:
        # Forma canónica: número (1 normal, 1.15 grande, 1.3 muy
        # grande, como manda la tablet). El editor mandaba texto
        # («normal»/«grandes»): se traduce al número equivalente.
        tamano = str(tamano or "").strip().lower()
        salida["tamanoBotones"] = {
            "normal": 1, "grande": 1.15, "grandes": 1.15,
            "muygrande": 1.3, "muy-grande": 1.3,
        }.get(tamano, TOUCH_POR_DEFECTO["tamanoBotones"])
    orientacion = str(datos.get("orientacion",
                                base["orientacion"]) or "").strip().lower()
    if orientacion == "libre":   # así lo llamaba el editor
        orientacion = "auto"
    salida["orientacion"] = (orientacion
                             if orientacion in ("auto", "horizontal",
                                                "vertical")
                             else "auto")
    salida["barraEstrecha"] = bool(datos.get("barraEstrecha",
                                             base["barraEstrecha"]))
    return salida


# ------------------------------------------------------------------- monitor
class MonitorPhotoshop:
    """Estado de Photoshop para Touch, con caché y una sola lectura
    en curso. El transporte se inyecta para poder probarlo con un
    doble sin Photoshop:

      transporte(cuerpo_jsx, lectura, plazo_s) -> (estado, datos)
        estado: 'ok' (datos = dict devuelto por el JSX),
                'ocupado' (la cola no estaba libre o Photoshop no
                           contestó a tiempo; datos = mensaje),
                'sin_photoshop' (Photoshop no está abierto),
                'error' (datos = mensaje),
                'caducado' (el JSX llegó tarde y no hizo nada).

      ejecutar_herramienta(tid) -> (ok, msg): reutiliza el camino de
        los botones (jsx_herramienta existente).
    """

    TTL_LECTURA = 1.5          # s de caché que fusiona ráfagas
    PLAZO_LECTURA = 15         # s para que un JSX de lectura arranque
    PLAZO_OPERACION = 20       # s para una operación
    PLAZO_MINIATURA = 90       # generar una miniatura puede tardar
    PLAZO_COLA_MINIATURA = 75  # espera total de una miniatura en cola
    INTENTOS_MINIATURA = 4     # intentos si el transporte da ocupado
    PAUSA_REINTENTO_MINIATURA = 0.4   # s, se duplica en cada intento
    # Cubos de tamaño: cada pantalla pedía el suyo (160/640/720/1600)
    # y cada tamaño era otra generación en Photoshop (otro parpadeo).
    # Se sirve el cubo que cubre lo pedido y todas comparten caché.
    TAMANOS_MINIATURA = (240, 480, 960, 1440)
    CACHE_MAX_BYTES = 64 * 1024 * 1024
    CACHE_MAX_EDAD = 7 * 24 * 3600

    def __init__(self, transporte, ejecutar_herramienta=None,
                 carpeta_cache=None, reloj=time.time,
                 ventana_minimizada=None):
        self._transporte = transporte
        # 2.1: () -> True si la ventana de Photoshop está minimizada
        # o no visible (sin tocarla). None = no se sabe y se actúa
        # como siempre (pruebas sin ventana).
        self._ventana_minimizada = ventana_minimizada
        self._ejecutar_herramienta = ejecutar_herramienta
        self._reloj = reloj
        if carpeta_cache:
            self._carpeta_cache = carpeta_cache
        elif os.name == "nt":
            base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
            self._carpeta_cache = os.path.join(
                base, "iMandro", "cache", "photoshop")
        else:
            self._carpeta_cache = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "cache", "photoshop")
        self._candado = threading.Lock()
        self._en_vuelo = {}        # clave -> [evento, resultado]
        self._lectura_en_curso = False
        self._estado = None        # último cuerpo de /estado servido
        self._estado_en = 0.0
        self._docs = {}            # id sesión -> registro interno
        self._contador_doc = 0
        self._capas = {}           # doc id -> (cuando, cuerpo, registro)
        self._generacion_mini = {}  # doc id -> n (miniatura documento)
        # 2.2: la miniatura de máscara/capa se invalida por su propia
        # generación (doc y capa), no por la huella del documento:
        # editar la foto no regenera todas las máscaras. La huella
        # registrada al generar cada una sirve para que el
        # Actualizar manual invalide solo las que cambiaron.
        self._generacion_mascara_doc = {}   # doc id -> n
        self._generacion_mascara = {}       # (doc id, capa id) -> n
        # 2.4: la miniatura de la capa y la de su máscara se
        # invalidan por separado (cambiar la fusión no regenera la
        # máscara, ni al revés).
        self._generacion_capa_mini = {}     # (doc id, capa id) -> n
        # 2.4: cambio hecho desde Touch aún no recogido por un
        # refresco (su historial nuevo no es «pintó en Photoshop»).
        self._cambio_propio = {}            # doc id -> True
        self._huella_mascara = {}           # (doc id, capa id) -> huella
        self._cola_miniaturas = []  # turnos de miniatura esperando
        # doc|tamaño|capa -> {clave, archivo}: última miniatura buena
        # generada, para servirla si generar falla o hay ocupación.
        self._ultima_mini = {}
        self._candado_indice_mini = threading.Lock()
        self._cargar_indice_ultima_mini()

    # ---------------------------------------------------------- utilidades
    def _ahora(self):
        return self._reloj()

    def _minimizado(self):
        if self._ventana_minimizada is None:
            return False
        try:
            return bool(self._ventana_minimizada())
        except Exception:
            return False

    def _estado_minimizado(self):
        """Lo último leído, marcado minimizado y con SU hora (no la
        de ahora): Touch enseña «datos de las HH:MM». Sin lectura
        previa, estado vacío honesto con photoshop=True (el proceso
        está, solo está minimizado). Nunca manda JSX."""
        with self._candado:
            cache = self._estado
        if cache is not None:
            copia = dict(cache)
            copia["minimizado"] = True
            copia["ocupado"] = False
            return 200, copia
        cuerpo = self._estado_vacio(True, False)
        cuerpo["minimizado"] = True
        cuerpo["msg"] = ("Photoshop está minimizado; todavía no hay "
                         "datos leídos")
        return 200, cuerpo

    def _operacion_minimizada(self):
        return 409, {"ok": False, "minimizado": True,
                     "msg": "Photoshop está minimizado; no se ha "
                            "hecho nada para no traerlo al frente "
                            "sin avisar"}

    def _estado_vacio(self, photoshop, ocupado, msg=""):
        cuerpo = {"ok": True, "photoshop": bool(photoshop),
                  "ocupado": bool(ocupado), "documentos": [],
                  "activoId": None,
                  "colores": {"frontal": None, "fondo": None},
                  "pincel": None, "minimizado": False,
                  "actualizado": self._ahora()}
        if msg:
            cuerpo["msg"] = msg
        return cuerpo

    def _invalidar(self, doc_id=None, miniaturas=True, capas=True):
        with self._candado:
            self._estado_en = 0.0
            if doc_id is None:
                if capas:
                    self._capas.clear()
                if miniaturas:
                    for d in list(self._docs):
                        self._generacion_mini[d] = \
                            self._generacion_mini.get(d, 0) + 1
                        self._generacion_mascara_doc[d] = \
                            self._generacion_mascara_doc.get(d, 0) + 1
            else:
                if capas:
                    self._capas.pop(doc_id, None)
                if miniaturas:
                    self._generacion_mini[doc_id] = \
                        self._generacion_mini.get(doc_id, 0) + 1
                    self._generacion_mascara_doc[doc_id] = \
                        self._generacion_mascara_doc.get(doc_id, 0) + 1

    def _lectura_unica(self, clave, funcion):
        """Como máximo una lectura en curso: las peticiones iguales se
        fusionan (esperan el mismo resultado) y una lectura distinta
        mientras otra trabaja devuelve None al instante, para que el
        llamador sirva su caché marcada ocupado. Así los botones del
        teléfono nunca esperan detrás de una pila de lecturas."""
        with self._candado:
            vuelo = self._en_vuelo.get(clave)
            if vuelo is not None:
                lider = False
            elif self._lectura_en_curso:
                return None
            else:
                vuelo = [threading.Event(), None]
                self._en_vuelo[clave] = vuelo
                self._lectura_en_curso = True
                lider = True
        if not lider:
            vuelo[0].wait(120)
            return vuelo[1]
        try:
            resultado = funcion()
            vuelo[1] = resultado
            return resultado
        finally:
            with self._candado:
                self._en_vuelo.pop(clave, None)
                self._lectura_en_curso = False
            vuelo[0].set()

    def _lectura_en_cola(self, clave, funcion, limite, revisar=None):
        """Como _lectura_unica, pero una lectura distinta espera su
        turno en cola (orden de llegada) hasta `limite` (reloj
        monotónico) en vez de devolver None al instante. Es para las
        miniaturas: Documentos/Inicio/Vista previa las piden a la vez
        y antes todas menos una recibían «ocupado» y quedaban huecos
        para siempre. Mientras espera, `revisar()` se llama en cada
        vuelta por si la miniatura ya apareció en la caché de disco
        (otra petición igual la generó). Las peticiones iguales se
        fusionan como siempre. Devuelve None solo si vence el plazo
        esperando. El estado y las capas no usan esta cola: siguen
        sirviendo su caché marcada ocupado sin esperar, y los botones
        del teléfono mantienen su prioridad en el transporte (la
        lectura abandona si hay botones esperando; la miniatura
        reintenta dentro de su plazo)."""
        turno = object()
        lider = False
        with self._candado:
            self._cola_miniaturas.append(turno)
        try:
            while True:
                if revisar is not None:
                    listo = revisar()
                    if listo is not None:
                        return listo
                vuelo = None
                lider = False
                with self._candado:
                    vuelo = self._en_vuelo.get(clave)
                    if vuelo is None and not self._lectura_en_curso \
                            and self._cola_miniaturas \
                            and self._cola_miniaturas[0] is turno:
                        vuelo = [threading.Event(), None]
                        self._en_vuelo[clave] = vuelo
                        self._lectura_en_curso = True
                        lider = True
                if vuelo is not None:
                    with self._candado:
                        if turno in self._cola_miniaturas:
                            self._cola_miniaturas.remove(turno)
                    if not lider:
                        quedan = limite - time.monotonic()
                        if quedan <= 0 \
                                or not vuelo[0].wait(quedan):
                            return None
                        return vuelo[1]
                    try:
                        resultado = funcion()
                    except Exception as e:   # no dejar colgados a
                        resultado = (500, {"ok": False,   # los fusionados
                                           "msg": str(e)}, None)
                    vuelo[1] = resultado
                    return resultado
                quedan = limite - time.monotonic()
                if quedan <= 0:
                    return None
                time.sleep(min(0.05, quedan))
        finally:
            with self._candado:
                if turno in self._cola_miniaturas:
                    self._cola_miniaturas.remove(turno)
                # Solo el líder limpia su vuelo; si este turno lideró,
                # su vuelo es el de la clave y ya terminó.
                vuelo = self._en_vuelo.get(clave)
                if vuelo is not None and vuelo[0].is_set() is False \
                        and lider:
                    self._en_vuelo.pop(clave, None)
                    self._lectura_en_curso = False
                    vuelo[0].set()

    # -------------------------------------------------------------- estado
    def estado(self, fresco=False, despertar=False):
        """(codigo_http, cuerpo) de GET /api/photoshop/estado.
        Minimizado y sin «despertar»: caché con su hora, sin JSX."""
        if self._minimizado() and not despertar:
            return self._estado_minimizado()
        ahora = self._ahora()
        with self._candado:
            cache = self._estado
            edad = ahora - self._estado_en
        if cache is not None and not fresco and edad < self.TTL_LECTURA:
            return 200, dict(cache)
        resultado = self._lectura_unica("estado", self._leer_estado)
        if resultado is None:
            # Otra lectura trabaja: caché marcada ocupado, sin esperar.
            if cache is not None:
                copia = dict(cache)
                copia["ocupado"] = True
                return 200, copia
            return 200, self._estado_vacio(True, True)
        return resultado

    def _procesar_estado(self, datos):
        """Datos JSX de estado -> cuerpo de /estado, actualizando
        registros y caché. Lo comparten _leer_estado y el refresco
        agrupado: mismo formato de siempre."""
        documentos = []
        activo_id = None
        with self._candado:
            registros = {}
            for doc in datos.get("documentos") or []:
                doc_id = self._id_para_documento(doc)
                registro = {
                    "id": doc_id,
                    "indice": doc.get("indice"),
                    "nombre": doc.get("nombre") or "",
                    "ancho": doc.get("ancho"),
                    "alto": doc.get("alto"),
                    "huella": self._huella_documento(doc),
                }
                registros[doc_id] = registro
                modo = str(doc.get("modo") or "").split(".")[-1] or None
                documentos.append({
                    "id": doc_id,
                    "nombre": registro["nombre"],
                    "ancho": doc.get("ancho"),
                    "alto": doc.get("alto"),
                    "dpi": doc.get("dpi"),
                    "modo": modo,
                    "bits": _BITS.get(str(doc.get("bits") or "")),
                    "perfil": doc.get("perfil"),
                    "guardado": doc.get("guardado"),
                    "activo": bool(doc.get("activo")),
                })
                if doc.get("activo"):
                    activo_id = doc_id
            self._docs = registros
            colores = datos.get("colores") or {}
            pincel = datos.get("pincel")
            cuerpo = {
                "ok": True, "photoshop": True, "ocupado": False,
                "minimizado": False,
                "documentos": documentos, "activoId": activo_id,
                "colores": {"frontal": colores.get("frontal"),
                            "fondo": colores.get("fondo")},
                "pincel": pincel if isinstance(pincel, dict) else None,
                "actualizado": self._ahora(),
            }
            self._estado = cuerpo
            self._estado_en = self._ahora()
        return cuerpo

    def _leer_estado(self):
        estado_t, datos = self._transporte(
            jsx_estado(), lectura=True, plazo_s=self.PLAZO_LECTURA)
        if estado_t == "sin_photoshop":
            with self._candado:
                self._docs.clear()
                self._capas.clear()
            cuerpo = self._estado_vacio(False, False)
            with self._candado:
                self._estado = cuerpo
                self._estado_en = self._ahora()
            return 200, dict(cuerpo)
        if estado_t in ("ocupado", "caducado"):
            with self._candado:
                cache = self._estado
            if cache is not None and cache.get("photoshop"):
                copia = dict(cache)
                copia["ocupado"] = True
                return 200, copia
            return 200, self._estado_vacio(True, True)
        if estado_t != "ok" or not isinstance(datos, dict):
            cuerpo = self._estado_vacio(True, False, str(datos or ""))
            cuerpo["ok"] = False
            return 502, cuerpo
        return 200, dict(self._procesar_estado(datos))

    def _id_para_documento(self, doc):
        """Id de sesión estable entre lecturas: se reconoce el mismo
        documento por (índice, nombre) y, si cambió de sitio, por
        (nombre, ancho, alto) cuando no hay ambigüedad. Llamar con el
        candado puesto."""
        nombre = doc.get("nombre") or ""
        for doc_id, reg in self._docs.items():
            if reg["indice"] == doc.get("indice") \
                    and reg["nombre"] == nombre:
                return doc_id
        candidatos = [doc_id for doc_id, reg in self._docs.items()
                      if reg["nombre"] == nombre
                      and reg["ancho"] == doc.get("ancho")
                      and reg["alto"] == doc.get("alto")]
        if len(candidatos) == 1:
            return candidatos[0]
        self._contador_doc += 1
        huella = hashlib.sha256(
            ("%s|%s|%s" % (nombre, doc.get("ancho"),
                           doc.get("alto"))).encode("utf-8")).hexdigest()[:8]
        return "d%d-%s" % (self._contador_doc, huella)

    @staticmethod
    def _huella_documento(doc):
        """Huella del contenido para la caché de miniaturas: historial
        (largo, posición y nombre del estado activo) y tamaño. Cambiar
        la visibilidad sin tocar el historial no la mueve; las
        operaciones propias de Touch invalidan la miniatura aparte.
        «guardado» no entra: guardar la foto no cambia ni un píxel y
        regenerar la miniatura por eso solo hacía parpadear Photoshop."""
        bruto = "|".join(str(doc.get(c)) for c in (
            "nombre", "ancho", "alto", "historial", "historialActivo",
            "historialNombre"))
        return hashlib.sha256(bruto.encode("utf-8")).hexdigest()[:16]

    def _registro_doc(self, doc_id):
        with self._candado:
            reg = self._docs.get(str(doc_id or ""))
            return dict(reg) if reg else None

    def _asegurar_estado(self):
        """Garantiza una lectura de estado reciente para validar ids;
        devuelve el código HTTP si algo impide seguir."""
        codigo, cuerpo = self.estado()
        if codigo != 200:
            return codigo, cuerpo
        if not cuerpo.get("photoshop"):
            return 409, {"ok": False, "photoshop": False,
                         "msg": "Photoshop no está abierto"}
        return None

    def _conflicto(self, msg, doc_id=None):
        """409 con refresco: invalida la caché, intenta una lectura
        fresca y la adjunta para que el cliente se ponga al día sin
        otra vuelta. Nunca se actúa sobre un id caducado."""
        # 2.4: el conflicto no tira la lista ni las miniaturas: la
        # lectura fresca que sigue compara contra lo último leído
        # y solo cambia lo que cambió de verdad.
        self._invalidar(doc_id, miniaturas=False, capas=False)
        codigo, cuerpo = self.estado(fresco=True)
        salida = {"ok": False, "conflicto": True, "msg": msg}
        if codigo == 200:
            salida["estado"] = cuerpo
        if doc_id and codigo == 200 and cuerpo.get("photoshop"):
            cod_c, cuerpo_c = self.capas(doc_id, fresco=True)
            if cod_c == 200:
                salida["capas"] = cuerpo_c
        return 409, salida

    # --------------------------------------------------------------- capas
    def capas(self, doc_id, fresco=False, despertar=False):
        """(codigo_http, cuerpo) de GET /api/photoshop/capas?doc=.
        Minimizado y sin «despertar»: lo último leído, sin JSX."""
        doc_id = str(doc_id or "")
        ahora = self._ahora()
        with self._candado:
            guardado = self._capas.get(doc_id)
        if self._minimizado() and not despertar:
            if guardado:
                copia = dict(guardado[1])
                copia["minimizado"] = True
                copia["ocupado"] = False
                return 200, copia
            codigo_e, estado_e = self._estado_minimizado()
            return 200, {"ok": True, "photoshop": True,
                         "ocupado": False, "minimizado": True,
                         "doc": doc_id, "capas": [],
                         "actualizado": estado_e.get("actualizado"),
                         "msg": "Photoshop está minimizado; todavía "
                                "no hay capas leídas"}
        if guardado and not fresco \
                and ahora - guardado[0] < self.TTL_LECTURA:
            return 200, dict(guardado[1])
        reg = self._registro_doc(doc_id)
        if reg is None:
            problema = self._asegurar_estado()
            if problema is not None:
                if problema[1].get("photoshop") is False:
                    return 200, {"ok": True, "photoshop": False,
                                 "ocupado": False, "doc": doc_id,
                                 "capas": []}
                return problema
            reg = self._registro_doc(doc_id)
            if reg is None:
                return self._conflicto(
                    "ese documento ya no está abierto tal como se leyó")
        resultado = self._lectura_unica(
            "capas:" + doc_id, lambda: self._leer_capas(doc_id, reg))
        if resultado is None:
            if guardado:
                copia = dict(guardado[1])
                copia["ocupado"] = True
                return 200, copia
            return 200, {"ok": True, "photoshop": True, "ocupado": True,
                         "doc": doc_id, "capas": []}
        return resultado

    @staticmethod
    def _huella_fila_capa(entrada):
        """Huella de lo que se ve en la fila (sin la activa: cambiar
        de capa escogida no es un cambio de la fila)."""
        bruto = json.dumps([
            entrada.get("nombre"), entrada.get("tipo"),
            entrada.get("visible"), entrada.get("grupo"),
            entrada.get("nivel"), entrada.get("mascaraUsuario"),
            entrada.get("mascaraVectorial"),
            entrada.get("mascaraActiva"),
            entrada.get("mascaraEnlazada"), entrada.get("opacidad"),
            entrada.get("relleno"), entrada.get("fusion"),
            entrada.get("fondo"), entrada.get("bloqueos"),
            entrada.get("limites")], sort_keys=True, default=str)
        return hashlib.sha256(bruto.encode("utf-8")).hexdigest()[:16]

    @staticmethod
    def _huella_mini_capa(entrada):
        """Huella visual de la miniatura de la capa: lo que cambia
        su imagen al duplicarla (fusión/opacidad/relleno, máscara
        puesta o quitada, límites). El ojo y los bloqueos no: la
        miniatura se genera con la capa visible en su temporal."""
        bruto = json.dumps([
            entrada.get("tipo"), entrada.get("opacidad"),
            entrada.get("relleno"), entrada.get("fusion"),
            entrada.get("mascaraUsuario"),
            entrada.get("mascaraActiva"),
            entrada.get("limites")], sort_keys=True, default=str)
        return hashlib.sha256(bruto.encode("utf-8")).hexdigest()[:16]

    def _invalidar_mini_capa(self, doc_id, capa_id, mascara=False):
        with self._candado:
            destino = (self._generacion_mascara if mascara
                       else self._generacion_capa_mini)
            clave = (str(doc_id), str(capa_id))
            destino[clave] = destino.get(clave, 0) + 1
            self._huella_mascara.pop(clave, None)

    def _procesar_capas(self, doc_id, datos):
        """Datos JSX de capas -> cuerpo de /capas, actualizando la
        caché y el registro de capas. Lo comparten _leer_capas y el
        refresco agrupado: mismo formato de siempre."""
        activa_ps = datos.get("activaIdPs")
        capas = []
        registro = {}
        for capa in datos.get("capas") or []:
            id_ps = capa.get("idPs")
            capa_id = ("c%d" % id_ps) if isinstance(id_ps, int) else None
            bloqueo = capa.get("bloqueo") or {}
            mascara_u = bool(capa.get("mascaraUsuario"))
            mascara_v = bool(capa.get("mascaraVectorial"))
            entrada = {
                "id": capa_id,
                "nombre": capa.get("nombre") or "",
                "tipo": _tipo_capa(capa),
                "visible": bool(capa.get("visible")),
                "grupo": bool(capa.get("grupo")),
                "nivel": int(capa.get("nivel") or 0),
                "mascara": mascara_u or mascara_v,
                "mascaraUsuario": mascara_u,
                "mascaraVectorial": mascara_v,
                "bloqueo": bool(bloqueo.get("todo")),
                "bloqueos": {
                    "todo": bool(bloqueo.get("todo")),
                    "pixeles": bool(bloqueo.get("pixeles")),
                    "posicion": bool(bloqueo.get("posicion")),
                    "transparencia": bool(bloqueo.get("transparencia")),
                },
                "opacidad": capa.get("opacidad"),
                "relleno": capa.get("relleno"),
                "mascaraActiva": (bool(capa.get("mascaraActiva"))
                                  if capa.get("mascaraActiva")
                                  is not None else mascara_u),
                "mascaraEnlazada": bool(capa.get("mascaraEnlazada")),
                "fusion": _fusion_corta(capa.get("fusion")),
                "activa": id_ps is not None and id_ps == activa_ps,
                "fondo": bool(capa.get("fondo")),
                "limites": capa.get("limites"),
            }
            capas.append(entrada)
            if capa_id is not None:
                registro[capa_id] = {
                    "idPs": id_ps, "nombre": entrada["nombre"],
                    "fondo": entrada["fondo"], "grupo": entrada["grupo"],
                    "mascaraUsuario": mascara_u,
                    "mascaraVectorial": mascara_v,
                    "mascaraActiva": entrada["mascaraActiva"],
                }
        # 2.4: diff contra lo último leído de este documento. Solo
        # las capas cuya huella visual cambió pierden su miniatura;
        # las nuevas no invalidan nada (su clave ya es nueva) y las
        # que no cambiaron se quedan como están, sin duplicados.
        with self._candado:
            anterior = self._capas.get(doc_id)
        previas = {}
        orden_previo = []
        if anterior:
            for entrada_previa in anterior[1].get("capas") or []:
                if entrada_previa.get("id"):
                    previas[entrada_previa["id"]] = entrada_previa
                    orden_previo.append(entrada_previa["id"])
        cambiadas, nuevas, mini_capa, mini_mascara = [], [], [], []
        orden_nuevo = []
        for entrada in capas:
            cid = entrada.get("id")
            if not cid:
                continue
            orden_nuevo.append(cid)
            previa = previas.get(cid)
            if previa is None:
                if anterior:
                    nuevas.append(cid)
                continue
            if (self._huella_fila_capa(previa)
                    != self._huella_fila_capa(entrada)):
                cambiadas.append(cid)
            if (self._huella_mini_capa(previa)
                    != self._huella_mini_capa(entrada)):
                mini_capa.append(cid)
                self._invalidar_mini_capa(doc_id, cid)
            if bool(previa.get("mascaraUsuario")) != bool(
                    entrada.get("mascaraUsuario")):
                mini_mascara.append(cid)
                self._invalidar_mini_capa(doc_id, cid, mascara=True)
        eliminadas = [cid for cid in orden_previo
                      if cid not in orden_nuevo] if anterior else []
        cambios = {
            "primeraLectura": anterior is None,
            "cambiadas": cambiadas, "nuevas": nuevas,
            "eliminadas": eliminadas,
            "miniCapa": mini_capa, "miniMascara": mini_mascara,
            "ordenCambiado": bool(anterior)
            and orden_previo != orden_nuevo,
        }
        cambios["sinCambios"] = bool(anterior) and not (
            cambiadas or nuevas or eliminadas
            or cambios["ordenCambiado"])
        cuerpo = {"ok": True, "photoshop": True, "ocupado": False,
                  "minimizado": False,
                  "doc": doc_id, "capas": capas,
                  "cambios": cambios,
                  "actualizado": self._ahora()}
        with self._candado:
            # El índice puede haber cambiado si se cerraron documentos.
            if doc_id in self._docs and datos.get("indice") is not None:
                self._docs[doc_id]["indice"] = datos["indice"]
            self._capas[doc_id] = (self._ahora(), cuerpo, registro)
        return cuerpo

    def _leer_capas(self, doc_id, reg):
        estado_t, datos = self._transporte(
            jsx_capas(reg["indice"], reg["nombre"]),
            lectura=True, plazo_s=self.PLAZO_LECTURA)
        if estado_t == "sin_photoshop":
            return 200, {"ok": True, "photoshop": False,
                         "ocupado": False, "doc": doc_id, "capas": []}
        if estado_t in ("ocupado", "caducado"):
            with self._candado:
                guardado = self._capas.get(doc_id)
            if guardado:
                copia = dict(guardado[1])
                copia["ocupado"] = True
                return 200, copia
            return 200, {"ok": True, "photoshop": True, "ocupado": True,
                         "doc": doc_id, "capas": []}
        if estado_t != "ok" or not isinstance(datos, dict):
            return 502, {"ok": False, "doc": doc_id, "capas": [],
                         "msg": str(datos or "Photoshop no contestó")}
        if datos.get("caducado"):
            return self._conflicto(datos.get("msg") or
                                   "ese documento cambió", doc_id)
        return 200, dict(self._procesar_capas(doc_id, datos))

    # ------------------------------------------------------------ refresco
    def _capas_minimizadas(self, doc_id):
        """Capas para el refresco minimizado: lo último leído de ese
        documento (o del activo guardado), sin mandar JSX."""
        with self._candado:
            guardado = self._capas.get(doc_id) if doc_id else None
            if guardado is None and self._estado:
                activo = self._estado.get("activoId")
                guardado = self._capas.get(activo)
                doc_id = activo
        if guardado:
            copia = dict(guardado[1])
            copia["minimizado"] = True
            copia["ocupado"] = False
            return copia
        _codigo, estado_e = self._estado_minimizado()
        return {"ok": True, "photoshop": True, "ocupado": False,
                "minimizado": True, "doc": doc_id or "", "capas": [],
                "actualizado": estado_e.get("actualizado"),
                "msg": "Photoshop está minimizado; todavía no hay "
                       "capas leidas"}

    def refresco(self, doc_id=None, fresco=False, despertar=False,
                 actualizar=False):
        """(codigo_http, {estado, capas}) de
        GET /api/photoshop/refresco?doc= : estado y capas en UNA
        sola entrada JSX (2.2, contra el parpadeo de entrar en
        Capas o tocar Actualizar). Sin doc, las capas del activo.
        Con actualizar=True (Actualizar manual) se invalidan las
        miniaturas de máscara/capa del documento cuya huella
        registrada ya no coincide: pintar una máscara en Photoshop
        se recoge al Actualizar, sin regenerarlas al navegar.
        Minimizado y sin despertar: cachés con su hora, 0 JSX.
        Ocupado: cachés marcadas ocupado, como estado/capas.
        Un doc que la sesión no conoce contesta 409 conflicto con
        el estado recién leído adjunto, para reintentar con el id
        vigente sin una segunda lectura de estado."""
        doc_id = str(doc_id or "") or None
        if self._minimizado() and not despertar:
            _codigo, estado_m = self._estado_minimizado()
            return 200, {"ok": True, "estado": estado_m,
                         "capas": self._capas_minimizadas(doc_id)}
        ahora = self._ahora()
        with self._candado:
            cache_estado = self._estado
            edad_estado = ahora - self._estado_en
            objetivo = doc_id or (cache_estado or {}).get("activoId")
            guardado = self._capas.get(objetivo) if objetivo else None
        if not fresco and cache_estado is not None \
                and edad_estado < self.TTL_LECTURA and guardado \
                and ahora - guardado[0] < self.TTL_LECTURA:
            return 200, {"ok": True, "estado": dict(cache_estado),
                         "capas": dict(guardado[1])}
        reg = self._registro_doc(doc_id) if doc_id else None
        clave = "refresco:" + (doc_id or "activo")
        resultado = self._lectura_unica(
            clave, lambda: self._leer_refresco(doc_id, reg, actualizar))
        if resultado is None:
            # Otra lectura trabaja: cachés marcadas ocupado.
            if cache_estado is not None:
                estado_o = dict(cache_estado)
                estado_o["ocupado"] = True
            else:
                estado_o = self._estado_vacio(True, True)
            if guardado:
                capas_o = dict(guardado[1])
                capas_o["ocupado"] = True
            else:
                capas_o = {"ok": True, "photoshop": True,
                           "ocupado": True, "doc": objetivo or "",
                           "capas": []}
            return 200, {"ok": True, "estado": estado_o,
                         "capas": capas_o}
        return resultado

    def _leer_refresco(self, doc_id, reg, actualizar=False):
        if reg is not None:
            cuerpo_jsx = jsx_refresco(reg["indice"], reg["nombre"])
        else:
            # Sin doc pedido (o desconocido para la sesión): capas
            # del activo en la misma entrada; si se pidió un doc
            # desconocido se contesta conflicto con este estado.
            cuerpo_jsx = jsx_refresco()
        estado_t, datos = self._transporte(
            cuerpo_jsx, lectura=True, plazo_s=self.PLAZO_LECTURA)
        if estado_t == "sin_photoshop":
            with self._candado:
                self._docs.clear()
                self._capas.clear()
            cuerpo_e = self._estado_vacio(False, False)
            with self._candado:
                self._estado = cuerpo_e
                self._estado_en = self._ahora()
            return 200, {"ok": True, "estado": dict(cuerpo_e),
                         "capas": {"ok": True, "photoshop": False,
                                   "ocupado": False,
                                   "doc": doc_id or "", "capas": []}}
        if estado_t in ("ocupado", "caducado"):
            with self._candado:
                cache_estado = self._estado
                objetivo = doc_id or (cache_estado or {}).get(
                    "activoId")
                guardado = self._capas.get(objetivo) if objetivo \
                    else None
            if cache_estado is not None and \
                    cache_estado.get("photoshop"):
                estado_o = dict(cache_estado)
                estado_o["ocupado"] = True
            else:
                estado_o = self._estado_vacio(True, True)
            if guardado:
                capas_o = dict(guardado[1])
                capas_o["ocupado"] = True
            else:
                capas_o = {"ok": True, "photoshop": True,
                           "ocupado": True, "doc": objetivo or "",
                           "capas": []}
            return 200, {"ok": True, "estado": estado_o,
                         "capas": capas_o}
        if estado_t != "ok" or not isinstance(datos, dict) \
                or not isinstance(datos.get("estado"), dict):
            cuerpo_e = self._estado_vacio(True, False,
                                          str(datos or ""))
            cuerpo_e["ok"] = False
            return 502, {"ok": False,
                         "msg": str(datos or "Photoshop no contestó"),
                         "estado": cuerpo_e,
                         "capas": {"ok": False, "doc": doc_id or "",
                                   "capas": []}}
        reg_previo = self._registro_doc(doc_id) if doc_id else None
        huella_previa = reg_previo["huella"] if reg_previo else None
        estado_cuerpo = self._procesar_estado(datos["estado"])
        datos_capas = datos.get("capas") or {}
        objetivo = doc_id or estado_cuerpo.get("activoId")
        if doc_id and reg is None:
            # Se pidió un documento que la sesión no conocía: las
            # capas leídas son las del activo, no las suyas. No se
            # sirven como si fueran del pedido.
            return 409, {"ok": False, "conflicto": True,
                         "msg": "ese documento ya no está abierto "
                                "tal como se leyo",
                         "estado": dict(estado_cuerpo)}
        if not estado_cuerpo.get("documentos"):
            return 200, {"ok": True, "estado": dict(estado_cuerpo),
                         "capas": {"ok": True, "photoshop": True,
                                   "ocupado": False,
                                   "minimizado": False,
                                   "doc": objetivo or "",
                                   "capas": [],
                                   "actualizado": self._ahora()}}
        if datos_capas.get("caducado"):
            with self._candado:
                self._capas.pop(objetivo, None)
            return 409, {"ok": False, "conflicto": True,
                         "msg": datos_capas.get("msg") or
                         "ese documento cambió",
                         "estado": dict(estado_cuerpo)}
        capas_cuerpo = self._procesar_capas(objetivo, datos_capas)
        cambios = capas_cuerpo.get("cambios") or {}
        reg_obj = self._registro_doc(objetivo)
        historial_cambio = bool(
            huella_previa and reg_obj
            and reg_obj["huella"] != huella_previa)
        activa = next((c for c in capas_cuerpo["capas"]
                       if c.get("activa") and c.get("id")), None)
        registrada = None
        if activa is not None:
            with self._candado:
                registrada = self._huella_mascara.get(
                    (str(objetivo), activa["id"]))
        # Si alguna fila cambió sus datos, eso ya explica el
        # historial nuevo: no se suma la capa activa.
        explicado = bool(cambios.get("cambiadas")
                         or cambios.get("nuevas")
                         or cambios.get("eliminadas")
                         or cambios.get("ordenCambiado"))
        pintado = bool(actualizar and activa is not None
                       and not explicado
                       and registrada and reg_obj
                       and registrada != reg_obj["huella"]
                       and activa["id"] not in (
                           cambios.get("miniCapa") or []))
        cambio_propio = False
        if actualizar:
            with self._candado:
                cambio_propio = self._cambio_propio.pop(
                    str(objetivo), False)
        if pintado and cambio_propio:
            # El historial nuevo lo hizo Touch (fusión/ojo/máscara
            # desde la tablet): las miniaturas ya están al día, se
            # registra la huella nueva y no se regenera nada.
            pintado = False
            with self._candado:
                for clave_h in list(self._huella_mascara):
                    if clave_h[0] == str(objetivo):
                        self._huella_mascara[clave_h] = \
                            reg_obj["huella"]
        if pintado:
            # Pintó dentro de una capa sin que cambiara ningún dato
            # de la lista: no se sabe cuál, pero se pinta en la
            # activa. Solo su miniatura (y su máscara) se regenera;
            # antes se regeneraban todas las visibles.
            self._invalidar_mini_capa(objetivo, activa["id"])
            cambios.setdefault("miniCapa", []).append(activa["id"])
            if activa.get("mascaraUsuario"):
                self._invalidar_mini_capa(
                    objetivo, activa["id"], mascara=True)
                cambios.setdefault("miniMascara", []).append(
                    activa["id"])
            cambios["sinCambios"] = False
            cambios["pintadoEnActiva"] = activa["id"]
        if estado_cuerpo.get("activoId") not in (None, objetivo):
            cambios["documentoCambiado"] = True
            cambios["sinCambios"] = False
        sin_cambios = bool(cambios.get("sinCambios")) and (
            not historial_cambio or cambio_propio)
        return 200, {"ok": True, "estado": dict(estado_cuerpo),
                     "capas": dict(capas_cuerpo),
                     "sinCambios": sin_cambios,
                     "cambios": cambios,
                     "actualizado": self._ahora()}

    def _invalidar_mascaras_cambiadas(self, doc_id, huella_actual):
        """(2.3, ya no se usa en el refresco: la 2.4 invalida solo
        la capa que cambió; se conserva por si hay que volver.)
        Actualizar manual: fuera las miniaturas de máscara/capa
        de ese documento generadas con otra huella (la máscara se
        pintó en Photoshop desde entonces) o sin huella registrada
        (generadas por una version anterior: no se sabe si valen).
        Las que coinciden se quedan: Actualizar sin cambios no
        regenera ninguna, 0 duplicados."""
        with self._candado:
            claves = [clave for clave in self._huella_mascara
                      if clave[0] == doc_id]
            for clave in claves:
                if self._huella_mascara[clave] != huella_actual:
                    self._generacion_mascara[clave] = \
                        self._generacion_mascara.get(clave, 0) + 1
                    del self._huella_mascara[clave]
            # Entradas del índice persistido sin huella registrada
            # en memoria (p. ej. tras reiniciar con índice viejo).
            for clave_indice, entrada in list(self._ultima_mini.items()):
                partes = clave_indice.split("|")
                if len(partes) < 3 or partes[0] != doc_id \
                        or not partes[2]:
                    continue
                capa_id = partes[2]
                if (doc_id, capa_id) in self._huella_mascara:
                    continue
                if entrada.get("huella") != huella_actual:
                    clave = (doc_id, capa_id)
                    self._generacion_mascara[clave] = \
                        self._generacion_mascara.get(clave, 0) + 1
                    entrada.pop("huella", None)

    def _registro_capa(self, doc_id, capa_id):
        """Valida (doc, capa) contra la última lectura, leyéndola si
        aún no la hay. Devuelve (reg_doc, reg_capa, problema)."""
        reg_doc = self._registro_doc(doc_id)
        if reg_doc is None:
            problema = self._asegurar_estado()
            if problema is not None:
                return None, None, problema
            reg_doc = self._registro_doc(doc_id)
            if reg_doc is None:
                return None, None, self._conflicto(
                    "ese documento ya no está abierto tal como se leyó")
        with self._candado:
            guardado = self._capas.get(str(doc_id))
        if guardado is None:
            codigo, cuerpo = self.capas(doc_id)
            if codigo != 200:
                return None, None, (codigo, cuerpo)
            with self._candado:
                guardado = self._capas.get(str(doc_id))
        registro = guardado[2] if guardado else {}
        reg_capa = registro.get(str(capa_id or ""))
        if reg_capa is None:
            return None, None, self._conflicto(
                "esa capa ya no está en el documento tal como se leyó",
                str(doc_id))
        return reg_doc, reg_capa, None

    # ---------------------------------------------------------- operaciones
    def _operar(self, cuerpo_jsx, doc_id=None, despertar=False):
        """Ejecuta una operación (prioridad de botón) y traduce el
        resultado: caducado dentro de Photoshop -> 409 con refresco;
        ocupado/sin Photoshop -> respuesta honesta sin reintentar.
        Minimizado y sin «despertar» confirmado: 409 minimizado,
        sin mandar nada (Touch avisa y reintenta despertando)."""
        if self._minimizado() and not despertar:
            return self._operacion_minimizada()
        estado_t, datos = self._transporte(
            cuerpo_jsx, lectura=False, plazo_s=self.PLAZO_OPERACION)
        if estado_t == "sin_photoshop":
            return 409, {"ok": False, "photoshop": False,
                         "msg": "Photoshop no está abierto"}
        if estado_t in ("ocupado", "caducado"):
            return 409, {"ok": False, "ocupado": True,
                         "msg": "Photoshop está ocupado (puede tener "
                                "un diálogo abierto); no se ha hecho "
                                "nada, inténtalo otra vez"}
        if estado_t != "ok" or not isinstance(datos, dict):
            return 502, {"ok": False,
                         "msg": str(datos or "Photoshop no contestó")}
        if datos.get("caducado"):
            return self._conflicto(datos.get("msg") or
                                   "Photoshop cambió entre la lectura "
                                   "y el toque", doc_id)
        return 200, datos

    def seleccionar(self, datos):
        doc_id = datos.get("doc")
        capa_id = datos.get("capa")
        if capa_id:
            if not doc_id:
                return 400, {"ok": False,
                             "msg": "para seleccionar una capa hace "
                                    "falta también el documento"}
            reg_doc, reg_capa, problema = self._registro_capa(doc_id,
                                                              capa_id)
            if problema is not None:
                return problema
            codigo, salida = self._operar(
                jsx_seleccionar_capa(reg_doc["indice"], reg_doc["nombre"],
                                     reg_capa["idPs"]), str(doc_id),
                despertar=bool(datos.get("despertar")))
            if codigo == 200:
                self._marcar_activa(str(doc_id), str(capa_id))
                return 200, {"ok": True, "msg": ""}
            return codigo, salida
        if doc_id:
            reg_doc = self._registro_doc(doc_id)
            if reg_doc is None:
                problema = self._asegurar_estado()
                if problema is not None:
                    return problema
                reg_doc = self._registro_doc(doc_id)
                if reg_doc is None:
                    return self._conflicto(
                        "ese documento ya no está abierto tal como "
                        "se leyó")
            codigo, salida = self._operar(
                jsx_seleccionar_documento(reg_doc["indice"],
                                          reg_doc["nombre"]), str(doc_id),
                despertar=bool(datos.get("despertar")))
            if codigo == 200:
                with self._candado:
                    if self._estado:
                        for d in self._estado["documentos"]:
                            d["activo"] = d["id"] == str(doc_id)
                        self._estado["activoId"] = str(doc_id)
                        # Lo acabamos de hacer nosotros: la caché
                        # local vale durante su TTL sin releer.
                        self._estado_en = self._ahora()
                return 200, {"ok": True, "msg": ""}
            return codigo, salida
        return 400, {"ok": False,
                     "msg": "hace falta el documento o la capa a "
                            "seleccionar"}

    def _marcar_activa(self, doc_id, capa_id):
        with self._candado:
            guardado = self._capas.get(doc_id)
            if guardado:
                for capa in guardado[1]["capas"]:
                    capa["activa"] = capa["id"] == capa_id

    def visibilidad(self, datos):
        doc_id, capa_id = datos.get("doc"), datos.get("capa")
        if not doc_id or not capa_id or "visible" not in datos:
            return 400, {"ok": False,
                         "msg": "hacen falta doc, capa y visible"}
        visible = bool(datos["visible"])
        reg_doc, reg_capa, problema = self._registro_capa(doc_id, capa_id)
        if problema is not None:
            return problema
        codigo, salida = self._operar(
            jsx_visibilidad(reg_doc["indice"], reg_doc["nombre"],
                            reg_capa["idPs"], visible), str(doc_id),
            despertar=bool(datos.get("despertar")))
        if codigo != 200:
            return codigo, salida
        # Confirmación de solo esta capa, en la misma entrada JSX.
        with self._candado:
            self._cambio_propio[str(doc_id)] = True
        real = salida.get("visible")
        real = visible if real is None else bool(real)
        with self._candado:
            guardado = self._capas.get(str(doc_id))
            if guardado:
                for capa in guardado[1]["capas"]:
                    if capa["id"] == str(capa_id):
                        capa["visible"] = real
            self._generacion_mini[str(doc_id)] = \
                self._generacion_mini.get(str(doc_id), 0) + 1
        return 200, {"ok": True, "msg": "", "visible": real,
                     "capa": str(capa_id)}

    def eliminar(self, datos):
        doc_id, capa_id = datos.get("doc"), datos.get("capa")
        if not doc_id or not capa_id:
            return 400, {"ok": False, "msg": "hacen falta doc y capa"}
        reg_doc, reg_capa, problema = self._registro_capa(doc_id, capa_id)
        if problema is not None:
            return problema
        if reg_capa.get("fondo"):
            return 409, {"ok": False,
                         "msg": "la capa de fondo no se puede eliminar"}
        codigo, salida = self._operar(
            jsx_eliminar(reg_doc["indice"], reg_doc["nombre"],
                         reg_capa["idPs"]), str(doc_id),
            despertar=bool(datos.get("despertar")))
        if codigo != 200:
            return codigo, salida
        with self._candado:
            self._cambio_propio[str(doc_id)] = True
        # Solo esa fila sale de la caché; las demás ni se releen ni
        # pierden su miniatura (2.4).
        with self._candado:
            guardado = self._capas.get(str(doc_id))
            if guardado:
                # Un grupo se va con sus capas hijas (las que
                # siguen con nivel mayor), sin releer la lista.
                lista = guardado[1]["capas"]
                fuera = set()
                nivel_grupo = None
                for c in lista:
                    if c["id"] == str(capa_id):
                        fuera.add(c["id"])
                        nivel_grupo = c.get("nivel") or 0
                    elif nivel_grupo is not None:
                        if (c.get("nivel") or 0) > nivel_grupo:
                            fuera.add(c["id"])
                        else:
                            nivel_grupo = None
                guardado[1]["capas"] = [
                    c for c in lista if c["id"] not in fuera]
                for cid in fuera:
                    guardado[2].pop(cid, None)
            self._generacion_mini[str(doc_id)] = \
                self._generacion_mini.get(str(doc_id), 0) + 1
        return 200, {"ok": True, "msg": "",
                     "eliminada": str(capa_id)}

    def capa_propiedades(self, datos):
        doc_id, capa_id = datos.get("doc"), datos.get("capa")
        if not doc_id or not capa_id:
            return 400, {"ok": False, "msg": "hacen falta doc y capa"}
        opacidad = datos.get("opacidad")
        if opacidad is not None:
            try:
                opacidad = float(opacidad)
            except Exception:
                return 400, {"ok": False, "msg": "opacidad no válida"}
            if not 0 <= opacidad <= 100:
                return 400, {"ok": False,
                             "msg": "la opacidad va de 0 a 100"}
        relleno = datos.get("relleno")
        if relleno is not None:
            try:
                relleno = float(relleno)
            except Exception:
                return 400, {"ok": False, "msg": "relleno no válido"}
            if not 0 <= relleno <= 100:
                return 400, {"ok": False,
                             "msg": "el relleno va de 0 a 100"}
        fusion = datos.get("fusion")
        fusion_jsx = None
        if fusion is not None:
            fusion_jsx = FUSIONES.get(str(fusion).strip().lower()
                                      .replace(" ", "").replace("_", ""))
            if fusion_jsx is None:
                return 400, {"ok": False,
                             "msg": "modo de fusión no reconocido"}
        bloqueo = datos.get("bloqueo")
        if bloqueo is not None and not isinstance(bloqueo, (bool, dict)):
            return 400, {"ok": False, "msg": "bloqueo no válido"}
        if isinstance(bloqueo, dict):
            bloqueo = {k: bool(v) for k, v in bloqueo.items()
                       if k in ("todo", "pixeles", "posicion",
                                "transparencia")}
            if not bloqueo:
                bloqueo = None
        if (opacidad is None and relleno is None
                and fusion_jsx is None and bloqueo is None):
            return 400, {"ok": False,
                         "msg": "nada que cambiar: manda opacidad, "
                                "relleno, fusion o bloqueo"}
        reg_doc, reg_capa, problema = self._registro_capa(doc_id, capa_id)
        if problema is not None:
            return problema
        codigo, salida = self._operar(
            jsx_capa_propiedades(reg_doc["indice"], reg_doc["nombre"],
                                 reg_capa["idPs"], opacidad, fusion_jsx,
                                 bloqueo, relleno=relleno), str(doc_id),
            despertar=bool(datos.get("despertar")))
        if codigo != 200:
            return codigo, salida
        # 2.4: se actualiza solo esta capa en la caché con los
        # valores leídos de vuelta en la misma entrada JSX, y solo
        # su miniatura de capa se regenera si cambió lo visual.
        # Antes _invalidar tiraba la lista y las miniaturas de
        # todas: cambiar la fusión parpadeaba por cada capa.
        with self._candado:
            self._cambio_propio[str(doc_id)] = True
        real = {"opacidad": salida.get("opacidad"),
                "relleno": salida.get("relleno"),
                "fusion": _fusion_corta(salida.get("fusion")),
                "bloqueo": salida.get("bloqueo")}
        with self._candado:
            guardado = self._capas.get(str(doc_id))
            if guardado:
                for capa in guardado[1]["capas"]:
                    if capa["id"] != str(capa_id):
                        continue
                    if real["opacidad"] is not None:
                        capa["opacidad"] = real["opacidad"]
                    if real["relleno"] is not None:
                        capa["relleno"] = real["relleno"]
                    if real["fusion"]:
                        capa["fusion"] = real["fusion"]
                    if isinstance(real["bloqueo"], dict):
                        capa["bloqueos"] = {
                            k: bool(real["bloqueo"].get(k))
                            for k in ("todo", "pixeles", "posicion",
                                      "transparencia")}
                        capa["bloqueo"] = capa["bloqueos"]["todo"]
            if (opacidad is not None or relleno is not None
                    or fusion_jsx is not None):
                self._generacion_mini[str(doc_id)] = \
                    self._generacion_mini.get(str(doc_id), 0) + 1
        if (opacidad is not None or relleno is not None
                or fusion_jsx is not None):
            self._invalidar_mini_capa(str(doc_id), str(capa_id))
        salida_cuerpo = {"ok": True, "msg": "",
                         "capa": str(capa_id)}
        salida_cuerpo.update(real)
        return 200, salida_cuerpo

    def mascara_accion(self, datos):
        """POST /api/photoshop/mascara {doc, capa, accion} con
        accion activar|desactivar|seleccionar|anadir. Activar y
        desactivar se verifican en Photoshop; seleccionar pone el
        canal máscara delante. Añadir no se intenta (la vía por
        descriptor falló en el Photoshop real en el kit): 422
        honesto sin mandar JSX, para que Touch avise sin fingir."""
        doc_id, capa_id = datos.get("doc"), datos.get("capa")
        accion = str(datos.get("accion") or "").strip().lower()
        if not doc_id or not capa_id:
            return 400, {"ok": False, "msg": "hacen falta doc y capa"}
        if accion not in ("activar", "desactivar", "seleccionar",
                          "anadir", "añadir"):
            return 400, {"ok": False,
                         "msg": "acción de máscara no reconocida"}
        if accion in ("anadir", "añadir"):
            return 422, {"ok": False, "sinAnadir": True,
                         "msg": "añadir la máscara desde Touch aún "
                                "no está probado en tu Photoshop; "
                                "añádela en Photoshop y toca "
                                "Actualizar"}
        reg_doc, reg_capa, problema = self._registro_capa(doc_id,
                                                          capa_id)
        if problema is not None:
            return problema
        if not reg_capa.get("mascaraUsuario"):
            return 422, {"ok": False, "sinMascara": True,
                         "msg": "esa capa no tiene máscara de "
                                "usuario (puede ser solo vectorial)"}
        if accion == "seleccionar":
            cuerpo = jsx_mascara_seleccionar(
                reg_doc["indice"], reg_doc["nombre"],
                reg_capa["idPs"])
        else:
            cuerpo = jsx_mascara_activar(
                reg_doc["indice"], reg_doc["nombre"],
                reg_capa["idPs"], accion == "activar")
        codigo, salida = self._operar(
            cuerpo, str(doc_id),
            despertar=bool(datos.get("despertar")))
        if codigo != 200:
            return codigo, salida
        if accion in ("activar", "desactivar"):
            activa = bool(salida.get("mascaraActiva"))
            with self._candado:
                guardado = self._capas.get(str(doc_id))
                if guardado:
                    for capa in guardado[1]["capas"]:
                        if capa["id"] == str(capa_id):
                            capa["mascaraActiva"] = activa
                    if str(capa_id) in guardado[2]:
                        guardado[2][str(capa_id)]["mascaraActiva"] = \
                            activa
            with self._candado:
                self._cambio_propio[str(doc_id)] = True
            # Solo el documento cambia de aspecto; la miniatura de
            # la máscara es la misma (la raya roja es de la tablet)
            # y las demás capas ni se tocan (2.4).
            with self._candado:
                self._generacion_mini[str(doc_id)] = \
                    self._generacion_mini.get(str(doc_id), 0) + 1
            return 200, {"ok": True, "msg": "",
                         "capa": str(capa_id),
                         "mascaraActiva": activa}
        self._marcar_activa(str(doc_id), str(capa_id))
        with self._candado:
            guardado = self._capas.get(str(doc_id))
            if guardado:
                for capa in guardado[1]["capas"]:
                    capa["mascaraSeleccionada"] = \
                        capa["id"] == str(capa_id)
        return 200, {"ok": True, "msg": "",
                     "capa": str(capa_id),
                     "mascaraSeleccionada": True}

    def deshacer(self, datos=None):
        datos = datos or {}
        codigo, salida = self._operar(
            jsx_deshacer(), despertar=bool(datos.get("despertar")))
        if codigo != 200:
            return codigo, salida
        # Deshacer puede traer de vuelta una capa: se relee la
        # huella (una entrada) y el diff pone solo esa fila; las
        # miniaturas de las demás se quedan (2.4).
        self._invalidar(miniaturas=False)
        with self._candado:
            for d in list(self._docs):
                self._generacion_mini[d] = \
                    self._generacion_mini.get(d, 0) + 1
        return 200, {"ok": True, "msg": ""}

    def colores(self, datos):
        frontal = fondo = None
        if datos.get("frontal") is not None:
            frontal = color_valido(datos["frontal"])
            if frontal is None:
                return 400, {"ok": False, "msg": "color frontal no válido"}
        if datos.get("fondo") is not None:
            fondo = color_valido(datos["fondo"])
            if fondo is None:
                return 400, {"ok": False, "msg": "color de fondo no válido"}
        if frontal is None and fondo is None:
            return 400, {"ok": False,
                         "msg": "manda el color frontal, el de fondo, "
                                "o los dos"}
        codigo, salida = self._operar(
            jsx_colores(frontal, fondo),
            despertar=bool(datos.get("despertar")))
        if codigo != 200:
            return codigo, salida
        colores = salida.get("colores") or {}
        with self._candado:
            if self._estado:
                self._estado["colores"] = {
                    "frontal": colores.get("frontal"),
                    "fondo": colores.get("fondo")}
        return 200, {"ok": True, "msg": "", "colores": colores}

    def herramienta(self, datos):
        tid = str(datos.get("herramienta") or "")
        if not herramienta_valida(tid):
            return 400, {"ok": False, "msg": "herramienta no válida"}
        if self._ejecutar_herramienta is None:
            return 503, {"ok": False,
                         "msg": "herramientas no disponibles"}
        if self._minimizado() and not datos.get("despertar"):
            return self._operacion_minimizada()
        ok, msg = self._ejecutar_herramienta(tid)
        if ok:
            # La herramienta cambia lo que lee el pincel: la próxima
            # lectura de estado lo recoge.
            with self._candado:
                self._estado_en = 0.0
        return 200, {"ok": bool(ok), "msg": msg or ""}

    def tras_accion_existente(self):
        """Un botón/acción existente pudo cambiar cualquier cosa en
        Photoshop: la próxima lectura de huella lo recoge con el
        diff (solo filas/miniaturas cambiadas). No se tiran las
        miniaturas de todas por adelantado (2.4)."""
        self._invalidar(miniaturas=False, capas=False)
        with self._candado:
            for d in list(self._docs):
                self._generacion_mini[d] = \
                    self._generacion_mini.get(d, 0) + 1

    # ----------------------------------------------------------- miniaturas
    def _ruta_cache(self, clave):
        return os.path.join(self._carpeta_cache, clave + ".jpg")

    def _podar_cache(self, conservar=None):
        """Límites de la caché en disco: fuera lo de más de 7 días y,
        si el total pasa del tope, fuera lo más viejo primero. La
        caché vive fuera de la configuración y de los respaldos. La
        última miniatura buena de cada documento y tamaño no se poda:
        es el respaldo que se sirve si generar falla."""
        try:
            nombres = os.listdir(self._carpeta_cache)
        except Exception:
            return
        protegidas = set()
        if conservar:
            protegidas.add(conservar)
        with self._candado:
            for entrada in self._ultima_mini.values():
                protegidas.add(os.path.join(
                    self._carpeta_cache, entrada["archivo"]))
        ahora = self._ahora()
        archivos = []
        for nombre in nombres:
            if not nombre.endswith(".jpg"):
                continue
            ruta = os.path.join(self._carpeta_cache, nombre)
            try:
                st = os.stat(ruta)
            except Exception:
                continue
            if ahora - st.st_mtime > self.CACHE_MAX_EDAD \
                    and ruta not in protegidas:
                try:
                    os.remove(ruta)
                    continue
                except Exception:
                    pass
            archivos.append((st.st_mtime, st.st_size, ruta))
        total = sum(a[1] for a in archivos)
        for _mtime, tamano, ruta in sorted(archivos):
            if total <= self.CACHE_MAX_BYTES:
                break
            if ruta in protegidas:
                continue
            try:
                os.remove(ruta)
                total -= tamano
            except Exception:
                pass

    @classmethod
    def _tam_cubo(cls, tam):
        """Tamaño pedido -> cubo de caché que lo cubre."""
        for cubo in cls.TAMANOS_MINIATURA:
            if tam <= cubo:
                return cubo
        return cls.TAMANOS_MINIATURA[-1]

    def _clave_miniatura(self, doc_id, reg_doc, tam, capa_id=None,
                         mascara=False):
        """Clave de caché en disco. Documento: huella (historial) y
        generación, como siempre. Máscara/capa (2.2): SIN la huella
        del documento entero -cualquier edición en Photoshop
        invalidaba todas las máscaras y al volver a Capas se
        regeneraban todas, un duplicado y un parpadeo por mascara-;
        manda la capa con su generación propia (operaciones de
        Touch y el Actualizar manual si la huella registrada
        cambió)."""
        with self._candado:
            if capa_id:
                bruto = "|".join([
                    str(doc_id), str(capa_id),
                    str(self._generacion_mascara_doc.get(
                        str(doc_id), 0)),
                    str((self._generacion_mascara if mascara
                         else self._generacion_capa_mini).get(
                        (str(doc_id), str(capa_id)), 0)),
                    str(tam), "mascara" if mascara else "capa"])
            else:
                bruto = "|".join([
                    str(doc_id), reg_doc["huella"],
                    str(self._generacion_mini.get(str(doc_id), 0)),
                    str(tam), "", ""])
        prefijo = "mascara" if mascara else ("capa" if capa_id
                                             else "doc")
        return prefijo + "-" + hashlib.sha256(
            bruto.encode("utf-8")).hexdigest()[:24]

    # ------------------------------------------- última miniatura buena
    def _ruta_indice_ultima_mini(self):
        return os.path.join(self._carpeta_cache, "ultima-buena.json")

    @staticmethod
    def _clave_ultima_mini(doc_id, tam, capa_id=None, mascara=False):
        return "%s|%d|%s%s" % (doc_id, tam, capa_id or "",
                               "|mascara" if mascara else "")

    def _cargar_indice_ultima_mini(self):
        """Índice persistido doc+tamaño -> último archivo bueno, para
        que el respaldo sobreviva a un reinicio del servidor. Si está
        dañado se ignora: la caché de archivos sigue valiendo."""
        try:
            with open(self._ruta_indice_ultima_mini(),
                      encoding="utf-8") as f:
                datos = json.load(f)
            ultimas = datos.get("ultimas") if isinstance(datos, dict) \
                else None
            if not isinstance(ultimas, dict):
                return
            for clave_indice, entrada in ultimas.items():
                if not isinstance(entrada, dict):
                    continue
                archivo = str(entrada.get("archivo") or "")
                clave = str(entrada.get("clave") or "")
                if archivo != os.path.basename(archivo) \
                        or not archivo.endswith(".jpg") \
                        or not re.match(r"^(doc|capa|mascara)-[0-9a-f]{24}$",
                                        clave):
                    continue
                entrada_mini = {"clave": clave, "archivo": archivo}
                huella = str(entrada.get("huella") or "")
                if re.match(r"^[0-9a-f]{16}$", huella):
                    entrada_mini["huella"] = huella
                    partes = str(clave_indice).split("|")
                    if len(partes) >= 3 and partes[2]:
                        self._huella_mascara[(partes[0], partes[2])] = \
                            huella
                self._ultima_mini[str(clave_indice)] = entrada_mini
        except Exception:
            pass

    def _guardar_indice_ultima_mini(self):
        with self._candado_indice_mini:
            with self._candado:
                foto = dict(self._ultima_mini)
            try:
                os.makedirs(self._carpeta_cache, exist_ok=True)
                temporal = self._ruta_indice_ultima_mini() + \
                    ".tmp-%d" % os.getpid()
                with open(temporal, "w", encoding="utf-8") as f:
                    json.dump({"version": 1, "ultimas": foto}, f)
                os.replace(temporal, self._ruta_indice_ultima_mini())
            except Exception:
                pass   # el índice en memoria sigue valiendo

    def _registrar_ultima_mini(self, doc_id, tam, capa_id, clave, ruta,
                               mascara=False, huella=None):
        clave_indice = self._clave_ultima_mini(doc_id, tam, capa_id,
                                              mascara)
        entrada = {"clave": clave, "archivo": os.path.basename(ruta)}
        if huella:
            # Huella del documento al generar esta máscara/capa:
            # el Actualizar manual compara y solo invalida las que
            # cambiaron desde entonces.
            entrada["huella"] = huella
            if capa_id:
                with self._candado:
                    self._huella_mascara[(str(doc_id),
                                          str(capa_id))] = huella
        with self._candado:
            anterior = self._ultima_mini.get(clave_indice)
            if huella is None and anterior is not None \
                    and anterior.get("clave") == clave \
                    and anterior.get("huella"):
                # Servir de caché no borra la huella registrada al
                # generar: sin ella el Actualizar no sabría si la
                # máscara cambió.
                entrada["huella"] = anterior["huella"]
            if anterior == entrada:
                return
            self._ultima_mini[clave_indice] = entrada
        self._guardar_indice_ultima_mini()

    @staticmethod
    def _leer_jpeg_valido(ruta, borrar_invalido=False):
        """Bytes del archivo solo si es un JPEG de verdad (tamaño > 0
        y cabecera FFD8); si no, None y, si se pide, el archivo
        vacío o parcial se borra para que nunca se sirva como imagen
        ni tape la regeneración."""
        try:
            with open(ruta, "rb") as f:
                contenido = f.read()
        except Exception:
            return None
        if len(contenido) >= 2 and contenido[:2] == b"\xff\xd8":
            return contenido
        if borrar_invalido:
            try:
                os.remove(ruta)
            except Exception:
                pass
        return None

    def _miniatura_de_cache(self, doc_id, tam, capa_id, clave, ruta,
                            borrar_invalido=True, mascara=False):
        contenido = self._leer_jpeg_valido(
            ruta, borrar_invalido=borrar_invalido)
        if contenido is None:
            return None
        self._registrar_ultima_mini(doc_id, tam, capa_id, clave, ruta,
                                    mascara)
        return 200, contenido, '"%s"' % clave

    def _ultima_miniatura_buena(self, doc_id, tam, capa_id=None,
                                mascara=False, cualquier_tamano=False):
        """La última miniatura buena de ese documento y tamaño, con
        etag distinto («-ultima») para que ningún cliente la confunda
        con la vigente. None si no hay ninguna válida. Con
        cualquier_tamano (soloCache al navegar) vale la mayor
        guardada de ese documento/capa: enseñarla al instante sin
        duplicar el documento solo por pedir otro tamaño."""
        clave_indice = self._clave_ultima_mini(doc_id, tam, capa_id,
                                              mascara)
        with self._candado:
            entrada = self._ultima_mini.get(clave_indice)
            if entrada is None and cualquier_tamano:
                candidatas = []
                for clave_i, entrada_i in self._ultima_mini.items():
                    partes = clave_i.split("|")
                    if len(partes) < 3 or partes[0] != str(doc_id):
                        continue
                    if partes[2] != (capa_id or ""):
                        continue
                    if ("mascara" in partes[3:]) != bool(mascara):
                        continue
                    try:
                        candidatas.append((int(partes[1]), clave_i,
                                           entrada_i))
                    except Exception:
                        continue
                if candidatas:
                    candidatas.sort()
                    _tam, clave_indice, entrada = candidatas[-1]
        if not entrada:
            return None
        ruta = os.path.join(self._carpeta_cache, entrada["archivo"])
        contenido = self._leer_jpeg_valido(ruta, borrar_invalido=True)
        if contenido is None:
            with self._candado:
                self._ultima_mini.pop(clave_indice, None)
            self._guardar_indice_ultima_mini()
            return None
        return 200, contenido, '"%s-ultima"' % entrada["clave"]

    def miniatura(self, doc_id, tam=480, capa_id=None, mascara=False,
                  despertar=False, solo_cache=False):
        """(codigo, bytes_o_cuerpo, etag) de las miniaturas JPEG.
        Con la huella del estado sin cambiar se sirve el archivo de
        la caché sin molestar a Photoshop. Si hay que generar, la
        petición espera su turno en cola (plazo total
        PLAZO_COLA_MINIATURA, re-comprobando la caché mientras espera)
        en vez de recibir «ocupado» al instante; y si generar falla o
        Photoshop está ocupado, se sirve la última miniatura buena de
        ese documento y tamaño en vez de un hueco. Solo se devuelve
        error sin imagen cuando no hay ninguna buena que servir, o
        cuando el documento/capa ya no es el leído (conflicto, para
        que el cliente se refresque) o la capa está vacía.
        Con mascara=True es la miniatura de la máscara de usuario de
        la capa (misma caché por cubos, cola y última buena).
        Minimizado y sin «despertar»: última buena si la hay y si
        no 409 minimizado, sin generar nada ni mandar JSX.
        Con solo_cache (2.2, al navegar): la última buena guardada
        al instante -de ese tamaño o el mayor que haya- o 409
        soloCache si no hay ninguna; nunca genera ni manda JSX,
        aunque el historial haya cambiado. Generar queda para el
        Actualizar manual o para cuando no hay ninguna."""
        limite = time.monotonic() + self.PLAZO_COLA_MINIATURA
        try:
            tam = int(tam)
        except Exception:
            return 400, {"ok": False, "msg": "tamaño no válido"}, None
        tam = self._tam_cubo(max(32, min(1600, tam)))
        if mascara and not capa_id:
            return 400, {"ok": False,
                         "msg": "para la miniatura de la máscara "
                                "hace falta la capa"}, None
        if solo_cache:
            ultima = self._ultima_miniatura_buena(
                doc_id, tam, capa_id, mascara, cualquier_tamano=True)
            if ultima is not None:
                return ultima
            return 409, {"ok": False, "soloCache": True,
                         "minimizado": bool(self._minimizado()
                                            and not despertar),
                         "msg": "todavía no hay miniatura guardada "
                                "de eso"}, None
        if self._minimizado() and not despertar:
            ultima = self._ultima_miniatura_buena(
                doc_id, tam, capa_id, mascara)
            if ultima is not None:
                return ultima
            codigo_m, cuerpo_m = self._operacion_minimizada()
            return codigo_m, cuerpo_m, None
        reg_doc = self._registro_doc(doc_id)
        if reg_doc is None:
            problema = self._asegurar_estado()
            if problema is not None:
                return problema[0], problema[1], None
            reg_doc = self._registro_doc(doc_id)
            if reg_doc is None:
                codigo, cuerpo = self._conflicto(
                    "ese documento ya no está abierto tal como se leyó")
                return codigo, cuerpo, None
        reg_capa = None
        if capa_id:
            _rd, reg_capa, problema = self._registro_capa(doc_id, capa_id)
            if problema is not None:
                return problema[0], problema[1], None
        if mascara and not (reg_capa or {}).get("mascaraUsuario"):
            return 422, {"ok": False, "sinMascara": True,
                         "msg": "esa capa no tiene máscara de "
                                "usuario (puede ser solo vectorial); "
                                "sin miniatura de máscara"}, None
        clave = self._clave_miniatura(doc_id, reg_doc, tam, capa_id,
                                      mascara)
        ruta = self._ruta_cache(clave)
        de_cache = self._miniatura_de_cache(doc_id, tam, capa_id,
                                            clave, ruta,
                                            mascara=mascara)
        if de_cache is not None:
            return de_cache
        resultado = self._lectura_en_cola(
            "miniatura:" + clave,
            lambda: self._generar_miniatura(
                doc_id, reg_doc, reg_capa, tam, capa_id, clave, ruta,
                limite, mascara=mascara, despertar=despertar),
            limite,
            revisar=lambda: self._miniatura_de_cache(
                doc_id, tam, capa_id, clave, ruta,
                borrar_invalido=False, mascara=mascara))
        if resultado is None:
            # Venció el plazo esperando turno.
            ultima = self._ultima_miniatura_buena(
                    doc_id, tam, capa_id, mascara)
            if ultima is not None:
                return ultima
            return 409, {"ok": False, "ocupado": True,
                         "msg": "Photoshop está ocupado; la miniatura "
                                "se genera en cuanto quede libre"}, None
        if resultado[0] != 200:
            codigo, cuerpo = resultado[0], resultado[1]
            # Conflicto (el documento cambió) y capa vacía se cuentan
            # tal cual; el resto (ocupado, sin Photoshop, error de
            # generación) se tapa con la última buena si la hay.
            if codigo in (409, 500, 502) and isinstance(cuerpo, dict) \
                    and not cuerpo.get("conflicto"):
                ultima = self._ultima_miniatura_buena(
                    doc_id, tam, capa_id, mascara)
                if ultima is not None:
                    return ultima
        return resultado

    def _generar_miniatura(self, doc_id, reg_doc, reg_capa, tam,
                           capa_id, clave, ruta, limite=None,
                           mascara=False, despertar=False):
        # Otra petición igual pudo generarla mientras esperábamos.
        de_cache = self._miniatura_de_cache(doc_id, tam, capa_id,
                                            clave, ruta,
                                            mascara=mascara)
        if de_cache is not None:
            return de_cache
        try:
            os.makedirs(self._carpeta_cache, exist_ok=True)
        except Exception as e:
            return 500, {"ok": False,
                         "msg": "no se pudo crear la caché de "
                                "miniaturas: %s" % e}, None
        pausa = self.PAUSA_REINTENTO_MINIATURA
        for intento in range(1, self.INTENTOS_MINIATURA + 1):
            # Si lo minimizó mientras esperaba turno, no se genera:
            # generar lo traería al frente sin avisar.
            if self._minimizado() and not despertar:
                codigo_m, cuerpo_m = self._operacion_minimizada()
                return codigo_m, cuerpo_m, None
            if limite is not None and time.monotonic() >= limite:
                return 409, {"ok": False, "ocupado": True,
                             "msg": "Photoshop está ocupado; la "
                                    "miniatura se genera en cuanto "
                                    "quede libre"}, None
            # Temporal único por intento: un JSX tardío de un intento
            # anterior nunca pisa el archivo del intento siguiente.
            temporal = ruta + ".tmp-%d-%d-%d.jpg" % (
                os.getpid(), threading.get_ident(), intento)
            if mascara:
                cuerpo = jsx_miniatura_mascara(
                    reg_doc["indice"], reg_doc["nombre"],
                    reg_capa["idPs"], temporal, tam)
            elif capa_id:
                cuerpo = jsx_miniatura_capa(reg_doc["indice"],
                                            reg_doc["nombre"],
                                            reg_capa["idPs"], temporal,
                                            tam)
            else:
                cuerpo = jsx_miniatura_documento(reg_doc["indice"],
                                                 reg_doc["nombre"],
                                                 temporal, tam)
            if limite is None:
                plazo_s = self.PLAZO_MINIATURA
            else:
                plazo_s = min(self.PLAZO_MINIATURA,
                              max(2.0, limite - time.monotonic()))
            estado_t, datos = self._transporte(
                cuerpo, lectura=True, plazo_s=plazo_s)
            if estado_t in ("ocupado", "caducado"):
                # Botones del teléfono esperando (tienen prioridad) o
                # diálogo modal: pausa corta y otro intento dentro
                # del plazo, en vez de rendirse al primer «ocupado».
                try:
                    os.remove(temporal)
                except Exception:
                    pass
                de_cache = self._miniatura_de_cache(
                    doc_id, tam, capa_id, clave, ruta,
                    borrar_invalido=False, mascara=mascara)
                if de_cache is not None:
                    return de_cache
                if intento < self.INTENTOS_MINIATURA and (
                        limite is None
                        or time.monotonic() + pausa < limite):
                    time.sleep(pausa)
                    pausa *= 2
                    continue
                return 409, {"ok": False, "ocupado": True,
                             "msg": "Photoshop está ocupado; la "
                                    "miniatura se genera en cuanto "
                                    "quede libre"}, None
            if estado_t == "sin_photoshop":
                return 409, {"ok": False, "photoshop": False,
                             "msg": "Photoshop no está abierto"}, None
            if estado_t != "ok" or not isinstance(datos, dict):
                return 502, {"ok": False,
                             "msg": str(datos
                                        or "Photoshop no contestó")}, None
            if datos.get("caducado"):
                codigo, cuerpo_c = self._conflicto(
                    datos.get("msg") or "ese documento cambió",
                    str(doc_id))
                return codigo, cuerpo_c, None
            if datos.get("sinMascara"):
                try:
                    os.remove(temporal)
                except Exception:
                    pass
                return 422, {"ok": False, "sinMascara": True,
                             "msg": datos.get("msg") or
                             "esa capa no tiene máscara de usuario"}, None
            if datos.get("vacia"):
                try:
                    os.remove(temporal)
                except Exception:
                    pass
                return 422, {"ok": False,
                             "msg": datos.get("msg") or
                             "esa capa está vacía, sin miniatura"}, None
            # Nunca servir un archivo vacío o parcial como imagen:
            # se valida el temporal antes de moverlo a la caché y el
            # archivo ya en caché antes de servirlo.
            if self._leer_jpeg_valido(temporal,
                                      borrar_invalido=True) is None:
                return 502, {"ok": False,
                             "msg": "Photoshop no dejó una miniatura "
                                    "válida"}, None
            try:
                os.replace(temporal, ruta)
            except Exception as e:
                return 502, {"ok": False,
                             "msg": "Photoshop no dejó la miniatura: %s"
                                    % e}, None
            contenido = self._leer_jpeg_valido(ruta,
                                               borrar_invalido=True)
            if contenido is None:
                return 502, {"ok": False,
                             "msg": "Photoshop no dejó una miniatura "
                                    "válida"}, None
            self._registrar_ultima_mini(
                doc_id, tam, capa_id, clave, ruta, mascara,
                huella=reg_doc["huella"] if capa_id else None)
            self._podar_cache(conservar=ruta)
            return 200, contenido, '"%s"' % clave
