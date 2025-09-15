#!/usr/bin/env python3
# Imports: threading/time = Loop, requests = HTTP, logging = Status
import threading
import time
import requests
import logging

log = logging.getLogger("health")


class HealthService:
    def __init__(self, bus, url="http://localhost:8080/health", interval=5):
        self.bus = bus
        self.url = url
        self.interval = interval
        self.headers = None

        # Auf neue Auth-Header reagieren
        bus.on("auth:updated", self._on_auth)
        # Beim Start gleich gültige Token anfordern
        self.bus.emit("auth:ensure")
        threading.Thread(target=self._loop, daemon=True).start()

    def _on_auth(self, data):
        self.headers = data["headers"]

    def _loop(self):
        while True:
            if not self.headers:
                # Kein Token? Versuche es erneut – nicht blockierend
                self.bus.emit("auth:ensure")
                time.sleep(1)
                continue

            try:
                r = requests.get(self.url, headers=self.headers, timeout=2)
                ok = r.status_code == 200
                if r.status_code == 401:
                    # Token abgelaufen/invalid → Refresh anstoßen
                    self.bus.emit("auth:refresh")
                self.bus.emit("health:update", ok)
            except Exception as e:
                self.bus.emit("health:update", False)
                log.debug("health error: %s", e)

            time.sleep(self.interval)
