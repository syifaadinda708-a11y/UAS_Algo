from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from logic import Session

Window.softinput_mode = "below_target"


class Terminal(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", **kw)
        Window.clearcolor = (0.05, 0.05, 0.07, 1)

        self.scroll = ScrollView(do_scroll_x=False)
        self.log = Label(text="", font_name="RobotoMono-Regular",
                         font_size="12sp", color=(0.6, 1, 0.6, 1),
                         size_hint_y=None, halign="left", valign="top",
                         padding=(dp(6), dp(6)))
        self.log.bind(width=lambda *_: setattr(
            self.log, "text_size", (self.log.width, None)))
        self.log.bind(texture_size=lambda *_: setattr(
            self.log, "height", self.log.texture_size[1]))
        self.scroll.add_widget(self.log)
        self.add_widget(self.scroll)

        bar = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(4))
        self.inp = TextInput(multiline=False, font_size="14sp",
                             write_tab=False)
        self.inp.bind(on_text_validate=self.kirim)
        btn = Button(text="Kirim", size_hint_x=None, width=dp(80))
        btn.bind(on_release=self.kirim)
        bar.add_widget(self.inp)
        bar.add_widget(btn)
        self.add_widget(bar)

        self.session = Session(self.cetak)
        self.inp.hint_text = self.session.prompt
        Clock.schedule_once(lambda *_: setattr(self.inp, "focus", True), 0.3)

    def cetak(self, teks):
        self.log.text += teks + "\n"
        Clock.schedule_once(lambda *_: setattr(self.scroll, "scroll_y", 0), 0.05)

    def kirim(self, *_):
        teks = self.inp.text
        self.inp.text = ""
        self.session.kirim(teks)
        if self.session.selesai:
            Clock.schedule_once(lambda *_: App.get_running_app().stop(), 1)
            return
        self.inp.hint_text = self.session.prompt
        Clock.schedule_once(lambda *_: setattr(self.inp, "focus", True), 0.1)


class UASApp(App):
    title = "UAS Algoritma Dasar"

    def build(self):
        return Terminal()


if __name__ == "__main__":
    UASApp().run()
