import os, random, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import solve
from collections import deque

def naive(grid):
    h=len(grid); w=len(grid[0]); s=e=None
    for y,r in enumerate(grid):
        for x,c in enumerate(r):
            if c=='S': s=(y,x)
            if c=='E': e=(y,x)
    dq=deque([s]); dist={s:0}
    while dq:
        y,x=dq.popleft()
        if (y,x)==e: return dist[(y,x)]
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<h and 0<=nx<w and grid[ny][nx]!='#' and (ny,nx) not in dist:
                dist[(ny,nx)]=dist[(y,x)]+1; dq.append((ny,nx))
    return -1

random.seed(42)
for trial in range(500):
    h=random.randint(1,30); w=random.randint(1,30)
    if h*w<2: continue
    cells=[(y,x) for y in range(h) for x in range(w)]
    s,e=random.sample(cells,2)
    grid=[['#' if random.random()<0.3 else '.' for _ in range(w)] for _ in range(h)]
    grid[s[0]][s[1]]='S'; grid[e[0]][e[1]]='E'
    rows=[''.join(r) for r in grid]
    exp=naive(rows)
    for variant in ('\n'.join(rows), f"{h} {w}\n"+'\n'.join(rows), '\n'.join(' '.join(r) for r in rows)):
        got=solve(variant.encode())
        assert got==exp,(trial,exp,got,rows)
print("random 500x3 variants OK")

assert solve(b"S.E")==2
assert solve(b"S#E")== -1
assert solve(b"")== -1
assert solve(b"SE")==1
print("edge OK")

# /input -> /output mode
with tempfile.TemporaryDirectory() as td:
    i=os.path.join(td,'in'); o=os.path.join(td,'out'); os.mkdir(i); os.mkdir(o)
    open(os.path.join(i,'a.in'),'w').write("S..\n##.\n..E\n")
    open(os.path.join(i,'b.in'),'w').write("S#E\n")
    env=dict(os.environ,MAKEFUN_INPUT_DIR=i,MAKEFUN_OUTPUT_DIR=o)
    subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'main.py')],env=env,check=True)
    assert open(os.path.join(o,'a.out')).read()=="4\n"
    assert open(os.path.join(o,'b.out')).read()=="-1\n"
print("io mode OK")

# perf: 1000x1000 open grid, corner to corner
n=1000
rows=['S'+'.'*(n-1)]+['.'*n]*(n-2)+['.'*(n-1)+'E']
data=('\n'.join(rows)).encode()
t=time.perf_counter(); ans=solve(data); dt=time.perf_counter()-t
assert ans==2*(n-1),ans
print(f"perf 1000x1000 open: {dt:.3f}s ans={ans}")
