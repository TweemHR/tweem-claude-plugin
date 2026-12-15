#!/usr/bin/env python3
"""Build a development copy of the Tweem plugin that talks to a non-production server.

    python3 scripts/make-dev-plugin.py                 # Tweem stage (default)
    python3 scripts/make-dev-plugin.py --env dev       # Tweem dev
    python3 scripts/make-dev-plugin.py --url URL       # any other MCP server

Environments (the sign-in server comes from each MCP server's own metadata):

    env     MCP server                          MCP name in Claude   sign-in
    stage   https://mcp.stage.tweem.com/mcp     tweem-stage          id-dev.tweem.com, realm worktime-dev
    dev     https://mcp.dev.tweem.com/mcp       tweem-dev-env        id-dev.tweem.com, realm worktime-dev

Stage and dev share the same identity server, so both show the worktime-dev
sign-in page. Production is the published plugin (plugins/tweem) and has no preset.

The copy is written to dev/build/ (ignored by git) as a local marketplace:

    dev/build/.claude-plugin/marketplace.json   marketplace "tweem-dev"
    dev/build/tweem-dev/                        plugin "tweem-dev"

It is the plugin in plugins/tweem with these changes, so it can be installed
next to the published plugin without clashing:

- plugin name `tweem-dev` and display name "Tweem (<env>)";
- the MCP server renamed after the environment (see the table) and pointing to it;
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
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "tweem"
BUILD = ROOT / "dev" / "build"
PLUGIN_NAME = "tweem-dev"

# Public client tweem-claude-plugin exists in realm worktime-dev, shared by stage and dev.
ENVIRONMENTS = {
    "stage": {"url": "https://mcp.stage.tweem.com/mcp", "client_id": "tweem-claude-plugin", "label": "stage"},
    "dev": {"url": "https://mcp.dev.tweem.com/mcp", "client_id": "tweem-claude-plugin", "label": "dev"},
}


def label_from_url(url: str) -> str:
    """mcp.stage.tweem.com -> stage, mcp.tweem.com -> prod, localhost -> localhost."""
    host = (urlparse(url).hostname or "").lower()
    if host.endswith(".tweem.com") or host == "tweem.com":
        host = host[: -len("tweem.com")].rstrip(".")
        host = re.sub(r"^mcp\.?", "", host)
        return host.replace(".", "-") or "prod"
    return re.sub(r"[^a-z0-9]+", "-", host).strip("-") or "custom"


def server_name(label: str) -> str:
    name = f"tweem-{label}"
    # Avoid giving the server the plugin's own name ("tweem-dev").
    return f"{name}-env" if name == PLUGIN_NAME else name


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
    parser.add_argument("--label", help="Name for the environment (default: taken from the URL)")
    args = parser.parse_args()

    env = dict(ENVIRONMENTS[args.env])
    if args.url:
        env.update(url=args.url, label=label_from_url(args.url))
    if args.client_id:
        env["client_id"] = args.client_id
    if args.label:
        env["label"] = re.sub(r"[^a-z0-9]+", "-", args.label.lower()).strip("-") or env["label"]
    if not env["url"].startswith("https://") and not env["url"].startswith("http://localhost"):
        print(f"refusing non-https url: {env['url']}", file=sys.stderr)
        return 2
    if env["label"] == "prod":
        print("warning: this build points to production; the published plugin already does that", file=sys.stderr)
    mcp_name = server_name(env["label"])

    target = BUILD / PLUGIN_NAME
    if BUILD.exists():
        shutil.rmtree(BUILD)
    shutil.copytree(PLUGIN, target)

    manifest_path = target / ".claude-plugin" / "plugin.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    release = manifest["version"]
    manifest.update(
        name=PLUGIN_NAME,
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
    write_json(mcp_path, {"mcpServers": {mcp_name: server}})

    market_dir = BUILD / ".claude-plugin"
    market_dir.mkdir(parents=True)
    write_json(market_dir / "marketplace.json", {
        "name": PLUGIN_NAME,
        "owner": {"name": "Tweem (development)"},
        "metadata": {"description": "Local development build of the Tweem plugin"},
        "plugins": [{
            "name": PLUGIN_NAME,
            "source": f"./{PLUGIN_NAME}",
            "description": manifest["description"],
        }],
    })

    print(f"Built {manifest['name']} {manifest['version']} -> {target.relative_to(ROOT)}")
    print(f"MCP server {mcp_name}: {env['url']} (client {env['client_id']})")
    print(f"Run: claude --plugin-dir {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
