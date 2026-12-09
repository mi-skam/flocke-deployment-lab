#!/usr/bin/env python3
"""Append one idempotent audit row to the deployment lab homepage."""
import argparse
from datetime import datetime, timezone
from html import escape
from pathlib import Path
import re

END = "<!-- run-log:rows-end -->"
BODY_END = "</main></body>"
START = "<!-- run-log:start -->"
STOP = "<!-- run-log:end -->"
BLOCK = """
<!-- run-log:start -->
<section aria-labelledby="run-log-title" style="margin-top:2rem">
<h2 id="run-log-title">Laufprotokoll</h2>
<div style="overflow-x:auto">
<table style="width:100%;border-spacing:0;text-align:left">
<caption style="text-align:left;color:var(--mute);padding-bottom:.5rem">Automatische Änderungen an dieser Seite</caption>
<thead><tr><th scope="col">Lauf-ID</th><th scope="col">UTC-Zeit</th><th scope="col">Änderung</th></tr></thead>
<tbody>
<!-- run-log:rows-end -->
</tbody>
</table>
</div>
</section>
<!-- run-log:end -->
"""

def append_run(page: Path, run_id: str, change: str) -> None:
    if re.fullmatch(r"FLOCKE-\d{2}", run_id) is None:
        raise ValueError("Invalid run ID")
    original = page.read_text(encoding="utf-8")
    row_id = f'id="run-{run_id}"'
    if row_id in original:
        return
    if END not in original:
        if original.count(BODY_END) != 1 or START in original or STOP in original:
            raise ValueError("Unexpected page structure")
        original = original.replace(BODY_END, BLOCK + BODY_END, 1)
    if original.count(END) != 1 or not original.index(START) < original.index(END) < original.index(STOP):
        raise ValueError("Unexpected run log structure")
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    row = (
        f'<tr {row_id}><th scope="row">{run_id}</th>'
        f'<td><time datetime="{stamp}">{stamp}</time></td>'
        f'<td>{escape(change)}</td></tr>\n'
    )
    page.write_text(original.replace(END, row + END, 1), encoding="utf-8")

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run_id")
    cli.add_argument("change")
    cli.add_argument("--page", type=Path, default=Path("index.html"))
    args = cli.parse_args()
    append_run(args.page, args.run_id, args.change)
