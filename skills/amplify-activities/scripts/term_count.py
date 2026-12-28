# 교과서·지도서에서 뽑은 글에서 낱말을 세고 앞뒤 문장을 보여 준다. 우리가 만든 말인지 가릴 때(wording-check.md 2절)
# 쓰는 법: python -X utf8 term_count.py <글 폴더 또는 파일>… -- "최고점|최저점" "에서 최[댓솟]값" [-n 4]
#   폴더 하나가 한 갈래(예: 대수/교과서, 대수/지도서). 낱말은 정규식
import glob, os, re, sys
def main(a):
    n = 4
    if '-n' in a: i = a.index('-n'); n = int(a[i+1]); a = a[:i] + a[i+2:]
    i = a.index('--'); src, pats = a[:i], a[i+1:]
    T = {}
    for s in src:
        fs = [s] if os.path.isfile(s) else [f for f in glob.glob(os.path.join(s, '**', '*'), recursive=True) if os.path.isfile(f) and f.lower().endswith(('.txt', '.md'))]
        T[s] = ' '.join(re.sub(r'\s+', ' ', open(f, encoding='utf-8', errors='ignore').read()) for f in sorted(fs))
        if not T[s]: print('글이 없음:', s)
    for p in pats:
        print('\n##', p)
        for s, t in T.items():
            m = list(re.finditer(p, t)); print(f'  {len(m):5d}  {s}')
            last = -999; k = 0
            for x in m:
                if x.start() - last < 200 or k >= n: continue
                last = x.start(); k += 1; print('         …' + t[max(0, x.start()-45):x.end()+55] + '…')
if __name__ == '__main__':
    if '--' not in sys.argv: print(__doc__ or '쓰는 법은 파일 첫머리'); sys.exit(2)
    main(sys.argv[1:])
