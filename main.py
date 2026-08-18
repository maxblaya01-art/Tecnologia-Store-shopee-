import threading
from urllib.parse import urlparse
import requests
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.screenmanager import Screen
from scraper import extract_product
from database import save_product, get_products, clear_history

KV = """
#:import dp kivy.metrics.dp
ScreenManager:
    HomeScreen:
    HistoryScreen:

<HomeScreen>:
    name: "home"
    BoxLayout:
        orientation: "vertical"
        padding: dp(14)
        spacing: dp(10)
        ScrollView:
            do_scroll_x: False
            BoxLayout:
                orientation: "vertical"
                size_hint_y: None
                height: self.minimum_height
                spacing: dp(10)
                Label:
                    text: "Gerador de Ofertas"
                    font_size: "26sp"
                    size_hint_y: None
                    height: dp(50)
                TextInput:
                    id: url_input
                    hint_text: "Cole o link do produto"
                    multiline: False
                    size_hint_y: None
                    height: dp(48)
                Button:
                    text: "🔎 Buscar produto"
                    size_hint_y: None
                    height: dp(48)
                    on_release: root.buscar()
                Label:
                    id: status
                    text: root.status
                    size_hint_y: None
                    height: dp(40)
                    text_size: self.width, None
                AsyncImage:
                    id: product_image
                    source: root.image_url
                    size_hint_y: None
                    height: dp(220)
                    allow_stretch: True
                    keep_ratio: True
                Label:
                    text: root.product_name
                    font_size: "20sp"
                    bold: True
                    size_hint_y: None
                    height: dp(60)
                    text_size: self.width, None
                Label:
                    text: root.price
                    font_size: "22sp"
                    size_hint_y: None
                    height: dp(45)
                TextInput:
                    id: ad_text
                    text: root.ad_text
                    multiline: True
                    size_hint_y: None
                    height: dp(180)
                BoxLayout:
                    size_hint_y: None
                    height: dp(48)
                    spacing: dp(8)
                    Button:
                        text: "📋 Copiar"
                        on_release: root.copiar()
                    Button:
                        text: "📤 Compartilhar"
                        on_release: root.compartilhar()
                BoxLayout:
                    size_hint_y: None
                    height: dp(48)
                    spacing: dp(8)
                    Button:
                        text: "🔄 Nova busca"
                        on_release: root.nova_busca()
                    Button:
                        text: "📚 Histórico"
                        on_release: app.root.current = "history"

<HistoryScreen>:
    name: "history"
    BoxLayout:
        orientation: "vertical"
        padding: dp(14)
        spacing: dp(8)
        Label:
            text: "Histórico"
            font_size: "24sp"
            size_hint_y: None
            height: dp(50)
        ScrollView:
            GridLayout:
                id: history_box
                cols: 1
                spacing: dp(8)
                size_hint_y: None
                height: self.minimum_height
        BoxLayout:
            size_hint_y: None
            height: dp(48)
            spacing: dp(8)
            Button:
                text: "🗑 Limpar"
                on_release: root.limpar()
            Button:
                text: "Voltar"
                on_release: app.root.current = "home"
"""

class HomeScreen(Screen):
    status = StringProperty("")
    product_name = StringProperty("")
    price = StringProperty("")
    image_url = StringProperty("")
    ad_text = StringProperty("")

    def buscar(self):
        url = self.ids.url_input.text.strip()
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            self.status = "Cole um link válido começando com http:// ou https://."
            return
        self.status = "Buscando informações..."
        threading.Thread(target=self._buscar_thread, args=(url,), daemon=True).start()

    def _buscar_thread(self, url):
        try:
            data = extract_product(url)
            Clock.schedule_once(lambda dt: self._mostrar(data), 0)
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self, "status", f"Erro: {e}"), 0)

    def _mostrar(self, data):
        self.product_name = data.get("name") or "Nome não encontrado"
        self.price = data.get("price") or "Preço não encontrado"
        self.image_url = data.get("image") or ""
        link = data.get("url") or self.ids.url_input.text.strip()
        self.ad_text = (
            f"🔥 OFERTA ENCONTRADA!\\n\\n"
            f"📦 {self.product_name}\\n\\n"
            f"💰 {self.price}\\n\\n"
            f"🔗 Confira aqui:\\n{link}\\n\\n"
            f"⚠️ O preço pode sofrer alterações no site."
        )
        self.ids.ad_text.text = self.ad_text
        save_product(self.product_name, self.price, self.image_url, link)
        self.status = "Produto encontrado. Confira os dados abaixo."

    def copiar(self):
        from kivy.core.clipboard import Clipboard
        Clipboard.copy(self.ids.ad_text.text)
        self.status = "Texto copiado."

    def compartilhar(self):
        # Android: abre o compartilhamento padrão quando possível.
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            intent = Intent()
            intent.setAction(Intent.ACTION_SEND)
            intent.setType("text/plain")
            intent.putExtra(Intent.EXTRA_TEXT, self.ids.ad_text.text)
            PythonActivity.mActivity.startActivity(Intent.createChooser(intent, "Compartilhar oferta"))
            self.status = "Abrindo compartilhamento..."
        except Exception:
            self.copiar()
            self.status = "Compartilhamento indisponível; texto copiado."

    def nova_busca(self):
        self.ids.url_input.text = ""
        self.ids.ad_text.text = ""
        self.product_name = self.price = self.image_url = self.status = ""

class HistoryScreen(Screen):
    def on_enter(self):
        self.carregar()

    def carregar(self):
        from kivy.uix.label import Label
        box = self.ids.history_box
        box.clear_widgets()
        for item in get_products():
            txt = f"{item['name']}\\n{item['price']}\\n{item['url']}"
            box.add_widget(Label(text=txt, size_hint_y=None, height=90, text_size=(None, None)))

    def limpar(self):
        clear_history()
        self.carregar()

class GeradorApp(App):
    def build(self):
        Builder.load_string(KV)
        return __import__("kivy").uix.screenmanager.ScreenManager()

    def on_start(self):
        self.root.add_widget(HomeScreen(name="home"))
        self.root.add_widget(HistoryScreen(name="history"))

if __name__ == "__main__":
    GeradorApp().run()
