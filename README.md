# Alijo PoE2

Aplicación de escritorio para Linux que registra y organiza los objetos del
alijo de **Path of Exile 2** a partir del texto que copia el juego con `Ctrl+C`.
Permite consultar cada objeto con sus características completas, buscar y
filtrar el alijo, y guardar todo en un archivo JSON local.

El proyecto no está afiliado a Grinding Gear Games.

## Características

- **Captura por portapapeles**: al pulsar `Ctrl+C` sobre un objeto del alijo,
  la app detecta el texto copiado y lo guarda en la pestaña activa.
- **Formato español e inglés**: reconoce `Clase de objeto`, `Rareza`,
  `Tamaño de la pila`, `Nivel de objeto`, `Requisitos`, `Engarces`,
  `Otorga habilidad`, `Calidad`, `Daño físico`, `Corrupto`, etc., además de
  sus equivalentes en inglés.
- **Organización por pestañas**: pestañas propias con contador de objetos,
  crear, renombrar, vaciar y eliminar.
- **Búsqueda y filtros**: búsqueda por nombre, base, tipo o mods; filtros por
  rareza y tipo; botón «Limpiar filtros».
- **Estadísticas de la pestaña**: total de objetos, raros, únicos, monedas y
  corruptos.
- **Detalle estructurado**: identificación, datos del objeto (calidad,
  defensas, huecos, nivel...), requisitos y modificadores con viñetas.
- **Texto original**: casilla para ver el texto crudo copiado del juego; el
  texto original se conserva siempre en el JSON.
- **Detección de avisos**: objetos que el personaje no puede usar, avisos del
  juego, objetos corruptos o sin identificar.
- **Objetos de ejemplo**: pestaña opcional de demostración para probar la
  interfaz sin haber capturado nada.
- **Instancia única**: evita abrir dos ventanas que escriban a la vez sobre el
  mismo archivo de datos.
- **100 % local**: no usa red, ni cuentas, ni telemetría. No lee la memoria del
  juego; solo escucha el portapapeles.

## Capturas

La interfaz usa un tema oscuro inspirado en PoB Redux: cabecera con estado de
captura, panel de pestañas, tarjetas de estadísticas, tabla de objetos y panel
de detalle con el formato de tooltip del juego.

## Requisitos

- Linux con entorno gráfico **X11** (probado en CachyOS/Arch con Steam Flatpak
  y Proton; en Wayland puede funcionar a través de XWayland, no está probado).
- Python 3.10 o posterior.
- [PySide6](https://pypi.org/project/PySide6/) (Qt 6).
- Path of Exile 2 instalado y ejecutándose (Steam/Proton u otra instalación de
  Windows compatible).

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/YisusDesigner/alijo-poe2.git
cd alijo-poe2
```

### 2. Instalar PySide6

Usa el gestor de paquetes de la distribución o pip:

```bash
# Arch Linux / CachyOS
sudo pacman -S python pyside6

# Debian / Ubuntu
sudo apt install python3 python3-pyside6.qtwidgets

# Fedora
sudo dnf install python3-pyside6

# Alternativa con pip (instalación de usuario)
python3 -m pip install --user PySide6
```

### 3. Ejecutar el instalador

```bash
chmod +x install.sh
./install.sh
```

El instalador crea, sin `sudo`:

- el lanzador `~/.local/bin/alijo-poe2`,
- el acceso directo «Alijo PoE2» en el menú de aplicaciones,
- el icono en `~/.local/share/icons/hicolor/scalable/apps/alijo-poe2.svg`.

### 4. Abrir la aplicación

```bash
alijo-poe2 gui
```

También se puede abrir desde el menú de aplicaciones como **«Alijo PoE2»**.

Si se prefiere no instalar nada, la aplicación se puede ejecutar directamente
desde el repositorio:

```bash
python3 main.py gui
```

Para desinstalar el lanzador y el acceso directo (los datos guardados se
conservan):

```bash
./install.sh --uninstall
```

## Uso

1. Abrir la app y elegir una pestaña en el panel izquierdo, o crear una nueva
   con «+ Nueva» (por ejemplo: `Armadura`, `Armas`, `Monedas`).
2. Pulsar **«▶ Iniciar captura»** en el panel «Captura».
3. En el juego, abrir el alijo, pasar el ratón sobre un objeto y pulsar
   `Ctrl+C`.
4. La app hace un pitido, guarda el objeto en la pestaña activa y lo muestra
   en el detalle.
5. Repetir con los objetos deseados. Copiar dos veces el mismo objeto no lo
   duplica.
6. Pulsar de nuevo el botón de captura para desactivarla.

Consejos:

- **«Añadir portapapeles ahora»** guarda el objeto que ya esté en el
  portapapeles sin necesidad de tener la captura activada.
- **«Texto original»** muestra el texto crudo tal como lo copió el juego.
- **«Copiar texto»** copia el objeto seleccionado para pegarlo en otras
  herramientas, y **«Eliminar»** lo borra de la pestaña.
- **«Limpiar filtros»** quita la búsqueda y los filtros y muestra todos los
  objetos de la pestaña.
- **«Vaciar pestaña actual»** borra todos los objetos de la pestaña tras pedir
  confirmación.
- En el juego, la captura funciona objeto a objeto: el juego no permite copiar
  una pestaña completa de una sola vez.

## Objetos de ejemplo

Para cargar una pestaña llamada `Ejemplos` con monedas, armas, armaduras,
joyas, gemas y waystones de demostración:

```bash
alijo-poe2 demo
```

Para recargarla:

```bash
alijo-poe2 demo --force
```

## Datos y privacidad

Los objetos se guardan en:

```
~/.local/share/alijo-poe2/alijo.json
```

con una copia de seguridad `alijo.json.bak`. La ruta se puede cambiar con la
opción `--data RUTA` o con la variable de entorno `ALIJO_POE2_DATA`.

La aplicación:

- no envía datos a ningún servidor,
- no necesita cuenta de Path of Exile,
- no lee la memoria del juego ni modifica archivos del juego,
- solo lee el portapapeles cuando la captura está activada.

## Línea de comandos

```bash
alijo-poe2 gui                 # Abrir la interfaz gráfica
alijo-poe2 capture --tab "..." # Capturar desde terminal
alijo-poe2 tabs                # Listar pestañas
alijo-poe2 summary             # Resumen del alijo
alijo-poe2 summary --json
alijo-poe2 items               # Listar objetos
alijo-poe2 items --search "mana" --rarity Rare
alijo-poe2 items --json
alijo-poe2 show <uid>          # Ver un objeto por UID
alijo-poe2 demo --force        # Recargar objetos de ejemplo
```

Todas las órdenes aceptan `--data RUTA` para usar otro archivo JSON.

## Por qué se usa el portapapeles

La API oficial de Grinding Gear Games no ofrece acceso al alijo de Path of
Exile 2 (los endpoints de stash son de Path of Exile 1). La forma fiable y
permitida en Linux de obtener los objetos es el texto que el juego copia al
pulsar `Ctrl+C` sobre un objeto. La app escucha ese texto y lo interpreta.

## Limitaciones

- La captura es objeto a objeto (`Ctrl+C` sobre cada objeto); todavía no existe
  un escáner automático de la cuadrícula del alijo.
- Algunos formatos nuevos o poco frecuentes del juego pueden necesitar ajustes
  en el intérprete de texto; el texto crudo se guarda siempre y la casilla
  «Texto original» permite consultarlo.
- Probado principalmente en Linux X11; el comportamiento bajo Wayland puro
  puede variar.
- No incluye precios ni integración con la web de comercio.

## Estructura del proyecto

```
alijo-poe2/
├── main.py                 # Punto de entrada
├── install.sh              # Instalador/desinstalador para Linux
├── requirements.txt        # Dependencias de Python
├── assets/                 # Icono de la aplicación
├── alijo_poe2/
│   ├── parser.py           # Interpretación del texto de objetos (ES/EN)
│   ├── storage.py          # Almacenamiento JSON y pestañas
│   ├── gui.py              # Interfaz gráfica PySide6
│   ├── theme.py            # Tema visual y detalle de objetos
│   ├── cli.py              # Comandos de terminal
│   ├── samples.py          # Objetos de ejemplo
│   └── util.py             # Utilidades de formato
└── tests/
    └── test_alijo.py       # Pruebas del intérprete, almacenamiento y tema
```

## Pruebas

```bash
python3 -m unittest -v tests/test_alijo.py
```

## Licencia

MIT. Consulta el archivo [LICENSE](LICENSE).
