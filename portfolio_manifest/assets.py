"""Locate the bundled public examples in both a checkout and a wheel."""
from pathlib import Path


ASSET_ROOT = Path(__file__).resolve().parent / "_assets"
if not ASSET_ROOT.is_dir():
    ASSET_ROOT = Path(__file__).resolve().parents[1]
