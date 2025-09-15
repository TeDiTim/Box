#!/usr/bin/env python3
# Imports: requests = HTTP, time = Ablauf, threading = non-blocking, logging = Status
import time
import threading
import logging
import requests

log = logging.getLogger("auth")


class AuthService:
    def __init__(self, bus, cfg):
        self.bus = bus
        self.base = cfg["server"]["url"].rstrip("/")
        self.dev_id = cfg["device"]["id"]
        self.dev_secret = cfg["device"]["secret"]
        self.margin = int(cfg.get("auth", {}).get("refresh_margin_s", 60))
        self.s = requests.Session()
        self.access = None
        self.refresh = None
        self.exp = 0

        # Bus-Events abonnieren
        bus.on("auth:login", lambda _=None: self._spawn(self._device_login))
        bus.on("auth:refresh", lambda _=None: self._spawn(self._refresh))
        bus.on("auth:ensure", lambda _=None: self._spawn(self._ensure))

    # -------- intern --------
    def _spawn(self, fn):  # nicht blockierend
        threading.Thread(target=fn, daemon=True).start()

    def _ensure(self):
        if self._is_valid():
            self._emit_updated()
            return
        if self.refresh and self._refresh():
            return
        self._device_login()

    def _is_valid(self):
        return self.access and (time.time() + self.margin) < self.exp

    def _device_login(self):
        try:
            ts = int(time.time())
            msg = f"{state['device_id']}|{ts}".encode()
            proof = hmac.new(
                bytes.fromhex(state["device_secret"]), msg, hashlib.sha256
            ).hexdigest()

            r = requests.post(
                f"{SERVER}/api/v1/devices/discover",
                json={
                    "device_id": state["device_id"],
                    "device_name": DEVICE_NAME,
                    "timestamp": ts,
                    "proof": proof,
                },
            )
            r.raise_for_status()
            self._apply(r.json())
            log.info("✅ device login")
            self._emit_updated()
        except Exception as e:
            log.error("login failed: %s", e)
            self.bus.emit("auth:error", str(e))

    def _refresh(self):
        try:
            r = self.s.post(
                f"{self.base}/api/auth/refresh",
                json={"refresh_token": self.refresh},
                timeout=3,
            )
            if r.status_code == 200:
                self._apply(r.json())
                log.info("🔄 token refreshed")
                self._emit_updated()
                return True
            log.warning("refresh failed %s", r.status_code)
        except Exception as e:
            log.warning("refresh error: %s", e)
        self.bus.emit("auth:error", "refresh_failed")
        return False

    def _apply(self, data):
        self.access = data["access_token"]
        self.refresh = data.get("refresh_token")
        self.exp = time.time() + int(data.get("expires_in", 900))

    def _emit_updated(self):
        hdr = {"Authorization": f"Bearer {self.access}"}
        self.bus.emit("auth:updated", {"headers": hdr, "exp_ts": self.exp})
