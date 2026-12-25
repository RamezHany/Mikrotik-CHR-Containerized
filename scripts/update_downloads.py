"""Update the MikroTik CHR total-download count in marked README sections.

Total = Docker Hub pulls (public API) + GHCR total downloads (public package
page; GitHub exposes no public API for package download counts).
Stdlib only. Fails loudly and writes nothing if either source cannot be
fetched/parsed, or if the new total is lower than the one already published
(a drop means a source changed shape, not that downloads went backwards).
"""
import json
import re
import sys
import urllib.request

DOCKER_API = "https://hub.docker.com/v2/repositories/ramezhany1/mikrotik-chr-containerized/"
GHCR_PAGE = "https://github.com/RamezHany/Mikrotik-CHR-Containerized/pkgs/container/mikrotik-chr-containerized"
MARKER = re.compile(
    r"(<!-- mikrotik-downloads:start -->).*?(<!-- mikrotik-downloads:end -->)",
    re.DOTALL,
)
TOTAL_RE = re.compile(r"\*\*([\d,]+) total downloads\*\*")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", "ignore")


def docker_pulls():
    value = int(json.loads(fetch(DOCKER_API))["pull_count"])
    if value <= 0:
        raise ValueError(f"implausible Docker Hub pull_count: {value}")
    return value


def ghcr_downloads():
    html = fetch(GHCR_PAGE)
    m = re.search(r"Total downloads</span>\s*<h3 title=\"([\d,]+)\"", html)
    if not m:
        raise RuntimeError("could not parse GHCR total downloads from package page")
    value = int(m.group(1).replace(",", ""))
    if value <= 0:
        raise ValueError(f"implausible GHCR download count: {value}")
    return value


def render(docker, ghcr):
    total = docker + ghcr
    return (
        f"**{total:,} total downloads** "
        f"({docker:,} [Docker Hub](https://hub.docker.com/r/ramezhany1/mikrotik-chr-containerized) pulls + "
        f"{ghcr:,} [GHCR](https://github.com/RamezHany/Mikrotik-CHR-Containerized/pkgs/container/mikrotik-chr-containerized) downloads)"
    )


def main(paths):
    docker, ghcr = docker_pulls(), ghcr_downloads()
    total = docker + ghcr
    updates = {}
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if not MARKER.search(text):
            raise RuntimeError(f"mikrotik-downloads markers not found in {path}")
        existing = TOTAL_RE.search(text)
        if existing and int(existing.group(1).replace(",", "")) > total:
            raise RuntimeError(
                f"new total {total} is below published {existing.group(1)} in {path}; refusing to write"
            )
        updates[path] = MARKER.sub(rf"\g<1>{render(docker, ghcr)}\g<2>", text)
    for path, text in updates.items():
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    print(f"mikrotik downloads: docker={docker} ghcr={ghcr} total={total}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["README.md"])
