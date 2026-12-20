from __future__ import annotations

from pathlib import Path

import click

from portfolio_manifest.assets import ASSET_ROOT
from portfolio_manifest.digest import Digest, latest_report_path, parse_report, render_changes, render_show
from portfolio_manifest.manifest import ManifestError, load_manifest
from portfolio_manifest.report import render_markdown
from portfolio_manifest.snapshot import build_snapshot


DEFAULT_MANIFEST = ASSET_ROOT / "manifests" / "example.yaml"


@click.group()
def main() -> None:
    """Portfolio Manifest CLI."""


@main.command("validate")
@click.option(
    "--manifest",
    "manifest_path",
    default=None,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="defaults to the bundled manifests/example.yaml",
)
def validate_cmd(manifest_path: Path | None) -> None:
    path = manifest_path or DEFAULT_MANIFEST
    try:
        load_manifest(path)
    except ManifestError as err:
        click.echo(f"validate: {err}", err=True)
        raise SystemExit(1)
    click.echo(f"validate: ok ({path.name})")


def _read_report(path: Path) -> Digest:
    try:
        digest = parse_report(path)
        if "?" in (digest.manifest_id, digest.iso_week, digest.generated_at):
            raise ValueError("missing audit front matter")
    except (OSError, ValueError) as exc:
        raise click.ClickException(f"cannot read audit report {path}: {exc}") from exc
    return digest


@main.command("show")
@click.argument("report", required=False, type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--against", type=click.Path(exists=True, dir_okay=False, path_type=Path),
              help="Compare this report's contract verdicts with an earlier report.")
def show_cmd(report: Path | None, against: Path | None) -> None:
    """Read a saved audit report, defaulting to the latest bundled snapshot."""
    path = report or latest_report_path()
    if path is None:
        click.echo("show: no report found under reports/ — run `audit` first.", err=True)
        raise SystemExit(1)
    digest = _read_report(path)
    if against is None:
        click.echo(render_show(digest))
        return
    try:
        click.echo(render_changes(_read_report(against), digest))
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


@main.command("audit")
@click.option(
    "--manifest",
    "manifest_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "--out",
    "out_path",
    required=True,
    type=click.Path(dir_okay=False, path_type=Path),
)
@click.option("--iso-week", "iso_week", required=True)
def audit_cmd(manifest_path: Path, out_path: Path, iso_week: str) -> None:
    try:
        manifest = load_manifest(manifest_path)
    except ManifestError as err:
        click.echo(f"audit: {err}", err=True)
        raise SystemExit(1)
    snapshot = build_snapshot(manifest, iso_week)
    body = render_markdown(snapshot)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(body, encoding="utf-8")
    for repo in snapshot["repos"]:
        click.echo(f"{repo['name']}: drift_score={repo['drift_score']}")


if __name__ == "__main__":
    main()
