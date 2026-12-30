"""Recheck the corrected testis analysis at a55f8bf, using only Python's standard library.

Usage: python3 RBA3_a55f8bf_check.py /path/to/rba-experiments3 > check.tsv
Input files are read only. Output is TSV on stdout, with diagnostics on stderr.
All subsets other than 'all159' below are post hoc. Restriction affects evaluation
only. Both sets of saved predictions were generated for the original intervention.
"""
import argparse
import csv
import gzip
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

TOOLS = ('CellChat', 'SingleCellSignalR', 'iTALK', 'CellPhoneDB', 'CellCall')


def rows(p):
    opener = gzip.open if p.suffix == '.gz' else open
    with opener(p, 'rt', encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream, delimiter='\t')


def key(lig, rec):
    return tuple(tuple(sorted(re.split(r'[,_+&]', x.strip()))) for x in (lig, rec))


def read_scores(p):
    out = {}
    for row in rows(p):
        k = key(row['ligand_complex'], row['receptor_complex'])
        if k in out:
            raise ValueError(f'Duplicate key {k} in {p}')
        out[k] = float(row['lrscore'])
        assert math.isfinite(out[k])
    return out


def auc(pos, neg, scores):
    # Missing pairs share a score below every prediction. A tie earns half a win.
    if not pos or not neg:
        return None
    a = [scores.get(k, -math.inf) for k in pos]
    b = [scores.get(k, -math.inf) for k in neg]
    return sum(2 * (x > y) + (x == y) for x in a for y in b) / (2 * len(a) * len(b))


def main(repo):
    tables = repo / 'results' / 'tables'
    plot = repo / 'results' / 'plot_data'
    labels, detected = {}, {}
    for row in rows(tables / 'source' / 'cellcall2021_tableS3.tsv'):
        k = key(*row['lr'].split('-', 1))
        assert k not in labels
        labels[k] = {'true': True, 'false': False}[row['literature_supported'].lower()]
        detected[k] = {t for t in TOOLS if int(row[t])}
        assert detected[k]
    assert len(labels) == 159 and sum(labels.values()) == 79
    lists = defaultdict(set)
    for row in rows(plot / 'tx1_lists.tsv.gz'):
        if row['supplement'] == 'none' and row['resource'] != 'common_H':
            lists[row['resource']].add(key(row['ligand'], row['receptor']))
    assert len(lists) == 13
    reported = {(r['resource'], r['supplement']): float(r['auc'])
                for r in rows(tables / 'tx1_auc_primary.tsv')
                if r['eval_set'] == 'fixed159' and r['tf_term'] == 'none'
                and r['score_col'] == 'lrscore' and r['list_group'] == 'own_13'}
    before, after = {}, {}
    retained = added = 0
    reference = None
    for name, db in sorted(lists.items()):
        a = read_scores(plot / 'tx1_scores' / f'liana_{name}_supp0.tsv')
        b = read_scores(plot / 'tx1_scores_norm' / f'liana_{name}_supp1.tsv')
        assert all(b.get(k) == score for k, score in a.items()), name
        assert b.keys() - a.keys() <= labels.keys(), name
        retained += len(a)
        added += len(b) - len(a)
        before[name] = {k: a[k] for k in labels if k in a}
        after[name] = {k: b[k] for k in labels if k in b}
        if reference is None:
            reference = after[name]
        assert reference == after[name], name
        assert {k: val for k, val in reference.items() if k in db} == before[name], name
    absent = labels.keys() - reference.keys()
    print('Unchanged and new output rows across lists:', retained, added, file=sys.stderr)
    print('Absent after addition:', len(absent), 'supported:', sum(labels[k] for k in absent),
          'selection patterns:', Counter(tuple(sorted(detected[k])) for k in absent), file=sys.stderr)
    print('Receptors of absent pairs:', Counter(k[1] for k in absent), file=sys.stderr)
    panels = {'all159': set(labels), 'one_only': {k for k in labels if len(detected[k]) == 1}}
    for n in range(2, 6):
        panels[f'at_least_{n}'] = {k for k in labels if len(detected[k]) >= n}
    for t in TOOLS:
        panels[f'omit_{t}'] = {k for k in labels if detected[k] - {t}}
    panels['with_output_after_addition'] = set(reference)
    w = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')
    w.writerow(['evaluation_set', 'n', 'supported', 'unsupported', 'median_before', 'median_after',
                'median_paired_change', 'gained', 'lost', 'tied', 'output_indicator_auc_after'])
    for kind, keys in panels.items():
        pos = {k for k in keys if labels[k]}
        neg = keys - pos
        if not pos or not neg:
            w.writerow([kind, len(keys), len(pos), len(neg)] + ['NA'] * 7)
            continue
        aa, bb, delta = [], [], []
        for name in lists:
            a, b = auc(pos, neg, before[name]), auc(pos, neg, after[name])
            if kind == 'all159':
                assert abs(a - reported[name, 'none']) < 1e-12
                assert abs(b - reported[name, 'normalized']) < 1e-12
            aa.append(a)
            bb.append(b)
            delta.append(b - a)
        w.writerow([kind, len(keys), len(pos), len(neg), statistics.median(aa), statistics.median(bb),
                    statistics.median(delta), sum(x > 0 for x in delta), sum(x < 0 for x in delta),
                    sum(x == 0 for x in delta), auc(pos, neg, dict.fromkeys(reference, 1))])
    print('Resource: literal key matches, label contains entry, entry contains label', file=sys.stderr)
    for name, db in sorted(lists.items()):
        pairs = [(set(l), set(r)) for l, r in db]
        def contains(a, b):
            return a[0] >= b[0] and a[1] >= b[1]
        target = [(set(l), set(r)) for l, r in labels]
        sub = sum(any(contains(q, x) for x in pairs) for q in target)
        sup = sum(any(contains(x, q) for x in pairs) for q in target)
        print(name, len(labels.keys() & db), sub, sup, file=sys.stderr)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path, nargs='?', default=Path.cwd())
    main(parser.parse_args().repo)
