from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.core.window import Window
from kivy.utils import platform
from kivy.clock import Clock

if platform == 'android':
    from jnius import autoclass
    from android.runnable import run_on_ui_thread

    WebView = autoclass('android.webkit.WebView')
    WebViewClient = autoclass('android.webkit.WebViewClient')
    WebChromeClient = autoclass('android.webkit.WebChromeClient')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    LayoutParams = autoclass('android.view.ViewGroup$LayoutParams')
    LinearLayout = autoclass('android.widget.LinearLayout')
    Gravity = autoclass('android.view.Gravity')
else:
    def run_on_ui_thread(func):
        return func


class FocusButton(Button):
    """Button styled for both touch and TV D-pad remote focus."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0.18, 0.18, 0.22, 1)
        self.color = (1, 1, 1, 1)
        self.font_size = '16sp'
        self.is_focused = False

    def set_focus(self, focused):
        self.is_focused = focused
        if focused:
            self.background_color = (0.85, 0.12, 0.12, 1)  # YouTube Red highlight
        else:
            self.background_color = (0.18, 0.18, 0.22, 1)


class YouTubeTVPlayer(App):
    def build(self):
        Window.clearcolor = (0.07, 0.07, 0.09, 1)
        self.webview = None
        self.focus_items = []
        self.focus_index = 0

        # Main layout
        root = BoxLayout(orientation='vertical', padding=12, spacing=10)

        # Top control bar (works with TV D-pad + Touch)
        top_bar = BoxLayout(size_hint_y=None, height='54dp', spacing=8)

        self.video_input = TextInput(
            text='dQw4w9WgXcQ',
            hint_text='Enter YouTube Video ID',
            multiline=False,
            size_hint_x=0.35,
            font_size='16sp'
        )

        btn_play = FocusButton(text='Play ID', size_hint_x=0.18)
        btn_play.bind(on_release=lambda x: self.load_video(self.video_input.text.strip()))

        btn_sample1 = FocusButton(text='Lofi Live', size_hint_x=0.18)
        btn_sample1.bind(on_release=lambda x: self.load_video('jfKfPfyJRdk'))

        btn_sample2 = FocusButton(text='Nature 4K', size_hint_x=0.18)
        btn_sample2.bind(on_release=lambda x: self.load_video('LXb3EKWsInQ'))

        btn_exit = FocusButton(text='Exit', size_hint_x=0.11)
        btn_exit.bind(on_release=lambda x: self.stop())

        top_bar.add_widget(self.video_input)
        top_bar.add_widget(btn_play)
        top_bar.add_widget(btn_sample1)
        top_bar.add_widget(btn_sample2)
        top_bar.add_widget(btn_exit)

        root.add_widget(top_bar)

        # Placeholder area where Android WebView sits
        self.player_area = Label(
            text='Loading YouTube Player...\nUse TV Remote Left/Right + OK or Tap Buttons',
            color=(0.7, 0.7, 0.7, 1)
        )
        root.add_widget(self.player_area)

        # Register TV D-pad focusable buttons
        self.focus_items = [btn_play, btn_sample1, btn_sample2, btn_exit]
        self.update_focus()

        # Bind TV remote / keyboard keys
        Window.bind(on_key_down=self.on_key_down)

        if platform == 'android':
            Clock.schedule_once(lambda dt: self.init_webview('jfKfPfyJRdk'), 0.5)

        return root

    def update_focus(self):
        for i, item in enumerate(self.focus_items):
            item.set_focus(i == self.focus_index)

    def on_key_down(self, window, key, scancode, codepoint, modifier):
        # 276 = Left, 275 = Right, 13 / 271 = Enter / TV D-pad Center
        if key == 276:  # Left
            self.focus_index = (self.focus_index - 1) % len(self.focus_items)
            self.update_focus()
            return True
        elif key == 275:  # Right
            self.focus_index = (self.focus_index + 1) % len(self.focus_items)
            self.update_focus()
            return True
        elif key in (13, 271):  # Enter / OK button on TV remote
            self.focus_items[self.focus_index].trigger_action(duration=0.1)
            return True
        return False

    def build_html(self, video_id):
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                html, body {{
                    margin: 0; padding: 0; width: 100%; height: 100%;
                    background-color: #000; overflow: hidden;
                }}
                iframe {{
                    width: 100%; height: 100%; border: none;
                }}
            </style>
        </head>
        <body>
            <iframe
                src="https://youtube.com{video_id}?autoplay=1&rel=0&playsinline=1&fs=1"
                allow="autoplay; encrypted-media; fullscreen"
                allowfullscreen>
            </iframe>
        </body>
        </html>
        """

    @run_on_ui_thread
    def init_webview(self, video_id):
        activity = PythonActivity.mActivity
        self.webview = WebView(activity)
        settings = self.webview.getSettings()
        settings.setJavaScriptEnabled(True)
        settings.setDomStorageEnabled(True)
        settings.setMediaPlaybackRequiresUserGesture(False)

        self.webview.setWebViewClient(WebViewClient())
        self.webview.setWebChromeClient(WebChromeClient())

        layout = LinearLayout(activity)
        layout.setOrientation(LinearLayout.VERTICAL)
        layout.setGravity(Gravity.BOTTOM)

        # Leave space at the top for Kivy's TV remote bar
        screen_height = activity.getResources().getDisplayMetrics().heightPixels
        top_margin = int(screen_height * 0.12)

        params = LayoutParams(LayoutParams.MATCH_PARENT, screen_height - top_margin)
        layout.add_widget = None
        layout.addView(self.webview, params)

        activity.addContentView(layout, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
        self.load_video(video_id)

    @run_on_ui_thread
    def load_video(self, video_id):
        if not video_id:
            return
        if platform == 'android' and self.webview:
            html = self.build_html(video_id)
            self.webview.loadDataWithBaseURL(
                "https://youtube.com",
                html,
                "text/html",
                "utf-8",
                None
            )


if __name__ == '__main__':
    YouTubeTVPlayer().run()
