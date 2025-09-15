# Kein extra Paket: nur Standardmodule
import logging  # einheitliche, filterbare Ausgaben (besser als print)

log = logging.getLogger("player")


class Player:
    def __init__(self, bus):
        self.paused = False
        # Beobachter anmelden
        bus.on("btn:press", self._toggle_pause)
        bus.on("btn:hold", self._stop)

    def _toggle_pause(self, _=None):
        self.paused = not self.paused
        log.info("⏯️  Pause" if self.paused else "▶️  Resume")

    def _stop(self, _=None):
        self.paused = False
        log.info("⏹️  Stop")
