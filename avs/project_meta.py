"""
avs/project_meta.py — Single-File Project & Fork Identity (ArVOS / AetherVault Studio).
100% Python Standard Library.

FORKING UNDER THE MIT LICENSE:
  Edit the constants below ONCE to re-point support emails, GitHub source-repo OTA
  hydration, GitHub Issue links, optional bug-report intake relays, and optional
  Ed25519 OTA signing keys for your own project or fork.

Security invariant:
  These values live in hashed source code (never mutable workspace_config.json) so a
  prompt injection or untrusted script cannot hijack OTA updates or reroute bug reports.
  Self-hosters running Docker/Headless racks may still override via environment variables.
"""
from __future__ import annotations

import os
from typing import Dict

# --- Brand & Product Trio ---
PROJECT_NAME = "AetherVault Studio"
PROJECT_SHORT = "AVS"
OS_NAME = "ArVOS"
OS_FULL_NAME = "ArVOS (AetherVault OS)"
UI_NAME = "Windshield"
UI_FULL_NAME = "Windshield (WMW Visualizer — Where's My Windshield)"
# Active frontend shell served at `/`. Default is `"windshield"` (`ui_studio.html`).
# Set to a folder name inside `custom_ui/` (e.g. `"my_wmw"`) to serve your own WMW!
UI_SHELL = "windshield"
MAINTAINER_HANDLE = "EnZeeeRu"
LICENSE_NAME = "MIT"

# --- Live Source Code Repo & Support Dispatch (edit here when forking!) ---
GITHUB_REPO = "EnZeeeRu/AetherVault-Studio"
SUPPORT_EMAIL = "enzeeeru@proton.me"

# Optional write-only HTTPS intake relay (e.g. deploy/bug_report_worker.js on Cloudflare Workers)
# that forwards explicitly user-submitted, secret-scrubbed bug reports to SUPPORT_EMAIL
# with ZERO credentials embedded in the public repository.
BUG_REPORT_RELAY_URL = ""

# Optional base64-encoded 32-byte raw Ed25519 public key for verifying `manifest.sig`
# during GitHub OTA updates (PEP 458 / TUF style supply-chain verification).
OTA_SIGNING_PUBKEY_B64 = ""


def get_github_repo() -> str:
    env_slug = str(os.environ.get("AVS_GITHUB_REPO") or "").strip().strip("/")
    return env_slug or GITHUB_REPO


def get_support_email() -> str:
    env_mail = str(os.environ.get("AVS_SUPPORT_EMAIL") or "").strip()
    return env_mail or SUPPORT_EMAIL


def get_bug_report_relay_url() -> str:
    env_url = str(os.environ.get("AVS_BUG_RELAY_URL") or "").strip()
    return env_url or BUG_REPORT_RELAY_URL


def get_ota_signing_pubkey_b64() -> str:
    env_pk = str(os.environ.get("AVS_OTA_PUBKEY_B64") or "").strip()
    return env_pk or OTA_SIGNING_PUBKEY_B64


def get_ui_shell() -> str:
    env_shell = str(os.environ.get("AVS_UI_SHELL") or "").strip().lower()
    raw = env_shell or str(UI_SHELL or "windshield").strip().lower()
    clean = "".join(ch for ch in raw if ch.isalnum() or ch in ("_", "-"))
    return clean or "windshield"


def get_github_issues_url() -> str:
    slug = get_github_repo()
    return f"https://github.com/{slug}/issues/new"


def get_public_project_meta() -> Dict[str, str]:
    return {
        "project_name": PROJECT_NAME,
        "project_short": PROJECT_SHORT,
        "os_name": OS_NAME,
        "ui_name": UI_NAME,
        "ui_shell": get_ui_shell(),
        "maintainer": MAINTAINER_HANDLE,
        "license": LICENSE_NAME,
        "github_repo": get_github_repo(),
        "github_issues_url": get_github_issues_url(),
        "support_email": get_support_email(),
        "relay_configured": "true" if bool(get_bug_report_relay_url()) else "false",
    }


def run_self_test() -> str:
    meta = get_public_project_meta()
    assert meta["os_name"] == "ArVOS" and meta["ui_name"] == "Windshield" and meta["ui_shell"] == "windshield"
    assert "/" in meta["github_repo"] and "@" in meta["support_email"]
    assert meta["github_issues_url"].startswith("https://github.com/")
    return "PROJECT_META_SELFTEST_OK"
