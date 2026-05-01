# =============================================================
# COMPROBADOR DE CONECTIVIDAD DE SITIOS WEB
# =============================================================
# LIBRERÍAS NECESARIAS:
#   Todas incluidas en Python. NO necesitas instalar nada.
#
#   - tkinter               : Para crear la interfaz gráfica (GUI)
#   - urllib.request        : Para hacer peticiones HTTP a sitios web
#   - urllib.error          : Para capturar errores de conexión HTTP
#   - threading             : Para no congelar la interfaz mientras comprueba
#   - datetime              : Para registrar la fecha/hora de cada comprobación
#
# CÓMO FUNCIONA:
#   1. El usuario escribe una URL (o varias) en el campo de entrada
#   2. El programa hace una petición HTTP a esa dirección usando urllib
#   3. Si el servidor responde con código 200 → el sitio está activo ✅
#   4. Cualquier otro código o error → el sitio no está disponible ❌
#   5. Se muestra un historial con todas las comprobaciones realizadas
#
# ¿QUÉ ES UN CÓDIGO HTTP?
#   Los servidores web responden con un número que indica el resultado:
#   200 = OK (sitio funcionando correctamente)
#   301 = Redirección permanente
#   403 = Prohibido (existe pero no tienes acceso)
#   404 = No encontrado
#   500 = Error interno del servidor
# =============================================================

import tkinter as tk
from tkinter import font as tkfont
import urllib.request    # Para abrir URLs y obtener respuestas HTTP
import urllib.error      # Para capturar excepciones específicas de urllib
import threading         # Para ejecutar comprobaciones en segundo plano
from datetime import datetime   # Para obtener la fecha y hora actual


# =============================================================
# CLASE PRINCIPAL
# =============================================================
class ComprobadorWeb:

    def __init__(self, ventana):
        """
        Constructor: configura la ventana y construye la interfaz.
        ventana : objeto tk.Tk(), la ventana principal
        """
        self.ventana = ventana
        self.ventana.title("🌐 Comprobador de Conectividad Web")
        self.ventana.geometry("700x620")
        self.ventana.resizable(False, False)
        self.ventana.configure(bg="#0f111a")

        # Lista que guarda el historial de comprobaciones
        # Cada elemento es un diccionario con url, código, estado y hora
        self.historial = []

        # Variable que controla si hay una comprobación en curso
        # Evita que el usuario lance múltiples comprobaciones simultáneas
        self.comprobando = False

        self._construir_interfaz()


    # ----------------------------------------------------------
    # CONSTRUCCIÓN DE LA INTERFAZ
    # ----------------------------------------------------------
    def _construir_interfaz(self):
        """Crea y coloca todos los elementos visuales."""

        # ── TÍTULO ───────────────────────────────────────────
        frame_titulo = tk.Frame(self.ventana, bg="#0f111a")
        frame_titulo.pack(fill="x", padx=24, pady=(22, 0))

        tk.Label(
            frame_titulo,
            text="🌐  Comprobador de Conectividad Web",
            font=tkfont.Font(family="Consolas", size=16, weight="bold"),
            bg="#0f111a", fg="#7aa2f7"
        ).pack(side="left")

        # ── ENTRADA DE URL ────────────────────────────────────
        frame_entrada = tk.Frame(self.ventana, bg="#0f111a")
        frame_entrada.pack(fill="x", padx=24, pady=(18, 0))

        tk.Label(
            frame_entrada,
            text="Dirección web:",
            font=tkfont.Font(family="Consolas", size=11),
            bg="#0f111a", fg="#a9b1d6"
        ).pack(anchor="w", pady=(0, 6))

        # Frame que agrupa el campo de texto y el botón en una sola fila
        frame_input_row = tk.Frame(frame_entrada, bg="#0f111a")
        frame_input_row.pack(fill="x")

        # StringVar: variable vinculada al campo de texto
        # Nos permite leer y escribir en el campo desde el código
        self.var_url = tk.StringVar()

        self.campo_url = tk.Entry(
            frame_input_row,
            textvariable=self.var_url,
            font=tkfont.Font(family="Consolas", size=12),
            bg="#1a1b2e", fg="#c0caf5",
            insertbackground="#7aa2f7",   # Color del cursor de escritura
            relief="flat",
            bd=0
        )
        self.campo_url.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 10))
        self.campo_url.focus()   # Foco automático al abrir

        # Al presionar Enter en el campo, se lanza la comprobación
        self.campo_url.bind("<Return>", lambda e: self._iniciar_comprobacion())

        self.btn_comprobar = tk.Button(
            frame_input_row,
            text="Comprobar",
            font=tkfont.Font(family="Consolas", size=11, weight="bold"),
            bg="#7aa2f7", fg="#0f111a",
            activebackground="#5a82d7",
            activeforeground="#0f111a",
            relief="flat",
            padx=18, pady=10,
            cursor="hand2",
            command=self._iniciar_comprobacion
        )
        self.btn_comprobar.pack(side="left")

        # ── COMPROBACIÓN MÚLTIPLE ─────────────────────────────
        # Sección para comprobar varios sitios a la vez
        frame_multi = tk.Frame(self.ventana, bg="#0f111a")
        frame_multi.pack(fill="x", padx=24, pady=(14, 0))

        tk.Label(
            frame_multi,
            text="Comprobación múltiple (una URL por línea):",
            font=tkfont.Font(family="Consolas", size=10),
            bg="#0f111a", fg="#565f89"
        ).pack(anchor="w", pady=(0, 5))

        # Frame con el área de texto múltiple y su scrollbar
        frame_multi_input = tk.Frame(frame_multi, bg="#0f111a")
        frame_multi_input.pack(fill="x")

        scroll_multi = tk.Scrollbar(frame_multi_input)
        scroll_multi.pack(side="right", fill="y")

        self.texto_multi = tk.Text(
            frame_multi_input,
            height=4,                    # 4 líneas visibles
            font=tkfont.Font(family="Consolas", size=10),
            bg="#1a1b2e", fg="#a9b1d6",
            insertbackground="#7aa2f7",
            relief="flat",
            bd=0,
            padx=8, pady=6,
            yscrollcommand=scroll_multi.set
        )
        self.texto_multi.pack(side="left", fill="x", expand=True)
        scroll_multi.config(command=self.texto_multi.yview)

        # Texto de ejemplo/placeholder
        self._insertar_placeholder()

        self.btn_multi = tk.Button(
            frame_multi,
            text="▶  Comprobar todas",
            font=tkfont.Font(family="Consolas", size=10, weight="bold"),
            bg="#1a1b2e", fg="#7aa2f7",
            activebackground="#292e42",
            relief="flat",
            padx=12, pady=6,
            cursor="hand2",
            command=self._comprobar_multiples
        )
        self.btn_multi.pack(anchor="e", pady=(8, 0))

        # ── INDICADOR DE ESTADO ───────────────────────────────
        # Muestra "Comprobando..." mientras se hace la petición
        self.lbl_estado = tk.Label(
            self.ventana,
            text="",
            font=tkfont.Font(family="Consolas", size=11),
            bg="#0f111a", fg="#e0af68"
        )
        self.lbl_estado.pack(pady=(12, 0))

        # ── RESULTADO PRINCIPAL ───────────────────────────────
        # Muestra el resultado de la última comprobación en grande
        self.lbl_resultado = tk.Label(
            self.ventana,
            text="",
            font=tkfont.Font(family="Consolas", size=13, weight="bold"),
            bg="#0f111a", fg="#a9b1d6",
            wraplength=650,
            justify="center"
        )
        self.lbl_resultado.pack(pady=(4, 0))

        # ── HISTORIAL ─────────────────────────────────────────
        frame_historial = tk.Frame(self.ventana, bg="#0f111a")
        frame_historial.pack(fill="both", expand=True, padx=24, pady=(14, 0))

        # Cabecera del historial con botón de limpiar
        frame_cab = tk.Frame(frame_historial, bg="#0f111a")
        frame_cab.pack(fill="x", pady=(0, 6))

        tk.Label(
            frame_cab,
            text="📋  Historial de comprobaciones",
            font=tkfont.Font(family="Consolas", size=10, weight="bold"),
            bg="#0f111a", fg="#565f89"
        ).pack(side="left")

        tk.Button(
            frame_cab,
            text="🗑 Limpiar",
            font=tkfont.Font(family="Consolas", size=9),
            bg="#0f111a", fg="#565f89",
            activebackground="#1a1b2e",
            relief="flat",
            cursor="hand2",
            command=self._limpiar_historial
        ).pack(side="right")

        # Lista de resultados (usamos un widget Text en modo solo lectura)
        scroll_hist = tk.Scrollbar(frame_historial)
        scroll_hist.pack(side="right", fill="y")

        self.lista_historial = tk.Text(
            frame_historial,
            font=tkfont.Font(family="Consolas", size=10),
            bg="#1a1b2e", fg="#a9b1d6",
            relief="flat",
            bd=0,
            padx=10, pady=8,
            state="disabled",            # Solo lectura: el usuario no puede escribir aquí
            yscrollcommand=scroll_hist.set
        )
        self.lista_historial.pack(fill="both", expand=True)
        scroll_hist.config(command=self.lista_historial.yview)

        # Configuramos etiquetas de color para el historial
        # tag_configure() define el estilo visual de una etiqueta
        self.lista_historial.tag_configure("ok",     foreground="#9ece6a")  # Verde: activo
        self.lista_historial.tag_configure("error",  foreground="#f7768e")  # Rojo: inactivo
        self.lista_historial.tag_configure("url",    foreground="#7dcfff")  # Azul: URL
        self.lista_historial.tag_configure("hora",   foreground="#565f89")  # Gris: timestamp
        self.lista_historial.tag_configure("codigo", foreground="#e0af68")  # Naranja: código HTTP

        # ── BARRA INFERIOR ────────────────────────────────────
        tk.Label(
            self.ventana,
            text="Tip: incluye http:// o https:// en la URL para mejores resultados",
            font=tkfont.Font(family="Consolas", size=9),
            bg="#0f111a", fg="#3b4261"
        ).pack(pady=(8, 12))


    # ----------------------------------------------------------
    # PLACEHOLDER DEL ÁREA MÚLTIPLE
    # ----------------------------------------------------------
    def _insertar_placeholder(self):
        """Inserta texto de ejemplo en el área de comprobación múltiple."""
        ejemplos = "https://www.google.com\nhttps://www.github.com\nhttps://www.python.org"
        self.texto_multi.insert("1.0", ejemplos)
        self.texto_multi.config(fg="#3b4261")   # Color gris para el placeholder

        # Al hacer clic, borramos el placeholder si aún está
        def _limpiar_placeholder(event):
            if self.texto_multi.cget("fg") == "#3b4261":
                self.texto_multi.delete("1.0", tk.END)
                self.texto_multi.config(fg="#a9b1d6")

        self.texto_multi.bind("<FocusIn>", _limpiar_placeholder)


    # ----------------------------------------------------------
    # LÓGICA DE COMPROBACIÓN
    # ----------------------------------------------------------
    def _normalizar_url(self, url):
        """
        Asegura que la URL tenga un esquema (http:// o https://).
        Si el usuario escribe 'google.com', lo convierte en 'https://google.com'.

        url : string con la dirección introducida por el usuario
        Devuelve la URL normalizada.
        """
        url = url.strip()   # Eliminamos espacios al inicio y al final

        if not url:
            return None

        # Si no empieza por http:// ni https://, añadimos https:// por defecto
        if not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url

        return url


    def _comprobar_url(self, url):
        """
        Hace la petición HTTP a la URL y devuelve (código, mensaje, ok).

        url : string con la dirección web completa (con http/https)
        Devuelve una tupla: (código_http, mensaje_texto, es_exitoso)

        urllib.request.urlopen() abre una conexión con el servidor.
        .getcode() devuelve el código de estado HTTP de la respuesta.
        """
        try:
            # Creamos una petición con un User-Agent para evitar bloqueos
            # Algunos servidores rechazan peticiones sin User-Agent
            peticion = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Python connectivity checker)"}
            )

            # urlopen() envía la petición y espera la respuesta
            # timeout=10 → si no responde en 10 segundos, lanza una excepción
            respuesta = urllib.request.urlopen(peticion, timeout=10)

            # getcode() obtiene el código de estado HTTP de la respuesta
            codigo = respuesta.getcode()

            if codigo == 200:
                return (codigo, f"✅  ACTIVO  —  Código HTTP: {codigo}", True)
            else:
                return (codigo, f"⚠️  RESPUESTA INUSUAL  —  Código HTTP: {codigo}", False)

        except urllib.error.HTTPError as e:
            # HTTPError: el servidor respondió con un código de error (404, 403, 500...)
            # El sitio existe pero devuelve un error
            return (e.code, f"❌  ERROR HTTP {e.code}  —  {e.reason}", False)

        except urllib.error.URLError as e:
            # URLError: no se pudo conectar al servidor
            # Puede ser DNS no encontrado, sin internet, timeout, etc.
            return (0, f"❌  NO DISPONIBLE  —  {e.reason}", False)

        except Exception as e:
            # Cualquier otro error inesperado
            return (0, f"❌  ERROR  —  {str(e)}", False)


    def _iniciar_comprobacion(self):
        """
        Inicia la comprobación de la URL del campo principal.
        Usa threading para no congelar la interfaz mientras espera la respuesta.
        """
        if self.comprobando:
            return   # Si ya hay una comprobación en curso, no hacemos nada

        url_raw = self.var_url.get()
        url = self._normalizar_url(url_raw)

        if not url:
            self.lbl_resultado.config(
                text="⚠️  Por favor, introduce una URL válida.",
                fg="#e0af68"
            )
            return

        self.comprobando = True
        self.lbl_estado.config(text=f"⏳  Comprobando {url} ...")
        self.lbl_resultado.config(text="")
        self.btn_comprobar.config(state="disabled", bg="#3b4261")

        # --- Threading: ejecutamos la comprobación en un hilo separado ---
        # Sin threading, la ventana se congela mientras urllib espera la respuesta
        # Thread(target=función) crea un hilo que ejecuta esa función
        # daemon=True hace que el hilo se cierre si la ventana se cierra
        hilo = threading.Thread(
            target=self._ejecutar_comprobacion,
            args=(url,),      # Argumentos que recibe la función
            daemon=True
        )
        hilo.start()   # Iniciamos el hilo


    def _ejecutar_comprobacion(self, url):
        """
        Función que corre en el hilo secundario.
        Hace la comprobación y luego actualiza la interfaz desde el hilo principal.
        """
        codigo, mensaje, ok = self._comprobar_url(url)

        # after() programa una función para ejecutarse en el hilo principal de tkinter
        # Esto es IMPORTANTE: tkinter no es thread-safe, nunca debemos modificar
        # widgets directamente desde un hilo secundario
        self.ventana.after(0, self._mostrar_resultado, url, codigo, mensaje, ok)


    def _mostrar_resultado(self, url, codigo, mensaje, ok):
        """
        Actualiza la interfaz con el resultado de la comprobación.
        Se ejecuta en el hilo principal gracias a after().
        """
        # Color según resultado
        color = "#9ece6a" if ok else "#f7768e"

        self.lbl_estado.config(text="")
        self.lbl_resultado.config(text=f"{mensaje}\n{url}", fg=color)

        # Añadimos al historial
        self._agregar_historial(url, codigo, mensaje, ok)

        # Restauramos el botón
        self.comprobando = False
        self.btn_comprobar.config(state="normal", bg="#7aa2f7")


    def _comprobar_multiples(self):
        """
        Comprueba todas las URLs del área de texto múltiple.
        Lanza un hilo separado para no bloquear la interfaz.
        """
        if self.comprobando:
            return

        contenido = self.texto_multi.get("1.0", tk.END).strip()

        # Ignoramos si el texto es el placeholder
        if not contenido or self.texto_multi.cget("fg") == "#3b4261":
            return

        # split("\n") divide el texto por saltos de línea → lista de URLs
        urls_raw = contenido.split("\n")
        # Filtramos líneas vacías y normalizamos cada URL
        urls = [self._normalizar_url(u) for u in urls_raw if u.strip()]
        urls = [u for u in urls if u]   # Eliminamos los None

        if not urls:
            return

        self.comprobando = True
        self.lbl_estado.config(text=f"⏳  Comprobando {len(urls)} sitios...")
        self.btn_multi.config(state="disabled")

        hilo = threading.Thread(
            target=self._ejecutar_multiples,
            args=(urls,),
            daemon=True
        )
        hilo.start()


    def _ejecutar_multiples(self, urls):
        """Comprueba cada URL de la lista secuencialmente en el hilo secundario."""
        for url in urls:
            # Actualizamos el indicador de estado para cada URL
            self.ventana.after(0, self.lbl_estado.config,
                               {"text": f"⏳  Comprobando: {url}"})

            codigo, mensaje, ok = self._comprobar_url(url)

            # Programamos la actualización de la interfaz en el hilo principal
            self.ventana.after(0, self._agregar_historial, url, codigo, mensaje, ok)

        # Al terminar todas, restauramos el estado
        self.ventana.after(0, self._finalizar_multiples)


    def _finalizar_multiples(self):
        """Restaura la interfaz al terminar la comprobación múltiple."""
        self.comprobando = False
        self.lbl_estado.config(text=f"✔  Comprobación completada ({len(self.historial)} entradas)")
        self.btn_multi.config(state="normal")


    # ----------------------------------------------------------
    # HISTORIAL
    # ----------------------------------------------------------
    def _agregar_historial(self, url, codigo, mensaje, ok):
        """
        Añade una entrada al historial con formato de colores.

        url     : dirección comprobada
        codigo  : código HTTP recibido
        mensaje : texto descriptivo del resultado
        ok      : True si el sitio está activo
        """
        # Guardamos en la lista interna
        entrada = {
            "url":    url,
            "codigo": codigo,
            "ok":     ok,
            "hora":   datetime.now().strftime("%H:%M:%S")   # Formato: HH:MM:SS
        }
        self.historial.append(entrada)

        # Habilitamos el widget para escribir en él
        self.lista_historial.config(state="normal")

        # insert() con etiqueta aplica el color definido en tag_configure()
        icono = "✅" if ok else "❌"
        self.lista_historial.insert(tk.END, f"[", "hora")
        self.lista_historial.insert(tk.END, entrada["hora"], "hora")
        self.lista_historial.insert(tk.END, "]  ", "hora")
        self.lista_historial.insert(tk.END, icono + "  ", "ok" if ok else "error")
        self.lista_historial.insert(tk.END, url, "url")
        self.lista_historial.insert(tk.END, "  →  ", "hora")
        self.lista_historial.insert(tk.END, f"HTTP {codigo}\n", "codigo")

        # Desplazamos el historial al final para ver la entrada más reciente
        self.lista_historial.see(tk.END)   # see() hace scroll hasta la posición indicada

        # Volvemos a deshabilitar el widget
        self.lista_historial.config(state="disabled")


    def _limpiar_historial(self):
        """Borra todas las entradas del historial."""
        self.historial = []
        self.lista_historial.config(state="normal")
        self.lista_historial.delete("1.0", tk.END)
        self.lista_historial.config(state="disabled")
        self.lbl_resultado.config(text="")
        self.lbl_estado.config(text="")


# =============================================================
# PUNTO DE ENTRADA
# =============================================================
if __name__ == "__main__":
    ventana = tk.Tk()
    app = ComprobadorWeb(ventana)
    ventana.mainloop()