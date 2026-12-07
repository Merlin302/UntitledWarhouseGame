# Economy targets and content lists

Companion to `docs/overhaul_spec.md`. These are **targets**: the balance
simulator (Phase 3) checks them, and the constants get tuned until they
match. Income figures are **per tick at the tick speed expected at that
time**. The per-second column is what the code should actually balance on,
because tick speed changes.

## 1. Pacing checkpoints

### Pre-war (0-30 min)

| Minute | Tick speed | Income / tick | ≈ Income / s | What just happened |
|---|---|---|---|---|
| 0 | 1.5 s | 10 | 7 | Start |
| 1 | 1.5 s | 30 | 20 | Research Lab revealed |
| 5 | 1.5 s | 150 | 100 | Tier 2 items, Business page |
| 10 | 1.3 s | 2,000 | 1,500 | Speed I, policies, tier 3 |
| 15 | 1.3 s | 12,000 | 9,000 | Acquisitions, artifacts |
| 20 | 1.1 s | 50,000 | 45,000 | Speed II, tier 4, war foreshadowing |
| 25 | 1.1 s | 150,000 | 135,000 | Tier 5, casino |
| 30 | 1.1 s | 400,000 | 360,000 | War starts at 15-25 min since 2026-12-07 (`WAR_INCOME_THRESHOLD` 100k/tick after `WAR_EARLIEST_MS`, or `WAR_LATEST_MS`); this row predates that |

### War (30-120 min)

| War minute | Tick speed | Income / tick | ≈ Income / s | Waves done |
|---|---|---|---|---|
| 0 | 1.1 s | 200,000 | 180,000 | 0 (sanctions: about −50%) |
| 15 | 0.9 s | 350,000 | 390,000 | 5 |
| 30 | 0.9 s | 700,000 | 780,000 | 10 (boss) |
| 45 | 0.7 s | 1,500,000 | 2.1M | 15 |
| 60 | 0.7 s | 3,000,000 | 4.3M | 20 (boss) |
| 75 | 0.5 s | 6,000,000 | 12M | 25 |
| 90 | 0.5 s | 10,000,000 | 20M | 30 (boss), then Wave 31 |

The table assumes a player who uses research, artifacts, acquisitions, and
an aggressive markup. Change the sanctions multiplier so that the war-start
drop is about 50% of income (today it is an 80% cut of profit).

### Wave pacing

31 waves in about 90 minutes means about 3 minutes per wave cycle:

| Era | Waves | Wave length | Target time between waves |
|---|---|---|---|
| 1 | 1-10 | 45 s | 1.5-2 min |
| 2 | 11-20 | 60 s | 2 min |
| 3 | 21-30 | 75 s | 2-2.5 min |
| Finale | 31 | 120 s | (requirements gate it) |

## 2. Pricing rules (use these instead of hand-picking numbers)

Describe every price in terms of the **target income at the moment the
player first sees it**. A helper in the simulator converts minutes into Ŧ
using the checkpoint table.

| Thing | Price when first shown |
|---|---|
| A new item tier's first unit | 1.5 minutes of income |
| Repeat units | × `COST_GROWTH` (1.15) per unit owned |
| Research that reveals a mechanic | 2 minutes of income |
| Research that unlocks a tier | 3 minutes of income |
| Speed upgrade | 4 minutes of income |
| Peacetime acquisition | 5-8 minutes |
| Wartime acquisition | 6-10 minutes (plus Government opinion) |
| Defenses for wave n | Buying the "recommended" defenses for the next wave costs about 50% of the income earned during one intermission |
| Expedition | 1 minute of income at the time artifacts are revealed, × 1.06 each |
| Casino bets | 1 to 60 minutes of *current* income, set with ▼/▲ (`BET_MINUTE_STEPS`; the spec section 8 asked for 1 / 5 / 15) |

**Effect growth:** each tier's per-unit effect is about **4.5×** the tier
below. Each tier's first-unit price is about **6×** the tier below's first
unit at that point. Higher tiers are more efficient per Ŧ, so players move
up a tier instead of buying old tiers forever.

## 3. Item tracks (10 tiers × 4 tracks)

Tiers 1-5 are peacetime and 6-10 are wartime. Existing items keep their
names where they fit.

### Procurement (goods stocked per tick)
1. Intern With a Clipboard
2. Procurement Agent *(exists)*
3. Bulk Buying Desk
4. Wholesale Liaison Office
5. Automated Supplier Portal
6. Grey Import Broker *(war)*
7. Third-Country Re-Export Hub
8. Shadow Fleet Charter
9. Sanctioned Goods Laundromat
10. "Ministry Supply Quota" (it's not clear who signed it)

### Delivery (goods delivered per tick)
1. Bicycle Courier
2. Fordov Delivery Van *(exists)*
3. Upgraded Pickup Truck *(exists)*
4. Kamazov Box Truck
5. Regional Rail Car
6. Armored Fordov Van *(war)*
7. Requisitioned Tractor Convoy
8. Unmarked Cargo Plane
9. "Humanitarian" Corridor Truck
10. Dual-Use Drone Swarm

(Better Conveyor Belt stays as a research or % boost, not a tier.)

### Warehouse (capacity)
1. Rented Garage
2. Warehouse Expansion *(exists)*
3. Pallet Racking
4. Climate-Controlled Wing
5. Regional Fulfillment Center
6. Bomb Shelter Storage *(war)*
7. Abandoned Metro Station
8. Decommissioned Missile Silo
9. Mountain Bunker Complex
10. "Strategic Reserve" (borrowed from the State, indefinitely)

### Marketing (market size: potential customers)
1. Flyers on Lampposts
2. Short Form Marketing Campaign *(exists)*
3. Paid Product Reviews
4. Loyalty Card Program
5. Prime-Time TV Spot
6. Patriotic Packaging *(war)*
7. State TV Product Placement
8. "Support Our Troops" Bundle
9. Mandatory Workplace Catalog
10. Anthem Jingle (Sung by a Choir of Interns)

## 4. Research that drives the reveals

Research names for the progressive reveal (spec section 3) and tier
unlocks. Existing research keeps its place. Fit these around it.

| Research | Reveals / unlocks | Phase |
|---|---|---|
| Product Catalog | Business page (goods) | Peace |
| Corporate Governance Handbook | Policies | Peace |
| Mergers & Acquisitions Desk | Acquisitions | Peace |
| Folk Valley Sponsorship | Artifacts | Peace |
| Corporate Retreat | Casino | Peace |
| Operations Planning I-II | Tick speed 1.3 s, 1.1 s | Peace |
| Operations Planning III-V | Tick speed 0.9, 0.7, 0.5 s | War |
| Supply Chain Tier 2-5 (one per tier, unlocks all 4 tracks' tier) | Item tiers 2-5 | Peace |
| Wartime Logistics I-V | Item tiers 6-10 | War |
| Private Security Charter | Requirement for Wave 31 | War (late) |

## 5. Artifacts (about 20; one of each)

Rarity weights 85 / 13 / 2. Each artifact boosts one or two stats:
Procurement (P), Delivery (D), Marketing (M), Income (I), War effectiveness
(W). Keep the existing names where possible and add new ones so the total is
about 20. Suggested spread: 11 common (one small stat each), 6 rare (one
larger stat, or two small ones), 3 legendary (big boosts, and the Divine
Guardians' instant-win ability).

## 6. Wave 31 and war contribution numbers

- `CONTRIBUTION_GATES`: wave 10, 20, 30, 31. Tune so that a player meeting
  the checkpoint table reaches each gate about 1 minute after the wave
  before it (a soft wait, not a wall).
- `WAVE_WIN_BONUS`: about +3% war-goods income per wave won (about +90% by
  wave 30).
- Wave 31 size: the base finale size × an opinion factor (×0.8 at opinion
  80+, ×1.3 at opinion below 20).

## 7. Balance simulator spec (Phase 3)

A separate file `tools/balance_sim.py` (not imported by `main.py`, not
deployed) that imports the pure helpers from `main.py`, or copies them if
importing would start the server, and simulates a scripted player:

- Every tick: buy the most cost-efficient affordable item; buy research
  when affordable in reveal order; keep markup at the best value for
  income; buy defenses to the "recommended" level before each wave; start
  a wave when defenses are ready or after 2 minutes of waiting.
- Print a table at each checkpoint minute: income per tick, income per
  second, tick speed, waves done, contribution vs the next gate. Mark any
  checkpoint more than 30% away from its target.
- Run in under a minute with `python tools/balance_sim.py`.

I tune the constants by re-running it. Claude only builds it and fixes
bugs in it.
