"""Approximate full-document lexical overlap nomination, with exact Jaccard verification."""
import argparse, collections, itertools, json, re, sqlite3, unicodedata, zlib
from pathlib import Path
import numpy as np
from contextlib import closing
TOKEN=re.compile(r'[^\W_]+',re.UNICODE)
K=64; MIN_SHARED=16; THRESHOLD=.80
P=np.uint64(1099511628211)
def tokens(text):return TOKEN.findall(unicodedata.normalize('NFKC',text).casefold())
def shingles(words):return set(zip(*(words[i:] for i in range(5))))
def signature(words):
    if len(words)<5:return []
    a=np.fromiter((zlib.crc32(w.encode('utf-8')) for w in words),dtype=np.uint64,count=len(words))
    h=a[:-4].copy()
    for i in range(1,5):h=h*P+a[i:len(a)-4+i]
    h ^= h >> np.uint64(30);h *= np.uint64(0xbf58476d1ce4e5b9)
    h ^= h >> np.uint64(27);h *= np.uint64(0x94d049bb133111eb)
    h ^= h >> np.uint64(31)
    return [int(x) for x in np.unique(h)[:K]]
def jaccard(a,b):return len(a&b)/len(a|b) if a or b else 1.0
def audit(db):
    postings=collections.defaultdict(list);meta={};sig_sizes=collections.Counter()
    with closing(sqlite3.connect(Path(db).resolve().as_uri()+'?mode=ro',uri=True)) as c:
        for doc,partition,text in c.execute('SELECT id,partition,text FROM docs ORDER BY id'):
            sig=signature(tokens(text));idx=len(meta);meta[idx]=(doc,partition);sig_sizes[len(sig)]+=1
            for h in sig:postings[h].append(idx)
        counts=collections.Counter();ignored=0
        for ids in postings.values():
            if len(ids)>128:ignored+=1;continue
            for a,b in itertools.combinations(ids,2):
                if meta[a][1]!=meta[b][1]:counts[(a,b)]+=1
        candidates=[(a,b,n) for (a,b),n in counts.items() if n>=MIN_SHARED]
        cache={};verified=[]
        for a,b,n in sorted(candidates):
            for i in (a,b):
                if i not in cache:cache[i]=shingles(tokens(c.execute('SELECT text FROM docs WHERE id=?',(meta[i][0],)).fetchone()[0]))
            score=jaccard(cache[a],cache[b]);verified.append({'a':meta[a][0],'b':meta[b][0],'partition_a':meta[a][1],'partition_b':meta[b][1],'shared_hashes':n,'exact_fivegram_jaccard':score,'flagged':score>=THRESHOLD})
    base=' '.join('word'+str(i) for i in range(300));modified=base.replace('word100 ','changed ',1)
    pos=len(set(signature(tokens(base)))&set(signature(tokens(modified))))>=MIN_SHARED and jaccard(shingles(tokens(base)),shingles(tokens(modified)))>=THRESHOLD
    if not pos:raise RuntimeError('positive control failed')
    return {'documents':len(meta),'partitions':dict(collections.Counter(p for _,p in meta.values())),'signature_sizes':dict(sig_sizes),'shingle_size':5,'bottom_k':K,'min_shared':MIN_SHARED,'common_posting_cap':128,'common_postings_ignored':ignored,'candidate_pairs_with_any_shared_hash':len(counts),'candidate_pairs_exactly_scored':len(verified),'flagged_pairs':sum(x['flagged'] for x in verified),'max_exact_candidate_jaccard':max((x['exact_fivegram_jaccard'] for x in verified),default=None),'positive_control_passed':pos,'full_clearance':False,'limitations':'Approximate lexical nomination; common postings omitted; no semantic, translation or cross-corpus clearance.','pairs':verified}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--db',required=True);p.add_argument('--out',required=True);a=p.parse_args();r=audit(a.db);Path(a.out).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='pairs'},indent=2))
