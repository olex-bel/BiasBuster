import tkinter as tk
from tkinter import font
from typing import Any
from queue import Queue, Empty
from text.analyzer import TextAnalyzer, MessageType, Message
from ui.text_view import TextView
from ui.status_bar import StatusBar

POLLING_INTERVAL_MS = 100

class Application(tk.Tk):
    
    def __init__(self, config: dict[str, Any], screenName: str | None = None, **kwargs: Any) -> None:
        super().__init__(screenName=screenName, **kwargs)
        self.config = config
        font.Font(name='AppMainFont', family=config['app']['font_family'], size=config['app']['font_size_main'])
        font.Font(name='AppUIFont', family=config['app']['font_family'], size=config['app']['font_size_ui'])
        self._configure_window()
        self._setup_ui()
        self.analyzer_queue: Queue[Message] = Queue()
        self.analyzer = TextAnalyzer(self.analyzer_queue, config=config)

    def _configure_window(self) -> None:
        self.geometry(self.config["app"]["window_geometry"])
        self.title('Bias Buster')

    def _create_input_area(self) -> None:
        container = tk.Frame(self)
        container.pack(side=tk.BOTTOM, fill=tk.BOTH, padx=10, pady=(0, 10))

        self.input_button = tk.Button(container, text='Analyze', command=self.on_analyze_click)
        self.input_button.pack(side=tk.RIGHT, fill=tk.Y)
        self.bind('<Control-Return>', lambda _: self.on_analyze_click())

        self.user_input_text = tk.Text(container, height=2, font='AppMainFont')
        self.user_input_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
    
    def _setup_ui(self) -> None:
        self.status_bar = StatusBar(self, padx=10)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.BOTH)
        self._create_input_area()
        self.viewer = TextView(self)
        self.viewer.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def _set_input_state(self, enabled: bool) -> None:
        state = tk.NORMAL if enabled else tk.DISABLED
        self.input_button.config(state=state)
        self.user_input_text.config(state=state)

    def on_analyze_click(self) -> None:
        user_input = self.user_input_text.get('1.0', 'end').strip()

        if not user_input:
            return

        self.user_input_text.delete('1.0', 'end')
        self.viewer.clear_text()
        self._set_input_state(False)

        self.analyzer.start(user_input)
    
    def _handle_message(self, message: Message) -> None:
        match message.type:
            case MessageType.STATUS:
                self.status_bar.set_status(message.payload)
            case MessageType.TOKEN:
                self.viewer.append_text(message.payload)
            case MessageType.END:
                self._set_input_state(True)
                self.status_bar.set_status('Ready.')
            case MessageType.ERROR:
                self.viewer.append_text(f'Error: {message.payload}\n\n')
                self._set_input_state(True)
                self.status_bar.set_status('Ready.')
    
    def _process_queue(self) -> None:
        try:
            while True:
                message = self.analyzer_queue.get_nowait()
                self._handle_message(message)
        except Empty:
            pass
        except Exception as e:
            print(f'Error processing message queue: {e}')
        finally:
            self.after(POLLING_INTERVAL_MS, self._process_queue)
    
    def mainloop(self, n: int = 0) -> None:
        self.after(POLLING_INTERVAL_MS, self._process_queue)
        super().mainloop(n)
