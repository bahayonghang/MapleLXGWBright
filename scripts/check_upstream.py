#!/usr/bin/env python3
"""Check upstream font repositories for new releases.

Compares the latest release tags from upstream repos against our latest
release tag, and outputs whether a new build is needed.

Output format (GitHub Actions compatible):
    NEED_BUILD=true|false
    MAPLE_VERSION=v7.9
    LXGW_VERSION=26.10.22
    MAPLE_DOWNLOAD_URL=https://...
    LXGW_DOWNLOAD_URL=https://...
    RELEASE_TAG=v7.9-26.10.22
"""

import json
import os
import sys
import urllib.request
import urllib.error


# Upstream repositories
MAPLE_REPO = "subframe7536/maple-font"
# LXGW Bright GB (with Medium weights), not LxgwBright-Code: the Code archive ships
# LXGWBrightCodeGB-* files without Medium, so the build would find nothing to copy.
LXGW_REPO = "lxgw/LxgwBright"

# Expected asset name patterns
MAPLE_ASSET_NAME = "MapleMono-NF.zip"
LXGW_ASSET_NAME = "LXGWBrightGB.7z"


def github_api_get(url: str) -> dict:
    """Make an authenticated GitHub API request.

    Uses GH_TOKEN or GITHUB_TOKEN environment variable if available.
    """
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print(f"Error: GitHub API request failed: {e.code} {e.reason}", file=sys.stderr)
        print(f"  URL: {url}", file=sys.stderr)
        if e.code == 403:
            print("  Hint: You may be rate-limited. Set GH_TOKEN to increase limits.", file=sys.stderr)
        sys.exit(1)


def get_latest_release(repo: str) -> dict:
    """Get the latest release info from a GitHub repository."""
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    return github_api_get(url)


def find_asset_url(release: dict, asset_name: str) -> str | None:
    """Find a download URL for a specific asset in a release."""
    for asset in release.get("assets", []):
        if asset["name"] == asset_name:
            return asset["browser_download_url"]
    return None


def get_our_latest_tag() -> str | None:
    """Get our repository's latest release tag.

    Returns None if no releases exist yet.
    """
    # Try to get our own repo info from environment or git
    repo = os.environ.get("GITHUB_REPOSITORY")

    if repo:
        url = f"https://api.github.com/repos/{repo}/releases/latest"
        try:
            release = github_api_get(url)
            return release.get("tag_name")
        except SystemExit:
            # No releases yet, that's fine
            return None
    else:
        # Local development: try git tags
        import subprocess

        try:
            result = subprocess.run(
                ["git", "tag", "--sort=-version:refname"],
                capture_output=True,
                text=True,
                check=True,
            )
            tags = result.stdout.strip().split("\n")
            # Find first tag matching our version pattern (v*-*)
            for tag in tags:
                if tag and "-" in tag and tag.startswith("v"):
                    return tag
            return None
        except (subprocess.CalledProcessError, FileNotFoundError):
            return None


def parse_our_tag(tag: str) -> tuple[str, str] | None:
    """Parse our combined version tag into (maple_version, lxgw_version).

    Tag format: v{maple}-{lxgw}, e.g. v7.9-2.822
    """
    if not tag or not tag.startswith("v"):
        return None

    tag_body = tag[1:]  # Remove leading 'v'
    parts = tag_body.split("-", 1)
    if len(parts) != 2:
        return None

    return parts[0], parts[1]


def normalize_version(tag: str) -> str:
    """Normalize a version tag by removing the leading 'v' prefix."""
    return tag.lstrip("v")


def main():
    force_build = os.environ.get("FORCE_BUILD", "false").lower() == "true"

    print("Checking upstream releases...", file=sys.stderr)

    # Get latest upstream releases
    maple_release = get_latest_release(MAPLE_REPO)
    lxgw_release = get_latest_release(LXGW_REPO)

    maple_tag = maple_release["tag_name"]
    lxgw_tag = lxgw_release["tag_name"]

    maple_version = normalize_version(maple_tag)
    lxgw_version = normalize_version(lxgw_tag)

    print(f"  Maple Mono NF latest: {maple_tag}", file=sys.stderr)
    print(f"  LXGW Bright GB latest: {lxgw_tag}", file=sys.stderr)

    # Find download URLs
    maple_url = find_asset_url(maple_release, MAPLE_ASSET_NAME)
    lxgw_url = find_asset_url(lxgw_release, LXGW_ASSET_NAME)

    if not maple_url:
        print(f"Error: Asset '{MAPLE_ASSET_NAME}' not found in {MAPLE_REPO} release {maple_tag}", file=sys.stderr)
        sys.exit(1)

    if not lxgw_url:
        print(f"Error: Asset '{LXGW_ASSET_NAME}' not found in {LXGW_REPO} release {lxgw_tag}", file=sys.stderr)
        sys.exit(1)

    # Build our release tag
    release_tag = f"v{maple_version}-{lxgw_version}"

    # Compare with our latest release
    need_build = True
    if not force_build:
        our_tag = get_our_latest_tag()
        if our_tag:
            print(f"  Our latest release: {our_tag}", file=sys.stderr)
            parsed = parse_our_tag(our_tag)
            if parsed:
                our_maple, our_lxgw = parsed
                if our_maple == maple_version and our_lxgw == lxgw_version:
                    need_build = False
                    print("  No upstream changes detected.", file=sys.stderr)
                else:
                    print(f"  Upstream changed: {our_maple}/{our_lxgw} -> {maple_version}/{lxgw_version}", file=sys.stderr)
        else:
            print("  No existing releases found, will build.", file=sys.stderr)
    else:
        print("  Force build requested.", file=sys.stderr)

    # Output for GitHub Actions
    print(f"NEED_BUILD={'true' if need_build else 'false'}")
    print(f"MAPLE_VERSION={maple_tag}")
    print(f"LXGW_VERSION={lxgw_tag}")
    print(f"MAPLE_DOWNLOAD_URL={maple_url}")
    print(f"LXGW_DOWNLOAD_URL={lxgw_url}")
    print(f"RELEASE_TAG={release_tag}")


if __name__ == "__main__":
    main()
