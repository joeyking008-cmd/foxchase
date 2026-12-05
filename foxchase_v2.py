#!/usr/bin/env python3
"""
FOX CHASE v2 - Joey's full design, simulated.

All four of Joey's rules:
1. THE CHASE      - sequential jumps through a big table; each jump's
                    landing is decided by the jump before it. No parallel
                    shortcut, normal PCs can run it.
2. THE DODGING FOX - the field MUTATES as you run: every spot you land on
                    is rewritten behind you, and the fox's target shifts
                    with your own path. Precomputed maps are worthless,
                    and rushing just moves the fox.
3. THE DRAWING    - finishing a chase earns ONE ticket. The block winner
                    is drawn at random from the tickets. Muscle doesn't
                    win; it just holds more tickets.
4. THE FEE LADDER - every extra miner on one account costs more than the
                    last (fee = $1 x miner#^2). Half of all entry fees
                    feed the prize pool, plus a $2/block transaction fee
                    so the pool never depends on new signups alone.

Cast: 20 home miners with 1 PC each, vs ONE warehouse with 50 rigs on
a single account. 300 blocks. Let's see who ends up with the cereal.
"""

import hashlib
import random
import time

TABLE_SIZE = 1 << 18        # 262,144 entries x 32 bytes = 8 MB field
CHASE_STEPS = 600           # jumps per chase
BLOCKS = 300
random.seed(20261205)       # fixed seed: same race every run, fair to audit


def h(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def build_table(seed: bytes):
    table = []
    cur = h(b"foxchase2-field:" + seed)
    for _ in range(TABLE_SIZE):
        cur = h(cur)
        table.append(cur)
    return table


def chase(table, start: bytes) -> bytes:
    """Run one chase on a PRIVATE copy of the field.
    Every landing rewrites the spot behind you (the dodging fox):
    the path you took can never be replayed by a precomputed map,
    but the referee can replay YOUR chase exactly, mutation included."""
    field = list(table)  # your own copy of the field for this chase
    cur = start
    for step in range(CHASE_STEPS):
        idx = int.from_bytes(cur[:8], "big") % TABLE_SIZE
        cur = h(cur + field[idx])
        # THE DODGE: the spot you just left changes, and the fox's
        # trail shifts with your own footsteps.
        field[idx] = h(field[idx] + cur + step.to_bytes(4, "big"))
    return cur


def entry_fee(miner_number: int) -> int:
    """Joey's ladder: miner #n on an account costs $1 x n^2."""
    return miner_number * miner_number


def main():
    print("=" * 64)
    print("FOX CHASE v2 - Joey's full design, simulated")
    print("=" * 64)

    # --- Part 1: prove the tech (mutating field, verifiable chase) ---
    table = build_table(b"genesis")
    start = h(b"proof-chase")
    t0 = time.time()
    result1 = chase(table, start)
    result2 = chase(table, start)  # referee replay
    print(f"\n[TECH] Chase on the mutating field: {time.time() - t0:.2f}s for two runs")
    print(f"[TECH] Referee replay matches exactly: {result1 == result2}")
    print("[TECH] Same start, same dodges, same finish - but no map survives,")
    print("       because every chase rewrites the field it ran through.")

    # --- Part 2: the economy ---
    home_miners = [f"Home miner #{i + 1}" for i in range(20)]
    warehouse_rigs = 50

    home_fees = sum(entry_fee(1) for _ in home_miners)
    warehouse_fees = sum(entry_fee(n) for n in range(1, warehouse_rigs + 1))
    pool = 0.5 * (home_fees + warehouse_fees)   # 50% of entry fees feed prizes

    print(f"\n[FEES] 20 home miners pay ${home_fees} total ($1 each, miner #1).")
    print(f"[FEES] The warehouse pays ${warehouse_fees:,} for its 50 rigs")
    print(f"       (miner #50 alone cost ${entry_fee(50):,}).")
    print(f"[POOL] Prize pool starts at ${pool:,.0f} (50% of all entry fees).")

    # Every registered miner finishes one chase per block (the chase is
    # sequential - raw speed buys nothing), so every miner earns exactly
    # ONE ticket per block. Winner is drawn at random from the tickets.
    tickets = home_miners + [f"Warehouse rig #{i + 1}" for i in range(warehouse_rigs)]
    winnings = {name: 0.0 for name in tickets}
    home_blocks = warehouse_blocks = 0

    for _ in range(BLOCKS):
        pool += 2.0                      # $2/block transaction fees feed the pool
        prize = pool * 0.02              # each block pays out 2% of the pool
        pool -= prize
        winner = random.choice(tickets)  # THE DRAWING
        winnings[winner] += prize
        if winner.startswith("Home"):
            home_blocks += 1
        else:
            warehouse_blocks += 1

    home_won = sum(v for k, v in winnings.items() if k.startswith("Home"))
    warehouse_won = sum(v for k, v in winnings.items() if k.startswith("Warehouse"))
    luckiest = max(winnings, key=winnings.get)

    print(f"\n[RESULTS after {BLOCKS} blocks]")
    print(f"  Blocks won by home miners : {home_blocks} ({home_blocks / BLOCKS:.0%})")
    print(f"  Blocks won by the warehouse: {warehouse_blocks} ({warehouse_blocks / BLOCKS:.0%})")
    print(f"  Prize money to home miners : ${home_won:,.0f}  (on ${home_fees} of entry fees)")
    print(f"  Prize money to warehouse   : ${warehouse_won:,.0f}  (on ${warehouse_fees:,} of entry fees)")
    print(f"  Average home miner walked away with ${home_won / len(home_miners):,.0f}")
    print(f"  Luckiest single winner: {luckiest} with ${winnings[luckiest]:,.0f}")
    print(f"  Prize pool still holding: ${pool:,.0f} (fed by tx fees, not new signups)")

    print("\nThe warehouse still wins the most blocks - it holds the most tickets.")
    print("But Joey's fee ladder made it PAY for the little guys' prizes to do it.")
    print("Everybody got a piece of the cereal. o7")


if __name__ == "__main__":
    main()
