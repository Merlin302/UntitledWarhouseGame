# Demo video guide

A list of the features worth showing, in a suggested order, followed by
how the project meets each assignment requirement. The full list of
every function that satisfies each requirement is in `REQUIREMENTS.md`;
this file picks the best example of each to show on screen.

**Tip:** the 🐞 Debug page skips ahead (add money, unlock everything, start
the war, skip to wave 10 or 30, jump to Wave 31), so each section below
can be shown in under a minute without playing the whole game.

## Part 1: Noteworthy features (suggested order)

### 1. Start page
- A hand-drawn world map, polished by a build tool (`tools/polish_map.py`).
- Pick a starting location (`SelectBox`) and name the company
  (`TextBox`). Each location has an upside now and a downside later
  (`apply_start_location`).

### 2. The core loop (Company page)
- Every tick: procurement buys goods, delivery sells them, and the
  customers and their satisfaction decide how many sell.
- One Drafter `Clock` calls the `tick` route, which returns a `Fragment`
  that updates only the numbers. The buttons are never redrawn, so no
  click is ever lost.
- The Buy list is color-coded by what each item does
  (`item_track_class`).
- Buttons turn amber the moment you can afford them: a hidden marker
  in the live numbers plus CSS `:has()` (`build_afford_marker`,
  `build_afford_css`).
- Markup buttons (more profit per sale against unhappier customers),
  the stocking mode (restock normally or stockpile), and X1/X5/X10 buy
  amounts.
- A softlock guard: if you go broke with an empty warehouse, the
  supplier sends one free unit (`run_emergency_restock`).

### 3. Progressive reveal, research, and email
- Features appear one at a time as you play (`unlock_feature`). Each new
  feature arrives with an email in the Inbox.
- The Research Lab lists projects cheapest first, sorted with insertion
  sort (`indexes_by_cost`). Research unlocks items, goods, policies, and
  whole pages.
- The Inbox has an unread badge, and the nav button pulses for new mail.

### 4. Business and the Government
- Goods checkboxes and policy checkboxes. Policies have upsides and
  downsides; risky ones can cause strikes.
- Acquisitions: buy whole companies (suppliers, logistics, media,
  banks).
- Government opinion works as a second currency: acquisitions cost
  opinion, and patriotic contributions raise it.

### 5. Events and world news
- Supply events (port strike, fuel shortage...) are announced 60 seconds
  ahead, so the player can switch to stockpiling first (`run_events`).
- A world news feed with satirical headlines.

### 6. Artifacts (gacha)
- Expeditions find 31 artifacts in four rarities: common, rare,
  legendary (1 in 1,000), and mythic (1 in 10,000).
- Only artifacts placed in the 6x2 grid count (Organize page, one
  `SelectBox` per slot). Their bonuses are totaled by a loop over
  `state.owned_artifacts` (`total_artifact_bonus`).

### 7. Casino
- Bets are measured in minutes of income, set with ▼/▲ buttons.
- Typing test with anti-paste tricks (unselectable text, hidden
  zero-width spaces, a superhuman-speed "foul play" check).
- One-Letter Wordle, whose earlier/later hints are a binary search.
- Higher or Lower, Trivia, and a trick quiz.
- Divine Sight: with the Divine Guardians artifact placed, find the one
  off-color tile in a 6x6 grid to win.

### 8. The war
- The war starts once income is high enough. Sanctions cut profits,
  and the player wins income back with a five-step sanction-busting
  research chain.
- 30 waves of air defense in three eras. Attackers fly at three
  altitudes, defenses hit each altitude differently, and leftover damage
  spills over.
- Spawners: a cargo plane launches cruise missiles, an ICBM releases
  warheads, and a truck releases 8 FPV drones.
- The threat meter grows while you wait between waves. Boss waves 10, 20,
  and 30 need a war contribution first.
- Domestic gear against better foreign gear that costs Government
  opinion. The Government also confiscates part of your money and
  defenses every few waves.

### 9. Wave 31 and the endings
- After the ceasefire, the Government tries to nationalize the company.
- A checklist (research, a bank, a media company, war contribution) must
  be met first. The final wave's size depends on Government opinion.
- Two endings: you become the Government, or you are nationalized.

### 10. Behind the scenes (good for the code walkthrough)
- About 960 `assert_equal` tests, directly below the functions they
  test.
- Randomness is isolated in tiny `roll_...` functions, so the game math
  stays testable (for example `build_wave` takes its rolls as an
  argument).
- Tools outside the game: a balance simulator (`tools/balance_sim.py`),
  the map polisher, and spreadsheet and email exports
  (`tools/export_spreadsheets.py`).

## Part 2: How the project meets each requirement

| Requirement | How it is met | Best example to show |
|---|---|---|
| At least 7 routes | 45 routes | `buy_item`, `tick`, `run_expedition`, `start_next_wave` |
| At least 5 pages | 15 pages: start, Company, Business, Acquisitions, Research, Artifacts, Organize, Casino, War, victory, defeat, Inbox, opened email, ending, Debug | Click through the nav bar |
| `State` dataclass with at least 4 fields | `State` has 59 fields | The `State` dataclass in `main.py` |
| A State field is a list of a second dataclass | 10 such lists | `State.owned_artifacts: list[Artifact]`, `State.buy_items: list[BuyItem]` |
| At least 4 State fields (incl. the list) changed in routes | Dozens | `buy_item` changes `money` and `buy_items[...].owned`; `raise_markup` changes `markup`; `run_expedition` changes `owned_artifacts`; `tick` changes `loyalty` |
| At least 3 input fields | 2 TextBoxes, 1 TextArea, CheckBoxes, SelectBoxes | Start page `TextBox("company_name")` and `SelectBox("start_location")`; goods and policy CheckBoxes; Organize SelectBoxes; typing test `TextArea` |
| At least 3 meaningful if statements | Hundreds | `buy_item` (can afford?), `run_emergency_restock` (broke and empty?), `finish_final_wave` (won or nationalized?) |
| A loop over the list of dataclasses | Many | `total_artifact_bonus` loops over `state.owned_artifacts`, skips unplaced ones, and totals one stat |
| Legitimate purpose | It's a game (entertainment) | The game itself |
| No global variables | Only ALL_CAPS constants, copied into State by `make_new_state` | The constants block at the top of `main.py` and `make_new_state` |
| Uses Drafter | Routes, components, Clock, Fragment | `start_server(make_new_state())` at the bottom of `main.py` |
| Techniques not covered in class are explained | One `# ADVANCED:` comment per technique | `docs/advanced_techniques.md`, plus the comment in `tick` (Fragment) |
| Every route has a unit test (or says it's random) | Tests directly below each route | `buy_item`'s tests; `run_expedition`'s docstring explains its randomness |
| Descriptive names, type hints, Google docstrings | Every function | Any function, e.g. `total_artifact_bonus` |
| Lines under 80 characters | All of `main.py` | — |
| Long functions broken into helpers | `tick` calls `run_stocking`, `run_selling`, `run_war_economy`... | The `tick` route |
| `set_site_information(...)` | Top of `main.py` | The top of `main.py` |
| Planning document, demo video, AI conversations | `docs/`, `ai_conversations/` | The repo's folders (the video link still needs adding) |
