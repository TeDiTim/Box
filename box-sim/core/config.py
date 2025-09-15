import yaml
import pathlib


def load_config(path="config/settings.yaml"):
    p = pathlib.Path(path)
    return yaml.safe_load(p.read_text(encoding="utf-8"))
