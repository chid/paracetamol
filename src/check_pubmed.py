"""
Surface new paracetamol mechanism / efficacy / safety papers from PubMed.

Uses NCBI E-utilities (no API key required for low-volume queries).
Compares results against `data/raw/seen_pubmed_ids.txt` and reports only new hits.

Usage from workspace root:
    python src/check_pubmed.py                      # all topic queries
    python src/check_pubmed.py --topic mechanism    # one topic
    python src/check_pubmed.py --since 2025-01-01   # date floor
    python src/check_pubmed.py --mark-seen          # add hits to seen list
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
SEEN_FILE = RAW / "seen_pubmed_ids.txt"
WATCHLIST = RAW / "research_watchlist.csv"

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

# Curated PubMed queries. Edit to broaden or refocus.
TOPIC_QUERIES = {
    "mechanism": (
        "(paracetamol[Title/Abstract] OR acetaminophen[Title/Abstract]) "
        "AND (mechanism[Title/Abstract] OR AM404[Title/Abstract] "
        "OR TRPV1[Title/Abstract] OR CB1[Title/Abstract] OR FAAH[Title/Abstract] "
        "OR Cav3[Title/Abstract] OR endocannabinoid[Title/Abstract])"
    ),
    "ntm006": "(JNJ-10450232 OR NTM-006)",
    "efficacy": (
        "(paracetamol[Title] OR acetaminophen[Title]) "
        "AND (\"systematic review\"[Publication Type] OR meta-analysis[Publication Type] "
        "OR \"randomized controlled trial\"[Publication Type])"
    ),
    "hepatotoxicity": (
        "(paracetamol[Title/Abstract] OR acetaminophen[Title/Abstract]) "
        "AND (hepatotoxicity[Title/Abstract] OR \"liver injury\"[Title/Abstract] "
        "OR NAPQI[Title/Abstract] OR \"N-acetylcysteine\"[Title/Abstract])"
    ),
    "pediatric_pk": (
        "(paracetamol[Title/Abstract] OR acetaminophen[Title/Abstract]) "
        "AND (pediatric[Title/Abstract] OR neonate[Title/Abstract] OR infant[Title/Abstract]) "
        "AND (pharmacokinetic*[Title/Abstract] OR clearance[Title/Abstract])"
    ),
    "behavioural": (
        "(paracetamol[Title/Abstract] OR acetaminophen[Title/Abstract]) "
        "AND (empathy[Title/Abstract] OR emotion[Title/Abstract] "
        "OR \"social pain\"[Title/Abstract] OR affect[Title/Abstract])"
    ),
}


def esearch(query: str, since: str, retmax: int = 50) -> list[str]:
    """Return PubMed IDs matching `query` published on/after `since` (YYYY-MM-DD)."""
    today = date.today().isoformat()
    params = {
        "db": "pubmed",
        "term": f"{query} AND ({since.replace('-', '/')}:{today.replace('-', '/')}[dp])",
        "retmax": retmax,
        "retmode": "json",
        "sort": "date",
    }
    url = f"{EUTILS}/esearch.fcgi?{urlencode(params)}"
    with urlopen(url, timeout=20) as r:
        data = json.load(r)
    return data.get("esearchresult", {}).get("idlist", [])


def esummary(pmids: list[str]) -> list[dict]:
    """Fetch title / authors / journal / date for each PMID."""
    if not pmids:
        return []
    params = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"}
    url = f"{EUTILS}/esummary.fcgi?{urlencode(params)}"
    with urlopen(url, timeout=20) as r:
        tree = ET.parse(r)
    out = []
    for doc in tree.findall(".//DocSum"):
        pmid = doc.findtext("Id")
        rec = {"pmid": pmid}
        for item in doc.findall("Item"):
            name = item.attrib.get("Name")
            if name in ("Title", "Source", "PubDate", "FullJournalName"):
                rec[name.lower()] = item.text
            elif name == "AuthorList":
                authors = [a.text for a in item.findall("Item")]
                rec["authors"] = ", ".join(authors[:3]) + (
                    f", +{len(authors) - 3} more" if len(authors) > 3 else ""
                )
        out.append(rec)
    return out


def load_seen() -> set[str]:
    if not SEEN_FILE.exists():
        return set()
    return set(SEEN_FILE.read_text().splitlines())


def save_seen(pmids: set[str]) -> None:
    SEEN_FILE.write_text("\n".join(sorted(pmids)) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", choices=list(TOPIC_QUERIES) + ["all"], default="all")
    parser.add_argument("--since", default=None,
                        help="YYYY-MM-DD floor (default: 90 days ago)")
    parser.add_argument("--mark-seen", action="store_true",
                        help="Add the new hits to seen_pubmed_ids.txt")
    parser.add_argument("--retmax", type=int, default=30)
    args = parser.parse_args()

    since = args.since or (date.today() - timedelta(days=90)).isoformat()
    topics = list(TOPIC_QUERIES) if args.topic == "all" else [args.topic]
    seen = load_seen()
    all_new: set[str] = set()

    for topic in topics:
        print(f"\n=== {topic.upper()} (since {since}) ===")
        pmids = esearch(TOPIC_QUERIES[topic], since, retmax=args.retmax)
        new = [p for p in pmids if p not in seen]
        if not new:
            print("  (no new results)")
            continue
        time.sleep(0.4)  # be polite to E-utilities
        for rec in esummary(new):
            print(f"  PMID {rec['pmid']}  {rec.get('pubdate', '')}")
            print(f"    {rec.get('title', '')[:160]}")
            print(f"    {rec.get('authors', '')}  [{rec.get('source', '')}]")
            print(f"    https://pubmed.ncbi.nlm.nih.gov/{rec['pmid']}/")
        all_new.update(new)

    if args.mark_seen and all_new:
        save_seen(seen | all_new)
        print(f"\nMarked {len(all_new)} new PMIDs as seen.")
    elif all_new:
        print(f"\n{len(all_new)} new PMIDs surfaced. Re-run with --mark-seen to record them.")


if __name__ == "__main__":
    main()
