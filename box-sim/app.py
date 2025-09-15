#!/usr/bin/env python3
import logging
from core.config import load_config
from core.bus import EventBus
from services.auth import AuthService
from services.health import HealthService
from services.volume import VolumeService
from services.player import Player  # dein vorhandener Player-Stub
from services.playlist import PlaylistService
from ui.demo_ui import DemoUI


def main():
    cfg = load_config()
    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s %(name)s: %(message)s"
    )
    bus = EventBus()

    # Services
    VolumeService(bus, step=5, start=60)
    Player(bus)
    PlaylistService(
        bus,
        tracks=[
            {"title": "Roy Bianco – L’Amore", "cover": "covers/cover.jpg"},
            {"title": "Roy Bianco – Saluti", "cover": "covers/cover.jpg"},
            {"title": "Random Track", "cover": None},  # zeigt Placeholder
        ],
    )

    AuthService(bus, cfg)  # reagiert auf auth:* und sendet auth:updated
    HealthService(bus, url=cfg["server"]["url"] + "/health", interval=5)

    # UI
    DemoUI(bus, window_title="Audiobox – Virtuelle Front").run()


if __name__ == "__main__":
    main()
