# collections.defaultdict: legt automatisch Listen an → kein Key-Check nötig
from collections import defaultdict

class EventBus:
    def __init__(self):
        self._subs = defaultdict(list)  # topic -> [callbacks]

    def on(self, topic, fn):
        """Observer registrieren."""
        self._subs[topic].append(fn)

    def emit(self, topic, data=None):
        """Event veröffentlichen (Publish) → alle Listener aufrufen."""
        for fn in self._subs.get(topic, []):
            fn(data)
