#!/usr/bin/env python3
"""Refresh this Feather source from the latest stable GitHub releases.

The script uses only the Python standard library. It downloads each selected
IPA to a temporary directory, verifies its size and SHA-256 digest, reads the
real bundle metadata (Info.plist and Mach-O entitlements), and only then writes
repo.json, SHA256SUMS and the generated sections of README.md.

Repositories that no longer exist on GitHub (HTTP 404) are skipped: their
existing entries are kept as-is while the remaining repositories are still
updated. Exit status is non-zero on any other fetch or validation failure.
Files are written only after every available repository has been processed
successfully.
"""

from __future__ import annotations

import copy
import hashlib
import html
import http.client
import json
import os
import plistlib
import re
import struct
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
API_ROOT = "https://api.github.com"
USER_AGENT = "feather-source-updater/1.0"
MAX_ATTEMPTS = 5
MAX_RELEASE_NOTES = 6000
SHANGHAI = timezone(timedelta(hours=8))

# Repositories may belong to different GitHub owners. Keep the insertion order
# here: it is also the order in which apps are presented in the source.
REPO_OWNERS = {
    "Awe": "huami1314",
    "Facet": "huami1314",
    "orca-ios": "huami1314",
    "GestaltX": "huami1314",
    "WCLab": "huami1314",
    "lara-f2": "Ping-2o",
    "HGhubX": "zxsos",
    "FluxDown": "zerx-lab",
    "jinsb": "34306",
}
REPOS = list(REPO_OWNERS)

# Curated compatibility statements shown in the README table. Review these
# when upstream changes its supported OS range or signing requirements.
PLATFORM_NOTES = {
    "Awe": "iOS 26+",
    "Facet": "iOS/iPadOS 27.0–27.2.1",
    "orca-ios": "iOS 26+",
    "GestaltX": "iOS/iPadOS 26.0+，上游声明适配至 27.4 beta",
    "WCLab": "iOS 16.0+",
    "lara-f2": "iOS 27.0–27.2.1（需匹配机型与构建）",
    "HGhubX": "iOS 15.0+",
    "FluxDown": "iOS 26.1+",
    "jinsb": "iOS 27.0–27.2.1（及 27.0 beta 3–27.2 beta）",
}

RETRYABLE_HTTP = {408, 425, 429, 500, 502, 503, 504}


class UpdateError(RuntimeError):
    """A release could not be fetched or failed validation."""


class NotFoundError(UpdateError):
    """A GitHub API resource (repository or release) does not exist."""


def log(message: str) -> None:
    print(message, flush=True)


def _http_headers(url: str, accept: str | None = None) -> dict[str, str]:
    headers = {"User-Agent": USER_AGENT}
    if accept:
        headers["Accept"] = accept
    if url.startswith(API_ROOT):
        headers["Accept"] = accept or "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if token:
            headers["Authorization"] = f"Bearer {token}"
    return headers


def _retry_delay(error: urllib.error.HTTPError, attempt: int) -> float | None:
    """Return how long to wait, or None when the HTTP error is not retryable."""
    code = error.code
    headers = error.headers or {}
    retry_after = headers.get("Retry-After")
    remaining = headers.get("X-RateLimit-Remaining")
    reset = headers.get("X-RateLimit-Reset")
    retryable = code in RETRYABLE_HTTP or (
        code == 403 and (retry_after is not None or remaining == "0")
    )
    if not retryable:
        return None
    if retry_after is not None:
        try:
            return max(0.0, min(float(retry_after), 120.0))
        except ValueError:
            pass
    if code == 403 and remaining == "0" and reset is not None:
        try:
            return max(0.0, min(float(reset) - time.time() + 1.0, 120.0))
        except ValueError:
            pass
    return min(2.0 ** attempt, 30.0)


def _http_error_message(error: urllib.error.HTTPError) -> str:
    try:
        raw = error.read(4096).decode("utf-8", "replace")
        message = json.loads(raw).get("message", raw)
    except Exception:
        message = str(error.reason)
    return f"HTTP {error.code}: {message}"


def api_get_json(url: str) -> dict[str, Any]:
    last_error = ""
    for attempt in range(MAX_ATTEMPTS):
        try:
            request = urllib.request.Request(url, headers=_http_headers(url))
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            last_error = _http_error_message(error)
            delay = _retry_delay(error, attempt)
            if delay is None or attempt == MAX_ATTEMPTS - 1:
                if error.code == 404:
                    raise NotFoundError(f"GET {url} failed: {last_error}") from error
                raise UpdateError(f"GET {url} failed: {last_error}") from error
            log(f"  ! {last_error}; retrying in {delay:.1f}s ({attempt + 1}/{MAX_ATTEMPTS})")
            time.sleep(delay)
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException, OSError) as error:
            last_error = f"{type(error).__name__}: {error}"
            if attempt == MAX_ATTEMPTS - 1:
                raise UpdateError(f"GET {url} failed: {last_error}") from error
            delay = min(2.0 ** attempt, 30.0)
            log(f"  ! {last_error}; retrying in {delay:.1f}s ({attempt + 1}/{MAX_ATTEMPTS})")
            time.sleep(delay)
    raise UpdateError(f"GET {url} failed after retries: {last_error}")


def download_file(url: str, destination: Path) -> tuple[int, str]:
    """Stream a release asset to disk and return (byte count, SHA-256 hex)."""
    last_error = ""
    for attempt in range(MAX_ATTEMPTS):
        digest = hashlib.sha256()
        written = 0
        try:
            request = urllib.request.Request(
                url, headers=_http_headers(url, accept="application/octet-stream")
            )
            with urllib.request.urlopen(request, timeout=60) as response:
                declared = response.headers.get("Content-Length")
                expected_length = int(declared) if declared and declared.isdigit() else None
                with destination.open("wb") as output:
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        output.write(chunk)
                        digest.update(chunk)
                        written += len(chunk)
            if expected_length is not None and written != expected_length:
                raise http.client.IncompleteRead(b"", expected_length - written)
            return written, digest.hexdigest()
        except urllib.error.HTTPError as error:
            last_error = _http_error_message(error)
            try:
                destination.unlink(missing_ok=True)
            except OSError:
                pass
            delay = _retry_delay(error, attempt)
            if delay is None or attempt == MAX_ATTEMPTS - 1:
                raise UpdateError(f"Download failed for {url}: {last_error}") from error
            log(f"  ! {last_error}; retrying download in {delay:.1f}s")
            time.sleep(delay)
        except (
            urllib.error.URLError,
            TimeoutError,
            ConnectionError,
            http.client.HTTPException,
            OSError,
        ) as error:
            last_error = f"{type(error).__name__}: {error}"
            try:
                destination.unlink(missing_ok=True)
            except OSError:
                pass
            if attempt == MAX_ATTEMPTS - 1:
                raise UpdateError(f"Download failed for {url}: {last_error}") from error
            delay = min(2.0 ** attempt, 30.0)
            log(f"  ! {last_error}; retrying download in {delay:.1f}s")
            time.sleep(delay)
    raise UpdateError(f"Download failed for {url} after retries: {last_error}")


def thin_macho_entitlements(data: bytes) -> list[str]:
    """Return entitlement keys from a thin little-endian 64-bit Mach-O."""
    if len(data) < 32 or struct.unpack_from("<I", data, 0)[0] != 0xFEEDFACF:
        return []
    ncmds = struct.unpack_from("<I", data, 16)[0]
    offset = 32
    code_signature = None
    for _ in range(ncmds):
        if offset + 8 > len(data):
            return []
        cmd, cmdsize = struct.unpack_from("<II", data, offset)
        if cmdsize < 8:
            return []
        if cmd == 0x1D:  # LC_CODE_SIGNATURE
            if offset + 16 > len(data):
                return []
            _, _, dataoff, datasize = struct.unpack_from("<IIII", data, offset)
            code_signature = (dataoff, datasize)
            break
        offset += cmdsize
    if not code_signature:
        return []
    base, size = code_signature
    if base + size > len(data) or base + 12 > len(data):
        return []
    magic, _, count = struct.unpack_from(">III", data, base)
    if magic != 0xFADE0CC0 or base + 12 + count * 8 > len(data):
        return []
    for index in range(count):
        # CSSLOT_ENTITLEMENTS = 5 in the code-signing SuperBlob.
        slot_type, blob_offset = struct.unpack_from(">II", data, base + 12 + index * 8)
        if slot_type != 5:
            continue
        if base + blob_offset + 8 > len(data):
            return []
        blob_magic, blob_length = struct.unpack_from(">II", data, base + blob_offset)
        end = base + blob_offset + blob_length
        if blob_magic != 0xFADE7171 or blob_length < 8 or end > len(data):
            return []
        try:
            entitlements = plistlib.loads(data[base + blob_offset + 8 : end])
        except Exception:
            return []
        return sorted(str(key) for key in entitlements.keys())
    return []


def macho_entitlements(data: bytes) -> list[str]:
    """Return entitlement keys from a thin or fat Mach-O executable."""
    if len(data) >= 8:
        magic = struct.unpack_from(">I", data, 0)[0]
        if magic in (0xCAFEBABE, 0xCAFEBABF):
            # Universal ("fat") binaries use a big-endian header followed by
            # one architecture record per slice. Inspect every slice so that
            # arm64e / arm64e.x1 releases are not mistaken for unsigned ones.
            entry_format = ">iiQQII" if magic == 0xCAFEBABF else ">iiIII"
            entry_size = struct.calcsize(entry_format)
            count = struct.unpack_from(">I", data, 4)[0]
            if count == 0 or 8 + count * entry_size > len(data):
                return []
            keys: set[str] = set()
            for index in range(count):
                entry = struct.unpack_from(entry_format, data, 8 + index * entry_size)
                if magic == 0xCAFEBABF:
                    _, _, offset, size, _, _ = entry
                else:
                    _, _, offset, size, _ = entry
                if size == 0 or offset + size > len(data):
                    return []
                keys.update(thin_macho_entitlements(data[offset : offset + size]))
            return sorted(keys)
    return thin_macho_entitlements(data)


def inspect_ipa(path: Path) -> dict[str, Any]:
    """Read bundle identity, version, privacy strings and entitlements from an IPA."""
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            plists = [
                name
                for name in names
                if name.startswith("Payload/")
                and name.count("/") == 2
                and name.endswith(".app/Info.plist")
            ]
            if len(plists) != 1:
                raise UpdateError(f"Expected one main app Info.plist, found {len(plists)}")
            main_plist_path = plists[0]
            app_dir = main_plist_path.rsplit("/", 1)[0]
            info = plistlib.loads(archive.read(main_plist_path))
            required = [
                "CFBundleIdentifier",
                "CFBundleShortVersionString",
                "CFBundleVersion",
                "CFBundleExecutable",
            ]
            missing = [key for key in required if not isinstance(info.get(key), str) or not info[key]]
            if missing:
                raise UpdateError(f"IPA Info.plist is missing {missing}")

            main_executable = f"{app_dir}/{info['CFBundleExecutable']}"
            if main_executable not in names:
                raise UpdateError(f"Main executable not found in IPA: {main_executable}")
            entitlements = macho_entitlements(archive.read(main_executable))

            extensions = []
            for plist_path in sorted(names):
                if not (
                    plist_path.startswith(f"{app_dir}/PlugIns/")
                    and plist_path.endswith(".appex/Info.plist")
                ):
                    continue
                ext_info = plistlib.loads(archive.read(plist_path))
                ext_dir = plist_path.rsplit("/", 1)[0]
                ext_executable = f"{ext_dir}/{ext_info.get('CFBundleExecutable', '')}"
                ext_entitlements = (
                    macho_entitlements(archive.read(ext_executable))
                    if ext_executable in names
                    else []
                )
                extensions.append(
                    {
                        "bundleIdentifier": ext_info.get("CFBundleIdentifier", ""),
                        "executable": ext_info.get("CFBundleExecutable", ""),
                        "entitlements": ext_entitlements,
                    }
                )
    except (
        zipfile.BadZipFile,
        zipfile.LargeZipFile,
        plistlib.InvalidFileException,
        RuntimeError,
        EOFError,
        ValueError,
        KeyError,
    ) as error:
        raise UpdateError(f"Could not parse IPA {path.name}: {error}") from error
    except OSError as error:
        raise UpdateError(f"Could not read IPA {path.name}: {error}") from error

    privacy = {
        key: value
        for key, value in sorted(info.items())
        if key.startswith("NS")
        and key.endswith("UsageDescription")
        and isinstance(value, str)
        and value.strip()
    }
    return {
        "bundleIdentifier": info["CFBundleIdentifier"],
        "name": info.get("CFBundleDisplayName") or info.get("CFBundleName") or info["CFBundleExecutable"],
        "version": info["CFBundleShortVersionString"],
        "buildVersion": info["CFBundleVersion"],
        "minimumOSVersion": str(info.get("MinimumOSVersion", "")),
        "privacy": privacy,
        "entitlements": entitlements,
        "extensions": extensions,
    }


def markdown_to_text(markdown: str) -> str:
    """Make an upstream Markdown release body readable in Feather's plain text UI."""
    text = markdown.replace("\r\n", "\n").replace("\r", "\n").strip()
    # Fenced code blocks: retain their contents but drop the fence markers.
    text = re.sub(r"^[ \t]*```[^\n]*\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"^[ \t]*```[ \t]*$", "", text, flags=re.MULTILINE)
    # Images, links, headings, bullets, blockquotes and horizontal rules.
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"^[ \t]{0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$", r"\1", text, flags=re.MULTILINE)
    text = re.sub(r"^[ \t]*>[ \t]?", "", text, flags=re.MULTILINE)
    text = re.sub(r"^[ \t]*[-*+][ \t]+", "• ", text, flags=re.MULTILINE)
    text = re.sub(r"^[ \t]*([-*_][ \t]*){3,}$", "", text, flags=re.MULTILINE)
    # Inline emphasis/code and raw HTML.
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"__(.+?)__", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = "\n".join(line.rstrip() for line in text.splitlines())
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text


def automatic_release_notes(release: dict[str, Any]) -> str:
    body = markdown_to_text(str(release.get("body") or ""))
    if not body:
        title = markdown_to_text(str(release.get("name") or release["tag_name"]))
        body = title or "上游未提供更新说明。"
    if len(body) > MAX_RELEASE_NOTES:
        body = body[:MAX_RELEASE_NOTES].rstrip() + "\n…（更新说明已截断）"
    return body


def select_ipa_asset(release: dict[str, Any], repo: str, owner: str) -> dict[str, Any]:
    assets = release.get("assets") or []
    candidates = [
        asset
        for asset in assets
        if str(asset.get("name", "")).lower().endswith(".ipa")
        and not str(asset.get("name", "")).lower().endswith(".tipa")
        and asset.get("state", "uploaded") == "uploaded"
    ]
    if len(candidates) != 1:
        names = ", ".join(str(asset.get("name")) for asset in assets) or "(none)"
        raise UpdateError(
            f"{repo}: expected exactly one released .ipa asset, found {len(candidates)}; assets: {names}"
        )
    asset = candidates[0]
    if not isinstance(asset.get("size"), int) or asset["size"] <= 0:
        raise UpdateError(f"{repo}: release asset has invalid size")
    if not str(asset.get("browser_download_url", "")).startswith(
        f"https://github.com/{owner}/{repo}/releases/download/"
    ):
        raise UpdateError(f"{repo}: unexpected download URL")
    return asset


def repository_exists(owner: str, repo: str) -> bool:
    """Return False only when GitHub confirms that the repository is absent."""
    try:
        api_get_json(f"{API_ROOT}/repos/{owner}/{repo}")
    except NotFoundError:
        return False
    return True


def fetch_release(repo: str, work_dir: Path) -> dict[str, Any] | None:
    """Fetch one repository's release, or return None when the repository is gone."""
    owner = REPO_OWNERS[repo]
    log(f"[{repo}] checking {owner}/{repo}/releases/latest")
    try:
        release = api_get_json(f"{API_ROOT}/repos/{owner}/{repo}/releases/latest")
    except NotFoundError as error:
        # A 404 from releases/latest can also mean the repository exists but has
        # no published release. Only skip repositories that are really missing.
        if repository_exists(owner, repo):
            raise UpdateError(
                f"{repo}: {owner}/{repo} exists but has no published stable release"
            ) from error
        log(f"[{repo}] SKIP: repository {owner}/{repo} does not exist")
        return None
    if release.get("draft") or release.get("prerelease"):
        raise UpdateError(f"{repo}: latest endpoint returned a draft or prerelease")
    if not release.get("tag_name") or not release.get("published_at"):
        raise UpdateError(f"{repo}: release is missing tag_name or published_at")
    asset = select_ipa_asset(release, repo, owner)
    destination = work_dir / asset["name"]
    log(f"[{repo}] downloading {asset['name']} ({asset['size']:,} bytes)")
    actual_size, actual_digest = download_file(asset["browser_download_url"], destination)
    if actual_size != asset["size"]:
        raise UpdateError(
            f"{repo}: downloaded size {actual_size} does not match GitHub asset size {asset['size']}"
        )
    expected_digest = asset.get("digest")
    if expected_digest:
        if not str(expected_digest).lower().startswith("sha256:"):
            raise UpdateError(f"{repo}: unsupported GitHub asset digest {expected_digest!r}")
        expected_digest = str(expected_digest).split(":", 1)[1].lower()
        if actual_digest != expected_digest:
            raise UpdateError(
                f"{repo}: SHA-256 mismatch (downloaded {actual_digest}, GitHub API {expected_digest})"
            )
    info = inspect_ipa(destination)
    log(
        f"[{repo}] OK {info['name']} {info['version']} ({info['buildVersion']}), "
        f"SHA-256 {actual_digest}"
    )
    return {
        "repo": repo,
        "release": release,
        "asset": asset,
        "info": info,
        "sha256": actual_digest,
        "size": actual_size,
    }


def existing_app(doc: dict[str, Any], repo: str) -> dict[str, Any] | None:
    """Return the app entry whose download URL belongs to this repository."""
    owner = REPO_OWNERS[repo]
    for app in doc["apps"]:
        if f"/{owner}/{repo}/releases/" in str(app.get("downloadURL", "")):
            return app
    return None


def find_existing_app(
    doc: dict[str, Any], repo: str, fallback_index: int
) -> dict[str, Any]:
    app = existing_app(doc, repo)
    if app is not None:
        return app
    if fallback_index < len(doc["apps"]):
        return doc["apps"][fallback_index]
    raise UpdateError(f"Cannot map {repo} to an existing app entry in repo.json")


def previous_checksum_line(old_sums_text: str, app: dict[str, Any] | None) -> str | None:
    """Return the existing SHA256SUMS line for an app, matched by asset filename."""
    if app is None:
        return None
    versions = app.get("versions") or [{}]
    url = str(app.get("downloadURL") or versions[0].get("downloadURL") or "")
    asset_name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
    if not asset_name:
        return None
    for line in old_sums_text.splitlines():
        parts = line.split("  ", 1)
        if len(parts) == 2 and parts[1].strip() == asset_name:
            return line
    return None


def apply_result(app: dict[str, Any], result: dict[str, Any]) -> None:
    release = result["release"]
    asset = result["asset"]
    info = result["info"]
    old_version = app.get("versions", [{}])[0].get("version") if app.get("versions") else None
    version_changed = old_version != info["version"]

    if version_changed:
        notes = automatic_release_notes(release)
    else:
        # Preserve hand-curated Chinese notes while the upstream version is unchanged.
        notes = (app.get("versions") or [{}])[0].get("localizedDescription") or automatic_release_notes(release)

    permissions: dict[str, Any] = {}
    if info["entitlements"]:
        permissions["entitlements"] = info["entitlements"]
    if info["privacy"]:
        permissions["privacy"] = info["privacy"]

    published = release["published_at"]
    app["bundleIdentifier"] = info["bundleIdentifier"]
    app["appPermissions"] = permissions
    app["versions"] = [
        {
            "version": info["version"],
            "buildVersion": info["buildVersion"],
            "date": published,
            "localizedDescription": notes,
            "size": result["size"],
            "downloadURL": asset["browser_download_url"],
        }
    ]
    # Feather reads versions.first; top-level fields are kept as a compatible mirror.
    app["version"] = info["version"]
    app["versionDate"] = published
    app["size"] = result["size"]
    app["downloadURL"] = asset["browser_download_url"]


def utc_display(timestamp: str) -> str:
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone(timezone.utc)
        return parsed.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError as error:
        raise UpdateError(f"Invalid release timestamp: {timestamp}") from error


def replace_readme_region(text: str, name: str, content: str) -> str:
    pattern = re.compile(
        rf"(<!-- {re.escape(name)}:START -->\n).*?(\n<!-- {re.escape(name)}:END -->)",
        re.DOTALL,
    )
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise UpdateError(f"README.md must contain exactly one {name} generated region")
    return pattern.sub(lambda match: match.group(1) + content.strip("\n") + match.group(2), text, count=1)


def readme_region_text(text: str, name: str) -> str:
    pattern = re.compile(
        rf"<!-- {re.escape(name)}:START -->\n(.*?)\n<!-- {re.escape(name)}:END -->",
        re.DOTALL,
    )
    match = pattern.search(text)
    return match.group(1) if match else ""


def render_readme(
    current: str,
    doc: dict[str, Any],
    results: list[dict[str, Any]],
    sum_lines: list[str],
    sync_date: str,
) -> str:
    meta = (
        f"核对日期：{sync_date}（Asia/Shanghai）。每个应用只列出最新正式版的 IPA；"
        "`.tipa` 为 TrollStore 伪签包，不适用于 Feather 重签，因此未收录。"
    )
    rows = [
        "| 应用 | Bundle ID | 版本（Build） | IPA 大小 | Release 发布时间（UTC） | 上游说明的系统要求 |",
        "| --- | --- | --- | ---: | --- | --- |",
    ]
    by_id = {app["bundleIdentifier"]: app for app in doc["apps"]}
    by_repo = {result["repo"]: result for result in results}
    old_rows = readme_region_text(current, "APPS_TABLE").splitlines()
    for repo in REPOS:
        result = by_repo.get(repo)
        if result is None:
            # Skipped repository: keep the previously generated row untouched.
            marker = f"github.com/{REPO_OWNERS[repo]}/{repo}/releases/"
            old_row = next((row for row in old_rows if marker in row), None)
            if old_row is not None:
                rows.append(old_row)
            continue
        info = result["info"]
        release = result["release"]
        app = by_id[info["bundleIdentifier"]]
        rows.append(
            "| [{name}]({url}) | `{bundle}` | {version}（{build}） | {size:,} 字节 | {published} | {platform} |".format(
                name=app["name"],
                url=release["html_url"],
                bundle=info["bundleIdentifier"],
                version=info["version"],
                build=info["buildVersion"],
                size=result["size"],
                published=utc_display(release["published_at"]),
                platform=PLATFORM_NOTES[repo],
            )
        )
    rendered = replace_readme_region(current, "UPDATE_META", meta)
    rendered = replace_readme_region(rendered, "APPS_TABLE", "\n".join(rows))
    rendered = replace_readme_region(
        rendered, "SHA256SUMS", "```text\n" + "\n".join(sum_lines) + "\n```"
    )
    return rendered


def write_text_if_changed(path: Path, text: str) -> bool:
    # Decode bytes directly (rather than read_text) so CRLF-only differences are
    # detected and normalized to LF as well.
    old = path.read_bytes().decode("utf-8") if path.exists() else None
    if old == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


def emit_github_output(changed: bool, skipped: list[str] | None = None) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8", newline="\n") as output:
            output.write(f"changed={'true' if changed else 'false'}\n")
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8", newline="\n") as summary:
            summary.write("### Feather source update\n\n")
            if changed:
                summary.write("Changes detected and committed by the workflow.\n")
            else:
                processed = len(REPOS) - len(skipped or [])
                summary.write(
                    f"All {processed} available apps were already current; no files changed.\n"
                )
            if skipped:
                missing = ", ".join(f"{REPO_OWNERS[repo]}/{repo}" for repo in skipped)
                summary.write(f"\nSkipped missing repositories: {missing}.\n")


def main() -> int:
    repo_path = ROOT / "repo.json"
    sums_path = ROOT / "SHA256SUMS"
    readme_path = ROOT / "README.md"
    skipped: list[str] = []
    try:
        old_repo_text = repo_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        old_sums_text = sums_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        old_readme_text = readme_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        doc = json.loads(old_repo_text)
        if not isinstance(doc.get("apps"), list):
            raise UpdateError("repo.json has no apps array")

        results: list[dict[str, Any]] = []
        # Keep downloads in the OS temp directory; no IPA is stored in the repository.
        with tempfile.TemporaryDirectory(prefix="feather-source-") as temp:
            work_dir = Path(temp)
            for repo in REPOS:
                result = fetch_release(repo, work_dir)
                if result is None:
                    skipped.append(repo)
                else:
                    results.append(result)

        if not results:
            log("No repositories are available; leaving the source unchanged.")
            emit_github_output(False, skipped)
            return 0

        new_doc = copy.deepcopy(doc)
        changed_apps = []
        for result in results:
            app = find_existing_app(
                new_doc, result["repo"], REPOS.index(result["repo"])
            )
            old_snapshot = copy.deepcopy(app)
            apply_result(app, result)
            if app != old_snapshot:
                changed_apps.append(f"{app['name']} {app['version']}")
        new_doc["featuredApps"] = [app["bundleIdentifier"] for app in new_doc["apps"]]
        new_repo_text = json.dumps(new_doc, ensure_ascii=False, indent=2) + "\n"
        # Skipped repositories keep their previous checksum lines in place.
        by_repo = {result["repo"]: result for result in results}
        sum_lines: list[str] = []
        for repo in REPOS:
            result = by_repo.get(repo)
            if result is not None:
                sum_lines.append(f"{result['sha256']}  {result['asset']['name']}")
                continue
            preserved = previous_checksum_line(old_sums_text, existing_app(new_doc, repo))
            if preserved is not None:
                sum_lines.append(preserved)
        new_sums_text = "\n".join(sum_lines) + "\n"

        data_changed = new_repo_text != old_repo_text or new_sums_text != old_sums_text
        existing_date = re.search(r"核对日期：(\d{4}-\d{2}-\d{2})（Asia/Shanghai）", old_readme_text)
        sync_date = (
            datetime.now(SHANGHAI).strftime("%Y-%m-%d")
            if data_changed or not existing_date
            else existing_date.group(1)
        )
        new_readme_text = render_readme(
            old_readme_text, new_doc, results, sum_lines, sync_date
        )

        changed_files = []
        if write_text_if_changed(repo_path, new_repo_text):
            changed_files.append("repo.json")
        if write_text_if_changed(sums_path, new_sums_text):
            changed_files.append("SHA256SUMS")
        if write_text_if_changed(readme_path, new_readme_text):
            changed_files.append("README.md")

        if changed_files:
            if changed_apps:
                log("Updated: " + ", ".join(changed_apps))
            log("Changed files: " + ", ".join(changed_files))
        else:
            log("No upstream changes. Software source is already up to date.")
        emit_github_output(bool(changed_files), skipped)
        return 0
    except UpdateError as error:
        log(f"ERROR: {error}")
        # Never leave a previous run's success output in a reusable shell/GITHUB_OUTPUT.
        emit_github_output(False, skipped)
        return 1


if __name__ == "__main__":
    sys.exit(main())
