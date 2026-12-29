from pathlib import Path

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.video import Video


PURPLE = (0.45, 0.32, 0.88, 1)
INK = (0.13, 0.14, 0.21, 1)
MUTED = (0.43, 0.45, 0.54, 1)
PALE = (0.95, 0.93, 1, 1)
SUPPORTED_MEDIA = {".png", ".jpg", ".jpeg", ".gif", ".mp4", ".mov", ".webm"}
MAX_MEDIA_BYTES = 50 * 1024 * 1024


def text_label(text, *, size=14, color=INK, height=None, bold=False):
    label = Label(
        text=text,
        color=color,
        font_size=sp(size),
        bold=bold,
        halign="left",
        valign="middle",
        size_hint_y=None,
        height=dp(height or size * 2),
    )
    label.bind(size=lambda widget, value: setattr(widget, "text_size", (value[0], None)))
    return label


def action_button(text, callback, *, background=PURPLE):
    button = Button(
        text=text,
        size_hint_y=None,
        height=dp(44),
        background_normal="",
        background_color=background,
        color=(1, 1, 1, 1),
        font_size=sp(14),
    )
    button.bind(on_release=callback)
    return button


class OrbitMobileApp(App):
    title = "Orbit"

    def build(self):
        Window.clearcolor = (0.97, 0.97, 0.99, 1)
        self.selected_media = None

        root = BoxLayout(
            orientation="vertical",
            padding=(dp(16), dp(12)),
            spacing=dp(10),
        )

        header = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(10))
        header.add_widget(text_label("orbit", size=25, color=PURPLE, bold=True))
        header.add_widget(text_label("13+ community preview", size=11, color=MUTED))
        root.add_widget(header)

        root.add_widget(
            text_label(
                "A kinder corner of the internet. Only mutuals can message; "
                "teens approve every call.",
                size=12,
                color=(0.31, 0.27, 0.44, 1),
                height=48,
            )
        )

        self.scroll = ScrollView(do_scroll_x=False)
        self.feed = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            size_hint_y=None,
            padding=(0, dp(4), 0, dp(16)),
        )
        self.feed.bind(minimum_height=self.feed.setter("height"))
        self.scroll.add_widget(self.feed)
        root.add_widget(self.scroll)

        self.feed.add_widget(
            self.make_post(
                "Jamie Moss · Art Club",
                "Tiny sketchbook tour ✏️ What should I draw next?",
            )
        )
        self.feed.add_widget(
            self.make_post(
                "Sam Kim · Music Makers",
                "A little behind-the-scenes from today's creative session.",
            )
        )

        composer = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            size_hint_y=None,
            height=dp(190),
            padding=dp(12),
        )
        composer.add_widget(text_label("Share with your community", size=15, bold=True))

        self.post_input = TextInput(
            hint_text="Write a post...",
            multiline=True,
            size_hint_y=None,
            height=dp(70),
            padding=(dp(10), dp(10)),
            font_size=sp(14),
        )
        composer.add_widget(self.post_input)

        controls = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        controls.add_widget(action_button("Add photo / video", self.open_picker))
        controls.add_widget(action_button("Post", self.share_post))
        composer.add_widget(controls)

        self.status = text_label("", size=10, color=MUTED, height=18)
        composer.add_widget(self.status)
        root.add_widget(composer)

        root.add_widget(
            text_label(
                "Demo only: posts stay on this device. No age checks or content moderation yet.",
                size=9,
                color=MUTED,
                height=22,
            )
        )
        return root

    def open_picker(self, *_):
        chooser = FileChooserListView(
            path=str(Path.home()),
            filters=["*" + extension for extension in sorted(SUPPORTED_MEDIA)],
            multiselect=False,
        )

        picker_layout = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            padding=dp(8),
        )
        picker_layout.add_widget(chooser)

        popup = Popup(
            title="Choose a photo or video",
            content=picker_layout,
            size_hint=(0.95, 0.85),
        )

        picker_actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        picker_actions.add_widget(
            action_button(
                "Cancel",
                lambda *_: popup.dismiss(),
                background=(0.55, 0.56, 0.62, 1),
            )
        )
        picker_actions.add_widget(
            action_button(
                "Use selected",
                lambda *_: self.choose_file(popup, chooser.selection),
            )
        )
        picker_layout.add_widget(picker_actions)
        popup.open()

    def choose_file(self, popup, selection):
        if not selection:
            return

        path = Path(selection[0])
        if path.suffix.lower() not in SUPPORTED_MEDIA:
            self.status.text = "Choose an image or video file."
            return

        try:
            if path.stat().st_size > MAX_MEDIA_BYTES:
                self.status.text = "This demo supports files up to 50 MB."
                return
        except OSError as error:
            self.status.text = f"Could not read that file: {error}"
            return

        self.selected_media = path
        self.status.text = f"Selected: {path.name}"
        popup.dismiss()

    def share_post(self, *_):
        body = self.post_input.text.strip()
        if not body and self.selected_media is None:
            self.status.text = "Write a post or select a photo or video first."
            return

        self.feed.add_widget(
            self.make_post(
                "Alex Rivera · Your community",
                body,
                media=self.selected_media,
            ),
            index=0,
        )
        self.post_input.text = ""
        self.selected_media = None
        self.status.text = "Added to this device's demo feed."
        self.scroll.scroll_y = 1

    def make_post(self, author, body, media=None):
        card = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            padding=dp(12),
            size_hint_y=None,
        )
        card.bind(minimum_height=card.setter("height"))
        card.add_widget(text_label(author, size=13, bold=True))

        if body:
            card.add_widget(text_label(body, size=13, height=42))

        if media:
            if media.suffix.lower() in {".mp4", ".mov", ".webm"}:
                player = Video(
                    source=str(media),
                    state="pause",
                    options={"eos": "stop"},
                    size_hint_y=None,
                    height=dp(220),
                )
                card.add_widget(player)
                card.add_widget(
                    action_button("Play / pause video", self.toggle_video(player))
                )
            else:
                card.add_widget(
                    Image(
                        source=str(media),
                        allow_stretch=True,
                        keep_ratio=True,
                        size_hint_y=None,
                        height=dp(220),
                    )
                )

        actions = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
        like = Button(
            text="♡ Like",
            background_normal="",
            background_color=PALE,
            color=PURPLE,
            font_size=sp(12),
        )
        like.bind(on_release=self.toggle_like)
        actions.add_widget(like)

        report = Button(
            text="Report",
            background_normal="",
            background_color=(0.94, 0.94, 0.96, 1),
            color=MUTED,
            font_size=sp(12),
        )
        report.bind(
            on_release=lambda *_: self.set_status(
                "Reporting is not connected in this demo."
            )
        )
        actions.add_widget(report)
        card.add_widget(actions)
        return card

    @staticmethod
    def toggle_video(player):
        def toggle(*_):
            player.state = "pause" if player.state == "play" else "play"

        return toggle

    @staticmethod
    def toggle_like(button):
        button.text = "♥ Liked" if button.text == "♡ Like" else "♡ Like"

    def set_status(self, text):
        self.status.text = text


if __name__ == "__main__":
    OrbitMobileApp().run()
