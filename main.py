from typing import Any
from tkinter import Misc, Tk, Scrollbar, Text, Button, Frame, Label, BOTH, DISABLED, NORMAL, LEFT, RIGHT, BOTTOM, Y
from queue import Queue
from text_analyzer import TextAnalyzer, MessageType, Message

class TextView(Text):
    
    def __init__(self, master: Misc | None = None, **kwargs: Any) -> None:
        super().__init__(master, **kwargs)

        self.scrollbar = Scrollbar(self.master)
        self.configure(wrap='word', font=('Arial', 12), yscrollcommand=self.scrollbar.set)
        self.tag_configure("indented", lmargin1=5, lmargin2=5, rmargin=5)
        self.scrollbar.config(command=self.yview) # type: ignore
        self.scrollbar.pack(side='right', fill='y')
        self.config(state=DISABLED)

    def insert_text(self, content: str) -> None:
        self.config(state=NORMAL)
        self.insert('end', content)
        self.config(state=DISABLED)
    
    def clear_text(self) -> None:
        self.config(state=NORMAL)
        self.delete('1.0', 'end')
        self.config(state=DISABLED)
        

class StatusBar(Frame):
    def __init__(self, master: Misc | None = None, **kwargs: Any) -> None:
        super().__init__(master, **kwargs)
        self.label = Label(self, height=1, font=('Arial', 10), justify=LEFT, anchor='w')
        self.label.pack(fill=BOTH, expand=True)

    def set_status(self, status: str) -> None:
        self.label.config(text=status)

class Application(Tk):
    
    def __init__(self, screenName: str | None = None, **kwargs: Any) -> None:
        super().__init__(screenName=screenName, **kwargs)

        self.geometry('400x400')
        self.title('Bias Buster')

        self.status_bar = StatusBar(self, padx=10)
        self.status_bar.pack(side=BOTTOM, fill=BOTH)

        self.bottom_frame = Frame(self)
        self.bottom_frame.pack(side=BOTTOM, fill=BOTH, padx=10, pady=(0, 10))

        self.input_button = Button(self.bottom_frame, text='Send', command=self.on_send)
        self.input_button.pack(side=RIGHT, fill=Y)

        self.user_input_text = Text(self.bottom_frame, height=2, font=('Arial', 12))
        self.user_input_text.pack(side=LEFT, fill='x', expand=True)

        self.viewer = TextView(self)
        self.viewer.pack(fill=BOTH, expand=True, padx=10, pady=10)

        self.analyzer_queue: Queue[Message] = Queue()
        self.analyzer = TextAnalyzer(self.analyzer_queue)

    def on_send(self) -> None:
        user_input = self.user_input_text.get('1.0', 'end').strip()
        if user_input:
            self.user_input_text.delete('1.0', 'end')
            self.viewer.clear_text()
            self._disable_input()
            self.analyzer.start(user_input)
    
    def _process_queue(self) -> None:
        try:
            while True:
                message = self.analyzer_queue.get_nowait()
                if message.type == MessageType.STATUS:
                    self.status_bar.set_status(message.payload)
                elif message.type == MessageType.TOKEN:
                    self.viewer.insert_text(message.payload)
                elif message.type == MessageType.END:
                    self._enable_input()
                    self.status_bar.set_status('Ready.')
                elif message.type == MessageType.ERROR:
                    self.viewer.insert_text(f'Error: {message.payload}\n\n')
                    self._enable_input()
                    self.status_bar.set_status('Ready.')
        except Exception:
            pass
        finally:
            self.after(100, self._process_queue)
    
    def _disable_input(self) -> None:
        self.input_button.config(state=DISABLED)
        self.user_input_text.config(state=DISABLED)
    
    def _enable_input(self) -> None:
        self.input_button.config(state=NORMAL)
        self.user_input_text.config(state=NORMAL)
    
    def _update_viewer(self, response: str | None) -> None:
        if response is not None:
            self.viewer.insert_text(response)
        else:
            self.viewer.insert_text('Could not get a valid response.\n\n')
        self._enable_input()
        self.status_bar.set_status('Ready.')
    
    def mainloop(self, n: int = 0) -> None:
        self.after(100, self._process_queue)
        super().mainloop(n)

def main():
    app = Application()
    app.mainloop()

if __name__ == '__main__':
    main()