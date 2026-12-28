# iMandro Touch Android — compilación y firma

- Paquete: `cu.estudioluna.imandrotouch` · nombre: iMandro Touch.
- Versión: 2.5 (`VERSION_APP` en `MainActivity.java` y `VERSION` en `assets/touch.html`).
- minSdk 24 / targetSdk 34. Sin Bluetooth: solo Wi-Fi local.
- Misma cadena manual que iMandro (aapt2 → javac JDK 17 → jar → d8 →
  zipalign → apksigner), con `assets/touch.html` y
  `src/cu/estudioluna/imandrotouch/MainActivity.java`.
- Firma: con la misma llave de siempre de iMandro (decisión de
  empaquetado de la 2.0, 23 dic 2026), para instalar encima sin
  perder el emparejamiento. La contraseña va solo como entrada de
  compilación, nunca escrita aquí.
- versionCode: 2.0 = 2, 2.1 = 3, 2.2 = 4, 2.3 = 5, 2.4 = 6, 2.5 = 7, 2.6 = 8, 2.7 = 9.
