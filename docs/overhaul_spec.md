# Overhaul Spec: Untitled Warehouse Inc. v2

This is the design for the overhaul. It refines `CISC106_Features_to_Implement`
into one connected design. Claude Code: read the section named in each phase
prompt, not the whole file. Numbers and item lists live in
`docs/economy_and_content.md`.

## 0. Open decisions (answer before Phase 1)

Each has a default. Edit the line if you want something else.

| # | Question | Default used in this spec |
|---|---|---|
| D1 | "Leftover altitude damage suffers a 50% penalty" means? | When every attacker at one altitude is dead, that altitude's unused damage spills over to the other altitudes at 50%. (Today leftover damage only carries to the next attacker at the *same* altitude, which stays at 100%.) |
| D2 | "Detach goods bought per tick from customer loyalty" means? | Customers (market size) and loyalty become separate. Market size comes from the Marketing track, acquisitions, and location. Loyalty is only a 0-100% multiplier on it, set by markup and policies. Procurement is its own track and never depends on loyalty. |
| D3 | What is Wave 31? | The Government's "Nationalization" assault on your company (see section 9). It replaces the post-war PMC phase in one final wave. |
| D4 | Casino exam game | "Trivia": a set of prewritten questions with RNG grading (see section 8). |
| D5 | Speed upgrades: when? | 2 in peacetime (2.0 → 1.8 → 1.6 s), 3 in wartime (→ 1.4 → 1.2 → 1.0 s). |
| D6 | Start map | Your drawn map is `map.svg` (red = enemy, blue = your country, green = friendly country). Claude polishes it into `assets/world_map.svg` for the UI (section 10). |

## 1. Design pillars

Every feature should serve at least one of these. If a feature serves none,
cut it.

1. **You profit from every crisis the Government causes.** Success comes from
   the player's own moves (acquisitions, workarounds, stockpiling), never
   from free bonuses. The Government is the antagonist from start to finish.
2. **Peace is fast clicking; war is strategy.** Pre-war is about 30 minutes
   of quick growth and one new mechanic at a time. The war is about
   90 minutes of planning: defenses, contribution, when to start waves.
3. **Every warning is a chance to act.** News gives you about 1 minute's
   notice before events. The warehouse, defenses, and acquisitions are the
   tools for answering those warnings.
4. **One story, told by emails and news.** Every new mechanic arrives with
   an email that explains it in character (John Johnson, Corporate HQ, the
   Government). The map shows the world those emails talk about.

## 2. Overall structure and timing (about 2 hours)

| Phase | Time | Player experience |
|---|---|---|
| Pre-war | 0-30 min | Income goes from about 10 to about 400k per tick. One mechanic is revealed every few minutes. News starts hinting at the coming war around minute 20. |
| War start | about 30 min | Begins only once income per tick passes `WAR_INCOME_THRESHOLD` (and never before `WAR_EARLIEST_MINUTE`). News warns about 1 minute ahead. Income crashes to about 200k. |
| War | 30-120 min | Waves 1-30 in three eras. Income climbs back to about 10M per tick through workarounds, acquisitions, research, and policies. Boss waves 10/20/30 need war contribution. |
| Wave 31 | about 120 min | The finale (section 9) and the ending screen. |

Pacing checkpoints are in `economy_and_content.md`. The balance simulator
(Phase 3) checks them.

## 3. Progressive reveal (pre-war tutorial)

Rule: a mechanic's nav button, card, or chip is **hidden** until it is
unlocked. Each reveal sends one email that explains it. Research is the
first thing revealed, and research reveals almost everything else.

Store this as one bounded field: `State.unlocked_features` (a list of
feature keys, bounded by the `FEATURE_` catalog). Add a helper
`is_unlocked(state, key)`.

| Order | Unlocked by | Reveals | Email from |
|---|---|---|---|
| 0 | Start | Company page: tier-1 items (all 4 tracks), markup | Corporate HQ (welcome) |
| 1 | Earning a small amount (~1 min in) | Research Lab | John Johnson |
| 2 | Research "Product Catalog" | Business page: goods selection | Corporate HQ |
| 3 | Research "Corporate Governance Handbook" | Policies | John Johnson |
| 4 | Research "Mergers & Acquisitions Desk" | Acquisitions (a few peacetime companies only) | John Johnson |
| 5 | Research "Operations Planning I" | Speed upgrades (section 4) | Corporate HQ |
| 6 | Research "Museum Sponsorship" | Artifacts / expeditions | A museum curator |
| 7 | Research "Corporate Retreat" | Casino | HR |
| 8 | About minute 20 | War foreshadowing in the news; Government emails start | the Government |
| 9 | The war starts | War page, sanctions, war research column | the Government, then John Johnson |

Tiers 2-5 of the item tracks are each unlocked by a research
(see `economy_and_content.md`), spread over the 30 minutes.

**Top bar alerts:** the Research and Inbox nav buttons get an alert color
(CSS class `nav-alert`, using the amber accent) when there is available
research or unread email. The Inbox button also pulses gently. These flags
are part of `controls_signature`, never money.

## 4. Tick speed

- The base tick is **2.0 s** (`BASE_TICK_MS = 2000`), the slowest it ever
  runs. Five "Operations Planning" research upgrades (I-V) take it to 1.8,
  1.6, 1.4, 1.2, and 1.0 s (`TICK_SPEED_LEVELS_MS`); 1.0 s is the fastest. I and II are peacetime; III-V are war
  research.
- When the interval changes, the persistent Clock must be replaced:
  `RemovePersistent(GAME_CLOCK_ID)` plus a new `Clock` with the new
  interval, returned in the same response, so exactly one clock is ever
  running. Test this on the deployed site.
- Everything measured in real time (waves, spawn timers, event warnings,
  upkeep "per second") must use `tick_interval(state)`, so speed upgrades
  don't change real-time lengths.
- **Performance gate:** before shipping 1.0 s, measure the tick route on
  the deployed site during a full era-3 wave. If it takes longer than about
  60% of the interval, raise the fastest level instead (for example to 1.2 s)
  and tell me.

## 5. Company page

### 5.1 Four item tracks, 10 tiers each

Tracks: **Procurement** (goods stocked per tick), **Delivery** (goods
delivered per tick), **Warehouse** (capacity), **Marketing** (market size
= potential customers). Tiers 1-5 are peacetime and tiers 6-10 appear in
wartime. Each tier is unlocked by a research. Names, effects, and costs are
in `economy_and_content.md`.

Within a track, a higher tier always gives much more per Ŧ than lower
tiers, so the player moves up instead of buying tier 1 forever.

### 5.2 Customers vs loyalty (D2)

- `demand = market_size × loyalty / 100`
- `market_size` = Marketing track + logistics/media acquisitions + start
  location bonus.
- Loyalty (0-100) still drifts toward a target set by markup, policies, and
  media acquisitions. It is shown as "Customer satisfaction %".
- Procurement never reads loyalty. Units sold = min(stock, delivery,
  demand), as now.

### 5.3 The warehouse is a stockpile (makes it useful)

The warehouse matters because the supply of goods can be interrupted or
become expensive, and the player gets warned first:

- **Supply events** (section 5.4): "Port strike" (no restocking for 60 s),
  "Fuel shortage" (unit cost ×3 for 60 s), "Customs raid", and in wartime
  "Border closure" and "Rail line struck".
- During an event, stocking is blocked or costs more, but selling from stock
  continues. A player who stockpiled keeps their income.
- **Stocking mode** toggle (Company page): "Restock normally" or
  "Stockpile (fill the warehouse)". Stockpile buys at the full procurement
  rate even when sales are lower. This is what makes capacity worth buying.
- Raids (failed waves) and confiscations destroy part of the stock, as now.

### 5.4 Events and news

- `State.pending_event`: at most one upcoming event (key, start tick,
  duration). When an event is scheduled, the news posts a **warning at
  least 60 real seconds before** it starts (`EVENT_WARNING_MS = 60000`), and
  it shows as a countdown chip.
- Scheduled war milestones (war start, boss waves, Wave 31, confiscations)
  also get warning headlines about a minute ahead.
- **Flavor headlines:** every `FLAVOR_NEWS_INTERVAL_MS` (about 45 s), post a
  random line from `FLAVOR_NEWS` (separate pools for peace and war; one
  isolated random function). The news feed stays capped at
  `MAX_NEWS_ITEMS`.
- Event rolls: one small random function chooses the next event from a
  phase-dependent pool, at most once every `EVENT_MIN_GAP_MS`.

### 5.5 Bonus summary: merged and bold

- The bonus panel groups by source, one line per group: "Research: **+35%
  stocking, +20% delivery**", "Artifacts (7 placed): **+12% income, +8%
  defense**", "Acquisitions: …", "Policies: …", "Sanctions: **-50%
  profit**". Effects are bold (Drafter `Bold`, or a `.fx` CSS class).
- The same bolding applies to effect text on research and acquisition
  cards.

## 6. Business page

- **Research Lab:** two columns, Peacetime and Wartime (the `.two-col`
  grid; it stacks on phones). The Wartime column shows "Classified until
  war" before the war starts.
- **Policies:** locked policies are hidden, not shown locked. They appear
  (with an email or headline) when unlocked.
- **Acquisitions:**
  - Peacetime: only about 4 companies for sale.
  - **High-tech companies** (electronics and imports, which get sanctioned
    in wartime) are worth buying before the war: if you own one when the
    war starts, its goods are **exempt from sanctions**, and it gives a
    bonus to its goods. The Corporate HQ email before the war hints at this
    ("Some of our board members are buying chip fabs. They seem nervous.").
    This rewards a player who reads the warnings.
  - **Essentials** (food, clothing, water) give a bonus only in wartime,
    when shortages make them valuable. They are for sale in peacetime but
    cheap and unexciting until the war.
  - Wartime brings the fleeing-foreign-owner companies, as now.

## 7. Artifacts

- **One of each.** Remove copies and duplicates. An expedition rolls only
  from artifacts the player doesn't own yet. When all are owned, the
  expedition buttons say "Nothing left to find."
- **Rarity:** weights common 85 / rare 13 / legendary 2 (constants). The
  expedition price grows per expedition (about 6%) so collecting
  everything is a long goal.
- **Catalog of about 20** so that choosing which 12 to place matters. Each
  artifact boosts one or two of: **Procurement, Delivery, Marketing,
  Income, War effectiveness** (% defense damage). Legendary ones can also
  have an ability (for example, the Divine Guardians of the Eastern Wind:
  instant casino win, from the earlier plan).
- The Company and War pages show the merged artifact bonuses (section 5.5).

## 8. Casino

**Bets scale with income.** Bets are chosen as "1 / 5 / 15 minutes of
income" (buttons), not typed amounts, so the casino stays relevant from
Ŧ10 per tick to Ŧ10M per tick. Payouts are multiples of the bet. Keep one
TextBox somewhere for the custom bet if it's needed for the input-field
requirement.

1. **Typing test (fix):**
   - One difficulty: a random prompt from one merged pool. The reward is the
     same for everyone. Remove the difficulty SelectBox (the Organize page
     still has SelectBoxes for the input requirement).
   - **Anti-paste:** (a) the prompt card gets CSS `user-select: none`;
     (b) the displayed prompt has an invisible zero-width character
     (`"​"`) after every few letters, so pasted text contains extra
     characters and fails the accuracy check, while the stored prompt used
     for scoring has none; (c) a WPM above `MAX_HUMAN_WPM` (about 200) pays
     nothing ("The casino suspects foul play"). Document all three as
     `# ADVANCED:`.
2. **Higher or Lower (new):** a card is shown; guess whether the next one is
   higher or lower. Each right guess raises the multiplier; cash out any
   time; a wrong guess loses the bet. Equal = lose (the house always wins).
3. **One-Letter Wordle (new):** the answer is one random letter. Up to 5
   guesses; after each wrong guess the game says "earlier" or "later" in
   the alphabet. Payout shrinks with each guess. This is binary search
   (from the course), which is worth pointing out in the demo video.
4. **Trivia (new; D4):** a multiple-choice question picked at random from
   a set of prewritten questions (`TRIVIA_QUESTIONS`, a global constant).
   Whether the answer counts as correct is decided by RNG, not by which
   answer the player picks (one isolated random function; the payout
   math stays a pure, tested function).
5. **"97.5% get this right" Trick Quiz (new):** one random trick question
   from a pool of about 15 **original** questions we write in that style
   (not copied from QuizMaker). Win if right; the payout is small, but the
   question pool is funny.

## 9. War changes

- **Remove the waiting penalty** (code, chips, research, artifacts that
  reduce it; repurpose those research and artifact effects to "war
  effectiveness" or "threat growth").
- **Threat** grows more slowly and no longer cuts income. Instead it adds
  attackers to the next wave: `extra_attackers = threat × THREAT_ATTACKERS`.
  The preview card shows "+N from threat". If the attacker cap is reached,
  the extra threat raises attacker HP instead. Starting a wave resets threat.
  So waiting still has a cost, but it's a strategic one.
- **War contribution** (`State.war_contribution`) replaces war-goods-sold
  as the gate:
  - It grows passively: each war good sold adds `1 × (1 + wave bonus)`.
  - **Beating waves** raises the wave bonus (`+WAVE_WIN_BONUS` per wave
    won), which also raises income from war goods. So defending pays.
  - Confiscated air defenses add contribution for their value (instead of
    war goods sold).
  - Required to start waves 10, 20, 30, and 31 (`CONTRIBUTION_GATES`).
- **Damage spillover (D1):** when all attackers at one altitude are dead,
  that altitude's leftover damage hits the other altitudes at 50%
  (`SPILLOVER_FRACTION = 0.5`).
- **Inbox alert** (the color + pulse from section 3) matters here, since the
  wave briefing email must be read.
- **Wave 31: "Nationalization" (D3)**
  - After wave 30, the economy collapses and the Government moves to seize
    the companies you acquired. Emails from John Johnson and the Government
    build up to it over several minutes.
  - Requirements to start: the Wave 31 contribution gate, **plus** research
    "Private Security Charter" (your PMC) and owning at least one bank and
    one media company.
  - Attackers: the Government's own forces, using the *domestic*
    equipment names you were pressured to buy. It is the biggest wave.
  - **Win:** you keep everything; the ending screen ("Untitled Warehouse
    Inc. is now the Government"). **Lose:** your companies are
    nationalized; the ending screen ("You are now a valued employee of the
    State Warehouse Directorate"). Both endings show stats: play time,
    waves won, peak income, artifacts found.
  - Government opinion matters here: high opinion means a smaller Wave 31
    (they hesitate); low opinion means a bigger one. This makes the opinion
    currency a real choice all game long.

## 10. Start page, map, and country names

### 10.1 Country names (rename everywhere)

| Role | Old name | New name | Map color |
|---|---|---|---|
| Your country (the invader) | Kalyxian Federation | **Libra Federated States** | Blue |
| The country you invade | Republic of Varnia | **Union of Tokorovka** | Red |
| Friendly country (foreign weapons are bought from here) | (unnamed; "Chinese-made") | **Union of Khamere** | Green |

Rename `HOME_COUNTRY` and `ENEMY_COUNTRY`, add `FRIENDLY_COUNTRY`, and
update every headline, email, and description that mentions the old names.
Foreign defenses and foreign buy items are now "made in Khamere." Search for
"Kalyx", "Varnia", and "Federation" to find them all.

### 10.2 Polishing the map

The source is `map.svg`, which I drew. Never edit it; write the polished
version to `assets/world_map.svg`. The polishing happens once, while
building: by editing the SVG directly or with a small script in `tools/`,
never at runtime in the game.

- **Borders:** add jitter so they look like real borders. Subdivide each
  border segment and move points by small random offsets from a fixed seed,
  so the result is the same every run. **A border shared by two countries
  must use the exact same jittered line for both**, or there will be gaps
  or overlaps. Coastlines can be a bit rougher than land borders.
- **Lakes:** a few irregular lakes inside the landmasses (water color).
- **Cities:** a dot and label for each starting location (10.3), a star for
  each country's capital, and a few more cities so the map doesn't look
  empty.
- **Other nations:** grey, neutral landmasses or neighbors with fictional
  names, so the three main countries don't float alone.
- **Country labels and a small legend** (blue / red / green / grey).
- **Colors:** keep the color meaning (blue / red / green), but use muted
  shades that fit `THEME_CSS` (no neon), plus an ocean background.
- **Fit for the UI:** a `viewBox` and no fixed `width`/`height`, so CSS
  (`max-width: 100%`) scales it; readable at phone width (375 px), so keep
  minor labels out or larger; a file size under about 200 KB.
- **Show me the result before using it in the game:** render the polished
  SVG to a PNG and save it to `docs/screenshots/world_map_preview.png` so
  I can check it.

### 10.3 The start page and starting locations

- The start page shows the polished map (Drafter `Image` with
  `assets/world_map.svg`) above the company name box.
- **Starting location** (buttons or a SelectBox under the map), each with an
  upside now and a consequence later. City names are placeholders; rename
  freely, but they must match the map labels:

| Location | Bonus | Later consequence |
|---|---|---|
| Port Aldmouth (coast) | +25% procurement | Sanctions hit harder at first (blockade) |
| Concordia (the capital) | +20 starting Government opinion, +market size | Wave 31 attackers arrive faster |
| Ironreach (on the Tokorovka border) | +30% warehouse capacity, cheaper defenses | +threat growth in the war |
| Northhold (far north) | Cheap expansion (-15% item cost) | Smaller market; fewer attackers |

- The map comes back as a small card on the War page, with a line of text
  for each era ("The Libra Federated States now claim…"). Reusing the same
  image is fine; a different map per era is a later idea.

## 11. Load time

- "Load time" here means the time from opening the site to being able to
  play. Measure before changing anything: Pyodide startup (fixed cost),
  importing `main.py`, and running the module-level tests (there are about
  620 `assert_equal` calls, many building whole pages).
- Likely wins: make the page-building route tests cheaper (compare a small
  part of the page, such as the title chip or one card, instead of
  building the entire expected page twice), and avoid work at import time.
  Every route still needs at least one test (assignment rule).
- Report the before and after numbers.

## 12. What not to change

- The assignment rules in CLAUDE.md still apply (routes, pages, inputs,
  tests, docstrings, no globals, `# ADVANCED:` comments).
- Keep `DEBUG_TOOLS` and add debug buttons for every new system (jump to
  minute 20, trigger an event now, give contribution, start Wave 31,
  unlock everything).
