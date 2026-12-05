# Fox Chase: a fair-mining design — sequential chase puzzle, adaptive field, ticket-drawn block winners, escalating registration fees. Working demos included. Looking for critique.

---

Hi all. I'm not a programmer or a cryptographer — I'm a guy who mines a little on a home PC, and I designed this over one evening by asking "why does the biggest warehouse always win everything?" I'm posting it to get it torn apart by people who actually build mining algorithms. There is **no coin, no token, nothing for sale, no launch planned** — this is a design and two small Python demos, posted for critique. Play-money numbers only.

## The design in four parts

**1. The Chase (the puzzle).** Instead of a parallel guessing race, a miner completes a *chase*: a fixed-length sequence of jumps through a large hash table (demo: 8–32 MB). Each jump's destination is determined by the previous jump's output, so jumps are strictly sequential — they can't be parallelized, batched, or skipped. One chase = one unit of work, and an ordinary PC completes one about as well as anything else.

**2. The Dodging Fox (adaptive field).** During a chase, every table entry the chaser lands on is rewritten behind them, deterministically, as a function of the entry, the chase state, and the step number. Precomputed maps of the field don't survive a single chase, and raw speed buys little because every step changes the terrain for the next. Verification still works: the mutations are deterministic, so replaying a chase reproduces every mutation exactly. (Demo verifies: referee replay matches bit-for-bit.)

**3. The Drawing (winner selection).** Finishing a chase earns one *ticket* for the block. The block winner is drawn uniformly at random from ticket holders. More miners = more tickets = more wins in aggregate, but never a lock — any ticket can take any block. Think sortition meets pool-style reward spreading.

**4. The Fee Ladder (registration economics).** Registering the n-th miner on one account costs $1 × n² (play money): #1 costs $1, #10 costs $100, #50 costs $2,500. 50% of registration fees fund the prize pool; a small per-block transaction fee also feeds the pool so it doesn't depend on new registrations forever.

## Simulation result (v2 demo)

20 home miners (1 rig each, $20 total fees) vs. one warehouse (50 rigs, $42,925 in ladder fees), 300 blocks: home miners won 79 blocks and $6,792 in prizes; the warehouse won 221 blocks and $15,133 — i.e., it paid far more into the system than it took out, and the little guys' prizes were largely funded by the big guy's fees. One known tuning bug: the pool nearly drained (payout rate outpaced the transaction-fee inflow). Parameters, not structure — I think. Tell me if I'm wrong.

## Weaknesses I already know about

- **Sybil identity is the load-bearing problem.** The fee ladder is priced per account. If one operator can mint fake accounts cheaply, the ladder collapses. I don't have a good answer for what makes an "account" costly to fake without shutting out normal people. This may be fatal; say so if it is.
- **Draw randomness** in the demo is a seeded PRNG for reproducibility. A real system needs unbiasable randomness (VRF or similar). Hand-waved for now.
- **Legal structure** of fees + random drawings + money prizes looks like lottery law territory in the US. Not my department and not today's question — flagging it so nobody thinks I missed it.
- Chase parameters (field size, chase length) are guesses. I haven't proven a completed chase is the *cheapest* way to earn a ticket.

## Questions for people who know more than me

1. Does the mutating field actually kill precomputation, or is there a smarter attack (e.g., partial-path reuse, time-memory tradeoffs) I'm not seeing?
2. Is sequential-chase work + sortition meaningfully different from just running RandomX and a lottery — and if not, is the fee ladder the only novel piece here?
3. Any prior work on escalating per-identity registration pricing as a Sybil defense I should read?
4. Where does the pool math break first at real scale?

Code and full spec (v0.1, dated Dec 5, 2026) are in the repo: `foxchase.py` (v1: plain chase mining), `foxchase_v2.py` (v2: mutating field + drawing + fee ladder simulation), `FOXCHASE-SPEC.md`.

Designed by Joey King. Be blunt — I'd rather hear it's broken here than believe it's not.

---
