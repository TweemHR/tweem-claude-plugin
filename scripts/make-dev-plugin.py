#!/usr/bin/env python3
"""Build a development copy of the Tweem plugin that talks to a non-production server.

    python3 scripts/make-dev-plugin.py                 # stage (default)
    python3 scripts/make-dev-plugin.py --url URL       # any other MCP server

The copy is written to dev/build/ (ignored by git) as a local marketplace:

    dev/build/.claude-plugin/marketplace.json   marketplace "tweem-dev"
    dev/build/tweem-dev/                        plugin "tweem-dev"

It is the plugin in plugins/tweem with three changes, so it can be installed
next to the published plugin without clashing:

- plugin name `tweem-dev` and display name "Tweem (stage)";
- MCP server `tweem-stage` pointing to the stage server;
- version `<release>-dev.<commit>` so you can see what you are running.

Use it from Claude Code:

    claude --plugin-dir dev/build/tweem-dev            # this session only
    # or install it once:
    /plugin marketplace add ./dev/build
    /plugin install tweem-dev@tweem-dev
    # after rebuilding:
    /plugin marketplace update tweem-dev

Nothing here is submitted to the directory: the directory reads plugins/tweem only.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "tweem"
BUILD = ROOT / "dev" / "build"

ENVIRONMENTS = {
    "stage": {
        "url": "https://mcp.stage.tweem.com/mcp",
        "client_id": "tweem-claude-plugin",  # public client in realm worktime-dev
        "label": "stage",
    },
}


def commit() -> str:
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--", "plugins/tweem"], cwd=ROOT,
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        return sha + (".dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "local"


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--env", choices=sorted(ENVIRONMENTS), default="stage")
    parser.add_argument("--url", help="MCP server URL (overrides --env)")
    parser.add_argument("--client-id", help="OAuth client id (overrides --env)")
    parser.add_argument("--label", help="Shown in the display name, e.g. 'local'")
    args = parser.parse_args()

    env = dict(ENVIRONMENTS[args.env])
    if args.url:
        env.update(url=args.url, label=args.label or "custom")
    if args.client_id:
        env["client_id"] = args.client_id
    if args.label:
        env["label"] = args.label
    if not env["url"].startswith("https://") and not env["url"].startswith("http://localhost"):
        print(f"refusing non-https url: {env['url']}", file=sys.stderr)
        return 2

    target = BUILD / "tweem-dev"
    if BUILD.exists():
        shutil.rmtree(BUILD)
    shutil.copytree(PLUGIN, target)

    manifest_path = target / ".claude-plugin" / "plugin.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    release = manifest["version"]
    manifest.update(
        name="tweem-dev",
        displayName=f"Tweem ({env['label']})",
        version=f"{release}-dev.{commit()}",
        description=f"Development build of the Tweem plugin against {env['url']}. "
        + manifest["description"],
    )
    write_json(manifest_path, manifest)

    mcp_path = target / ".mcp.json"
    mcp = json.loads(mcp_path.read_text(encoding="utf-8"))
    (server,) = mcp["mcpServers"].values()
    server = dict(server, url=env["url"])
    server.setdefault("oauth", {})["clientId"] = env["client_id"]
    write_json(mcp_path, {"mcpServers": {f"tweem-{env['label']}": server}})

    market_dir = BUILD / ".claude-plugin"
    market_dir.mkdir(parents=True)
    write_json(market_dir / "marketplace.json", {
        "name": "tweem-dev",
        "owner": {"name": "Tweem (development)"},
        "metadata": {"description": "Local development build of the Tweem plugin"},
        "plugins": [{
            "name": "tweem-dev",
            "source": "./tweem-dev",
            "description": manifest["description"],
        }],
    })

    print(f"Built {manifest['name']} {manifest['version']} -> {target.relative_to(ROOT)}")
    print(f"MCP server tweem-{env['label']}: {env['url']} (client {env['client_id']})")
    print("Run: claude --plugin-dir dev/build/tweem-dev")
    return 0


if __name__ == "__main__":
    sys.exit(main())
