"""Aggregate the public UCI Bank Marketing outcome, without exporting records.

Moro, Rita & Cortez (2014), CC BY 4.0, https://doi.org/10.24432/C5K306
Download https://archive.ics.uci.edu/static/public/222/bank+marketing.zip
"""
import csv
from hashlib import sha256
import io
import json
import sys
import zipfile
from decision_cost import matrix


def audit(path):
    with zipfile.ZipFile(path) as outer:
        raw = outer.read("bank-additional.zip")
    with zipfile.ZipFile(io.BytesIO(raw)) as inner:
        csv_bytes = inner.read("bank-additional/bank-additional-full.csv")
    rows = csv.DictReader(io.StringIO(csv_bytes.decode()), delimiter=";")
    labels = [{"yes": 1, "no": 0}[r["y"]] for r in rows]
    if len(labels) != 41188:
        raise ValueError("Unexpected dataset size")
    return dict(dataset_sha256=sha256(csv_bytes).hexdigest(), rows=len(labels),
                outcome="term deposit subscription", rule="always no",
                counts=matrix(labels, [0] * len(labels)))


if __name__ == "__main__":
    print(json.dumps(audit(sys.argv[1]), indent=2))
