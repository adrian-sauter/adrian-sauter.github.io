"""Screenshot every page of two built sites and report how much they differ.

Serves both `_site` folders locally, takes a full-page screenshot of each page
(desktop + mobile, light + dark mode) and writes, per page:
  - the share of pixels that differ,
  - a side-by-side image (baseline | candidate | changed pixels in red) when they differ.

Example (as run in .github/workflows/visual-compare.yml):
    python test/visual/compare.py baseline/_site candidate/_site visual-diff
"""

import functools
import http.server
import sys
import threading
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

VIEWPORTS = {
    "desktop": {"viewport": {"width": 1366, "height": 900}},
    "mobile": {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 1, "is_mobile": True, "has_touch": True},
}
THEMES = ["light", "dark"]
# Third-party badges load live data, so they would show up as noise in the diff.
BLOCKED_HOSTS = ["altmetric.com", "dimensions.ai", "google-analytics.com", "googletagmanager.com"]
FREEZE_CSS = "*, *::before, *::after { transition: none !important; animation: none !important; caret-color: transparent !important; }"


def serve(directory, port):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


def routes(site):
    found = set()
    for page in site.rglob("*.html"):
        rel = page.relative_to(site)
        if rel.parts[0] == "assets":
            continue
        found.add("/" + (str(rel.parent) + "/" if rel.name == "index.html" else str(rel)).replace("./", ""))
    return found


def shoot(browser, url, viewport, theme, path):
    context = browser.new_context(**VIEWPORTS[viewport], color_scheme=theme)
    context.add_init_script(f"localStorage.setItem('theme', '{theme}');")
    context.route(
        "**/*",
        lambda route: route.abort() if any(h in route.request.url for h in BLOCKED_HOSTS) else route.continue_(),
    )
    page = context.new_page()
    page.goto(url, wait_until="networkidle", timeout=60000)
    page.add_style_tag(content=FREEZE_CSS)
    page.wait_for_timeout(500)
    page.screenshot(path=path, full_page=True)
    context.close()


def diff(base_path, cand_path, out_path):
    a = Image.open(base_path).convert("RGB")
    b = Image.open(cand_path).convert("RGB")
    w, h = max(a.width, b.width), max(a.height, b.height)
    pa, pb = Image.new("RGB", (w, h), "white"), Image.new("RGB", (w, h), "white")
    pa.paste(a), pb.paste(b)
    mask = ImageChops.difference(pa, pb).convert("L").point(lambda v: 255 if v > 16 else 0)
    changed = mask.histogram()[255]
    ratio = changed / (w * h)
    if changed:
        red = Image.new("RGB", (w, h), (255, 0, 0))
        highlight = Image.composite(red, pb.point(lambda v: v // 3 + 170), mask)
        sheet = Image.new("RGB", (w * 3 + 20, h), "black")
        sheet.paste(pa, (0, 0)), sheet.paste(pb, (w + 10, 0)), sheet.paste(highlight, (2 * w + 20, 0))
        sheet.save(out_path)
    return ratio, (a.size, b.size)


def main(baseline, candidate, out):
    baseline, candidate, out = Path(baseline), Path(candidate), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    serve(baseline, 4100)
    serve(candidate, 4000)
    base_routes, cand_routes = routes(baseline), routes(candidate)
    rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for route in sorted(base_routes & cand_routes):
            slug = route.strip("/").replace("/", "_") or "home"
            for viewport in VIEWPORTS:
                for theme in THEMES:
                    name = f"{slug}__{viewport}__{theme}"
                    b, c = out / f"{name}__baseline.png", out / f"{name}__candidate.png"
                    shoot(browser, f"http://127.0.0.1:4100{route}", viewport, theme, b)
                    shoot(browser, f"http://127.0.0.1:4000{route}", viewport, theme, c)
                    ratio, sizes = diff(b, c, out / f"{name}__diff.png")
                    rows.append((ratio, route, viewport, theme, sizes))
        browser.close()

    rows.sort(reverse=True)
    lines = ["# Visual comparison (baseline vs. candidate)", "", "| changed pixels | page | view | theme | size baseline → candidate |", "|---|---|---|---|---|"]
    lines += [f"| {r:.2%} | `{route}` | {v} | {t} | {s[0][0]}×{s[0][1]} → {s[1][0]}×{s[1][1]} |" for r, route, v, t, s in rows]
    for label, missing in (("only in baseline", base_routes - cand_routes), ("only in candidate", cand_routes - base_routes)):
        if missing:
            lines += ["", f"**Pages {label}:** " + ", ".join(f"`{m}`" for m in sorted(missing))]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:4])
