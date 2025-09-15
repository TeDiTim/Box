import logging  # Logs statt print

log = logging.getLogger("volume")


class VolumeService:
    def __init__(self, bus, step=2, start=70):
        self.bus = bus
        self.level = max(0, min(100, start))
        self.step = step
        # Auf Events hören
        bus.on("vol:+1", lambda _=None: self._change(+self.step))
        bus.on("vol:-1", lambda _=None: self._change(-self.step))
        # Startwert melden
        self.bus.emit("vol:changed", self.level)

    def _change(self, delta):
        self.level = max(0, min(100, self.level + delta))
        self.bus.emit("vol:changed", self.level)
        log.info("🔊 Volume: %d%%", self.level)
