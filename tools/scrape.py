"""Fetch web pages with Scrapling and save their text.

Use:  .venv\\Scripts\\python.exe tools\\scrape.py <url> [<url> ...]
Text goes to research\\raw\\<name>.txt
"""
import re
import sys
from pathlib import Path

from scrapling.fetchers import Fetcher

OUT = Path(__file__).resolve().parent.parent / "research" / "raw"
OUT.mkdir(parents=True, exist_ok=True)


def slug(url: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", url.split("://", 1)[-1]).strip("_")[:120]


def main() -> None:
    for url in sys.argv[1:]:
        try:
            page = Fetcher.get(url, stealthy_headers=True, timeout=40)
            body = page.css("main") or page.css("body")
            text = body[0].get_all_text(separator="\n", strip=True) if body else ""
            links = sorted({a.attrib.get("href", "") for a in page.css("a") if a.attrib.get("href")})
            path = OUT / f"{slug(url)}.txt"
            path.write_text(
                f"URL: {url}\nSTATUS: {page.status}\n\n{text}\n\n--- LINKS ---\n" + "\n".join(links),
                encoding="utf-8",
            )
            print(f"OK {page.status} {len(text):>7} chars  {path.name}")
        except Exception as exc:  # report and continue with the next URL
            print(f"FAIL {url}  {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
