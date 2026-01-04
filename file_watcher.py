from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import os

class FileWatcher(FileSystemEventHandler):
    def __init__(self, filepath, callback):
        self.filepath = os.path.abspath(filepath)
        self.callback = callback

    def on_modified(self, event):
        if os.path.abspath(event.src_path) == self.filepath:
            self.callback()
