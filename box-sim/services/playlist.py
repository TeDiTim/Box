import itertools
import logging

log = logging.getLogger("playlist")


class PlaylistService:
    def __init__(self, bus, tracks):
        self.bus = bus
        self.tracks = tracks or []
        self.cycle = itertools.cycle(self.tracks) if self.tracks else None

        bus.on("track:next", lambda _=None: self._next())
        bus.on("track:prev", lambda _=None: self._prev())

        if self.tracks:
            self.current = self.tracks[0]
            self._announce()
        else:
            self.current = None

    def _next(self):
        if self.cycle:
            self.current = next(self.cycle)
            self._announce()

    def _prev(self):
        # simpel: einmal rückwärts über eine rotierte Liste
        if self.tracks:
            idx = self.tracks.index(self.current)
            self.current = self.tracks[(idx - 1) % len(self.tracks)]
            self._announce()

    def _announce(self):
        meta = {"title": self.current["title"], "cover": self.current.get("cover")}
        self.bus.emit("track:changed", meta)
        log.info("🎵 %s", meta["title"])
