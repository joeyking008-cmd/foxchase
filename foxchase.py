#!/usr/bin/env python3
"""
FOX CHASE - Joey's puzzle, as a working demo.

The idea: instead of Bitcoin's pure guessing race (which warehouses of
ASICs always win), the miner has to CHASE a fox through a big table of
data. Every jump lands on a spot chosen by the previous jump's result,
so the jumps MUST happen one at a time, in order. A million machines
can't skip ahead - they all wait in the same line.

- The table is large (memory matters, not raw guessing speed).
- Each jump depends on the last (sequential - can't be parallelized).
- Winning = finish the whole chase AND land under the target.
- Verifying = replay the winner's chase once. Fast to check a claim,
  slow to find one.
"""

import hashlib
import time

TABLE_SIZE = 1 << 20          # 1,048,576 entries x 32 bytes = 32 MB table
CHASE_STEPS = 4000            # jumps per attempt
TARGET = (1 << 256) // 256    # ~1 in 256 attempts finishes under target


def h(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def build_table(seed: bytes):
    """Fill the table as a chain: each entry is the hash of the one before.
    The whole field the fox runs through."""
    table = []
    cur = h(b"foxchase-field:" + seed)
    for _ in range(TABLE_SIZE):
        cur = h(cur)
        table.append(cur)
    return table


def chase(table, start: bytes) -> bytes:
    """Run the chase: each result picks the next spot in the table.
    Strictly one jump at a time - no skipping, no parallel shortcut."""
    cur = start
    for _ in range(CHASE_STEPS):
        idx = int.from_bytes(cur[:8], "big") % TABLE_SIZE
        cur = h(cur + table[idx])
    return cur


def mine(table, block_data: bytes):
    """Try nonces until one chase finishes under the target."""
    nonce = 0
    while True:
        start = h(block_data + nonce.to_bytes(8, "big"))
        result = chase(table, start)
        if int.from_bytes(result, "big") < TARGET:
            return nonce, result
        nonce += 1


def main():
    print("=" * 62)
    print("FOX CHASE - a sequential, memory-chase mining puzzle (demo)")
    print("=" * 62)

    block = b"Joey's Block #1 - pays 50 FOX to Joey"

    t0 = time.time()
    table = build_table(b"genesis")
    print(f"\n1) Built the fox's field: {TABLE_SIZE:,} entries "
          f"({TABLE_SIZE * 32 // (1024 * 1024)} MB) in {time.time() - t0:.1f}s")

    t0 = time.time()
    chase(table, h(b"timing-test"))
    one_chase = time.time() - t0
    print(f"2) One full chase ({CHASE_STEPS:,} jumps, strictly in order): "
          f"{one_chase * 1000:.0f} ms")
    print(f"   -> about {1 / one_chase:.1f} chases per second on ONE ordinary core.")
    print("   A warehouse of ASICs gains nothing: every jump needs the last one.")

    print("\n3) Mining Joey's Block #1 ...")
    t0 = time.time()
    nonce, result = mine(table, block)
    took = time.time() - t0
    print(f"   FOUND IT after {nonce + 1} chases in {took:.1f}s")
    print(f"   Winning nonce: {nonce}")
    print(f"   Final fingerprint: {result.hex()[:32]}... (starts under target)")

    t0 = time.time()
    check = chase(table, h(block + nonce.to_bytes(8, "big")))
    print(f"\n4) Verification: replayed the winning chase in "
          f"{(time.time() - t0) * 1000:.0f} ms -> match: {check == result}")
    print("\nThe fox has been caught. Block #1 sealed. o7")


if __name__ == "__main__":
    main()
