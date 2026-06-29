import multiprocessing

import uvicorn
from gunicorn.app.base import BaseApplication   
from gunicorn.util import import_app
from src import settings


class StandaloneApplication(BaseApplication):
    def __init__(self, app_uri, options=None):
        self.options = options or {}
        self.app_uri = app_uri
        super().__init__()
    def load_config(self):
        config = {
            key: value
            for key, value in self.options.items()
            if key in self.cfg.settings and value is not None
        }
        for key, value in config.items():
            self.cfg.set(key.lower(), value)
    def load(self):
        return import_app(self.app_uri)

if __name__ == "__main__":
    if settings.DEBUG:
        uvicorn.run("src.app:app", host="0.0.0.0", port=8080, reload=True)
    else:
        options = {
            "bind": "0.0.0.0:8080",
            "workers": (multiprocessing.cpu_count() * 2) + 1,
            "worker_class": "uvicorn.workers.UvicornWorker",
            "loglevel": "info",
        }
        StandaloneApplication("src.app:app", options).run()