"""Download the PDFs listed in docs/SOURCES.md into corpus/ (skips files already there)."""
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "docs" / "SOURCES.md"
CORPUS = ROOT / "corpus"


def main() -> None:
    CORPUS.mkdir(exist_ok=True)
    urls = re.findall(r"https?://\S+?\.pdf", SOURCES.read_text())
    print(f"{len(urls)} PDF links found in {SOURCES.name}")
    for url in urls:
        target = CORPUS / url.rsplit("/", 1)[-1].replace("%20", "_")
        if target.exists():
            print(f"  skip (already downloaded): {target.name}")
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (mfg-rag-bedrock)"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                target.write_bytes(resp.read())
            print(f"  ok   {target.name} ({target.stat().st_size // 1024} KB)")
        except Exception as e:  # one broken link should not stop the rest
            print(f"  FAIL {url}: {e}")


if __name__ == "__main__":
    main()