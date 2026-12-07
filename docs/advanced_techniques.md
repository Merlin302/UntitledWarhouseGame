# Advanced Techniques

A running list of every technique the course hasn't covered. Each technique
used in the project is explained **once**: here, and in one `# ADVANCED:`
comment in `main.py` (at the place named in "Explained at"). Other uses of
the same technique get no extra comment. When a new technique is added,
add a row here and one `# ADVANCED:` comment.

## Used in the project

| # | Technique | What it does (plain English) | Explained at | Also used in |
|---|-----------|------------------------------|--------------|--------------|
| 1 | Drafter site settings (`hide_debug_information`, `set_website_title`, `set_website_framed`) | Hide Drafter's debug panel, name the browser tab, and let the game fill the whole window instead of a small frame. | top of `main.py` | — |
| 2 | `set_browser_history(False)` | Stops Drafter copying each route into the URL, so refreshing the browser can't rerun the `tick` route on a blank page and crash. | top of `main.py` | — |
| 3 | CSS styling (`THEME_CSS`, `add_website_css`, `classes="..."`) | CSS is the language browsers use to style a page. Each rule names a class (like `.card`) and sets its colors, spacing, and layout. Components get those class names through `classes="..."`. `@keyframes` describes an animation (the Inbox button's gentle pulse). | `THEME_CSS` | `add_website_css(THEME_CSS)`, `build_chip` and every page helper (`classes=`) |
| 4 | `Div` / `Span` and `id=` | A `Div` groups components into a block; a `Span` groups them inside one line. An `id` names a `Div` so a `Fragment` can find it and replace just that part. | `build_top_bar` (`#live_numbers`) | every page helper; `#live_area` in each page |
| 5 | `Fragment` | Replaces one element of the page instead of rebuilding the whole page, so the `Clock` isn't restarted and buttons outside it aren't redrawn mid-click. | `tick` | — |
| 6 | `Clock` (persistent) | Calls a route over and over (here `tick`). `persistent=True` keeps it running when the player changes pages. | `build_game_clock` | — |
| 7 | `RemovePersistent` | Stops the persistent `Clock` with a given id, so a new game never has two clocks ticking. | `build_start_content` | `build_clock_swap` (replaces the Clock when the tick speed changes) |
| 8 | `Argument` | Lets a `Button` send an extra value to its route, so one route can serve many buttons. | `build_buy_amount_controls` | `buy_item`, `buy_research`, `buy_company`, `buy_defense`, `run_expedition`, `open_email`, `debug_add_money`, `debug_jump`, `debug_set_speed` buttons |
| 9 | `random.random()` | Gives a decimal from 0 up to (not including) 1; comparing it with a chance (like 0.1) is true that often. | `roll_strike` | — |
| 10 | `random.randint(a, b)` | Picks a whole number from `a` to `b`, including both ends. | `roll_wave_choices` | `roll_rarity`, `roll_artifact_row`, `roll_prompt`, `roll_list_item` |
| 11 | `.lower()` | Returns a copy of a string with every capital letter made lowercase, so "M" and "m" count as the same Wordle guess. (Replaced `.isascii()`, which left with the typed bet box in overhaul phase 8.) | `clean_letter_guess` | — |
| 12 | `.capitalize()` | Returns a copy of a string with its first letter in upper case (`"stat"` → `"Stat"`). | `research_summary` | `build_altitude_summary`, `build_company_row` |
| 13 | Default parameter values (`= False`) | A parameter with `= False` uses `False` when no value is sent. A locked goods type has no CheckBox, so the browser sends nothing for it. | `save_goods` | `save_policies` |
| 14 | List repetition (`[x] * n`) | A list times a number repeats it: `["x"] * 3` is `["x", "x", "x"]`. Used in tests to build long sample lists. | test below `add_news` | tests for `state_after_emails`, `build_wave`, `spawn_attackers` |
| 15 | The `time` module (`time.time()`) | Reads the computer's clock in seconds. Subtracting two readings gives how long something took (here, how long a typing test took). | the `import time` line | `current_time` |
| 16 | Standard library modules in the balance simulator (`os`, `sys`, `io`, `contextlib.redirect_stdout`, `math.log`, `.ljust`) | The tool `tools/balance_sim.py` (not part of the game) finds `main.py`, turns its web server off, hides its test output while loading it, measures misses on a log scale, and pads table columns. | `tools/balance_sim.py` (top) | — |
| 17 | `getattr` / `setattr`, `isinstance`, `.sort(reverse=True)` | Read or write a module's variable by its name (to raise one constant by 20% for a test run), check a value's type, and sort biggest first. Simulator only. | `run_sensitivity` in `tools/balance_sim.py` | `scaled_rows` |
| 18 | Unicode escape `"\u200b"` (zero-width space) | A character that takes up no room on screen but is still part of the text. The shown typing prompt hides one every 3 letters, so pasted text no longer matches. | `ZERO_WIDTH_SPACE` | `add_zero_width` |
| 19 | CSS `user-select: none` | Stops the browser from selecting (and so copying) an element's text. | `build_typing_form` (the rule is in `.prompt` in `THEME_CSS`) | — |
| 20 | Map polisher modules (`re`, `math.dist`, `math.cos`/`sin`, seeded `random.Random(...)`, `os.makedirs`) | Find the polygons' points in the SVG text with a pattern, do the geometry, and make the random jitter repeatable (the same seed gives the same numbers every run). Build tool only, not part of the game. | module docstring of `tools/polish_map.py` | — |
| 21 | `base64.b64encode`, `open(..., "rb")`, `.decode("ascii")`, and a `data:` URL | `"rb"` reads a file as raw bytes; base64 turns any bytes into plain letters and digits (`.decode("ascii")` makes them a `str`), so a whole file (the map) fits inside a `data:image/svg+xml;base64,...` URL that a browser shows like an image file. | `world_map_data_url` | — |
| 22 | The `csv` module and `open(..., "w", encoding="utf-8-sig")` (spreadsheet tool) | `csv.writer(file).writerows(rows)` writes a list of rows as a spreadsheet file that Excel or Google Sheets can open. `"utf-8-sig"` marks the file as UTF-8 so Excel shows the emoji. | `tools/export_spreadsheets.py` (top comment) | — |
| 23 | CSS `:has(...)` selector (branch `affordable-buttons`) | `body:has(.afford-item-3)` matches the page while it contains an element with that class. The tick refreshes a hidden marker in `#live_numbers` listing what the player can afford, and the CSS turns the matching Buy/expedition buttons amber, so no button is ever redrawn. | `afford_selectors` | — |
| 24 | Drafter's server internals (`get_main_server()`, `.state.history`, `.event_bus.subscribers`, `getattr(x, name, "")`) | Drafter keeps a copy of the State after every request and sends a description of each State and page to its (hidden) debug panel, which keeps them all: hundreds of KB per tick, until the browser runs out of memory. The tick clears the copies and removes the debug panel's listener. | `release_drafter_memory` | — |

## On the course's "not covered" list, but not used

f-strings, list comprehensions, lambdas, `min`/`max` with keys, Drafter's
`Timer`, and default dataclass fields (`field(...)`). The project builds
strings with `+` and `str()`, uses plain `for` loops, and calls `min`/`max`
only on two numbers.
