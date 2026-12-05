# FOX CHASE — Design Specification

**Version:** 0.1 (initial design draft)
**Date:** December 5, 2026
**Designer:** Joey King (Corryton, Tennessee)
**Drafted with:** Remy (Muse)
**Status:** Concept with working proof-of-concept code. Not launched. No token exists. Nothing in this document is an offer to sell anything.

---

## 1. The Problem

Bitcoin mining in 2026 is dominated by warehouse-scale ASIC operations. The puzzle (finding a block hash below a target by brute-force guessing) rewards raw parallel guessing power above all else, so:

- Home miners cannot compete in any meaningful way.
- Winner-take-all block rewards mean the largest operation takes the entire prize, every time.
- Specialized hardware (ASICs) has made general-purpose computers irrelevant to Bitcoin mining.

Fox Chase is a mining system designed from first principles to reverse all three: a puzzle ordinary PCs can run, a mechanism that removes the speed advantage, and a prize system that spreads rewards across participants.

## 2. Design Goals

1. **Fair hardware footing** — the puzzle must be run effectively on ordinary consumer PCs.
2. **No speed advantage** — raw computational speed and precomputation must not buy a meaningful edge.
3. **Distributed prizes** — block rewards must be winnable by any participant, not monopolized by the largest.
4. **Self-funding prizes** — the prize pool is funded by the system's own fees, not by printing value from nothing or depending forever on new entrants.
5. **Cheap verification** — any participant must be able to verify a claimed win quickly and exactly.

## 3. The Four Mechanisms

### 3.1 The Chase (sequential memory-chase puzzle)

Instead of Bitcoin's parallel guessing race, a miner must complete a **chase**: a fixed-length sequence of jumps through a large table of data (the "field").

- The field is a large table (demo: 1,048,576 entries × 32 bytes = 32 MB in v1; 8 MB in v2) generated deterministically by chained hashing from a public seed.
- A chase begins from a starting value derived from the block data and the miner's nonce.
- Each jump: the current value selects the next field entry; the next value is the hash of the current value combined with that entry.
- Because each jump's destination is determined by the previous jump's result, **jumps cannot be parallelized, batched, or skipped**. A warehouse of machines gains nothing per-chase: every chaser waits in the same line.
- A chase is complete after a fixed number of jumps (demo: 4,000 in v1; 600 in v2). Completing the chase — not winning a guessing race — is the unit of work.

This is related in spirit to sequential proof-of-work and to memory-hard designs such as Monero's RandomX, which keep general-purpose CPUs competitive.

### 3.2 The Dodging Fox (adaptive target / mutating field)

The field is not static. During a chase, **every field entry the chaser lands on is rewritten behind them**, deterministically, as a function of the entry, the current chase value, and the step number.

Consequences:

- **Precomputation is destroyed.** No map of the field survives a single chase, because the chase itself rearranges the field. Studying the field in advance ("watching what's ahead") fails: the fox moves in response to the chaser's own footsteps.
- **Speed is neutralized.** Rushing does not help; every step changes the terrain for the next one.
- **Verification still works.** The mutations are deterministic functions of the chase path, so a verifier replaying the winning chase reproduces every dodge exactly and confirms the result. (Verified in the v2 demo: referee replay matches exactly.)

### 3.3 The Drawing (random winner selection)

Completing a chase does not win the block. It earns the miner **one ticket** for that block.

- When a block is due, the winner is drawn **uniformly at random** from all tickets earned in that round.
- A participant with more miners holds more tickets and wins more often in aggregate — but never with certainty. Any single ticket can win any block.
- Design intent: "everybody can get a piece of the box of cereal." Participation, not dominance, is what the system rewards.

This resembles cryptographic sortition (random leader election, as used in production by chains such as Algorand) combined with pool-style reward spreading.

### 3.4 The Fee Ladder (escalating entry fees funding the prize pool)

Each account may register multiple miners, but registration is priced on an **escalating ladder**:

- The fee for the *n*-th miner on an account is **$1 × n²** (demo parameters): miner #1 costs $1, #2 costs $4, #10 costs $100, #50 costs $2,500.
- A home user with one PC pays pocket change. A warehouse registering 50 rigs on one account pays **$42,925** (the sum of the ladder). Registering miners across fake accounts is the obvious counter-move; see §6 for the Sybil discussion — the ladder is priced per *identity*, so the system's identity rules are load-bearing.
- **50% of all entry fees flow into the prize pool** (demo parameter).
- To keep the pool alive after registration growth slows, **a small fee on every transaction (demo: $2 per block equivalent) also feeds the pool**. Entry fees give the pool a strong start; transaction fees give it a permanent heartbeat. A pool funded by entry fees alone would eventually drain or collapse — this failure mode is explicitly designed against.

## 4. Reference Parameters (from the working demos)

| Parameter | v1 demo | v2 demo |
|---|---|---|
| Field size | 32 MB (2²⁰ entries) | 8 MB (2¹⁸ entries) |
| Chase length | 4,000 jumps | 600 jumps |
| Win condition | Final value below target (~1/256 of attempts) | Chase completion earns a ticket |
| Field mutation | No | Yes (every landing) |
| Winner selection | First valid chase | Random draw from ticket holders |
| Entry fee | — | $1 × n² per miner on an account |
| Pool funding | — | 50% of entry fees + $2/block in transaction fees |
| Block payout | 50 FOX (fictional) | 2% of pool per block |

Demo code: `foxchase.py` (v1) and `foxchase_v2.py` (v2), written and executed December 5, 2026. v1 mined its Block #1 in 1.1 seconds (179 chases); verification replay took 5 ms.

## 5. Simulation Results (v2)

Cast: 20 home miners (1 rig each, $1 entry each) vs. one warehouse (50 rigs, $42,925 in entry fees). 300 blocks simulated.

| Outcome | Home miners | Warehouse |
|---|---|---|
| Entry fees paid | $20 | $42,925 |
| Blocks won | 79 (26%) | 221 (74%) |
| Prize money won | $6,792 | $15,133 |
| Average per miner | $340 per home miner | — |

The warehouse still wins the most blocks — it holds the most tickets, and that is fair. But the fee ladder made it pay $42,925 for the privilege, and half of that funded the pool that paid the home miners $6,792 on $20 of entries. Size subsidizes participation instead of crushing it.

**Known tuning issue:** the pool nearly drained by block 300 ($148 remaining) because the 2%-per-block payout outpaced the $2/block transaction-fee inflow. Payout rate and transaction fee must be balanced against each other in any production parameterization; this is an open design parameter, not a solved one.

## 6. Security Considerations (honest list)

- **Sybil attacks.** The drawing and fee ladder both depend on what counts as one "account" or "identity." If one operator can cheaply create many identities, the ladder collapses (50 accounts × $1 beats one account × $42,925). Any real implementation needs an identity cost that cannot be faked in bulk — this is the hardest open problem in the design, as it is in most of crypto.
- **Randomness of the drawing.** The winner draw must use randomness no participant can predict or bias (e.g., derived from future block data or a verifiable random function). The demo uses a seeded PRNG for reproducibility only; that is not production-grade.
- **Chase grinding.** Parameters (field size, chase length) must be tuned so that completing a chase is the cheapest way to earn a ticket — no shortcut may exist that produces a valid-looking chase faster.
- **51% / network attacks, double-spending, wallet security, and consensus safety** are inherited problems of any blockchain and are not addressed by this document. A production system would build on an existing audited codebase rather than starting from zero.

## 7. Legal Considerations (must be resolved before any real launch)

- **Entry fees + random prize drawings for money** may constitute a lottery or gambling under U.S. federal and Tennessee law. The fee/drawing structure likely needs restructuring (e.g., prizes funded differently, no purchase necessary to participate) and formal legal review.
- **Selling a token with an expectation of profit** implicates U.S. securities law (SEC). No Fox Chase token exists, and none should be sold, pre-sold, or marketed as an investment without counsel.
- **Money transmission and tax** rules may also apply to a live network.
- This document is a design record, not legal advice.

## 8. Roadmap to Real (staged, with honest costs)

1. **Spec (this document)** — $0. Done in draft.
2. **Public feedback** — publish the design for critique by people who build mining algorithms; expect holes to be found; revise. $0, slow.
3. **Testnet prototype** — fork an existing open-source chain, implement chase consensus and the drawing, run it with worthless test coins among volunteers. Needs real blockchain development (hired: typically tens of thousands of dollars; community-built: months to years).
4. **Legal review** — before any real money, entry fees, or token distribution. Budget: hundreds to thousands for an initial consult; more for a full opinion.
5. **Audit + launch** — independent security audit, public nodes, wallet support. Realistic all-in for a credible small launch: $50k–$250k+ and a small team, or the slow open-source path Bitcoin itself took — no budget, just believers, measured in years.

## 9. What This Design Is and Isn't

**Is:** an original, internally consistent fair-mining design — sequential chase puzzle, adaptive field, ticket drawing, escalating fee ladder — with working proof-of-concept code and simulation results, designed in one evening by a non-programmer asking the right questions.

**Isn't:** a launched cryptocurrency, an investment, a promise of returns, or a finished production system. Its component ideas have relatives in published work (RandomX, sequential proof-of-work, sortition, pool mining); the specific combination and the fee-ladder-funded drawing are the design's own.

---

*Recorded December 5, 2026. If this design is ever developed further, this document is the dated record of where it started and whose it is.*
