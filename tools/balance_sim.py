"""Balance simulator for Untitled Warehouse Inc. (a tool, not the game).

Plays the game with a scripted player, using the real game math from
main.py, and prints the pacing checkpoints from
docs/economy_and_content.md next to their targets. It is not imported by
main.py and is not deployed.

Run it from the repository folder:
    py -3.10 tools/balance_sim.py
    py -3.10 tools/balance_sim.py --sensitivity

--sensitivity also re-runs the game with a few constants raised by 20%
and ranks the constants by how much they change the misses.

The scripted player, every tick:
- reads every email (so the air defense briefing never blocks a wave);
- sells every goods type it may sell;
- buys every research it can afford, cheapest first;
- acquires every company it can afford (and has the opinion for);
- keeps the markup at the value that earns the most once satisfaction
  settles (checked every MARKUP_CHECK_TICKS ticks);
- buys the best item (most effect per Ŧ) for its bottleneck: stocking,
  delivery, customers, or warehouse space;
- in the war: buys domestic air defense until it can destroy the next
  wave in time ("recommended" defenses), then starts the wave, or starts
  it anyway after WAVE_WAIT_LIMIT_MS of waiting.
It does not use artifacts, the casino, or policies, so it should land
below the checkpoint table's "aggressive" player.

Keep sim_tick in step with the tick route in main.py.
"""
# ADVANCED: os, sys, io, contextlib, and math are standard library modules.
# They point Python at main.py, turn off its web server, hide its test
# output while it loads (redirect_stdout inside a "with" block), and take
# logarithms. .ljust(n) pads text to n characters for the table.
import contextlib
import io
import math
import os
import random
import sys

os.environ["DRAFTER_SKIP"] = "true"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(
    __file__))))
# Drafter opens files (like the world map) relative to the main script,
# so pretend main.py is the script being run.
sys.argv[0] = os.path.join(sys.path[0], "main.py")
with contextlib.redirect_stdout(io.StringIO()):
    import main as game

RANDOM_SEED = 1
MINUTE_MS = 60 * 1000
# Peacetime checkpoints: minute of play -> target income per second.
PEACE_TARGETS = [[0, 7.0], [1, 20.0], [5, 100.0], [10, 1500.0],
                 [15, 9000.0], [20, 45000.0], [25, 135000.0],
                 [30, 360000.0]]
# War checkpoints: minute since the war started -> target income per
# second and target waves done.
WAR_TARGETS = [[0, 180000.0, 0], [15, 390000.0, 5], [30, 780000.0, 10],
               [45, 2100000.0, 15], [60, 4300000.0, 20],
               [75, 12000000.0, 25], [90, 20000000.0, 30]]
MISS_TOLERANCE = 0.30
# The simulation stops after this much play even if the war never ends.
MAX_PLAY_MS = 240 * MINUTE_MS
MARKUP_CHECK_TICKS = 10
MAX_PURCHASES_PER_TICK = 60
WAVE_WAIT_LIMIT_MS = 2 * MINUTE_MS
# Defenses are "recommended" when they could destroy the next wave in
# this fraction of the wave's length.
DEFENSE_SAFETY = 0.8
# Income per tick is averaged over this many ticks for the table.
INCOME_WINDOW_TICKS = 10
# Constants raised by 20% for --sensitivity. Item and research costs are
# scaled as groups.
SENSITIVITY_CONSTANTS = ["UNIT_COST", "COST_GROWTH", "MARKET_SIZE",
                         "SANCTIONS_INCOME_MULTIPLIER",
                         "WAR_INCOME_THRESHOLD", "WORKAROUND_RECOVERY",
                         "MAX_LOYALTY"]
SENSITIVITY_GROUPS = ["item costs", "item effects", "research costs"]
SENSITIVITY_FACTOR = 1.2


def sim_tick(state: game.State) -> None:
    """Run one game tick without building any page.

    Args:
        state: The game state to update.
    """
    interval_ms = game.tick_interval(state)
    state.play_ms = state.play_ms + interval_ms
    game.run_strikes(state)
    game.run_stocking(state)
    game.run_emergency_restock(state)
    game.run_government_supply(state)
    game.run_selling(state)
    state.peak_income = max(state.peak_income, state.income_last_tick)
    game.run_war_economy(state, interval_ms)
    game.run_policy_opinion_drain(state, interval_ms)
    game.run_company_upkeep(state, interval_ms)
    game.run_loyalty_drift(state)
    game.run_reveals(state)
    game.run_events(state, interval_ms)
    game.run_flavor_news(state, interval_ms)
    game.run_email_triggers(state)
    state.tick_count = state.tick_count + 1


def read_all_email(state: game.State) -> None:
    """Mark every email read.

    Args:
        state: The game state to update.
    """
    for email in state.inbox:
        email.is_read = True


def sell_everything(state: game.State) -> None:
    """Sell every goods type the player may sell.

    Args:
        state: The game state to update.
    """
    if not game.is_unlocked(state, game.FEATURE_GOODS):
        return
    choices = []
    for goods in state.goods_types:
        choices.append(True)
    game.set_goods_choices(state, choices)
    state.sells_war_supplies = state.goods_types[3].is_selling


def buy_all_research(state: game.State) -> None:
    """Buy every affordable research, cheapest first.

    Args:
        state: The game state to update.
    """
    bought = True
    while bought:
        bought = False
        best_index = -1
        for index, project in enumerate(state.research):
            if game.can_buy_research(state, index) and (
                    best_index == -1
                    or project.cost < state.research[best_index].cost):
                best_index = index
        if best_index != -1:
            before = game.policy_unlock_flags(state)
            game.complete_research(state, best_index)
            game.announce_new_policies(state, before)
            bought = True


def buy_all_companies(state: game.State) -> None:
    """Acquire every company the player can afford and get approved for.

    Args:
        state: The game state to update.
    """
    for index, company in enumerate(state.companies):
        if (game.is_company_for_sale(company, state.companies,
                                     state.research, state.game_phase)
                and game.can_buy_company(state, index)):
            game.acquire_company(state, index)


def settled_income(state: game.State, markup: float) -> float:
    """Estimate income per tick at a markup once satisfaction settles.

    Args:
        state: The current game state.
        markup: The markup to try.

    Returns:
        The income per tick if every unit in demand (up to delivery and
        stocking) were sold at that markup.
    """
    loyalty = game.calculate_loyalty_target(markup, state.policies,
                                            state.companies)
    units = min(game.effective_delivery_capacity(state),
                game.effective_stocking_rate(state),
                game.calculate_demand(loyalty,
                                      game.current_market_size(state)))
    return game.calculate_income(units, game.calculate_sale_price(markup),
                                 game.calculate_total_bonus(state),
                                 game.profit_multiplier(state))


def choose_markup(state: game.State) -> None:
    """Set the markup that earns the most once satisfaction settles.

    Args:
        state: The game state to update.
    """
    best_markup = state.markup
    best_income = settled_income(state, state.markup)
    markup = game.MIN_MARKUP
    while markup <= game.MAX_MARKUP + 0.001:
        income = settled_income(state, markup)
        if income > best_income:
            best_income = income
            best_markup = markup
        markup = round(markup + game.MARKUP_STEP, 2)
    state.markup = best_markup


def bottleneck_kind(state: game.State) -> str:
    """Find which item track holds sales back the most.

    Args:
        state: The current game state.

    Returns:
        One of the EFFECT_ constants for the four tracks.
    """
    stocking = game.effective_stocking_rate(state)
    delivery = game.effective_delivery_capacity(state)
    demand = game.calculate_demand(state.loyalty,
                                   game.current_market_size(state))
    capacity = game.warehouse_capacity(state)
    if capacity < 2 * min(delivery, demand):
        return game.EFFECT_CAPACITY
    smallest = min(stocking, delivery, demand)
    if smallest == stocking:
        return game.EFFECT_STOCKING
    if smallest == delivery:
        return game.EFFECT_DELIVERY
    return game.EFFECT_MARKET


def best_item_index(state: game.State, kind: str) -> int:
    """Find the visible item of one track with the most effect per Ŧ.

    Args:
        state: The current game state.
        kind: One of the EFFECT_ constants.

    Returns:
        Its index in state.buy_items, or -1 if none is affordable.
    """
    best_index = -1
    best_value = 0.0
    for index, item in enumerate(state.buy_items):
        if (item.effect_kind == kind and not item.is_one_time
                and game.is_item_visible(item, state.research)
                and game.can_afford(item, 1, state.money)):
            value = item.effect_amount / game.item_cost(item, 0)
            if value > best_value:
                best_value = value
                best_index = index
    return best_index


def buy_items(state: game.State) -> None:
    """Buy the best item for the bottleneck until money runs short.

    Args:
        state: The game state to update.
    """
    for purchase in range(MAX_PURCHASES_PER_TICK):
        index = best_item_index(state, bottleneck_kind(state))
        if index == -1:
            return
        item = state.buy_items[index]
        state.money = state.money - game.batch_cost(item, 1)
        item.owned = item.owned + 1
        game.change_opinion(state, -game.foreign_purchase_opinion_loss(
            item, 1, state.game_phase))


def altitude_needs(state: game.State) -> list[float]:
    """Find the damage per second needed at each altitude for next wave.

    Args:
        state: The current game state.

    Returns:
        The needed damage per second against high, medium, and low
        attackers.
    """
    number = state.wave_number + 1
    seconds = game.wave_duration_ms(number) / 1000 * DEFENSE_SAFETY
    # The threat adds attackers (or HP) when the wave starts: scale the
    # stored wave up by the same share.
    size = max(1, len(state.next_wave))
    split = game.threat_extra_attackers(state.threat, size)
    seconds = seconds / ((size + split[0]) / size
                         * (1 + split[1] * game.THREAT_HP_PER_EXTRA))
    needs = [0.0, 0.0, 0.0]
    altitudes = [game.ALTITUDE_HIGH, game.ALTITUDE_MEDIUM,
                 game.ALTITUDE_LOW]
    for attacker in state.next_wave:
        for index in range(3):
            if attacker.altitude == altitudes[index]:
                needs[index] = needs[index] + attacker.hp / seconds
    return needs


def defense_damage(state: game.State) -> list[float]:
    """Add up the owned defenses' damage per second at each altitude.

    Args:
        state: The current game state.

    Returns:
        Damage per second against high, medium, and low attackers.
    """
    damage = [0.0, 0.0, 0.0]
    for defense in state.defenses:
        damage[0] = damage[0] + defense.dps_high * defense.owned
        damage[1] = damage[1] + defense.dps_medium * defense.owned
        damage[2] = damage[2] + defense.dps_low * defense.owned
    return damage


def defense_dps(defense: game.DefenseEquipment, altitude: int) -> float:
    """Find one defense's damage per second at one altitude.

    Args:
        defense: The equipment.
        altitude: 0 for high, 1 for medium, 2 for low.

    Returns:
        Its damage per second there.
    """
    if altitude == 0:
        return defense.dps_high
    if altitude == 1:
        return defense.dps_medium
    return defense.dps_low


def buy_recommended_defenses(state: game.State) -> bool:
    """Buy domestic air defense until the next wave can be destroyed.

    Args:
        state: The game state to update.

    Returns:
        True if the defenses are ready for the next wave.
    """
    needs = altitude_needs(state)
    for purchase in range(MAX_PURCHASES_PER_TICK):
        damage = defense_damage(state)
        missing = -1
        for altitude in range(3):
            if damage[altitude] < needs[altitude] and missing == -1:
                missing = altitude
        if missing == -1:
            return True
        best_index = -1
        best_value = 0.0
        for index, defense in enumerate(state.defenses):
            value = (defense_dps(defense, missing)
                     / game.defense_unit_cost(defense))
            if not defense.is_foreign and value > best_value:
                best_value = value
                best_index = index
        if best_index == -1 or not game.can_buy_defense(state, best_index):
            return False
        defense = state.defenses[best_index]
        state.money = state.money - game.defense_unit_cost(defense)
        defense.owned = defense.owned + 1
    return False


def play_war(state: game.State, waiting_ms: int) -> int:
    """Prepare for and start waves.

    Args:
        state: The game state to update.
        waiting_ms: How long the player has waited since the last wave.

    Returns:
        The new waiting time (0 once a wave starts).
    """
    if state.game_phase != game.PHASE_WAR or game.is_wave_active(state):
        return 0
    ready = buy_recommended_defenses(state)
    if game.wave_blocker(state) == "" and (
            ready or waiting_ms >= WAVE_WAIT_LIMIT_MS):
        game.start_wave(state)
        return 0
    return waiting_ms + game.tick_interval(state)


def play_turn(state: game.State, waiting_ms: int) -> int:
    """Make the scripted player's choices for one tick.

    Args:
        state: The game state to update.
        waiting_ms: How long the player has waited since the last wave.

    Returns:
        The new waiting time.
    """
    read_all_email(state)
    sell_everything(state)
    buy_all_research(state)
    buy_all_companies(state)
    if state.tick_count % MARKUP_CHECK_TICKS == 0:
        choose_markup(state)
    waiting_ms = play_war(state, waiting_ms)
    buy_items(state)
    return waiting_ms


def next_boss_text(state: game.State) -> str:
    """Describe the war contribution against the next gate.

    Args:
        state: The current game state.

    Returns:
        Text like "1500/2000", or "-" with no gate left.
    """
    gate = game.next_contribution_gate(state.wave_number)
    if gate == 0:
        return "-"
    return str(int(state.war_contribution)) + "/" + str(gate)


def make_row(label: str, state: game.State, income: float, target: float,
             target_waves: int) -> list:
    """Build one checkpoint row.

    Args:
        label: The checkpoint's name.
        state: The game state at the checkpoint.
        income: The average income per tick.
        target: The target income per second.
        target_waves: The target waves done (-1 in peacetime).

    Returns:
        [label, income per tick, income per second, tick seconds, waves,
        contribution text, target per second, target waves, ratio].
    """
    seconds = game.tick_interval(state) / 1000
    per_second = income / seconds
    ratio = per_second / target
    return [label, income, per_second, seconds, state.wave_number,
            next_boss_text(state), target, target_waves, ratio]


def run_simulation() -> list:
    """Play one game and collect the checkpoint rows.

    Returns:
        The checkpoint rows (see make_row), in order.
    """
    random.seed(RANDOM_SEED)
    state = game.make_new_state()
    rows = []
    recent_income = []
    peace_index = 0
    war_index = 0
    war_start_ms = -1
    war_reported = False
    waiting_ms = 0
    while state.play_ms < MAX_PLAY_MS and war_index < len(WAR_TARGETS):
        waiting_ms = play_turn(state, waiting_ms)
        sim_tick(state)
        recent_income.append(state.income_last_tick)
        if len(recent_income) > INCOME_WINDOW_TICKS:
            recent_income.pop(0)
        income = sum(recent_income) / len(recent_income)
        if war_start_ms == -1 and state.game_phase != game.PHASE_PEACE:
            war_start_ms = state.play_ms
            rows.append(["(war starts at minute "
                         + str(round(state.play_ms / MINUTE_MS, 1)) + ")"])
        if (peace_index < len(PEACE_TARGETS) and state.play_ms
                >= PEACE_TARGETS[peace_index][0] * MINUTE_MS):
            target = PEACE_TARGETS[peace_index]
            rows.append(make_row("peace " + str(target[0]) + " min", state,
                                 income, target[1], -1))
            peace_index = peace_index + 1
        if war_start_ms != -1 and (state.play_ms - war_start_ms
                                   >= WAR_TARGETS[war_index][0]
                                   * MINUTE_MS):
            target = WAR_TARGETS[war_index]
            rows.append(make_row("war " + str(target[0]) + " min", state,
                                 income, target[1], target[2]))
            war_index = war_index + 1
        if state.game_phase == game.PHASE_WAR_OVER and not war_reported:
            rows.append(["(war over at minute "
                         + str(round(state.play_ms / MINUTE_MS, 1))
                         + " after wave " + str(state.wave_number)
                         + ", won: " + str(state.war_won) + ")"])
            war_reported = True
    if war_start_ms == -1:
        rows.append(["(the war never started in "
                     + str(MAX_PLAY_MS // MINUTE_MS) + " minutes)"])
    return rows


def short_number(value: float) -> str:
    """Write a number compactly, like 1.5k or 2.1M.

    Args:
        value: The number.

    Returns:
        The compact text.
    """
    if value >= 1000000:
        return str(round(value / 1000000, 1)) + "M"
    if value >= 1000:
        return str(round(value / 1000, 1)) + "k"
    return str(round(value, 1))


def print_table(rows: list) -> None:
    """Print the checkpoint table, marking misses.

    Args:
        rows: The rows from run_simulation.
    """
    header = ["checkpoint", "Ŧ/tick", "Ŧ/s", "target Ŧ/s", "tick s",
              "waves", "target", "contribution", "vs target"]
    widths = [14, 9, 9, 11, 7, 6, 7, 18, 12]
    line = ""
    for index in range(len(header)):
        line = line + header[index].ljust(widths[index])
    print(line)
    for row in rows:
        if len(row) == 1:
            print(row[0])
        else:
            target_waves = "-"
            if row[7] >= 0:
                target_waves = str(row[7])
            verdict = str(round(row[8] * 100)) + "%"
            if abs(row[8] - 1) > MISS_TOLERANCE:
                verdict = verdict + " MISS"
            cells = [row[0], short_number(row[1]), short_number(row[2]),
                     short_number(row[6]), str(row[3]), str(row[4]),
                     target_waves, row[5], verdict]
            line = ""
            for index in range(len(cells)):
                line = line + cells[index].ljust(widths[index])
            print(line)


def miss_score(rows: list) -> float:
    """Add up how far every checkpoint is from its target (log scale).

    Args:
        rows: The rows from run_simulation.

    Returns:
        The sum of |log(actual / target)|; 0 would be a perfect match.
        Missing war checkpoints count as a 10x miss each.
    """
    total = 0.0
    count = 0
    for row in rows:
        if len(row) > 1:
            total = total + abs(math.log(max(row[8], 0.000001)))
            count = count + 1
    expected = len(PEACE_TARGETS) + len(WAR_TARGETS)
    return total + (expected - count) * math.log(10)


def scaled_rows(rows: list, column: int, factor: float) -> list:
    """Copy catalog rows with one numeric column scaled.

    Args:
        rows: The catalog rows.
        column: The column to scale.
        factor: What to multiply it by.

    Returns:
        New rows (the originals are not changed).
    """
    new_rows = []
    for row in rows:
        new_row = list(row)
        new_row[column] = new_row[column] * factor
        if isinstance(row[column], int):
            new_row[column] = int(new_row[column])
        new_rows.append(new_row)
    return new_rows


def run_sensitivity(base_score: float) -> None:
    """Rank constants by how much a 20% rise changes the miss score.

    Each run swaps one module constant of main.py for a raised copy and
    puts the original back afterwards.

    Args:
        base_score: The miss score with the constants as they are.
    """
    # ADVANCED: getattr(module, "NAME") reads a module's variable by its
    # name, and setattr writes it; isinstance checks a value's type, and
    # .sort(reverse=True) sorts biggest first.
    results = []
    for name in SENSITIVITY_CONSTANTS:
        original = getattr(game, name)
        setattr(game, name, original * SENSITIVITY_FACTOR)
        score = miss_score(run_simulation())
        setattr(game, name, original)
        results.append([abs(score - base_score), name, score])
    groups = [["item costs", "STARTING_ITEM_ROWS", 2],
              ["item effects", "STARTING_ITEM_ROWS", 4],
              ["research costs", "RESEARCH_ROWS", 4]]
    for group in groups:
        original = getattr(game, group[1])
        setattr(game, group[1], scaled_rows(original, group[2],
                                            SENSITIVITY_FACTOR))
        score = miss_score(run_simulation())
        setattr(game, group[1], original)
        results.append([abs(score - base_score), group[0], score])
    results.sort(reverse=True)
    print()
    print("Sensitivity (+20% each; base miss score "
          + str(round(base_score, 2)) + ", lower is better):")
    for result in results[:5]:
        print("  " + result[1].ljust(30) + "miss score "
              + str(round(result[2], 2)))


def main() -> None:
    """Run the simulation and print the report."""
    rows = run_simulation()
    print_table(rows)
    print()
    print("Miss score (sum of |log(actual/target)|): "
          + str(round(miss_score(rows), 2)))
    if "--sensitivity" in sys.argv:
        run_sensitivity(miss_score(rows))


if __name__ == "__main__":
    main()
