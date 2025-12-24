from queue import Queue
from dataclasses import dataclass
from enum import Enum
import threading
from url_expander import replace_urls_with_content
from llm import stream_response

class MessageType(Enum):
    STATUS = "status"
    TOKEN = "token"
    END = "end"
    ERROR = "error"

@dataclass
class Message:
    type: MessageType
    payload: str

class TextAnalyzer:

    def __init__(self, queue: Queue[Message]) -> None:
        self.queue = queue
        self.is_running = False

    def _emit(self, message_type: MessageType, payload: str) -> None:
        message = Message(type=message_type, payload=payload)
        self.queue.put(message)
    
    def _on_status_update(self, message: str):
        self._emit(MessageType.STATUS, message)
    
    def _on_token(self, chunk: str):
        self._emit(MessageType.TOKEN, chunk)
    
    def _process_text(self, text: str) -> None:
        self.is_running = True
        try:
            text = replace_urls_with_content(text, self._on_status_update)
            stream_response(text, self._on_token)
            self._emit(MessageType.END, '')
        except Exception as e:
            self._emit(MessageType.ERROR, str(e))
        finally:
            self.is_running = False

    def start(self, text: str) -> None:
        if not self.is_running:
            threading.Thread(target=self._process_text, args=(text,), daemon=True).start()


 