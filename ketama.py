#!/usr/bin/env python3
"""Ketama — memcached-compatible consistent hashing."""
import hashlib, bisect, struct, sys

class Ketama:
    def __init__(self):
        self.ring = []
        self.nodes = {}
    def add(self, node, weight=1):
        for i in range(weight * 40):
            key = f"{node}-{i}"
            digest = hashlib.md5(key.encode()).digest()
            for j in range(4):
                h = struct.unpack_from("<I", digest, j*4)[0]
                self.ring.append(h)
                self.nodes[h] = node
        self.ring.sort()
    def get(self, key):
        if not self.ring: return None
        digest = hashlib.md5(key.encode()).digest()
        h = struct.unpack_from("<I", digest)[0]
        idx = bisect.bisect_right(self.ring, h) % len(self.ring)
        return self.nodes[self.ring[idx]]

if __name__ == "__main__":
    k = Ketama()
    nodes = sys.argv[1:] or ["mc-1", "mc-2", "mc-3"]
    for n in nodes: k.add(n)
    from collections import Counter
    dist = Counter()
    for i in range(10000):
        dist[k.get(f"key:{i}")] += 1
    print(f"Ketama ring ({len(nodes)} nodes):")
    for n, c in sorted(dist.items()):
        print(f"  {n}: {c} ({c/100:.1f}%)")
