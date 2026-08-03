"""Punto de entrada del cliente movil."""

from kivy.config import Config
from kivy.utils import platform


# En escritorio muestra una vista previa móvil compacta que cabe en portátiles.
# La ventana se puede redimensionar para revisar el diseño. En Android e iOS,
# Kivy utiliza automáticamente el tamaño real de la pantalla.
if platform not in {"android", "ios"}:
    Config.set("graphics", "width", "360")
    Config.set("graphics", "height", "700")
    Config.set("graphics", "resizable", "1")

from frontend.app import MobileApp


if __name__ == "__main__":
    MobileApp().run()
