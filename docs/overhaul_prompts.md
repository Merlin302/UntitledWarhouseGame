# Overhaul prompts for Claude Code

**Before Phase 1:**
1. Put `overhaul_spec.md` and `economy_and_content.md` in your repo's
   `docs/` folder.
2. Answer the open decisions table (spec section 0) by editing it.
3. Push and deploy the current working version, so the live site stays
   safe while you rebuild. Don't redeploy until a phase is play-tested.

**Every phase:** start with `/clear` and plan mode (Shift+Tab). After it's
built, play-test, then `/export ai_conversations/overhaul_phaseN.txt`,
commit, and push.

---

## Phase 1: Foundations (tick speed, reveals, events)

```
Overhaul Phase 1. Read docs/overhaul_spec.md sections 0, 1, 3, 4, and 5.4,
and CLAUDE.md. Plan first and wait for my OK.
Build:
1. Tick speed (spec 4): BASE_TICK_MS = 2000 and TICK_SPEED_LEVELS_MS for
   the five Operations Planning research upgrades. Swap the persistent
   Clock safely when the interval changes, so exactly one clock is ever
   running. Check every real-time system (waves, spawns, upkeep, threat)
   still uses tick_interval(state).
2. The progressive reveal system (spec 3): State.unlocked_features,
   is_unlocked(), hiding nav buttons, cards, and chips until unlocked,
   and one email per reveal. Wire up the reveal order; create the
   research rows listed in docs/economy_and_content.md section 4 as
   placeholders with placeholder costs.
3. Nav alerts (spec 3): the nav-alert class (and a gentle pulse for the
   Inbox) when research is available or email is unread, through
   controls_signature (never money).
4. Events and news (spec 5.4): pending_event with a 60-second warning
   headline and a countdown chip, flavor headlines every
   FLAVOR_NEWS_INTERVAL_MS, and isolated random rolls. Event effects can be
   stubs this phase (Phase 2 adds supply events).
Add debug buttons: unlock everything, trigger an event now, set any speed
level. Update CLAUDE.md (the tick interval, the reveal system, events)
and REQUIREMENTS.md. Tests below each function. Commit.
```

## Phase 2: Company economy

```
Overhaul Phase 2. Read docs/overhaul_spec.md sections 2 and 5, and
docs/economy_and_content.md sections 1-3. Plan first.
Build:
1. Four item tracks × 10 tiers (Procurement, Delivery, Warehouse,
   Marketing), named as in economy_and_content.md section 3, tiers
   unlocked by research (tiers 6-10 in wartime only). Placeholder numbers
   that follow the pricing rules (section 2); keep them in the constants
   block.
2. Customers vs loyalty (spec 5.2): market size from Marketing, logistics
   and media acquisitions, and location (stub 0 for now); loyalty as a %
   multiplier shown as "Customer satisfaction".
3. The warehouse as a stockpile (spec 5.3): supply events (port strike,
   fuel shortage, customs raid; war: border closure, rail line struck)
   through the Phase 1 event system, and the Stocking mode toggle.
4. The merged, bolded bonus summary (spec 5.5).
5. The war starts on income per tick ≥ WAR_INCOME_THRESHOLD (and not
   before WAR_EARLIEST_MINUTE), with a warning headline 60 s before. Change
   the sanctions multiplier so the war-start drop is about 50%.
Update CLAUDE.md's game design section, REQUIREMENTS.md, and tests.
Commit.
```

## Phase 3: Business page

```
Overhaul Phase 3. Read docs/overhaul_spec.md section 6. Plan first.
Build: the Research Lab's Peacetime and Wartime columns ("Classified until
war" before the war); locked policies hidden until unlocked (with a
headline); acquisitions reworked: about 4 for sale in peacetime, high-tech
companies whose goods are exempt from sanctions if owned when the war
starts (plus the Corporate HQ hint email before the war), essentials that
pay a bonus only in wartime, wartime companies as now. Bold effects on
research and acquisition cards. Update CLAUDE.md, REQUIREMENTS.md, and
tests. Commit.
```

## Phase 4: Balance simulator

```
Overhaul Phase 4. Read docs/economy_and_content.md section 7. Plan first.
Build tools/balance_sim.py as specified: not imported by main.py and not
deployed. Run it, show me the checkpoint table, and list the 5 constants
that most affect the misses. Do not tune the numbers yourself unless I
ask. Commit.
```

(Now tune the constants yourself and re-run the simulator until it's
close. This costs no AI tokens.)

## Phase 5: War rework

```
Overhaul Phase 5. Read docs/overhaul_spec.md section 9 (not Wave 31 yet)
and docs/economy_and_content.md sections 1 and 6. Plan first.
Build: remove the waiting penalty (repurpose the research and artifacts
that reduced it, and tell me how); threat grows slower and adds attackers
to the next wave (preview shows "+N from threat"; over the cap it adds HP
instead); war contribution (passive from war goods, the wave win bonus,
confiscated defenses add contribution) gating waves 10/20/30; 50%
spillover of leftover altitude damage (decision D1); wave lengths by era.
Update debug tools, CLAUDE.md, REQUIREMENTS.md, and tests. Commit.
```

## Phase 6: Wave 31 and the ending

```
Overhaul Phase 6. Read docs/overhaul_spec.md section 9 (Wave 31). Plan
first.
Build: the lead-up emails after wave 30; the requirements (the contribution
gate, Private Security Charter, owning a bank and a media company), shown
as a checklist on the War page; the Nationalization wave sized by
Government opinion; the win and lose ending screens with stats (play
time, waves won, peak income, artifacts found). Remove the old Epilogue
placeholder. Debug button: jump to Wave 31 with the requirements met.
Update CLAUDE.md, REQUIREMENTS.md, and tests. Commit.
```

## Phase 7: Artifacts

```
Overhaul Phase 7. Read docs/overhaul_spec.md section 7 and
docs/economy_and_content.md section 5. Plan first.
Build: one of each artifact (remove copies; expeditions roll only
unowned ones; "Nothing left to find" when complete), rarity weights 85/13/2,
the catalog grown to about 20 with stats P/D/M/I/W, war effectiveness
feeding defense damage, and merged artifact lines in the bonus summary.
Keep the Organize page's SelectBoxes. Update CLAUDE.md, REQUIREMENTS.md,
and tests. Commit.
```

## Phase 8: Casino

```
Overhaul Phase 8. Read docs/overhaul_spec.md section 8. Plan first.
Build: income-scaled bets (1/5/15 minutes of income); the typing test with
one merged prompt pool, no difficulty choice, and the three anti-paste
measures (user-select: none, zero-width characters in the displayed prompt
only, MAX_HUMAN_WPM); then the new games, Higher or Lower, One-Letter
Wordle (earlier/later hints), Trivia (prewritten questions, RNG
grading), and the Trick Quiz (about 15 original
questions). Each game's scoring is a pure, tested function with its
randomness isolated. Make sure the assignment's input-field requirement
is still met; update REQUIREMENTS.md and CLAUDE.md. Commit.
```

## Phase 9: Country names, map, and starting locations

```
Overhaul Phase 9. Read docs/overhaul_spec.md section 10. Plan first.
1. Rename the countries everywhere (spec 10.1): Libra Federated States
   (us), Union of Tokorovka (enemy), Union of Khamere (friendly; foreign
   gear is made there). Run the tests.
2. Polish my map.svg into assets/world_map.svg as spec 10.2 describes
   (jittered borders with identical shared borders, lakes, cities,
   other nations, legend, muted colors, viewBox, phone width, size under
   200 KB). Don't touch map.svg. Render a preview PNG to
   docs/screenshots/world_map_preview.png and stop so I can check it.
3. After my OK: the start page with the map and the four starting
   locations with their bonuses and later consequences (spec 10.3), and
   the era map card on the War page. Confirm Image shows the SVG on the
   deployed site with our Drafter version.
Update CLAUDE.md, REQUIREMENTS.md, and tests. Commit.
```

## Phase 10: Load time and final audit

```
Overhaul Phase 10. Read docs/overhaul_spec.md sections 11 and 12.
1. Measure load time on the deployed site: Pyodide startup, the main.py
   import, and the module-level tests. Report the numbers, then make the
   expensive route tests cheaper (each route still keeps at least one
   test). Report before and after.
2. Measure the tick on the deployed site in an era-3 wave at the fastest
   speed (spec 4's performance gate).
3. Run the full requirements and code-quality audit from CLAUDE.md and fix
   the failures.
4. Set DEBUG_TOOLS = False only after I confirm. Commit.
```
