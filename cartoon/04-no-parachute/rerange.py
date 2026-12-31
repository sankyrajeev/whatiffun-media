# prints "first last" frame numbers for the shots given, from the start times build.py prints
import sys
st = [float(x) for x in open('/tmp/starts').read().split()] + [49.8334]
for n in map(int, sys.argv[1:]):
    print(round(st[n-1]*12), round(st[n]*12))
