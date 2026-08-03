from collections.abc import Callable
from threading import Thread
from typing import Any

import requests
from kivy.clock import Clock
from kivy.properties import BooleanProperty, StringProperty
from kivy.uix.screenmanager import Screen
from kivymd.app import MDApp

from frontend.api_client import friendly_error


def background(work: Callable[[], Any], success: Callable[[Any], None], failure: Callable[[Exception], None]) -> None:
    def target() -> None:
        try:
            result = work()
            Clock.schedule_once(lambda _dt: success(result), 0)
        except Exception as exc:
            Clock.schedule_once(lambda _dt, captured=exc: failure(captured), 0)

    Thread(target=target, daemon=True).start()


class LoginScreen(Screen):
    loading = BooleanProperty(False)
    error_message = StringProperty("")

    def login(self) -> None:
        email = self.ids.email.text.strip()
        password = self.ids.password.text
        self.ids.email.error = "@" not in email
        if not email or not password or self.ids.email.error:
            self.error_message = "Completa correctamente el correo y la contraseña."
            return

        self.loading = True
        self.error_message = ""
        app = MDApp.get_running_app()

        def success(_token: str) -> None:
            self.loading = False
            home = app.root.get_screen("home")
            home.show_home()
            app.root.current = "home"
            home.load_profile()

        def failure(error: Exception) -> None:
            self.loading = False
            self.error_message = friendly_error(error)

        background(lambda: app.api.login(email, password), success, failure)


class RegisterScreen(Screen):
    loading = BooleanProperty(False)
    error_message = StringProperty("")

    def register(self) -> None:
        values = {
            "email": self.ids.email.text.strip(),
            "password": self.ids.password.text,
        }
        confirmation = self.ids.password_confirmation.text

        if not values["email"] or "@" not in values["email"] or not values["password"]:
            self.error_message = "Escribe un correo y una contraseña válidos."
            return
        if len(values["password"]) < 8:
            self.error_message = "La contraseña debe tener al menos 8 caracteres."
            return
        if values["password"] != confirmation:
            self.error_message = "Las contraseñas no coinciden."
            return

        self.loading = True
        self.error_message = ""
        app = MDApp.get_running_app()

        def success(_token: str) -> None:
            self.loading = False
            self.ids.password.text = ""
            self.ids.password_confirmation.text = ""
            home = app.root.get_screen("home")
            home.show_home()
            app.root.current = "home"
            home.load_profile()

        def failure(error: Exception) -> None:
            self.loading = False
            self.error_message = friendly_error(error)

        background(lambda: app.api.register(values), success, failure)


class HomeScreen(Screen):
    loading = BooleanProperty(False)
    error_message = StringProperty("")
    user_name = StringProperty("—")
    email = StringProperty("—")
    location = StringProperty("—")
    local_time = StringProperty("—")
    timezone = StringProperty("—")

    def show_home(self) -> None:
        """Restablece la navegación en la pestaña central de inicio."""
        navigation = self.ids.navigation
        navigation.ids.tab_manager.current = "home_tab"
        navigation.switch_tab("home_tab")

    def load_profile(self) -> None:
        if self.loading:
            return
        self.loading = True
        self.error_message = ""
        app = MDApp.get_running_app()

        def success(data: dict[str, Any]) -> None:
            self.loading = False
            self.user_name = str(data.get("name") or "Usuario")
            self.email = str(data.get("email") or "—")
            self.location = ", ".join(filter(None, (data.get("city"), data.get("country")))) or "—"
            self.timezone = str(data.get("timezone") or "—")
            self.local_time = str(data.get("local_time") or "—")

        def failure(error: Exception) -> None:
            self.loading = False
            if isinstance(error, requests.HTTPError) and error.response.status_code == 401:
                app.logout("La sesión expiró. Inicia sesión nuevamente.")
            else:
                self.error_message = friendly_error(error)

        background(app.api.profile, success, failure)
