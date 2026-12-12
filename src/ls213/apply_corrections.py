from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent / "dedup2"
ALERT_MARKERS = ("تصحيح:", "تصحيح :")


def main() -> None:
    files = sorted(SOURCE_DIR.glob("*.html"))
    if not files:
        raise SystemExit(f"No source HTML files found in {SOURCE_DIR}")

    found = []
    for path in files:
        content = path.read_text(encoding="utf-8")
        for marker in ALERT_MARKERS:
            if marker in content:
                found.append(f"{path.name}: {marker}")

    if found:
        details = "\n".join(found)
        raise SystemExit(
            "Standalone correction alerts are not allowed in dedup2/:\n" + details
        )

    print(
        f"Checked {len(files)} dedup2 HTML files. "
        "Corrections must remain integrated in the source content; no files changed."
    )


if __name__ == "__main__":
    main()
