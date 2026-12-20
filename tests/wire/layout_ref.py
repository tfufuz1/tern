#!/usr/bin/env python3
"""Layout arithmetic from the ICD tables (EXT-01, EXT-03, EXT-04). Evidence class: [I]."""
assert 1 + 16 * (2 + 2) + 2 == 67                      # cmd + 16 x (2B data + 2B CRC) + ConnID
offs = [(0, 1)] + [(1 + 4 * b, 1 + 4 * b + 4) for b in range(16)] + [(65, 67)]
assert sorted(offs)[0][0] == 0 and all(a[1] == b[0] for a, b in zip(sorted(offs), sorted(offs)[1:])) and offs[-1][1] == 67
assert 7 * 4 + 2 + 2 == 32                             # 7 x i32 + cap(u16) + flags(u16)
assert 32 + 4096 + 65536 == 69664                      # v1 ICD max AEG1 frame (v2 allows larger bodies, see DEVIATIONS D-07)
rec = [8,8,8,8,8,8,8,4,4,2,1,1,1,1,1,1,32,24]
assert sum(rec) == 128                                 # v1 audit record
assert 0x139B7 & 0xFFFF == 0x39B7                      # poly truncation
print("wire layout reference: ok")
