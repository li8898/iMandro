package cu.estudioluna.imandrotouch;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import android.content.pm.ActivityInfo;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import org.json.JSONArray;
import org.json.JSONObject;

import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;

/** iMandro Touch 2.1 — Panel visual de Photoshop para tablet Android.
 *  Creador: Liesky Vázquez.
 *  Muestra la cara Touch (HTML en assets), descubre la PC por la red
 *  local (mismo anuncio que iMandro), mantiene la pantalla encendida,
 *  vibra al tocar y guarda el token de emparejamiento cifrado.
 *  Solo Wi-Fi. */
public class MainActivity extends Activity {
    public static final String VERSION_APP = "2.7";
    public static final String CREADOR = "Liesky Vázquez";
    private static final int PUERTO_AVISO = 8933;    // la PC anuncia aquí
    private static final int PUERTO_BUSCAR = 8932;  // aquí se le pregunta

    private WebView web;
    private SharedPreferences prefs;
    private final Map<String, JSONObject> pcs = new ConcurrentHashMap<>();
    private final Handler ui = new Handler(Looper.getMainLooper());
    private volatile boolean vivo = true;
    // Descubrimiento UDP (1.7.9, D3): los sockets viven en campos para
    // poder cerrarlos en onDestroy; antes eran variables locales que
    // nadie cerraba y su hilo quedaba bloqueado en receive().
    private DatagramSocket sockAvisos;
    private DatagramSocket sockBuscar;

    /** Puente general: descubrimiento, vibración y pantalla encendida. */
    public class Puente {
        @JavascriptInterface
        public String buscar() {
            JSONArray arr = new JSONArray();
            for (JSONObject p : pcs.values()) arr.put(p);
            return arr.toString();
        }

        @JavascriptInterface
        public void vibrar(int ms) {
            try {
                Vibrator v = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
                if (v == null) return;
                if (Build.VERSION.SDK_INT >= 26) {
                    v.vibrate(VibrationEffect.createOneShot(ms, VibrationEffect.DEFAULT_AMPLITUDE));
                } else {
                    v.vibrate(ms);
                }
            } catch (Exception ignored) {}
        }

        @JavascriptInterface
        public void pantallaSiempre(boolean on) {
            prefs.edit().putBoolean("siempre", on).apply();
            ui.post(() -> aplicarPantalla());
        }

        /** Orientación elegida en Personalizar: auto | horizontal | vertical. */
        @JavascriptInterface
        public void orientacion(String modo) {
            final int pedida;
            if ("horizontal".equals(modo)) pedida = ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE;
            else if ("vertical".equals(modo)) pedida = ActivityInfo.SCREEN_ORIENTATION_PORTRAIT;
            else pedida = ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED;
            ui.post(() -> setRequestedOrientation(pedida));
        }

        /** Nombre de este equipo, para enseñarlo en la PC al emparejar (1.7). */
        @JavascriptInterface
        public String nombreEquipo() {
            try {
                String n = android.provider.Settings.Global.getString(
                        getContentResolver(), "device_name");
                if (n != null && !n.trim().isEmpty()) return n.trim();
            } catch (Exception ignored) {}
            String m = Build.MODEL == null ? "" : Build.MODEL.trim();
            return m.isEmpty() ? "Tablet Android" : m;
        }

        // ---- Tokens cifrados (1.9.2, punto 3 de la revisión) ----
        // El token de emparejamiento de cada PC se guarda cifrado con
        // AES-GCM y una llave que vive en el Android Keystore de este
        // teléfono (solo APIs de plataforma; minSdk 24 las trae). El
        // valor guardado es «v1:» + Base64([nº de bytes del IV][IV]
        // [cifrado]). Los tokens de versiones anteriores iban en
        // claro: al leerlos se devuelven tal cual y se re-guardan
        // cifrados (migración transparente, sin reemparejar). Si algo
        // del cifrado fallara, la aplicación NO se cierra: leer
        // devuelve «» y el panel pedirá emparejar de nuevo.
        private static final String PREFIJO_CIFRADO = "v1:";
        private static final String ALIAS_LLAVE = "imandrotouch_tokens";

        private SecretKey llaveTokens() throws Exception {
            KeyStore ks = KeyStore.getInstance("AndroidKeyStore");
            ks.load(null);
            KeyStore.Entry entrada = ks.getEntry(ALIAS_LLAVE, null);
            if (entrada instanceof KeyStore.SecretKeyEntry) {
                return ((KeyStore.SecretKeyEntry) entrada).getSecretKey();
            }
            KeyGenerator g = KeyGenerator.getInstance(
                    KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
            g.init(new KeyGenParameterSpec.Builder(ALIAS_LLAVE,
                    KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                    .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                    .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                    .build());
            return g.generateKey();
        }

        private String cifrarToken(String token) {
            try {
                Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
                c.init(Cipher.ENCRYPT_MODE, llaveTokens());
                byte[] iv = c.getIV();
                byte[] cifrado = c.doFinal(token.getBytes(StandardCharsets.UTF_8));
                byte[] todo = new byte[1 + iv.length + cifrado.length];
                todo[0] = (byte) iv.length;
                System.arraycopy(iv, 0, todo, 1, iv.length);
                System.arraycopy(cifrado, 0, todo, 1 + iv.length, cifrado.length);
                return PREFIJO_CIFRADO + Base64.encodeToString(todo, Base64.NO_WRAP);
            } catch (Exception e) {
                return null;
            }
        }

        private String descifrarToken(String guardado) {
            try {
                byte[] todo = Base64.decode(
                        guardado.substring(PREFIJO_CIFRADO.length()), Base64.NO_WRAP);
                if (todo.length < 2) return "";
                int nIv = todo[0] & 0xFF;
                if (nIv <= 0 || todo.length <= 1 + nIv) return "";
                byte[] iv = new byte[nIv];
                System.arraycopy(todo, 1, iv, 0, nIv);
                Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
                c.init(Cipher.DECRYPT_MODE, llaveTokens(), new GCMParameterSpec(128, iv));
                byte[] plano = c.doFinal(todo, 1 + nIv, todo.length - 1 - nIv);
                return new String(plano, StandardCharsets.UTF_8);
            } catch (Exception e) {
                return "";
            }
        }

        /** Guarda el token de emparejamiento de una PC (1.7), cifrado
         *  desde la 1.9.2. Vive en las mismas SharedPreferences que el
         *  resto de ajustes de la app, para que no se pierda si se
         *  limpia la caché del WebView. */
        @JavascriptInterface
        public void guardarToken(String base, String token) {
            if (base == null) return;
            try {
                if (token == null || token.isEmpty()) {
                    prefs.edit().remove("token:" + base).apply();
                } else {
                    String cifrado = cifrarToken(token);
                    if (cifrado != null) {
                        prefs.edit().putString("token:" + base, cifrado).apply();
                    }
                }
            } catch (Exception ignored) {}
        }

        @JavascriptInterface
        public String leerToken(String base) {
            if (base == null) return "";
            try {
                String t = prefs.getString("token:" + base, "");
                if (t == null || t.isEmpty()) return "";
                if (t.startsWith(PREFIJO_CIFRADO)) {
                    String plano = descifrarToken(t);
                    if (plano.isEmpty()) {
                        // Cifrado ilegible (la llave se regeneró, el
                        // dato vino de otro teléfono…): se borra y el
                        // panel pedirá emparejar de nuevo.
                        prefs.edit().remove("token:" + base).apply();
                    }
                    return plano;
                }
                // Token en claro de una versión anterior: vale igual
                // (el emparejamiento no se rompe) y se re-guarda
                // cifrado en este mismo momento.
                guardarToken(base, t);
                return t;
            } catch (Exception e) {
                return "";
            }
        }
    }

    private void aplicarPantalla() {
        boolean on = prefs.getBoolean("siempre", true);
        if (on) {
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        } else {
            getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        }
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        prefs = getSharedPreferences("imandrotouch", MODE_PRIVATE);
        aplicarPantalla();
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowUniversalAccessFromFileURLs(true);
        // Nadie usa content:// dentro del panel (1.7.9, D1).
        s.setAllowContentAccess(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        // 1.7.9 (auditoría D1): la vista solo puede navegar dentro del
        // panel empaquetado (file:///android_asset/). Cualquier otra
        // navegación — un enlace, una redirección, un contenido remoto
        // que llegara alguna vez a la vista — se bloquea: con los
        // puente AndroPC montado (que guardan y leen los
        // tokens de emparejamiento), ningún contenido ajeno debe poder
        // vivir en esta vista. El panel nunca navega: habla con la PC
        // por fetch, que no es navegación y no se toca.
        web.setWebViewClient(new WebViewClient() {
            private boolean fueraDelPanel(String url) {
                return url == null || !url.startsWith("file:///android_asset/");
            }
            @Override
            public boolean shouldOverrideUrlLoading(WebView vista, WebResourceRequest pet) {
                return fueraDelPanel(pet.getUrl() == null ? null : pet.getUrl().toString());
            }
            @Override
            @SuppressWarnings("deprecation")
            public boolean shouldOverrideUrlLoading(WebView vista, String url) {
                return fueraDelPanel(url);
            }
        });
        web.addJavascriptInterface(new Puente(), "AndroPC");
        setContentView(web);
        web.loadUrl("file:///android_asset/touch.html");
        new Thread(this::escucharAvisos, "imandrotouch-avisos").start();
        new Thread(this::preguntar, "imandrotouch-buscar").start();
    }

    /** El botón Atrás vuelve a la primera página del panel; si ya está ahí, sale. */
    @Override
    public void onBackPressed() {
        if (web == null) { super.onBackPressed(); return; }
        web.evaluateJavascript(
            "(function(){try{return (window.__paginaActual && window.__primeraPagina"
            + " && window.__paginaActual!==window.__primeraPagina)"
            + " ? (window.__irPagina(window.__primeraPagina),'si') : 'no';}"
            + "catch(e){return 'no';}})()",
            value -> {
                if (!"\"si\"".equals(value)) MainActivity.super.onBackPressed();
            });
    }

    /** Escucha los anuncios de la PC: "IMANDRO_PC <ip> <puerto> <nombre>".
     *  Desde la 1.7.9 (auditoría E1) la IP que vale es la de ORIGEN del
     *  paquete (pkt.getAddress()), no la escrita dentro del anuncio:
     *  cualquiera en la red puede anunciar el nombre que quiera, pero el
     *  tráfico ya no se puede redirigir a una máquina que no sea la que
     *  anuncia de verdad. Del mensaje se conservan nombre y puerto; el
     *  formato "IMANDRO_PC …" no cambia y la PC no se toca. */
    private void escucharAvisos() {
        DatagramSocket sock;
        try {
            sock = new DatagramSocket(PUERTO_AVISO);
            sock.setBroadcast(true);
            sockAvisos = sock;
        } catch (Exception e) {
            // sin red o puerto ocupado: el panel permite escribir la IP a mano
            return;
        }
        byte[] buf = new byte[512];
        while (vivo) {
            // El try va POR PAQUETE (1.7): un datagrama mal formado (puerto que
            // no es un número, texto cortado, JSON que falla) se descarta y la
            // escucha sigue viva. Antes el try envolvía todo el bucle y un solo
            // paquete malo mataba el hilo de descubrimiento hasta reiniciar
            // la app. El paquete se crea dentro del bucle para que su longitud
            // no quede recortada por el datagrama anterior.
            try {
                DatagramPacket pkt = new DatagramPacket(buf, buf.length);
                sock.receive(pkt);
                String msg = new String(pkt.getData(), 0, pkt.getLength(), "UTF-8").trim();
                if (msg.startsWith("IMANDRO_PC ")) {
                    String[] partes = msg.split(" ", 4);
                    if (partes.length >= 4) {
                        // La IP de origen manda; la del texto solo es la
                        // reserva si el paquete no trajera dirección.
                        String ip = pkt.getAddress() != null
                                ? pkt.getAddress().getHostAddress() : partes[1];
                        int puerto = Integer.parseInt(partes[2]);
                        String nombre = partes[3];
                        JSONObject p = new JSONObject();
                        p.put("ip", ip); p.put("port", puerto); p.put("name", nombre);
                        pcs.put(ip, p);
                        final String js = "window.__pcEncontrada && window.__pcEncontrada("
                                + JSONObject.quote(ip) + "," + puerto + "," + JSONObject.quote(nombre) + ")";
                        ui.post(() -> { if (web != null) web.evaluateJavascript(js, null); });
                    }
                }
            } catch (Exception e) {
                // paquete descartado: la escucha continúa con el siguiente
            }
        }
        try { sock.close(); } catch (Exception ignored) {}
    }

    /** Pregunta periódicamente si hay una PC con iMandro en la red. */
    private void preguntar() {
        try {
            DatagramSocket sock = new DatagramSocket();
            sock.setBroadcast(true);
            sockBuscar = sock;
            byte[] datos = "IMANDRO_BUSCA".getBytes("UTF-8");
            InetAddress destino = InetAddress.getByName("255.255.255.255");
            while (vivo) {
                try { sock.send(new DatagramPacket(datos, datos.length, destino, PUERTO_BUSCAR)); }
                catch (Exception ignored) {}
                Thread.sleep(4000);
            }
            try { sock.close(); } catch (Exception ignored) {}
        } catch (Exception e) {
            // la escucha de anuncios sigue funcionando por su cuenta
        }
    }

    @Override
    protected void onDestroy() {
        vivo = false;
        // 1.7.9 (auditoría D3): los dos sockets UDP del descubrimiento
        // se cierran aquí. Cerrar el de avisos despierta su receive()
        // bloqueado (la excepción ya está tragada paquete a paquete) y
        // su hilo termina; antes los dos quedaban abiertos con la
        // actividad ya destruida.
        try { if (sockAvisos != null) sockAvisos.close(); } catch (Exception ignored) {}
        try { if (sockBuscar != null) sockBuscar.close(); } catch (Exception ignored) {}
        if (web != null) { web.destroy(); web = null; }
        super.onDestroy();
    }
}
