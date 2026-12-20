from __future__ import annotations

from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader
from portfolio_manifest.assets import ASSET_ROOT

_TEMPLATE_DIR = ASSET_ROOT / "templates"


def render_markdown(snapshot: dict[str, Any]) -> str:
    env = Environment(
        loader=FileSystemLoader(str(_TEMPLATE_DIR)),
        autoescape=False,
        keep_trailing_newline=True,
    )
    template = env.get_template("snapshot.md.j2")
    return template.render(snapshot=snapshot)
