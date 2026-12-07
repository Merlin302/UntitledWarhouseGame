# CLAUDE.md — Untitled Warehouse Inc. (CISC-106 Final Project)

You are helping a beginner Python student (CISC-106, University of Delaware)
build their final project: an incremental/idle management game that runs as a
website using the **Drafter** library. The student's professors encouraged
vibecoding, but the student must be able to explain the code in a video and
to a TA. Read this whole file before every task.

## How to work with me

- **Plan before coding.** For every phase, propose a short plan first: the
  dataclasses/fields, routes, and helper functions you will add or change.
  Wait for my OK.
- **Build one phase at a time.** Don't add features I didn't ask for. If you
  think something is missing, suggest it in one line at the end.
- **Keep explanations short.** After each phase, give me: (1) what you built in
  3-5 bullets, (2) a brief explanation of any technique I haven't seen before
  (see "Course concepts" below), (3) how to run and test it, (4) anything I
  should check by playing the game. No long recaps.
- **Save tokens.** Don't re-read or reprint whole files unnecessarily. Make
  targeted edits. Don't paste large code blocks into chat that are already in
  the file.
- **Run the tests** after every change and fix failures before reporting done.
- **Commit** at the end of each phase with a concise, descriptive message
  (e.g. "Add artifact expeditions and grid placement"), never
  "Update main.py".
- **Keep `REQUIREMENTS.md` updated**: a checklist mapping each assignment
  requirement to the exact function/field that satisfies it. I'll use it for my
  video and to double-check before submitting.
- **Keep `docs/advanced_techniques.md` updated**: the running list of
  techniques the course hasn't covered. Explain each technique once, in
  one `# ADVANCED:` comment at the place the list names, and add no
  comment for later uses of the same technique.
- **Keep `docs/playtest_issues.md` updated**: add issues noticed while
  play-testing (yours or mine), and move fixed ones to "Resolved".

## Assignment requirements (missing more than 2 = zero credit)

Site:
- At least 7 routes and at least 5 pages.
- `State` dataclass with at least 4 fields. At least one field is a list (or
  dict) of instances of a second dataclass. At least 4 State fields, including
  that list/dict, must be meaningfully modified in at least one route (not
  constants).
- At least 3 input fields (TextBox, CheckBox, SelectBox, TextArea).
- At least 3 meaningful if statements.
- At least 1 loop that iterates over the list/dict of dataclass instances in a
  meaningful way.
- Legitimate purpose (it's a game — entertainment).
- **No global variables.** Global CONSTANTS (ALL_CAPS, never mutated) are fine.
  Never mutate a global constant list/dataclass — copy it into State instead.
- Must use Drafter.
- Any technique not covered in the course must be explained in a comment or
  docstring.

Code quality (graded by a TA):
- Good, descriptive variable and function names.
- Every route has at least one unit test using Drafter's `assert_equal`, unless
  it uses randomness — then say so in its docstring.
- Lines under 80 characters (hard limit 120).
- Type hints on every function header.
- A docstring as the first line of every function body, in Google format: a
  description, then `Args:` and `Returns:` sections. Leave out `Args:` only if
  the function has no parameters, and `Returns:` only if it returns `None`.
- Each function's `assert_equal` tests go directly below that function, not
  in a separate tests section. Route tests compare the State fields the
  route changes (`route(...).state.money`), not a whole State or Page:
  every test runs when the deployed page loads, and a whole-State
  comparison costs about 15 ms there (overhaul phase 10). Sample data shared by tests goes in the "Test
  helpers" section, above the code that uses it.
- Long functions broken into helper functions.

Repository:
- `set_site_information(...)` called in `main.py`.
- Planning document, a linked demo video, and all AI conversations in the repo
  (I'll handle those; keep a `docs/` and `ai_conversations/` folder ready).

## Course concepts (stick to these when possible)

Covered: variables, int/float/str/bool, arithmetic incl. `//` and `%`,
comparisons, `and`/`or`/`not`, string indexing/slicing, `in`, string methods
(`.split`, `.strip`, `.replace`, `.isdigit`), functions with type hints and
docstrings, `assert_equal` testing, if/elif/else, truthiness, dataclasses,
nested dataclasses, lists, lists of dataclasses, 2D lists, `for` loops,
`range(len(...))`, `enumerate`, `while` loops, `.append`, file reading,
recursion, bubble/insertion sort, linear/binary search, basic dictionaries
(JSON is being covered now). String building with `+` and `str()`.

Not covered (use only when it clearly helps, and mark it with a comment that
starts `# ADVANCED:` plus a 1-2 line plain-English explanation): f-strings,
list comprehensions, lambdas, `random` module functions beyond the basics,
`min`/`max` with keys, Drafter's `Clock`, `Fragment`, `Timer`, CSS/HTML
styling, default dataclass fields via `field(...)`.

Avoid entirely unless I ask: classes with methods, inheritance, decorators
other than `@dataclass` and `@route`, try/except, generators, JavaScript.

## Drafter notes

- Docs: https://drafter-edu.github.io/drafter/ — check the docs (especially
  the Components, Timers, Testing, and Deploy pages) instead of guessing APIs.
- **Drafter's memory (`release_drafter_memory`, first line of `tick`):**
  Drafter keeps a copy of the State after every request and sends each
  State and page to its debug panel (built even when hidden), which
  keeps them all, so memory grows by megabytes per tick and the game
  slows and crashes after 20-30 minutes. The helper clears
  `get_main_server().state.history` and unsubscribes the debug panel's
  `handle_server_event` listener. Keep it as the tick's first call; the
  debug panel shows nothing as a result (it is hidden anyway).
- **The game tick:** use one Drafter `Clock` that calls a `tick` route. The
  tick route updates State and returns a `Fragment` targeting the stats area,
  so the page (and the clock) isn't re-rendered every tick. Per the docs:
  re-rendering a page restarts a non-persistent clock, and a persistent clock
  plus a re-rendered copy can run at the same time. Make sure exactly ONE
  clock is ever ticking, including when the player switches pages. Verify
  this works before building more on top of it.
- Tick interval: `BASE_TICK_MS` = 2000 at the start. Each Operations
  Planning research (`CATEGORY_SPEED`, I-II peacetime, III-V wartime)
  raises `State.speed_level` (`next_speed_level`), and `tick_interval`
  reads `TICK_SPEED_LEVELS_MS[speed_level]` (2.0 -> 1.0 s). Always use
  `tick_interval(state)`, never a hard-coded value: every real-time system
  (waves, spawns, upkeep, opinion drain, threat, events, flavor news) is
  scaled by it. When the interval changes, the route's Page includes
  `build_clock_swap(state)` (`RemovePersistent(GAME_CLOCK_ID)` plus a new
  Clock): Drafter's bridge evicts first, then adopts, so exactly one clock
  ever runs (`buy_research`, `debug_jump`, `debug_set_speed`).
- Keep all code in `main.py` unless you confirm that Drafter's GitHub Pages
  deployment supports importing other local `.py` files.
- No libraries other than Drafter and the Python standard library (`random`,
  `dataclasses`). The site must work when deployed to GitHub Pages.
- Images: use emoji placeholders. Don't generate images.

## Architecture rules

0. **Balance simulator** (`tools/balance_sim.py`, overhaul phase 4): a
   tool, not part of the game (not imported by `main.py`). It imports
   `main.py` with `DRAFTER_SKIP` set, plays with a scripted player
   (`play_turn`; `sim_tick` copies the `tick` route's steps, so keep it
   in step), and prints the checkpoint table of
   `docs/economy_and_content.md` with misses over 30% marked.
   `--sensitivity` raises a few constants by 20% and ranks them. Run:
   `py -3.10 tools/balance_sim.py`. The user tunes the numbers; Claude
   only builds the tool and fixes bugs in it.
0b. **Map polisher** (`tools/polish_map.py`, overhaul phase 9): a build
   tool, not part of the game. It reads `docs/map.svg` (the user's
   drawing; never edit it) and writes `assets/world_map.svg`: borders
   jittered by midpoint displacement seeded from each edge's end points
   (a shared border is computed once, so neighbors meet exactly), lakes,
   cities (capitals, the four starting locations, extras), the neutral
   neighbors Pellucia and Vesk (`neutral_lands`: narrow strips at the
   map's edges sharing Libra's west and east borders), labels, and a
   legend. Run:
   `py -3.10 tools/polish_map.py`; the preview is
   `docs/screenshots/world_map_preview.png` (headless Edge screenshot).
0c. **Spreadsheet export** (`tools/export_spreadsheets.py`): a tool,
   not part of the game. It imports `main.py` like the simulator and
   writes `docs/spreadsheets/weapons_and_gear.csv` (attackers, air
   defenses, air defense research) and `docs/spreadsheets/drop_chances.csv`
   (attacker pick chance per era, artifact find chance), and
   `docs/spreadsheets/artifact_descriptions.csv` (each artifact's rarity,
   bonuses, ability, and description), and `docs/spreadsheets/emails.json`
   (every `EMAIL_ROWS` template). Re-run it after changing
   `ATTACKER_ROWS`, `DEFENSE_ROWS`, `DEFENSE_RESEARCH_BONUSES`,
   `ARTIFACT_ROWS`, `RARITY_WEIGHTS`, or `EMAIL_ROWS`:
   `py -3.10 tools/export_spreadsheets.py`.
1. **All balance numbers are global constants in one block at the top of
   `main.py`** (prices, rates, bonuses, cost growth, tick interval). I will
   tune these later without touching logic.
2. **`make_new_state() -> State`** builds the starting state. Use it in
   `start_server(...)` and in tests, so adding a State field later only means
   editing one place.
3. **Routes stay thin.** Game math lives in small pure helper functions
   (inputs in, value out, no randomness) so they're easy to unit test.
4. **Isolate randomness** in tiny functions (e.g. `roll_rarity()`), so
   everything else stays testable.
5. **Group code by system** with section comments: constants, dataclasses,
   economy, purchases, business (goods/policies), artifacts, casino, page
   helpers, routes. Each future system (research, invest, decisions,
   war, an ending) should be addable without rewriting existing systems.
6. **Shared page helpers**: one helper builds the top navigation bar
   (Company / Business / Artifacts / Casino) and the money display, used by
   every page.
7. **Bounded State, small ticks.** Every list (or dict) stored in State must
   have a maximum size, set by a constant (e.g. `MAX_NEWS_ITEMS`) or by a
   fixed catalog (e.g. one entry per artifact type), and must be trimmed
   wherever it grows. Per-tick work must stay small: `tick` may loop only
   over those bounded lists, must not loop over a player-chosen count, and
   should update `#live_numbers` rather than redraw `#live_area` whenever
   no button has changed. The game runs in the browser (Pyodide), where
   Python is much slower than on a desktop.
8. **UI theme and layout** (see `docs/ui_theme.md` for the full guide).
   - All styling lives in `THEME_CSS` (Theme section of `main.py`), added
     with `add_website_css`. Components get styles only through
     `classes="..."`; no inline styles, no other CSS files.
   - Colors come from the CSS variables at the top of `THEME_CSS` (slate
     top bar, amber accent, light gray page, white cards). Reuse them
     rather than adding new colors.
   - Reuse the existing building blocks: `build_top_bar` (sticky, holds
     nav + money), `build_chip` (one labelled number), `build_card_head`
     plus a `Div(..., classes="card")`, `.page`, `.dashboard`/`.two-col`
     grids, `.buy-row`, `.check-row`, `.button-row`, `.muted`.
   - Money must stay visible on every page (it is the first chip in
     `#live_numbers`). New per-tick numbers go into `#live_numbers` as
     chips; never put buttons there.
   - Action buttons stay on screen even when unaffordable; the route
     refuses the action. `controls_signature` must not depend on money.
     Buy and expedition buttons are gray until affordable: each has a
     `need-` class, `build_afford_marker` (in `#live_numbers`) lists
     the affordable ones, and `build_afford_css` (CSS `:has()`) colors
     them amber, so the tick never redraws a button for money.
   - Keep frequently clicked buttons outside `#live_area` when a page has
     per-tick content besides the top bar (the Company page puts the Buy
     list and Pricing cards in `build_company_controls`, after
     `#live_area`). A tick that redraws `#live_area` replaces every button
     inside it, which can swallow a click in progress. `#live_area` uses
     `display: contents` so the sticky top bar still sticks.
   - Check new pages at phone width (375 px): no sideways scrolling.

## Game design (current understanding — numbers are placeholders)

Theme: "Untitled Warehouse Inc." — an e-commerce warehouse company operating
in the middle of a war (a loose reference to the Russian company Wildberries).
Currency symbol: Ŧ.

**Core loop (every tick):**
1. Stocking: Procurement items buy goods into the warehouse at
   `current_unit_cost` (`UNIT_COST`, x an event's cost multiplier),
   limited by capacity and money. Stocking mode (`State.stockpile_mode`,
   route `set_stocking_mode`, card `build_stocking_controls`):
   "Restock normally" buys only up to what sells (`restock_rate`,
   `current_sell_limit`); "Stockpile" fills the warehouse at full rate.
2. Selling: units sold = the smallest of goods in stock, delivery capacity,
   and customer demand.
   Purchases may spend every last coin: if the warehouse is empty and
   money can't buy one unit, `run_emergency_restock` (after stocking)
   sends `EMERGENCY_RESTOCK_UNITS` free, so the game can't get stuck.
3. Customers vs satisfaction (overhaul phase 2): demand =
   `current_market_size` (customers: `MARKET_SIZE` + Marketing items +
   logistics acquisitions + research + `location_market_bonus`) x
   `State.loyalty` / 100. `loyalty` is shown as
   "Customer satisfaction" (%); it drifts toward
   `calculate_loyalty_target` (markup, policies, media companies).
4. Income = units sold * sale price * (1 + total bonus), where
   sale price = unit cost * markup, and total bonus adds goods-type bonuses,
   artifact bonuses, and policy effects.

**Supply events (overhaul phase 2):** `EVENT_ROWS` columns 8 and 9 are
the stocking multiplier and unit cost multiplier while an event runs
(`event_effect`, `event_stocking_multiplier`, `current_unit_cost`):
port strike and border closure stop stocking, customs raid and rail line
struck halve it, fuel shortage triples the unit cost. The 60 s warning
lets the player switch to Stockpile first.

**Start page and starting locations (overhaul phase 9):** `index` shows
`build_start_content`: the map (`build_world_map`: an `Image` of
`WORLD_MAP_PATH` as a base64 data URL from `world_map_data_url`, because
Drafter turns a plain path into a root link that breaks on GitHub Pages;
Drafter's `open` fetches the file next to the deployed page; checked on a
compiled build served from a subfolder), `build_location_list`, a
`SelectBox("start_location")` (default Concordia), and the company name.
`start_game(company_name, start_location)` calls `apply_start_location`
(`State.start_location`; one-time upsides change State's own copies of
prices). `LOCATION_ROWS` (names match the map labels): Port Aldmouth
(`location_stocking_bonus`; later `blockade_penalty` in
`profit_multiplier` until the first workaround), Concordia (+opinion,
`location_market_bonus`; later `final_wave_duration_ms`), Ironreach
(`warehouse_capacity` x `location_capacity_multiplier`, cheaper
defenses; later `location_threat_increase` through
`effective_threat_reduction`), Northhold (cheaper items, fewer
customers, `trim_wave_rolls` in `generate_next_wave`). `NO_LOCATION`
(no effects) is the new-game default, so tests and the balance
simulator are unaffected. The War page has a map card
(`build_era_map_card`, `era_map_text` per era) beside the shop. Use
`warehouse_capacity(state)`, not `calculate_warehouse_capacity`.

**Company page (main dashboard):** money, goods stocked/sold per tick,
delivery capacity, warehouse capacity %, customer satisfaction, demand
("X of Y customers"), the bonus summary (`build_bonus_summary`: one tag
per stat, merging research, policies, companies, artifacts, goods, and
events; effects in bold), the buy list, the Pricing and Stocking cards,
and a World News feed (a list of recent flavor-text strings).
- Buy list (overhaul phase 2): four tracks x 10 tiers in
  `STARTING_ITEM_ROWS` (indexes 0-39, tier t's Procurement, Delivery,
  Warehouse, Marketing at 4(t-1) to 4(t-1)+3), named as in
  `docs/economy_and_content.md` section 3. Each tier's effect is about
  4.5x the one below and its price 6x (placeholders for the simulator).
  Tier 1 is free; tiers 2-5 need Supply Chain Tier 2-5, tiers 6-10 need
  Wartime Logistics I-V (war research). Marketing adds customers
  (`EFFECT_MARKET`). Index 40 is "Next Generation Corporate
  Organization" (unlocks a policy), 41 the Better Conveyor Belt.
- Each repeat purchase costs more (cost * COST_GROWTH ** owned).
- X1 / X5 / X10 buttons set how many units one Buy click purchases.
- Each row's left edge is colored by track (`item_track_class`:
  procurement, delivery, warehouse, marketing, other; `--track-` CSS
  variables), with a key under the title (`build_track_legend`).
- New items appear only through research (`required_research`), never
  from earnings alone, so a tick never has to redraw the Buy list.
- Increase/lower markup buttons.

**Business page:** checkboxes for which goods types to sell (each adds an
income bonus once its supplier is owned, see Acquisitions; war goods,
including "War Supplies", can only be sold once the war starts:
`is_war_goods_locked` in `set_goods_choices`, a "🔒 Only during a war"
row in `build_goods_row`, and `WAR_GOODS_NEWS` from `start_war`), and checkboxes for policies (each has an upside and a downside, e.g.
unpaid overtime: +stocking, -loyalty, raises strike risk). Strikes (labor
unrest from policies) cause temporary penalties.

**Progressive reveal (overhaul phase 1):** a mechanic's nav button, card,
or chip is hidden until revealed. `State.unlocked_features` holds
`FEATURE_` keys (bounded by `FEATURE_ROWS`: key, name, revealing
research, email); `is_unlocked(state, key)` checks one, and
`unlock_feature` adds it and sends its email once. Order: Research Lab
(`run_reveals`, at `REVEAL_RESEARCH_EARNED`), then research reveals the
Business page (Product Catalog), policies (Corporate Governance Handbook),
acquisitions (Mergers & Acquisitions Desk), the ⏱️ Tick chip (Operations
Planning I), artifacts (Folk Valley Sponsorship), the casino (Corporate
Retreat) (`reveal_for_research`, from `complete_research`). Government
relations (opinion chip, Business card, foreshadowing news) appear after
`FORESHADOW_MS` of play (`State.play_ms`) or at war (`is_government_shown`);
the War button appears with the war (`unlock_feature(state, FEATURE_WAR)`
in `start_war`). `NAV_ROWS` has a feature column (`is_nav_visible`).
Supply Chain Tier 2-5, Wartime Logistics I-V (`CATEGORY_TIER`), and the
Private Security Charter exist as placeholder research rows. Nav alerts:
`nav_classes` adds `nav-alert` to Research (`has_research_alert`) and
`nav-alert nav-pulse` to Inbox (unread mail); both flags are in
`controls_signature`, never money.

**Events and news (overhaul phase 1):** `State.event` is a `GameEvent`
(key, warning_ms_left, active_ms_left; key "" = none; `make_no_event`).
`run_events` (tick) counts `State.ms_until_event` down (first after
`EVENT_FIRST_MS`, then `EVENT_MIN_GAP_MS` after each event ends), then
`schedule_event` posts the warning headline `EVENT_WARNING_MS` ahead;
`begin_event` and `finish_event` post the start/end headlines.
`EVENT_ROWS` (key, emoji, name, length, wartime-only, three headlines);
`event_pool(phase)` picks peace or war events; the only randomness is
`roll_list_item`. `build_event_chips` shows the countdown chip.
`is_event_running(state, key)` is the hook for event effects.
`run_flavor_news` posts a random `flavor_pool` headline every
`FLAVOR_NEWS_INTERVAL_MS` (peace, plus foreshadowing once Government
relations are revealed, or war).

**Research page (its own nav button since overhaul phase 1):** a
"🔬 Research" chip in
`#live_numbers` (`build_research_chips`) counts research that is available
(prerequisite done and unlocked by total_earned; money is ignored, per
rule 8). The Lab has two columns (`build_research_column`): Peacetime
and Wartime (`Research.requires_war`); before the war the Wartime column
only says "Classified until war". Both columns, and the Acquisitions
list, show the cheapest first (`indexes_by_cost`, an insertion sort, on
`research_costs` / `company_costs`). Effects are bold (`.fx`). Each
`Research` (catalog: `RESEARCH_ROWS`) is bought once with money and takes
effect instantly, posting a World News headline. Categories: stat (%
stocking/delivery), equipment (unlocks a buy item), unlock (unlocks a goods
type or policy), world (market size, or a goods type's bonus), workaround
(wins back income lost to sanctions). Buy items,
goods types, and policies have a `required_research` field ("" = none):
locked buy items, goods, and policies are hidden. When a policy becomes
usable, `announce_new_policies` (from `buy_research` and `buy_item`,
comparing `policy_unlock_flags` before and after) posts
`POLICY_UNLOCK_NEWS`; `save_policies` defaults every CheckBox to False.
Research bonuses feed `total_stocking_bonus` / `total_delivery_bonus` (into
`apply_rate_modifiers`), `current_market_size` (into `calculate_demand`), and
`goods_income_bonus` (into `calculate_total_bonus`). The Better
Conveyor Belt uses `EFFECT_DELIVERY_BOOST` (a % per unit).

**Acquisitions (economy rework E1 built; sub-page of Business):** the
government is the antagonist, so success should come from exploiting the
situation, not from free bonuses. A goods type has no income bonus of its
own. `Company` (catalog: `COMPANY_ROWS`, copied into `State.companies`) is
bought once on the Acquisitions page (`acquisitions_page`, `buy_company`,
reached from the "Open Acquisitions" button). Sectors (`SECTOR_`):
supplier (gives its `goods_name` an income bonus: `supplier_bonus` ->
`goods_income_bonus`), logistics (market size: `current_market_size`),
media (loyalty target: `calculate_loyalty_target`), bank (shields part
of each confiscation: `bank_protection`). Advertising research (Canned
Food Jingle Campaign, Influencer Unboxing Program) adds to a goods type's
bonus. Companies with a `required_research` are hidden until it is done;
`Company.requires_war` companies (fleeing foreign owners: Gourmond Foods,
Brunsvik Preserves, ParcelPro, Ozonix, plus Boxly, Libra Today, and
Narodny Savings Bank) only come up for sale once the war starts, so
peacetime offers about four. `Company.kind` (overhaul phase 3,
`COMPANY_`): high-tech (Voltik, Maison Lux) owned when the war starts
become `is_exempt` (`mark_exempt_companies` in `start_war`), so their
goods escape sanctions (`is_goods_exempt` in `is_sanctioned_now`);
Corporate HQ hints at this (`EMAIL_HIGH_TECH_HINT`, sent by
`run_reveals` with the foreshadowing). Essentials (Cleanex, Tushonka,
Gourmond, Brunsvik) pay their supplier bonus only in wartime
(`supplier_bonus` takes the game phase). `company_kind_text` explains
the kind on each card; effects are bold. The Acquire buttons sit outside
`#live_area`.

**Arms bailouts:** some arms makers are failing and must be kept running:
`Company.upkeep` is money per second while owned (`run_company_upkeep` in
the tick; `upkeep_payment` never touches the last `UPKEEP_RESERVE`, so
unpaid upkeep is skipped). Once the Defense Procurement License is done,
Bronik Armor Factory's CEO emails an offer (`EMAIL_BAILOUT_OFFER`, from
`run_email_triggers`). Bronik has a negative `opinion_cost`, so rescuing it
raises opinion, and `acquire_company` then sends the Government's warning
(`EMAIL_BAILOUT_WARNING`, on the first purchase of a company with upkeep).
Zhuzh Drone Works and Kovalev Shell Works have `required_company` =
Bronik (`is_company_for_sale` checks `is_company_owned`), so they only
appear after the rescue, and they cost opinion like other acquisitions.
The Company page shows a "💸 Bailout upkeep" effect tag.

**Wartime food (no free bonus):** Canned Food earns more in wartime only
through what the player buys: the fleeing food suppliers (Gourmond,
Brunsvik) plus war research Dynamic Goods Pricing and Expiry Date
Flexibility Study (both `goods_name` Canned Food). With every Canned Food
supplier and research (`is_food_empire_complete`), Canned Food earns +55%
(comment by `COMPANY_ROWS`, tested) and John Johnson sends the food empire
email (`EMAIL_FOOD_EMPIRE`, from `run_email_triggers`). His crash email
(`EMAIL_CRASH`, sent by `start_war`) advises this, the workarounds, and
minding the Government.

**Government opinion (economy rework E3, reworked):** `State.government_opinion`
(0-100, starts at `STARTING_OPINION`; `change_opinion` clamps it), shown by
the "🏛️ Gov. opinion" chip in `#live_numbers` (warning color below
`LOW_OPINION_WARNING`). It is a second currency and never falls on its
own. Spent on: acquisitions (`Company.opinion_cost`, paid in
`acquire_company`; `can_buy_company` needs enough). Drained by: policies
with `Policy.opinion_drain` per second while active
(`run_policy_opinion_drain` in the tick: Gig Worker Reclassification,
Wartime Price Gouging, Hire Draft Dodgers), and foreign-made buy items
bought during the war (`BuyItem.is_foreign`; `foreign_purchase_opinion_loss`
in `buy_item`). Sanction workarounds cost nothing. Raised by: patriotic
contributions (`make_contribution`; price grows by
`CONTRIBUTION_COST_GROWTH` per `contributions_made`) and, after the Pellucia
Re-Export Corridor, supplying the Government (`toggle_government_supply` sets
`State.supplies_government`; during the war `run_government_supply` hands
over `GOVERNMENT_SUPPLY_UNITS_PER_TICK` units of stock per tick, before
selling, for `OPINION_PER_SUPPLIED_UNIT` each). Both buttons sit in the
Business page's Government Relations card. Below `LOW_OPINION_WARNING`,
the Government sends `EMAIL_LOW_OPINION` once. Every
`CONFISCATION_EVERY_WAVES` waves, `end_wave` calls `confiscate`: it takes
`confiscation_fraction` of money (bigger as opinion falls, shielded by
banks) and `DEFENSE_CONFISCATION_FRACTION` of each air defense
(`confiscate_defenses`), credits war contribution for the defenses'
value (`confiscated_contribution`), posts a headline, and sends
`EMAIL_CONFISCATION` (repeatable).

**Sanctions crash (economy rework E2 built):** from the war's start until
it ends (`finish_war` posts a "sanctions lifted" headline), the profit
on each sale (what it earns above `UNIT_COST`) is multiplied by
`sanctions_multiplier` (`calculate_income`'s `multiplier`); every sale
still earns back `UNIT_COST`, so selling never loses money (an earlier
version cut all revenue, which made each sale lose money and softlocked
the game). The multiplier is `SANCTIONS_INCOME_MULTIPLIER` (0.30, a 70%
cut, so the war-start drop is about 50%) plus
`Research.sanction_recovery` of each completed workaround research
(`CATEGORY_WORKAROUND`, war-only, a chain of five: Third-Country
Supplier Search (`SUPPLIER_SEARCH`), Pellucia Re-Export Corridor
(`PARALLEL_IMPORTS`), Payment Agent Network (`PAYMENT_AGENTS`), Offshore
Holding Structure (`SHELL_COMPANY`), Country-of-Origin Relabeling
(`REBRANDING`); each `WORKAROUND_RECOVERY` = 6%, 30% in total). The
Re-Export Corridor also makes sanctioned goods sellable again
(`is_sanctioned_now`). There is no free wartime goods bonus. Target: about
1.5x pre-war income by the end of the war; every workaround plus the war
goods suppliers gives about 1.16x (at markup 1.5), and artifacts, food
acquisitions, and
policies are meant to make up the rest. The worked example is in a comment
by the constants and is tested below `calculate_income`
(`example_income_ratio`). The Company page shows a
"🚫 Sanctions" effect tag in wartime. `start_war` sends the crash email
(`EMAIL_CRASH`).

**The War (phase W1 built: war economy):** `State.game_phase` goes
peace -> war -> war_over (`PHASE_` constants). The war starts when
last tick's income (`income_last_tick`) reaches
`WAR_INCOME_THRESHOLD`, but not before `WAR_EARLIEST_MS` of play, and
at `WAR_LATEST_MS` of play whatever the income (`is_war_due`). `run_war_countdown` (from `run_war_economy`) then posts
`WAR_WARNING_NEWS` and counts `State.war_warning_ms_left` down from
`WAR_WARNING_MS` (the "⚔️ War in" chip, `build_war_warning_chips`) before
calling `start_war`, which posts headlines. The player's country,
the Libra Federated States (`HOME_COUNTRY`, blue on the map), is the
invader: it begins a "special intervention" in the Union of Tokorovka
(`ENEMY_COUNTRY`, red), and Tokorovka and its friends abroad strike back at
the
warehouse. The economy reflects that: the world sanctions the player's
country, foreign owners flee, and the Government is hostile. In wartime, sanctioned goods
(`GoodsType.is_sanctioned`: Electronics, Imported Luxuries) are shown as
"🚫 Sanctioned" and forced off until the Pellucia Re-Export Corridor is
researched or the war ends, and all income is cut (see Sanctions crash).
Air defense research (`CATEGORY_AIR_DEFENSE`, war-only chain: Radar
Early Warning Net, Interceptor Crew Drills, Electronic Warfare Jammers,
Layered Air Defense Doctrine) raises every air defense's damage by
`DEFENSE_RESEARCH_BONUSES` (`research_defense_bonus`, added in
`boosted_dps`).
War research (`Research.requires_war`): Defense Procurement License
(unlocks the war goods Body Armor and Drone Components), the workarounds,
and the wartime food research (see Wartime food). `war_goods_sold` adds
the war goods' share of each tick's sales (`war_units_sold`).

**Threat and war contribution (overhaul phase 5; the waiting penalty is
gone):** `threat` fills per real second between waves (scaled by the tick
length, x `DEBUG_WAR_SPEED`), faster with more war goods sold, capped at
`MAX_THREAT_PER_SECOND`, and slowed by `threat_growth_reduction` (the
civil defense research Basement Bomb Shelter Program / Siren
Desensitization Training and the placed artifacts Liveleak Footage
Denial Device / Very Loud Motivational Music over the Intercoms
(`DENIAL_DEVICE_ARTIFACT`, `INTERCOM_MUSIC_ARTIFACT`), repurposed from the old penalty; amounts
in `THREAT_GROWTH_REDUCTIONS`, at most `MAX_THREAT_REDUCTION`). Threat
never cuts income: when a wave starts, `threat_extra_attackers` turns it
into `threat x THREAT_ATTACKERS` extra attackers (rolled by
`roll_extra_choices`, added by `add_threat_attackers`); those that don't
fit under `MAX_GENERATED_ATTACKERS` add `THREAT_HP_PER_EXTRA` HP to every
attacker instead. Starting a wave empties the meter. The preview shows
"⚠️ From threat" (`threat_preview_text`). `State.war_contribution` gates
waves 10, 20, 30, and 31 (`CONTRIBUTION_GATE_WAVES` / `CONTRIBUTION_GATES`,
`contribution_gate`, `next_contribution_gate`): each war good sold adds
`contribution_for_sales` = 1 x (1 + `wave_bonus`), where `wave_bonus` is
`WAVE_WIN_BONUS` per wave repelled; the same bonus is added to the income
of every war goods type being sold (`total_goods_income_bonus`, shown as
"🎖️ Waves repelled" in the bonus summary). Confiscated air defense also
adds contribution. `profit_multiplier` is now only sanctions.

**War page (W2 air defense, reworked):** the War nav button appears once
the war starts (badge ⚠️ during a wave). `WAVE_COUNT` = 30 waves in three
eras of `WAVES_PER_ERA` (`era_for_wave`). The player starts every wave with
the "🚨 Start the next wave" button (route `start_next_wave`, in the
Command Post card `build_wave_controls`, outside `#live_area`); it refuses
when `wave_blocker` gives a reason: the briefing email
(`EMAIL_FIRST_WAVE`, sent at `BRIEFING_THREAT`) not yet arrived or unread,
a wave running, or a gated wave whose war contribution is too low.
Boss waves (`is_boss_wave`: 10, 20, 30) need their contribution gate and
are tougher (`BOSS_EXTRA_ATTACKERS`, `BOSS_HP_MULTIPLIER`).
The next wave is generated when the previous one ends (and wave 1 in
`start_war`) and stored in `State.next_wave` (`generate_next_wave`);
between waves the battle board shows it (`build_preview_card`: attacker
counts, spawner warning, threat attackers, contribution gate and
progress); `start_wave` adds the threat attackers, moves it into
`attackers`, and empties the meter. Randomness is isolated
in `roll_wave_choices` (one weighted roll per attacker); `build_wave`
(pure, tested) turns rolls into attackers with `pick_row_index`.
`ATTACKER_ROWS` (columns: era, pick weight, spawn; spoofs of the
defender's and its allies' weapons; enemy names keep designation and
type in English, with a romanized Russian nickname): era 1 converted
light aircraft, TKH-7T "Flapingo" and TP-360 "Garpun" missiles, a rare
KH-SALP "Shtormovoy Oryol", and the Nondescript Truck (spawns 8 FPV
Drones on its first tick, a jump scare); era 2 LoM-16 "Sokol" fighters,
BoG-52M "Nebesny Zamok" bombers, KH-109 "Ognenny Topor" cruise missiles,
9M140 "TAKMS" ballistic missiles, the LoM-130 "Akhilles" cargo plane
(spawner); era 3 KH-185EUV "Dzh-LRSM" stealth cruise missiles, 9M183K
"Strela" hypersonic missiles, the RS-118 "Molokh" ICBM
(spawner; MIRV warheads have weight 0, spawned only). **Spawners:** `run_spawners` (in `run_wave`)
counts down `Attacker.spawn_ms_left` of living spawners; when it runs out,
`spawn_attackers` adds `spawn_count` x `spawn_name`, never past
`MAX_ATTACKERS` (generated waves stop at `MAX_GENERATED_ATTACKERS` to
leave room). `DEFENSE_ROWS` (bought any time, kept between waves, flat
cost): each kind has a domestic and a better foreign version
(`DefenseEquipment.is_foreign`; buying foreign costs
`OPINION_LOSS_PER_FOREIGN_DEFENSE` opinion in `buy_defense`, since the
Government wants the domestic arms industry funded; foreign gear is
made in the Union of Khamere, `FRIENDLY_COUNTRY` (green), with
British-sounding names, labeled `FOREIGN_MADE_TEXT`, also on foreign buy
items via `item_origin_text`): FIM-333 "Skybolt" / Starstruck-N6 HVM
MANPADS, F-29 Block 28+ / Hurricane Tranche 20 fighters, MIN-300
"Grumpy" / SkyDome FSA Mk.19 SAMs; 2 Skybolt MANPADS at the start.
`DefenseEquipment.cost` is the first unit's price: each unit owned
makes the next `DEFENSE_COST_GROWTH` times dearer (`defense_unit_cost`,
used by `can_buy_defense`, `buy_defense`, the shop, and the simulator),
so savings can't simply buy the war. Confiscation values defenses at
the first-unit price. A wave lasts `wave_duration_ms(wave)`:
its era's `ERA_WAVE_DURATION_MS` (45/60/75 s) / `DEBUG_WAR_SPEED` (spawn
timers are sped up too). `run_wave`: each altitude's damage hits the
first living attacker there, leftovers carry over; once every attacker
at an altitude is down, its leftover spills to the other altitudes at
`SPILLOVER_FRACTION` (`spill_damage`, decision D1). Failing a wave (`end_wave` / `apply_raid_damage`): each survivor
destroys stock, adds to `raid_ms_left` (production penalty through
`rate_penalty`), and destroys `ITEMS_LOST_PER_SURVIVOR` Company page items
(at most `MAX_ITEMS_LOST_PER_WAVE`; `lose_company_items` takes from the
repeatable item owned most). On the War page the top bar is not sticky
and `#live_numbers` holds the whole battle board (Drafter 2.1.4 Fragments
update one element); the Command Post and shop sit outside it.
**End of the war (W3, reworked):** when wave `WAVE_COUNT` ends, `end_wave`
sets `State.war_won` (true if that wave was repelled) and calls
`finish_war`: `game_phase` becomes war_over and a ceasefire headline is
posted. The War button becomes "War 📜", and `war_page` then shows
`war_victory_page` or `war_defeat_page` (waves defended, waves that broke
through, war goods sold), with the Wave 31 checklist in `#live_area` and
the Nationalization card (`build_finale_card`) beside the report. The
economy keeps running after the war.

**Wave 31: Nationalization (overhaul phase 6):** phases go war_over ->
finale -> ended (`PHASE_FINALE`, `PHASE_ENDED`). After the ceasefire,
`run_finale_lead_up` (from `run_war_economy`) counts `State.finale_ms` and
sends the lead-up emails at `FINALE_EMAIL_TIMES` (collapse, notice of
intent, John Johnson's PMC advice, final notice), plus `COLLAPSE_NEWS`.
`final_wave_checklist` (shown by `build_finale_checklist`; its flags are
in `controls_signature` on the report page) needs the final notice, the
wave 31 contribution gate, the Private Security Charter, a bank, and a
media company (`owns_sector`); `is_final_wave_ready` checks all. The
route `start_final_wave` (button in the Nationalization card) calls
`begin_final_wave`: `final_wave_size(opinion)` attackers
(`FINAL_WAVE_ATTACKERS` x0.8 at opinion >= `FINALE_HIGH_OPINION`, x1.3
below `FINALE_LOW_OPINION`), rolled by `roll_final_choices` and built by
`build_final_wave` from the `FINAL_ERA` rows of `ATTACKER_ROWS` (the
Government's forces, English names) at
`FINAL_WAVE_HP_MULTIPLIER`, lasting `FINAL_WAVE_DURATION_MS`. When it
ends, `end_wave` calls `finish_final_wave`: `State.ending` is
`ENDING_WON` (keep everything) or `ENDING_LOST` (every company is
nationalized). `war_page` then shows `ending_page` (route): "Untitled
Warehouse Inc. is now the Government" or "You are now a valued employee
of the State Warehouse Directorate", with `ending_stat_lines` (play time,
waves won, `State.peak_income` from the tick, artifacts found). The War
badge becomes 🏁.

**Emails (Inbox page):** `EMAIL_ROWS` is the catalog of templates (trigger
key, sender, subject, body, repeatable). `send_email(state, key)` copies one
into `State.inbox` (newest first, trimmed to `MAX_INBOX_EMAILS`) as an
`Email` (key, sender, subject, body, tick_received, is_read). A template is
sent once unless repeatable; `State.sent_email_keys` remembers what was
sent, even after trimming. Senders: John Johnson (the advisor), Corporate
HQ, the Government. Tone: dry corporate satire. Triggers: welcome
(`start_game`), one per revealed feature (`unlock_feature`), war
(`start_war`, through `unlock_feature`), first wave (`run_intermission`,
when threat reaches `BRIEFING_THREAT`; no wave can be started until it
has arrived and been read: `wave_blocker`), crash (`start_war`), food empire and low opinion
(`run_email_triggers`), first acquisition (`acquire_company`),
confiscation (repeatable; `confiscate`). The nav shows "Inbox (N)" (`inbox_badge`,
part of `controls_signature`; it never depends on money). `inbox_page`
lists emails inside `#live_area`, so new mail appears at once;
`open_email` marks one read and shows it (`PAGE_EMAIL`). New emails: add a
row to `EMAIL_ROWS` and one `send_email` call at the trigger.

**Debug page (🐞 in the nav, hidden when `DEBUG_TOOLS = False`):** buttons
that add money and jump ahead (restart in peace, unlock peacetime research,
start the war, fill the threat meter, start the next wave now, skip to
boss wave 10, skip to the last wave, end the war with a win or a loss,
run a confiscation now, add 50 Government opinion, unlock everything,
trigger an event now, reach the next contribution gate, jump to Wave 31
with its requirements met), plus one button per tick speed
(`debug_set_speed`), for demos and play-testing.

**Artifacts page (gacha, overhaul phase 7):** pay for expeditions
(buttons X1, X5, X10, X100; each expedition costs `EXPEDITION_COST_GROWTH`
(6%) more than the last). The player owns at most one of each of the 31
`ARTIFACT_ROWS` (15 common, 10 rare, 5 legendary, 1 mythic: The Medal,
+10% on every stat; the names come from the user's spreadsheet, and the
last nine rows are military salvage that raises defense damage).
`RARITY_WEIGHTS` add up to 10000: rare 13%, legendary 0.1% (1 in 1000),
mythic 0.01%, common the rest. An expedition finds only unowned
artifacts: `roll_rarity`, then
`available_rarity` moves on to the next rarity with one left (so once
every common and rare is owned, legendaries and the mythic come next), and
`roll_artifact_row` picks among `unowned_rows_of_rarity`.
`expedition_batch_size` shrinks a batch to what is left (`run_expedition`,
`build_expedition_controls`; "Nothing left to find." when all 31 are
owned). Each artifact boosts one or two stats (`STAT_` order:
procurement = stocking, delivery, marketing = customers, income, war =
defense damage; `artifact_stat_bonus`, `total_artifact_bonus(owned,
stat)`), feeding `total_stocking_bonus`, `total_delivery_bonus`,
`current_market_size`, `calculate_total_bonus`, and `boosted_dps` (the
War page and `run_wave`). Legendary abilities: `Artifact.ability`
(`ABILITY_CASINO_WIN` on the Divine Guardians of the Eastern Wind, see
Casino; `has_placed_ability`). Only artifacts placed in the 6x2 grid (12 slots)
count. The bonus summary merges them into one line
(`artifact_summary_effects`). An "Organize" page uses one SelectBox per
slot to choose which owned artifact goes there. Adjacency bonuses come in
a later phase.

**Casino page (overhaul phase 8):** deliberately silly games using
in-game money. `build_game_menu` shows the bet card
(`build_bet_controls`: ▼/▲ buttons, route `change_bet_minutes`, moving
`State.bet_minutes` along `BET_MINUTE_STEPS` with `next_bet_minutes`)
and one card per `GAME_ROWS` game with a "Play for Ŧx" button
(`bet_for_minutes`, `current_bet`, at least `MIN_BET`); every game starts
through the route `start_casino_game(game)` (`bet_refusal`: busy or
`can_place_bet`; `begin_casino_game` deals it). With the Divine
Guardians of the Eastern Wind placed (`ABILITY_CASINO_WIN`), starting a
game opens Divine Sight instead (`begin_divine_sight`;
`State.casino_round` with game `GAME_GUARDIAN` and the odd tile in
`number`, the chosen game in `State.guardian_game`): a
`GUARDIAN_GRID_SIZE` x `GUARDIAN_GRID_SIZE` grid of buttons
(`build_sight_grid`, `sight_tile_classes`, CSS `.sight-0` to `.sight-3`
plus `.sight-odd`), one slightly off-color (`roll_guardian_tile`). Route
`pick_guardian_tile(tile)`: the odd tile wins (`pay_guardian_win`,
x`GUARDIAN_MULTIPLIER`); a wrong one deals the chosen game normally
(`GUARDIAN_MISS_TEXT`). Games:
- Typing test (`State.typing_round`): one prompt pool (`TYPING_PROMPTS`),
  type it (TextArea), reward = bet x accuracy tier x speed tier (real
  seconds: `current_time`; `settle_typing_round` takes the time as an
  argument). Anti-paste: `.prompt` has `user-select: none`, the shown
  prompt gets a zero-width space every `ZERO_WIDTH_EVERY` letters
  (`add_zero_width`; the stored prompt has none), and above
  `MAX_HUMAN_WPM` `calculate_payout` pays nothing ("foul play").
- The other four use `State.casino_round` (`CasinoRound`: game, bet,
  number, guesses; `end_casino_round` pays and clears it). Higher or
  Lower (`settle_higher_lower` with the drawn card; ties lose;
  `higher_lower_payout`, routes `guess_higher_lower`,
  `cash_out_higher_lower`), One-Letter Wordle (TextBox `letter`,
  `settle_letter_guess`, `wordle_hint` earlier/later = binary search,
  `WORDLE_MULTIPLIERS`, route `guess_letter`), Trivia (`TRIVIA_QUESTIONS`,
  graded by `roll_trivia_correct`, route `answer_trivia`), and the
  "97.5% Get This Right" Trick Quiz (`TRICK_QUESTIONS`, 15 original
  questions, route `answer_trick`). Each payout is a pure, tested
  function.

**Later phases (don't build yet, but don't block them):** Invest → Company
upgrades (Admin = tick speed, Input = stocking multiplier, Output = sales
multiplier), more research projects, HOI4-style
decisions (pay a cost now, effect lands N ticks later), more casino games
(pick-a-color pixel game on a code-generated colored grid, AI-image
geoguessr parody), stock market, artifact adjacency bonuses, the war
mechanic's later phases that eventually change
how the game is played (like Universal Paperclips' phases).
