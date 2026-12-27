#!/usr/bin/env python3
"""Literature search (§3.1): Europe PMC + PubMed (E-utilities). Saves hits and a search log.

Run: /data/conda/envs/rba3-py/bin/python -I scripts/lit_search.py
Out: docs/search_log.tsv (append), results/tables/search_hits.tsv
"""
import datetime, json, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
TODAY = datetime.date.today().isoformat()
Q_BETWEEN = ('("cell-cell communication" OR "cell-cell interaction" OR "intercellular communication" '
             'OR "cell cell communication" OR "cell-cell crosstalk") AND ("ligand-receptor" OR "ligand receptor") '
             'AND ("single-cell" OR "scRNA-seq" OR "spatial transcriptomics") '
             'AND (compar* OR benchmark* OR evaluat* OR validat* OR performance OR infer*)')
Q_FEATURE = ('("cell-cell communication" OR "cell-cell interaction" OR "intercellular signaling" OR "ligand-receptor") '
             'AND ("single-cell" OR "spatial transcriptomics" OR multiomics) '
             'AND (inference OR prediction OR framework OR method OR tool)')
QUERIES = {"between_methods": Q_BETWEEN, "feature": Q_FEATURE}


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception:
            time.sleep(3 * (i + 1))
    raise RuntimeError(url)


def europepmc(q):
    out, cursor = [], "*"
    while True:
        url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
            {"query": f"TITLE_ABS:({q})" + f" AND FIRST_PDATE:[1900-01-01 TO {TODAY}]", "format": "json", "pageSize": 1000,
             "cursorMark": cursor, "resultType": "lite"}))
        j = json.loads(get(url))
        res = j.get("resultList", {}).get("result", [])
        out += res
        nc = j.get("nextCursorMark")
        if not res or not nc or nc == cursor:
            break
        cursor = nc
    return out, j.get("hitCount")


def pubmed(q):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode(
        {"db": "pubmed", "term": q, "retmax": 100000, "retmode": "json", "mindate": "1900/01/01",
         "maxdate": TODAY.replace("-", "/"), "datetype": "pdat"})
    j = json.loads(get(url))["esearchresult"]
    return j.get("idlist", []), j.get("count")


def main():
    hits, log = [], []
    for name, q in QUERIES.items():
        ep, n_ep = europepmc(q)
        for r in ep:
            hits.append({"query": name, "source": "europepmc", "id": r.get("id"), "pmid": r.get("pmid"),
                         "pmcid": r.get("pmcid"), "doi": r.get("doi"), "title": r.get("title"),
                         "year": r.get("pubYear"), "journal": r.get("journalTitle"), "src": r.get("source")})
        log.append({"date": TODAY, "query_name": name, "database": "Europe PMC (TITLE_ABS)", "period": f"to {TODAY}",
                    "query": q, "n_hits": n_ep, "n_retrieved": len(ep)})
        pm, n_pm = pubmed(q)
        for p in pm:
            hits.append({"query": name, "source": "pubmed", "id": p, "pmid": p})
        log.append({"date": TODAY, "query_name": name, "database": "PubMed", "period": f"to {TODAY}",
                    "query": q, "n_hits": n_pm, "n_retrieved": len(pm)})
    h = pd.DataFrame(hits)
    h.to_csv(REPO / "results/tables/search_hits.tsv", sep="\t", index=False)
    lp = REPO / "docs/search_log.tsv"
    pd.DataFrame(log).to_csv(lp, sep="\t", index=False, mode="a", header=not lp.exists())
    print(pd.DataFrame(log)[["query_name", "database", "n_hits", "n_retrieved"]])
    u = h.dropna(subset=["pmid"]).groupby("query").pmid.nunique()
    print("unique PMIDs per query:", u.to_dict(), "| union:", h.pmid.dropna().nunique())


if __name__ == "__main__":
    main()
