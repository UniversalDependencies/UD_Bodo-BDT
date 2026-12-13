#!/usr/bin/env python3
"""Build the UD_Bodo-BDT release files from gold (Dee, 13 Dec 2026).

Run from ~/BodoInput:
  python3 ud/scripts/make_release.py            (dry run: report only)
  python3 ud/scripts/make_release.py --write    (write the files)

Reads ud/gold/*/*.conllu. Writes to ~/ud-release/UD_Bodo-BDT (or --out DIR):
  brx_bdt-ud-train.conllu, brx_bdt-ud-dev.conllu, brx_bdt-ud-test.conllu
  not-to-release/split/{test,dev,train}.ids   (the frozen split)

Split: test >= 10K words, dev = 10% of the rest, train = the remainder.
A conversation stays whole in one part. Conv and Gen go into test and dev
in proportion. The split is frozen in the .ids files after the first
--write; later runs reuse it and new sentences go to train.

Release-only changes (gold is not touched): Mood=Ind on finite VERB/AUX
without Mood; PronType on PRON copied from the same lemma elsewhere in
gold; newdoc id before each conversation.
"""
import glob, os, random, re, sys
from collections import Counter, defaultdict

WRITE = '--write' in sys.argv
OUT = os.path.expanduser('~/ud-release/UD_Bodo-BDT')
if '--out' in sys.argv:
    OUT = os.path.expanduser(sys.argv[sys.argv.index('--out') + 1])
TEST_WORDS = 10500
DEV_SHARE = 0.10
SEED = 2027
IDS_DIR = os.path.join(OUT, 'not-to-release', 'split')


def sort_key(sid):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', sid)]


def read_gold():
    sents = {}
    for path in sorted(glob.glob('ud/gold/*/*.conllu'), key=sort_key):
        for block in open(path, encoding='utf-8').read().split('\n\n'):
            block = block.strip('\n')
            if not block.strip():
                continue
            m = re.search(r'^# sent_id = (\S+)', block, re.M)
            if not m:
                sys.exit(f'No sent_id in a sentence of {path}')
            sid = m.group(1)
            if sid in sents:
                print(f'WARNING: {sid} is in {sents[sid][0]} and {path}; using {path}')
            sents[sid] = (path, block.split('\n'))
    return {k: v[1] for k, v in sents.items()}


def words(lines):
    return sum(1 for l in lines if l and l[0].isdigit() and l.split('\t')[0].isdigit())


def unit_of(sid):
    m = re.match(r'(conv-d\d+)-', sid)
    return m.group(1) if m else sid


def parse_feats(s):
    return {} if s == '_' else dict(x.split('=', 1) for x in s.split('|'))


def fmt_feats(d):
    return '|'.join(f'{k}={d[k]}' for k in sorted(d, key=str.lower)) or '_'


def pick(units, size, target, rng):
    order = sorted(units, key=sort_key)
    rng.shuffle(order)
    chosen, total = [], 0
    for u in order:
        if total >= target:
            break
        chosen.append(u)
        total += size[u]
    return set(chosen)


def make_split(sents):
    by_unit = defaultdict(list)
    for sid in sents:
        by_unit[unit_of(sid)].append(sid)
    size = {u: sum(words(sents[s]) for s in ids) for u, ids in by_unit.items()}
    conv = [u for u in by_unit if u.startswith('conv-')]
    gen = [u for u in by_unit if not u.startswith('conv-')]
    all_w = sum(size.values())
    conv_share = sum(size[u] for u in conv) / all_w
    rng = random.Random(SEED)
    test = pick(conv, size, TEST_WORDS * conv_share, rng) | pick(gen, size, TEST_WORDS * (1 - conv_share), rng)
    rest_w = all_w - sum(size[u] for u in test)
    dev_target = rest_w * DEV_SHARE
    dev = pick([u for u in conv if u not in test], size, dev_target * conv_share, rng) | \
        pick([u for u in gen if u not in test], size, dev_target * (1 - conv_share), rng)
    split = {}
    for u, ids in by_unit.items():
        part = 'test' if u in test else 'dev' if u in dev else 'train'
        for s in ids:
            split[s] = part
    return split


def load_split():
    split = {}
    for part in ('test', 'dev', 'train'):
        f = os.path.join(IDS_DIR, part + '.ids')
        if not os.path.exists(f):
            return None
        for l in open(f, encoding='utf-8'):
            if l.strip():
                split[l.strip()] = part
    return split


def pron_types(sents):
    seen = defaultdict(Counter)
    for lines in sents.values():
        for l in lines:
            c = l.split('\t')
            if len(c) == 10 and c[3] == 'PRON':
                pt = parse_feats(c[5]).get('PronType')
                if pt:
                    seen[c[2]][pt] += 1
    return {lem: next(iter(c)) for lem, c in seen.items() if len(c) == 1}


def release_lines(lines, pt_map, stats, missing_pt):
    out = []
    for l in lines:
        c = l.split('\t')
        if len(c) == 10 and c[0].isdigit():
            f = parse_feats(c[5])
            if c[3] in ('VERB', 'AUX') and f.get('VerbForm') == 'Fin' and 'Mood' not in f:
                f['Mood'] = 'Ind'
                stats['Mood=Ind'] += 1
            if c[3] == 'PRON' and 'PronType' not in f:
                if c[2] in pt_map:
                    f['PronType'] = pt_map[c[2]]
                    stats['PronType copied'] += 1
                else:
                    missing_pt[c[2]] += 1
            c[5] = fmt_feats(f)
            l = '\t'.join(c)
        out.append(l)
    return out


def main():
    sents = read_gold()
    split = load_split()
    if split is None:
        split = make_split(sents)
        print('New split chosen (seed %d).' % SEED)
    else:
        new = [s for s in sents if s not in split]
        gone = [s for s in split if s not in sents]
        for s in new:
            split[s] = 'train'
        print(f'Frozen split reused; {len(new)} new sentences go to train.')
        if gone:
            print(f'WARNING: {len(gone)} ids in the split are no longer in gold, e.g. {gone[:5]}')
            split = {s: p for s, p in split.items() if s in sents}

    pt_map = pron_types(sents)
    stats, missing_pt = Counter(), Counter()
    parts = {p: [] for p in ('train', 'dev', 'test')}
    for sid in sorted(sents, key=sort_key):
        parts[split[sid]].append(sid)

    print(f'{"part":6} {"sents":>6} {"words":>7} {"conv":>5} {"gen":>5}  conversations')
    texts = {}
    for p in ('test', 'dev', 'train'):
        ids = parts[p]
        w = sum(words(sents[s]) for s in ids)
        convs = sorted({unit_of(s) for s in ids if s.startswith('conv-')}, key=sort_key)
        ng = sum(1 for s in ids if not s.startswith('conv-'))
        print(f'{p:6} {len(ids):6} {w:7} {len(ids) - ng:5} {ng:5}  {" ".join(c[5:] for c in convs)}')
        blocks, last_doc = [], None
        for s in ids:
            lines = release_lines(sents[s], pt_map, stats, missing_pt)
            doc = unit_of(s) if s.startswith('conv-') else 'gen'
            if doc != last_doc and not any(l.startswith('# newdoc') for l in lines):
                lines = ['# newdoc id = ' + doc] + lines
            last_doc = doc
            blocks.append('\n'.join(lines))
        texts[p] = '\n\n'.join(blocks) + '\n\n'
    if sum(words(sents[s]) for s in parts['test']) < 10000:
        print('WARNING: test has fewer than 10,000 words')
    print('Release-only changes:', dict(stats))
    if missing_pt:
        print('PRON without PronType (lemma: count), please rule:')
        for lem, n in missing_pt.most_common():
            print(f'  {lem}\t{n}')

    if not WRITE:
        print('\nDry run. Run again with --write to write the files to', OUT)
        return
    os.makedirs(IDS_DIR, exist_ok=True)
    for p, ids in parts.items():
        with open(os.path.join(IDS_DIR, p + '.ids'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(ids) + '\n')
        with open(os.path.join(OUT, f'brx_bdt-ud-{p}.conllu'), 'w', encoding='utf-8') as f:
            f.write(texts[p])
    print('Written to', OUT)


if __name__ == '__main__':
    main()
