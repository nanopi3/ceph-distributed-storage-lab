import argparse
import hashlib
from pathlib import Path

def digest(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('retrieved',type=Path);a=p.parse_args()
    left,right=digest(a.original),digest(a.retrieved)
    print(f'original={left} retrieved={right} equal={left==right}')
    raise SystemExit(0 if left==right else 1)
if __name__=='__main__':main()
