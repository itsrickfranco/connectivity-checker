# =============================================================
# WEBSITE CONNECTIVITY CHECKER
# =============================================================
# REQUIRED LIBRARIES:
#   All included with Python. No installation needed.
#
#   - tkinter               : For the graphical user interface (GUI)
#   - urllib.request        : For making HTTP requests to websites
#   - urllib.error          : For catching HTTP connection errors
#   - threading             : For checking without freezing the interface
#   - datetime              : For logging the date/time of each check
#
# HOW IT WORKS:
#   1. The user types a URL (or several) in the input field
#   2. The program sends an HTTP request to that address using urllib
#   3. If the server responds with code 200 → the site is up 
#   4. Any other code or error → the site is unavailable 
#   5. A history of all checks performed is displayed
#
# WHAT IS AN HTTP STATUS CODE?
#   Web servers respond with a number indicating the result:
#   200 = OK (site working correctly)
#   301 = Permanent redirect
#   403 = Forbidden (exists but you don't have access)
#   404 = Not found
#   500 = Internal server error
# =============================================================
#
#   Version Español:
#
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
#   3. Si el servidor responde con código 200 → el sitio está activo 
#   4. Cualquier otro código o error → el sitio no está disponible 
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