#!/usr/bin/env python3
"""Fetch PubMed title/abstract/pubtype for search hits + rule-based pre-screen flags (not decisions).

Run: /data/conda/envs/rba3-py/bin/python -I scripts/lit_abstracts.py
Out: /data/rba3/processed/lit/abstracts.tsv, results/tables/screening_prescreen.tsv
"""
import re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
OUT = Path("/data/rba3/processed/lit"); OUT.mkdir(parents=True, exist_ok=True)

DEV = re.compile(r"\b(we (develop|developed|present|presented|propose|proposed|introduce|introduced|describe|report)|"
                 r"here,? we (develop|present|propose|introduce|describe)|novel (method|tool|framework|algorithm|approach|computational)|"
                 r"(r|python) package|software|web server|toolkit|deep learning|graph neural)\b", re.I)
CCI = re.compile(r"(cell[- ]cell (communication|interaction|signal)|intercellular (communication|signal)|ligand[- ]receptor|cell[- ]to[- ]cell communication)", re.I)
BENCH = re.compile(r"\b(benchmark|systematic(ally)? (evaluat|compar)|comparison of|we compared|outperform|compared (with|to) (existing|other|state))", re.I)
ABL = re.compile(r"\b(ablation|without|w/o|variant|sensitivity analysis|incremental|baseline|permutation)\b", re.I)


def efetch(pmids):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    data = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"}).encode()
    for i in range(5):
        try:
            with urllib.request.urlopen(url, data=data, timeout=180) as r:
                return r.read()
        except Exception:
            time.sleep(5 * (i + 1))
    raise RuntimeError("efetch failed")


def main():
    hits = pd.read_csv(REPO / "results/tables/search_hits.tsv", sep="\t", dtype=str)
    pm = sorted(set(hits.pmid.dropna()))
    cache = OUT / "abstracts.tsv"
    have = pd.read_csv(cache, sep="\t", dtype=str) if cache.exists() else pd.DataFrame(columns=["pmid"])
    todo = [p for p in pm if p not in set(have.pmid)]
    rows = []
    for i in range(0, len(todo), 200):
        root = ET.fromstring(efetch(todo[i:i + 200]))
        for a in root.findall(".//PubmedArticle"):
            g = lambda p: " ".join("".join(e.itertext()) for e in a.findall(p))
            rows.append({"pmid": g(".//MedlineCitation/PMID"), "title": g(".//ArticleTitle"),
                         "abstract": g(".//Abstract/AbstractText"), "journal": g(".//Journal/Title"),
                         "year": g(".//JournalIssue/PubDate/Year") or g(".//JournalIssue/PubDate/MedlineDate")[:4],
                         "pubtypes": ";".join(e.text for e in a.findall(".//PublicationType")),
                         "doi": " ".join(e.text or "" for e in a.findall("./PubmedData/ArticleIdList/ArticleId[@IdType='doi']"))})
        time.sleep(0.4)
    ab = pd.concat([have, pd.DataFrame(rows)], ignore_index=True).drop_duplicates("pmid")
    ab.to_csv(cache, sep="\t", index=False)
    q = hits.dropna(subset=["pmid"]).groupby("pmid").query.apply(lambda s: ",".join(sorted(set(s))))
    ab["queries"] = ab.pmid.map(q)
    txt = (ab.title.fillna("") + " " + ab.abstract.fillna(""))
    ab["flag_cci"] = txt.str.contains(CCI)
    ab["flag_dev"] = txt.str.contains(DEV)
    ab["flag_bench"] = txt.str.contains(BENCH)
    ab["flag_ablation_terms"] = txt.str.contains(ABL)
    ab["flag_review"] = ab.pubtypes.fillna("").str.contains("Review")
    ab["prescreen"] = "low"
    ab.loc[ab.flag_cci & (ab.flag_dev | ab.flag_bench) & ~ab.flag_review, "prescreen"] = "candidate"
    cols = ["pmid", "doi", "year", "journal", "title", "pubtypes", "queries", "flag_cci", "flag_dev", "flag_bench",
            "flag_ablation_terms", "flag_review", "prescreen"]
    ab[cols].to_csv(REPO / "results/tables/screening_prescreen.tsv", sep="\t", index=False)
    print(len(ab), ab.prescreen.value_counts().to_dict(), ab.groupby("queries").prescreen.value_counts().to_dict())


if __name__ == "__main__":
    main()
