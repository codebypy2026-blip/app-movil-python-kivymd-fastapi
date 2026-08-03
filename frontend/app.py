from pathlib import Path

from kivy.lang import Builder
from kivymd.app import MDApp

from frontend.api_client import ApiClient
from frontend.screens import HomeScreen, LoginScreen, RegisterScreen  # noqa: F401: registra clases KV


class MobileApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api = ApiClient()

    def build(self):
        self.title = "Mi cuenta"
        self.theme_cls.primary_palette = "DeepPurple"
        self.theme_cls.primary_hue = "400"
        self.theme_cls.theme_style = "Dark"
        kv_file = Path(__file__).with_name("ui.kv")
        return Builder.load_file(str(kv_file))

    def logout(self, message: str = "") -> None:
        self.api.clear_session()
        login = self.root.get_screen("login")
        login.ids.password.text = ""
        login.error_message = message
        self.root.current = "login"
