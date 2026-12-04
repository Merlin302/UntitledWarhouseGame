"""Spreadsheet export for Untitled Warehouse Inc. (a tool, not the game).

Reads the catalogs in main.py and writes three CSV spreadsheets (they
open in Excel or Google Sheets) and one JSON file:
- docs/spreadsheets/weapons_and_gear.csv: every attacker, air defense,
  and air defense research, with its numbers.
- docs/spreadsheets/drop_chances.csv: how likely each attacker is to be
  picked in its era, and each artifact on an expedition.
- docs/spreadsheets/artifact_descriptions.csv: every artifact's rarity,
  bonuses, ability, and description.
- docs/spreadsheets/emails.json: every email the game can send (its
  trigger key, sender, subject, body, and whether it can repeat).

It is not imported by main.py and is not deployed. Run it from the
repository folder after changing those catalogs:
    py -3.10 tools/export_spreadsheets.py
"""
# ADVANCED: csv is a standard library module that writes rows of values
# as a spreadsheet file. os, sys, io, and contextlib load main.py quietly,
# as in tools/balance_sim.py. "utf-8-sig" lets Excel show the emoji.
import contextlib
import csv
import io
import json
import os
import sys

os.environ["DRAFTER_SKIP"] = "true"
REPO_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_FOLDER)
# Drafter opens files (like the world map) relative to the main script.
sys.argv[0] = os.path.join(REPO_FOLDER, "main.py")
with contextlib.redirect_stdout(io.StringIO()):
    import main as game

OUTPUT_FOLDER = os.path.join(REPO_FOLDER, "docs", "spreadsheets")
GEAR_FILE = "weapons_and_gear.csv"
CHANCES_FILE = "drop_chances.csv"
ARTIFACTS_FILE = "artifact_descriptions.csv"
EMAILS_FILE = "emails.json"
GEAR_HEADER = ["Kind", "Name", "Emoji", "Made by", "Era", "Cost (Ŧ)",
               "Base HP", "Damage/s high", "Damage/s medium",
               "Damage/s low", "Flies at", "Spawns", "Notes"]
CHANCES_HEADER = ["Table", "Name", "Emoji", "Group", "Weight",
                  "Chance (%)", "Notes"]
# One bonus column per STAT_LABELS entry follows "Rarity".
ARTIFACT_HEADER_START = ["Emoji", "Name", "Rarity"]
ARTIFACT_HEADER_END = ["Ability", "Description"]


def attacker_maker(era: int) -> str:
    """Name who sends attackers of an era.

    Args:
        era: The attacker's era (FINAL_ERA is the Government's final wave).

    Returns:
        The country or force that sends them.
    """
    if era == game.FINAL_ERA:
        return "The Government (Wave 31)"
    return game.ENEMY_COUNTRY + " and allies"


def attacker_gear_row(row: list) -> list:
    """Turn one ATTACKER_ROWS row into a spreadsheet row.

    Args:
        row: The attacker's catalog row.

    Returns:
        The values in GEAR_HEADER order.
    """
    spawns = ""
    if row[7] != "":
        spawns = (str(row[8]) + " x " + row[7] + " after "
                  + str(row[9] / 1000) + " s")
    notes = ""
    if row[6] == 0:
        notes = "Only appears when spawned"
    return ["Attacker", row[0], row[1], attacker_maker(row[5]), row[5], "",
            row[4], "", "", "", row[2] + " / " + row[3], spawns, notes]


def defense_gear_row(row: list) -> list:
    """Turn one DEFENSE_ROWS row into a spreadsheet row.

    Args:
        row: The air defense's catalog row.

    Returns:
        The values in GEAR_HEADER order.
    """
    maker = game.HOME_COUNTRY + " (domestic)"
    notes = ""
    if row[7]:
        maker = game.FRIENDLY_COUNTRY + " (foreign)"
        notes = ("Costs " + str(game.OPINION_LOSS_PER_FOREIGN_DEFENSE)
                 + " Government opinion")
    if row[6] > 0:
        notes = "The company starts with " + str(row[6])
    return ["Air defense", row[0], row[1], maker, "", row[2], "", row[3],
            row[4], row[5], "", "", notes]


def defense_research_gear_rows() -> list:
    """Build one spreadsheet row per air defense research project.

    Returns:
        A list of rows in GEAR_HEADER order.
    """
    rows = []
    for research_row in game.RESEARCH_ROWS:
        name = research_row[0]
        if name in game.DEFENSE_RESEARCH_BONUSES:
            bonus = game.DEFENSE_RESEARCH_BONUSES[name]
            needs = "available once the war starts"
            if research_row[10] != game.NO_REQUIREMENT:
                needs = "needs " + research_row[10]
            rows.append(["Air defense research", name, research_row[1],
                         "Research Lab (wartime)", "", research_row[4], "",
                         "", "", "", "", "",
                         "+" + str(round(bonus * 100)) + "% damage of every "
                         + "air defense; " + needs])
    return rows


def gear_rows() -> list:
    """Build every row of the weapons and gear spreadsheet.

    Returns:
        The header, then attackers, air defenses, and defense research.
    """
    rows = [GEAR_HEADER]
    for row in game.ATTACKER_ROWS:
        rows.append(attacker_gear_row(row))
    for row in game.DEFENSE_ROWS:
        rows.append(defense_gear_row(row))
    return rows + defense_research_gear_rows()


def attacker_chance_rows(era: int) -> list:
    """Build the pick chance of each attacker in one era.

    Args:
        era: The era (1-3, or FINAL_ERA).

    Returns:
        One row per attacker of that era, in CHANCES_HEADER order.
    """
    era_rows = game.attacker_rows_for_era(era)
    total = game.total_pick_weight(era_rows)
    rows = []
    for row in era_rows:
        chance = round(row[6] * 100 / total, 1)
        rows.append(["Attacker pick", row[0], row[1], "Era " + str(era),
                     row[6], chance, "Each attacker in a wave is one pick"])
    return rows


def rarity_count(rarity: str) -> int:
    """Count the artifacts of one rarity.

    Args:
        rarity: One of the RARITY_ constants.

    Returns:
        How many ARTIFACT_ROWS have that rarity.
    """
    count = 0
    for row in game.ARTIFACT_ROWS:
        if row[2] == rarity:
            count = count + 1
    return count


def artifact_chance_rows() -> list:
    """Build each artifact's chance to be the next find.

    Assumes none are owned yet: a found artifact is never found again, so
    the chances of the rest rise as the collection grows.

    Returns:
        One row per artifact, in CHANCES_HEADER order.
    """
    total = game.total_rarity_weight()
    rows = []
    for row in game.ARTIFACT_ROWS:
        weight = 0
        for rarity_row in game.RARITY_WEIGHTS:
            if rarity_row[0] == row[2]:
                weight = rarity_row[1]
        chance = round(weight * 100 / total / rarity_count(row[2]), 2)
        rows.append(["Artifact find", row[1], row[0], row[2], weight,
                     chance, "With none owned yet"])
    return rows


def chance_rows() -> list:
    """Build every row of the chances spreadsheet.

    Returns:
        The header, then attacker picks for each era, then artifacts.
    """
    rows = [CHANCES_HEADER]
    for era in range(1, game.FINAL_ERA + 1):
        rows = rows + attacker_chance_rows(era)
    return rows + artifact_chance_rows()


def artifact_rows() -> list:
    """Build every row of the artifact descriptions spreadsheet.

    Returns:
        The header, then one row per ARTIFACT_ROWS entry: emoji, name,
        rarity, each stat's bonus in % (blank if none), the ability
        text, and the description.
    """
    stat_headers = []
    for label in game.STAT_LABELS:
        stat_headers.append("+% " + label)
    rows = [ARTIFACT_HEADER_START + stat_headers + ARTIFACT_HEADER_END]
    for row in game.ARTIFACT_ROWS:
        values = [row[0], row[1], row[2]]
        for bonus in row[3]:
            if bonus == 0:
                values.append("")
            else:
                values.append(round(bonus * 100))
        ability = ""
        if row[5] == game.ABILITY_CASINO_WIN:
            ability = game.CASINO_WIN_TEXT
        if row[1] in game.THREAT_GROWTH_REDUCTIONS:
            ability = ("Slows the threat meter by "
                       + str(round(game.THREAT_GROWTH_REDUCTIONS[row[1]]
                                   * 100)) + "%")
        rows.append(values + [ability, row[4]])
    return rows


def write_rows(file_name: str, rows: list) -> None:
    """Write rows to a CSV file in OUTPUT_FOLDER.

    Args:
        file_name: The file's name.
        rows: The rows, header first.
    """
    path = os.path.join(OUTPUT_FOLDER, file_name)
    with open(path, "w", newline="", encoding="utf-8-sig") as sheet:
        csv.writer(sheet).writerows(rows)
    print("Wrote " + path + " (" + str(len(rows) - 1) + " rows)")


def email_entries() -> list:
    """Build one dictionary per EMAIL_ROWS template.

    Returns:
        A list of dictionaries with the email's trigger key, sender,
        subject, body, and whether it can be sent more than once.
    """
    entries = []
    for row in game.EMAIL_ROWS:
        entries.append({"trigger": row[0], "sender": row[1],
                        "subject": row[2], "body": row[3],
                        "repeatable": row[4]})
    return entries


def write_json(file_name: str, entries: list) -> None:
    """Write a list as a readable JSON file in OUTPUT_FOLDER.

    Args:
        file_name: The file's name.
        entries: The values to write.
    """
    path = os.path.join(OUTPUT_FOLDER, file_name)
    with open(path, "w", encoding="utf-8") as json_file:
        # indent makes it readable; ensure_ascii=False keeps the emoji.
        json.dump(entries, json_file, indent=2, ensure_ascii=False)
    print("Wrote " + path + " (" + str(len(entries)) + " entries)")


def main() -> None:
    """Write every spreadsheet and the emails file."""
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    write_rows(GEAR_FILE, gear_rows())
    write_rows(CHANCES_FILE, chance_rows())
    write_rows(ARTIFACTS_FILE, artifact_rows())
    write_json(EMAILS_FILE, email_entries())


main()
