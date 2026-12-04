import base64
import random
# ADVANCED: The time module reads the computer's clock (see current_time).
import time
from dataclasses import dataclass
from drafter import *


# ADVANCED: These Drafter settings hide the debug panel, name the browser tab,
# and let the game fill the whole window instead of a small frame.
hide_debug_information()
set_website_title("Untitled Warehouse Inc.")
set_website_framed(False)
# ADVANCED: Stops Drafter copying each route into the URL. Otherwise a browser
# refresh would rerun the "tick" route on a blank page and crash.
set_browser_history(False)
set_site_information(
    author="Merlin302",
    description="An incremental warehouse management game.",
    sources=["Drafter documentation"],
    planning=["docs/"],
    links=[],
)


# ---------------------------------------------------------------------------
# Constants: every balance number lives here
# ---------------------------------------------------------------------------

CURRENCY_SYMBOL = "Ŧ"
DEFAULT_COMPANY_NAME = "Untitled Warehouse Inc."

# The id shared by the one persistent Clock and its RemovePersistent.
GAME_CLOCK_ID = "game_clock"
# The tick lasts BASE_TICK_MS at the start, the slowest it ever runs. Each
# Operations Planning research (CATEGORY_SPEED) moves State.speed_level one
# step along TICK_SPEED_LEVELS_MS (level 0 is BASE_TICK_MS). A Clock needs
# whole milliseconds.
BASE_TICK_MS = 2000
TICK_SPEED_LEVELS_MS = [BASE_TICK_MS, 1800, 1600, 1400, 1200, 1000]

STARTING_MONEY = 200.0
UNIT_COST = 15

STARTING_MARKUP = 1.5
MARKUP_STEP = 0.1
MIN_MARKUP = 1.0
MAX_MARKUP = 5.0

BASE_STOCKING_RATE = 1
BASE_DELIVERY_CAPACITY = 1
BASE_WAREHOUSE_CAPACITY = 20

# Customers: the market size before Marketing items, research, logistics
# companies, and the starting location. Demand is market size x customer
# satisfaction (loyalty) / 100.
MARKET_SIZE = 4

# Starting locations (overhaul phase 9). The names match the map labels.
# NO_LOCATION (no effects) is only used before the player chooses.
NO_LOCATION = ""
LOCATION_PORT = "Port Aldmouth"
LOCATION_CAPITAL = "Concordia"
LOCATION_BORDER = "Ironreach"
LOCATION_NORTH = "Northhold"
# Each row: location, emoji, its upside now, and its consequence later.
LOCATION_ROWS = [
    [LOCATION_PORT, "⚓", "On the coast: +25% stocking.",
     "Blockade: in the war, sanctions cut 10% more profit until your "
     "first sanctions workaround."],
    [LOCATION_CAPITAL, "🏛️", "The capital: +20 Government opinion and "
     "+3 customers.", "Wave 31 reaches the capital first: 25% less time "
     "to stop it."],
    [LOCATION_BORDER, "🏭", "On the Tokorovka border: +30% warehouse "
     "capacity and 20% cheaper air defense.",
     "In the war, threat fills 25% faster."],
    [LOCATION_NORTH, "🏔️", "Far north: Buy list items cost 15% less.",
     "1 fewer customer, but waves bring 20% fewer attackers."],
]
PORT_STOCKING_BONUS = 0.25
PORT_BLOCKADE_PENALTY = 0.10
CAPITAL_OPINION_BONUS = 20.0
CAPITAL_MARKET_BONUS = 3
CAPITAL_FINAL_WAVE_TIME = 0.75
BORDER_CAPACITY_BONUS = 0.30
BORDER_DEFENSE_PRICE = 0.80
BORDER_THREAT_INCREASE = 0.25
NORTH_ITEM_PRICE = 0.85
NORTH_MARKET_PENALTY = -1
NORTH_ATTACKER_FRACTION = 0.8
# The polished map (made by tools/polish_map.py), shown on the start page
# and the War page.
WORLD_MAP_PATH = "assets/world_map.svg"
STARTING_LOYALTY = 50.0
MIN_LOYALTY = 0.0
MAX_LOYALTY = 100.0
BASE_LOYALTY_TARGET = 60.0
# Loyalty target lost for each 1.0 of markup above MIN_MARKUP.
MARKUP_LOYALTY_PENALTY = 20.0
# Each tick, loyalty moves this fraction of the way to its target.
LOYALTY_DRIFT_FRACTION = 0.1

COST_GROWTH = 1.15
BUY_AMOUNTS = [1, 5, 10]
# The two stocking modes (State.stockpile_mode), sent by their buttons.
STOCKING_NORMAL = "normal"
STOCKING_STOCKPILE = "stockpile"
STARTING_BUY_AMOUNT = 1

EFFECT_STOCKING = "stocking"
EFFECT_DELIVERY = "delivery"
# Marketing items add customers (market size).
EFFECT_MARKET = "market"
EFFECT_CAPACITY = "capacity"
EFFECT_UNLOCK = "unlock"
# Each owned unit adds effect_amount percent to delivery capacity.
EFFECT_DELIVERY_BOOST = "delivery boost"

# Research names, used by the rows that require them.
LEAN_PROCUREMENT = "Lean Procurement"
ROUTE_OPTIMIZATION = "Route Optimization Software"
PICKUP_TRUCK_STUDY = "Pickup Truck Feasibility Study"
CONVEYOR_RESEARCH = "Conveyor Belt R&D"
IMPORT_LICENSES = "Import Licenses"
LABOR_CONSULTANCY = "Labor Relations Consultancy"
SOUP_JINGLE = "Canned Food Jingle Campaign"
UNBOXING_PROGRAM = "Influencer Unboxing Program"
DEFENSE_LICENSE = "Defense Procurement License"
DYNAMIC_PRICING = "Dynamic Goods Pricing"
EXPIRY_STUDY = "Expiry Date Flexibility Study"
MARKETING_PLAYBOOK = "Social Media Playbook"
ZONING_PERMIT = "Warehouse Zoning Permit"
RESTRUCTURING_STUDY = "Corporate Restructuring Study"
# The five sanction-busting steps (CATEGORY_WORKAROUND), in order.
SUPPLIER_SEARCH = "Third-Country Supplier Search"
PARALLEL_IMPORTS = "Pellucia Re-Export Corridor"
PAYMENT_AGENTS = "Payment Agent Network"
SHELL_COMPANY = "Offshore Holding Structure"
REBRANDING = "Country-of-Origin Relabeling"
# Air defense research (CATEGORY_AIR_DEFENSE, DEFENSE_RESEARCH_BONUSES).
RADAR_NET = "Radar Early Warning Net"
CREW_DRILLS = "Interceptor Crew Drills"
EW_JAMMERS = "Electronic Warfare Jammers"
LAYERED_DOCTRINE = "Layered Air Defense Doctrine"
SHELTER_RESEARCH = "Basement Bomb Shelter Program"
SIREN_RESEARCH = "Siren Desensitization Training"
# Research that reveals a new mechanic (see FEATURE_ROWS).
PRODUCT_CATALOG = "Product Catalog"
GOVERNANCE_HANDBOOK = "Corporate Governance Handbook"
MERGERS_DESK = "Mergers & Acquisitions Desk"
MUSEUM_SPONSORSHIP = "Museum Sponsorship"
CORPORATE_RETREAT = "Corporate Retreat"
# Operations Planning I-V each make the tick faster (CATEGORY_SPEED).
OPERATIONS_PLANNING_1 = "Operations Planning I"
OPERATIONS_PLANNING_2 = "Operations Planning II"
OPERATIONS_PLANNING_3 = "Operations Planning III"
OPERATIONS_PLANNING_4 = "Operations Planning IV"
OPERATIONS_PLANNING_5 = "Operations Planning V"
# Each unlocks the next tier of every item track (CATEGORY_TIER).
SUPPLY_CHAIN_2 = "Supply Chain Tier 2"
SUPPLY_CHAIN_3 = "Supply Chain Tier 3"
SUPPLY_CHAIN_4 = "Supply Chain Tier 4"
SUPPLY_CHAIN_5 = "Supply Chain Tier 5"
WARTIME_LOGISTICS_1 = "Wartime Logistics I"
WARTIME_LOGISTICS_2 = "Wartime Logistics II"
WARTIME_LOGISTICS_3 = "Wartime Logistics III"
WARTIME_LOGISTICS_4 = "Wartime Logistics IV"
WARTIME_LOGISTICS_5 = "Wartime Logistics V"
# Needed before the final wave can start.
PRIVATE_SECURITY = "Start Private Military Company"
NO_REQUIREMENT = ""

# Each row: name, emoji, base cost, effect kind, effect amount, whether
# it is a one-time buy, the research it requires (NO_REQUIREMENT if none),
# and whether it is foreign-made (buying it during the war lowers the
# Government's opinion). New items only ever appear through research,
# which the player buys with a click, so a tick never has to redraw the
# Buy list.
#
# Four tracks of ten tiers: Procurement (goods stocked per tick), Delivery
# (goods delivered per tick), Warehouse (capacity), and Marketing
# (customers). Tiers 2-5 are unlocked by Supply Chain research and tiers
# 6-10 by Wartime Logistics research. Pricing rule: each tier's effect per
# unit is about 4.5x the tier below, and its first unit costs about 6x the
# tier below's first unit. Repeat units cost COST_GROWTH more each, so
# once a few are owned, the next tier is the better deal.
STARTING_ITEM_ROWS = [
    # Tier 1
    ["Intern With a Clipboard", "📋", 40.0, EFFECT_STOCKING, 1, False,
     NO_REQUIREMENT, False],
    ["Bicycle Courier", "🚲", 30.0, EFFECT_DELIVERY, 1, False,
     NO_REQUIREMENT, False],
    ["Rented Garage", "🏚️", 25.0, EFFECT_CAPACITY, 20, False,
     NO_REQUIREMENT, False],
    ["Flyers on Lampposts", "📄", 50.0, EFFECT_MARKET, 3, False,
     NO_REQUIREMENT, False],
    # Tier 2
    ["Procurement Agent", "🧑‍💼", 240.0, EFFECT_STOCKING, 5, False,
     SUPPLY_CHAIN_2, False],
    ["Fordov Delivery Van", "🚐", 180.0, EFFECT_DELIVERY, 5, False,
     SUPPLY_CHAIN_2, False],
    ["Warehouse Expansion", "🏗️", 150.0, EFFECT_CAPACITY, 90, False,
     SUPPLY_CHAIN_2, False],
    ["Short Form Marketing Campaign", "📱", 300.0, EFFECT_MARKET, 14, False,
     SUPPLY_CHAIN_2, False],
    # Tier 3
    ["Bulk Buying Desk", "🗄️", 1440.0, EFFECT_STOCKING, 20, False,
     SUPPLY_CHAIN_3, False],
    ["Upgraded Pickup Truck", "🛻", 1080.0, EFFECT_DELIVERY, 20, False,
     SUPPLY_CHAIN_3, True],
    ["Pallet Racking", "🪜", 900.0, EFFECT_CAPACITY, 400, False,
     SUPPLY_CHAIN_3, False],
    ["Paid Product Reviews", "⭐", 1800.0, EFFECT_MARKET, 60, False,
     SUPPLY_CHAIN_3, False],
    # Tier 4
    ["Wholesale Liaison Office", "🏬", 8640.0, EFFECT_STOCKING, 90, False,
     SUPPLY_CHAIN_4, False],
    ["Kamazov Box Truck", "🚚", 6480.0, EFFECT_DELIVERY, 90, False,
     SUPPLY_CHAIN_4, False],
    ["Climate-Controlled Wing", "❄️", 5400.0, EFFECT_CAPACITY, 1800, False,
     SUPPLY_CHAIN_4, False],
    ["Loyalty Card Program", "💳", 10800.0, EFFECT_MARKET, 270, False,
     SUPPLY_CHAIN_4, False],
    # Tier 5
    ["Automated Supplier Portal", "🖥️", 51840.0, EFFECT_STOCKING, 400,
     False, SUPPLY_CHAIN_5, False],
    ["Regional Rail Car", "🚃", 38880.0, EFFECT_DELIVERY, 400, False,
     SUPPLY_CHAIN_5, False],
    ["Regional Fulfillment Center", "🏭", 32400.0, EFFECT_CAPACITY, 8000,
     False, SUPPLY_CHAIN_5, False],
    ["Prime-Time TV Spot", "📺", 64800.0, EFFECT_MARKET, 1200, False,
     SUPPLY_CHAIN_5, False],
    # Tier 6 (wartime)
    ["Grey Import Broker", "🕶️", 311040.0, EFFECT_STOCKING, 1800, False,
     WARTIME_LOGISTICS_1, False],
    ["Armored Fordov Van", "🚓", 233280.0, EFFECT_DELIVERY, 1800, False,
     WARTIME_LOGISTICS_1, False],
    ["Bomb Shelter Storage", "🧱", 194400.0, EFFECT_CAPACITY, 36000, False,
     WARTIME_LOGISTICS_1, False],
    ["Patriotic Packaging", "🎁", 388800.0, EFFECT_MARKET, 5400, False,
     WARTIME_LOGISTICS_1, False],
    # Tier 7
    ["Third-Country Re-Export Hub", "🌐", 1866240.0, EFFECT_STOCKING, 8000,
     False, WARTIME_LOGISTICS_2, False],
    ["Requisitioned Tractor Convoy", "🚜", 1399680.0, EFFECT_DELIVERY, 8000,
     False, WARTIME_LOGISTICS_2, False],
    ["Abandoned Metro Station", "🚇", 1166400.0, EFFECT_CAPACITY, 160000,
     False, WARTIME_LOGISTICS_2, False],
    ["State TV Product Placement", "📡", 2332800.0, EFFECT_MARKET, 24000,
     False, WARTIME_LOGISTICS_2, False],
    # Tier 8
    ["Shadow Fleet Charter", "🚢", 11197440.0, EFFECT_STOCKING, 36000,
     False, WARTIME_LOGISTICS_3, False],
    ["Unmarked Cargo Plane", "🛩️", 8398080.0, EFFECT_DELIVERY, 36000,
     False, WARTIME_LOGISTICS_3, False],
    ["Decommissioned Missile Silo", "🕳️", 6998400.0, EFFECT_CAPACITY,
     720000, False, WARTIME_LOGISTICS_3, False],
    ['"Support Our Troops" Bundle', "🎖️", 13996800.0, EFFECT_MARKET,
     108000, False, WARTIME_LOGISTICS_3, False],
    # Tier 9
    ["Sanctioned Goods Laundromat", "🫧", 67184640.0, EFFECT_STOCKING,
     160000, False, WARTIME_LOGISTICS_4, False],
    ['"Humanitarian" Corridor Truck', "🚛", 50388480.0, EFFECT_DELIVERY,
     160000, False, WARTIME_LOGISTICS_4, False],
    ["Mountain Bunker Complex", "⛰️", 41990400.0, EFFECT_CAPACITY, 3200000,
     False, WARTIME_LOGISTICS_4, False],
    ["Mandatory Workplace Catalog", "📚", 83980800.0, EFFECT_MARKET, 480000,
     False, WARTIME_LOGISTICS_4, False],
    # Tier 10
    ['"Ministry Supply Quota"', "📜", 403107840.0, EFFECT_STOCKING, 720000,
     False, WARTIME_LOGISTICS_5, False],
    ["Dual-Use Drone Swarm", "🐝", 302330880.0, EFFECT_DELIVERY, 720000,
     False, WARTIME_LOGISTICS_5, False],
    ['"Strategic Reserve"', "🏦", 251942400.0, EFFECT_CAPACITY, 14400000,
     False, WARTIME_LOGISTICS_5, False],
    ["Anthem Jingle (Sung by a Choir of Interns)", "🎤", 503884800.0,
     EFFECT_MARKET, 2160000, False, WARTIME_LOGISTICS_5, False],
    # Extras outside the tracks
    ["Next Generation Corporate Organization", "🏢", 2000.0, EFFECT_UNLOCK, 1,
     True, RESTRUCTURING_STUDY, False],
    ["Better Conveyor Belt", "⚙️", 600.0, EFFECT_DELIVERY_BOOST, 5, False,
     CONVEYOR_RESEARCH, True],
]

STARTING_NEWS = [
    "Local warehouse opens; neighbors report increased forklift noise.",
    "Economists agree that boxes remain popular.",
    "Front line reported to be 'somewhere over there'.",
]
MAX_NEWS_ITEMS = 8

# Which page is showing, so the tick refreshes the right content.
PAGE_COMPANY = "company"
PAGE_BUSINESS = "business"
PAGE_ARTIFACTS = "artifacts"
PAGE_ORGANIZE = "organize"
PAGE_RESEARCH = "research"

HOUSEHOLD_GOODS = "Household Goods"
CANNED_FOOD = "Canned Food"
ELECTRONICS = "Electronics"
WAR_SUPPLIES = "War Supplies"
IMPORTED_LUXURIES = "Imported Luxuries"
BODY_ARMOR = "Body Armor"
DRONE_COMPONENTS = "Drone Components"

# Each row: name, emoji, CheckBox name (must match a save_goods parameter),
# the research it requires, whether it is a war good, and whether wartime
# sanctions ban it. A goods type has no income bonus of its own: that comes
# from owning its supplier (COMPANY_ROWS) and from advertising research.
STARTING_GOODS_ROWS = [
    [HOUSEHOLD_GOODS, "🧺", "sell_household", NO_REQUIREMENT,
     False, False],
    [CANNED_FOOD, "🥫", "sell_canned_food", NO_REQUIREMENT,
     False, False],
    [ELECTRONICS, "📺", "sell_electronics", NO_REQUIREMENT,
     False, True],
    [WAR_SUPPLIES, "💣", "sell_war_supplies", NO_REQUIREMENT,
     True, False],
    [IMPORTED_LUXURIES, "💎", "sell_imported_luxuries",
     IMPORT_LICENSES, False, True],
    [BODY_ARMOR, "🦺", "sell_body_armor", DEFENSE_LICENSE,
     True, False],
    [DRONE_COMPONENTS, "🔧", "sell_drone_parts", DEFENSE_LICENSE,
     True, False],
]

# Each row: name, emoji, CheckBox name (must match a save_policies parameter),
# stocking bonus, delivery bonus, income bonus, loyalty target change,
# strike risk per tick, whether it needs an unlock purchase, the research
# it requires, and the Government opinion it drains per second while active.
# Locked policies are hidden; each one posts POLICY_UNLOCK_NEWS when it
# becomes usable.
POLICY_UNLOCK_NEWS = "📋 New policy on the Business page: "
STARTING_POLICY_ROWS = [
    ["Unpaid Overtime", "⏰", "unpaid_overtime",
     0.5, 0.0, 0.0, -5.0, 0.03, False, NO_REQUIREMENT, 0.0],
    ["Aggressive Upselling", "💬", "aggressive_upselling",
     0.0, 0.0, 0.15, -8.0, 0.0, False, NO_REQUIREMENT, 0.0],
    ["Algorithmic Route Quotas", "🗺️", "route_quotas",
     0.0, 0.5, 0.0, -3.0, 0.05, True, NO_REQUIREMENT, 0.0],
    ["Gig Worker Reclassification", "📋", "gig_reclassification",
     0.0, 0.0, 0.20, -6.0, 0.02, False, LABOR_CONSULTANCY, 0.05],
    ["Wartime Price Gouging", "💰", "price_gouging",
     0.0, 0.0, 0.30, -10.0, 0.0, False, DYNAMIC_PRICING, 0.15],
    ["Hire Draft Dodgers", "🫥", "draft_dodgers",
     0.4, 0.2, 0.0, 0.0, 0.01, False, DEFENSE_LICENSE, 0.1],
]

CATEGORY_STAT = "stat"
CATEGORY_EQUIPMENT = "equipment"
CATEGORY_UNLOCK = "unlock"
CATEGORY_WORLD = "world"
# Workarounds win back income lost to wartime sanctions.
CATEGORY_WORKAROUND = "workaround"
# Civil defense research slows the war's threat meter
# (THREAT_GROWTH_REDUCTIONS).
CATEGORY_CIVIL_DEFENSE = "civil defense"
# Air defense research raises the damage of every air defense
# (DEFENSE_RESEARCH_BONUSES).
CATEGORY_AIR_DEFENSE = "air defense"
# Reveal research shows a new part of the game (FEATURE_ROWS).
CATEGORY_REVEAL = "reveal"
# Speed research makes the tick faster (TICK_SPEED_LEVELS_MS).
CATEGORY_SPEED = "speed"
# Tier research unlocks the next tier of every item track.
CATEGORY_TIER = "supply chain"

# Sanctions: from the moment the war starts until it ends, the profit on
# each sale (what it earns above UNIT_COST) is multiplied by
# SANCTIONS_INCOME_MULTIPLIER. Every sale still earns back its UNIT_COST,
# so selling never loses money. Each of the five workaround research
# steps adds WORKAROUND_RECOVERY back, and the Pellucia Re-Export Corridor
# also lets sanctioned goods be sold again.
#
# Target: a player who finds every workaround and sells the war goods
# should end the war at about 1.5x their pre-war income. The workarounds
# and war goods suppliers alone get to about 1.15x; the rest comes from
# artifacts, food acquisitions, and policies. Worked example at markup 1.5
# (a sale price of 22.50; tested below calculate_income):
# (War Supplies can now only be sold during the war, so real pre-war
# income is lower than this example; the ratios below are unchanged.)
#   Pre-war: sells Household, Canned, Electronics, and War Supplies and
#     owns the four peacetime suppliers. The two essentials pay nothing
#     yet: bonus 0.15 + 1.00 = 1.15, so each sale earns 22.50 x 2.15 =
#     48.38.
#   War starts: Voltik (high-tech, owned) keeps Electronics on sale, the
#     essentials start paying (bonus 1.30), and 70% of the profit is
#     lost: 15 + (22.50 x 2.30 - 15) x 0.30 = 26.03, about 54% of
#     pre-war. This is the crash (about -50%).
#   All five workarounds: the multiplier is 0.30 + 5 x 0.06 = 0.60:
#     15 + 36.75 x 0.60 = 37.05, about 77%.
#   Plus the Body Armor and Drone Components suppliers (+0.60, +0.80):
#     15 + (22.50 x 3.70 - 15) x 0.60 = 55.95, about 1.16x pre-war.
SANCTIONS_INCOME_MULTIPLIER = 0.30
WORKAROUND_RECOVERY = 0.06

# Each row: name, emoji, description, category, cost, stocking bonus,
# delivery bonus (both fractions), market size bonus, the goods type it
# boosts ("" for none) and that goods bonus, the prerequisite research
# (NO_REQUIREMENT if none), lifetime earnings needed to appear, the World
# News headline posted when it is completed, whether it only appears once
# the war has started, and the income it wins back from sanctions.
RESEARCH_ROWS = [
    [LEAN_PROCUREMENT, "📉",
     "Consultants remove three chairs and call it a methodology.",
     CATEGORY_STAT, 800.0, 0.10, 0.0, 0, "", 0.0, NO_REQUIREMENT, 500.0,
     "Procurement team goes lean; snacks reclassified as 'waste'.", False,
     0.0],
    [ROUTE_OPTIMIZATION, "🧭",
     "An app that tells drivers the road is shorter than they think.",
     CATEGORY_STAT, 1000.0, 0.0, 0.10, 0, "", 0.0, NO_REQUIREMENT, 800.0,
     "Drivers report the app keeps routing them through a lake.", False, 0.0],
    [PICKUP_TRUCK_STUDY, "🛻",
     "A 40-page study concludes that bigger trucks hold more boxes.",
     CATEGORY_STAT, 1500.0, 0.0, 0.10, 0, "", 0.0, NO_REQUIREMENT,
     1500.0, "Study confirms trucks are 'like vans, but more so'.", False,
     0.0],
    [CONVEYOR_RESEARCH, "⚙️",
     "Engineers discover that belts can move boxes without lunch breaks.",
     CATEGORY_EQUIPMENT, 2500.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT,
     3000.0, "New conveyor belt prototype eats only one intern.", False, 0.0],
    [IMPORT_LICENSES, "📜",
     "Paperwork so thick it is itself a taxable import.",
     CATEGORY_UNLOCK, 3000.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT, 3000.0,
     "Customs office approves licenses after a 'gift basket'.", False, 0.0],
    [LABOR_CONSULTANCY, "🤝",
     "Experts in making 'no' sound like 'great question'.",
     CATEGORY_UNLOCK, 4000.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT, 5000.0,
     "Consultants rename workers 'independent box partners'.", False, 0.0],
    [SOUP_JINGLE, "🎵",
     "Eleven notes, legally distinct from every other jingle.",
     CATEGORY_WORLD, 6000.0, 0.0, 0.0, 0, CANNED_FOOD, 0.10,
     MARKETING_PLAYBOOK, 8000.0,
     "Canned food jingle stuck in the nation's head; doctors baffled.",
     False, 0.0],
    [UNBOXING_PROGRAM, "🤳",
     "Pay strangers to open boxes slowly while gasping.",
     CATEGORY_WORLD, 12000.0, 0.0, 0.0, 0, ELECTRONICS, 0.10,
     MARKETING_PLAYBOOK, 15000.0,
     "Influencer unboxes a television for 40 minutes; views soar.",
     False, 0.0],
    [DEFENSE_LICENSE, "🎖️",
     "A stamp that turns a warehouse into a 'strategic asset'.",
     CATEGORY_UNLOCK, 20000.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT, 0.0,
     "Ministry of Defense approves warehouse as 'basically a fort'.", True,
     0.0],
    [DYNAMIC_PRICING, "📈",
     "Prices rise with the sirens. An algorithm did it, not us.",
     CATEGORY_WORLD, 15000.0, 0.0, 0.0, 0, CANNED_FOOD, 0.10,
     NO_REQUIREMENT, 0.0,
     "Canned food prices now update every minute 'for your convenience'.",
     True, 0.0],
    [EXPIRY_STUDY, "🗓️",
     "Food is good until it isn't, and we decide when that is.",
     CATEGORY_WORLD, 25000.0, 0.0, 0.0, 0, CANNED_FOOD, 0.10,
     DYNAMIC_PRICING, 0.0,
     "Study finds canned food 'basically immortal'; labels updated.",
     True, 0.0],
    [MARKETING_PLAYBOOK, "📱",
     "A guide to dancing in front of boxes until people buy them.",
     CATEGORY_WORLD, 100.0, 0.0, 0.0, 5, "", 0.0, NO_REQUIREMENT, 200.0,
     "Warehouse staff now legally required to 'go viral' weekly.", False, 0.0],
    [ZONING_PERMIT, "🏗️",
     "Permission to build more loading docks, signed in triplicate.",
     CATEGORY_STAT, 250.0, 0.10, 0.0, 0, "", 0.0, NO_REQUIREMENT, 500.0,
     "City approves expansion after warehouse promises 'fewer forklifts'.",
     False, 0.0],
    [RESTRUCTURING_STUDY, "🏢",
     "Consultants draw boxes around boxes and call it an org chart.",
     CATEGORY_EQUIPMENT, 750.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT, 1500.0,
     "Management restructured; everyone now reports to everyone.", False, 0.0],
    [PARALLEL_IMPORTS, "🔀",
     "Pellucian firms buy the televisions, then sell them on to us.",
     CATEGORY_WORKAROUND, 8000.0, 0.0, 0.0, 0, "", 0.0, SUPPLIER_SEARCH,
     0.0, "Electronics are back on shelves, labelled in four languages.",
     True, WORKAROUND_RECOVERY],
    [SHELL_COMPANY, "🐚",
     "A holding company abroad owns the company that owns us. On paper.",
     CATEGORY_WORKAROUND, 16000.0, 0.0, 0.0, 0, "", 0.0, PAYMENT_AGENTS,
     0.0, "Island of 300 people becomes Libra's biggest trading partner.",
     True, WORKAROUND_RECOVERY],
    [REBRANDING, "🏷️",
     "Foreign goods get one last 'assembly' step here: a new label.",
     CATEGORY_WORKAROUND, 22000.0, 0.0, 0.0, 0, "", 0.0, SHELL_COMPANY,
     0.0, "Foreign brands 'were always local', says the new packaging.",
     True, WORKAROUND_RECOVERY],
    [SHELTER_RESEARCH, "🧱",
     "The basement is now a shelter. The shelter is now a break room.",
     CATEGORY_CIVIL_DEFENSE, 10000.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT,
     0.0, "Warehouse staff now take lunch underground 'for morale'.",
     True, 0.0],
    [SIREN_RESEARCH, "🔕",
     "Workers learn to hear an air raid siren as 'ambient music'.",
     CATEGORY_CIVIL_DEFENSE, 20000.0, 0.0, 0.0, 0, "", 0.0, SHELTER_RESEARCH,
     0.0, "Productivity unaffected by sirens; experts call it 'worrying'.",
     True, 0.0],
    # Placeholder costs below: the balance pass tunes them later.
    [PRODUCT_CATALOG, "📒",
     "A binder listing everything we sell, and two things we don't.",
     CATEGORY_REVEAL, 300.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT, 0.0,
     "Warehouse publishes catalog; customers learn what a 'SKU' is.",
     False, 0.0],
    [GOVERNANCE_HANDBOOK, "📘",
     "Rules for making rules, with a chapter on ignoring them.",
     CATEGORY_REVEAL, 800.0, 0.0, 0.0, 0, "", 0.0, PRODUCT_CATALOG, 1500.0,
     "Company adopts governance handbook; uses it to prop up a desk.",
     False, 0.0],
    [MERGERS_DESK, "🤝",
     "A desk, a phone, and a list of companies that don't know yet.",
     CATEGORY_REVEAL, 2000.0, 0.0, 0.0, 0, "", 0.0, GOVERNANCE_HANDBOOK,
     3000.0, "New M&A desk calls every company in the phone book.",
     False, 0.0],
    [OPERATIONS_PLANNING_1, "⏱️",
     "Consultants time every task with a stopwatch, then the stopwatch.",
     CATEGORY_SPEED, 2500.0, 0.0, 0.0, 0, "", 0.0, PRODUCT_CATALOG, 4000.0,
     "Workday shortened by 10%; work stays the same size.", False, 0.0],
    [MUSEUM_SPONSORSHIP, "🏛️",
     "Our logo on a museum wing, and the museum's basement on loan.",
     CATEGORY_REVEAL, 4000.0, 0.0, 0.0, 0, "", 0.0, MERGERS_DESK, 6000.0,
     "Museum renames its Bronze Age wing after a warehouse.",
     False, 0.0],
    [CORPORATE_RETREAT, "🎰",
     "A team-building weekend at a hotel that is mostly casino.",
     CATEGORY_REVEAL, 6000.0, 0.0, 0.0, 0, "", 0.0, MUSEUM_SPONSORSHIP,
     10000.0, "Executives return from retreat 'stronger, and in debt'.",
     False, 0.0],
    [OPERATIONS_PLANNING_2, "⏱️",
     "Meetings now have agendas. The agendas have meetings.",
     CATEGORY_SPEED, 10000.0, 0.0, 0.0, 0, "", 0.0, OPERATIONS_PLANNING_1,
     15000.0, "Company abolishes lunch; calls it 'a faster afternoon'.",
     False, 0.0],
    [SUPPLY_CHAIN_2, "🔗",
     "We now know which supplier lies to us, and how much.",
     CATEGORY_TIER, 500.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT, 800.0,
     "Supply chain gains a second link; first link 'feels replaced'.",
     False, 0.0],
    [SUPPLY_CHAIN_3, "🔗",
     "A spreadsheet so big it needs its own warehouse.",
     CATEGORY_TIER, 2000.0, 0.0, 0.0, 0, "", 0.0, SUPPLY_CHAIN_2, 3000.0,
     "Logistics team discovers the 'sort' button; morale soars.",
     False, 0.0],
    [SUPPLY_CHAIN_4, "🔗",
     "Our suppliers now have suppliers, and so on, forever.",
     CATEGORY_TIER, 6000.0, 0.0, 0.0, 0, "", 0.0, SUPPLY_CHAIN_3, 8000.0,
     "Supply chain now longer than the coastline, analysts confirm.",
     False, 0.0],
    [SUPPLY_CHAIN_5, "🔗",
     "Fully automated, except for the part that is Dave.",
     CATEGORY_TIER, 15000.0, 0.0, 0.0, 0, "", 0.0, SUPPLY_CHAIN_4, 20000.0,
     "Automated supply portal goes live; Dave asks for a raise.",
     False, 0.0],
    [OPERATIONS_PLANNING_3, "⏱️",
     "Wartime efficiency: every second now counts, and is counted.",
     CATEGORY_SPEED, 20000.0, 0.0, 0.0, 0, "", 0.0, OPERATIONS_PLANNING_2,
     0.0, "Shifts now measured in 'sirens'; productivity 'up, somehow'.",
     True, 0.0],
    [OPERATIONS_PLANNING_4, "⏱️",
     "Breaks replaced with a motivational poster of a break.",
     CATEGORY_SPEED, 40000.0, 0.0, 0.0, 0, "", 0.0, OPERATIONS_PLANNING_3,
     0.0, "Poster of a coffee break wins employee of the month.",
     True, 0.0],
    [OPERATIONS_PLANNING_5, "⏱️",
     "The clock on the wall now runs slightly faster. Nobody asks.",
     CATEGORY_SPEED, 80000.0, 0.0, 0.0, 0, "", 0.0, OPERATIONS_PLANNING_4,
     0.0, "Warehouse clocks found to be '12% ahead'; HR calls it policy.",
     True, 0.0],
    [WARTIME_LOGISTICS_1, "🚛",
     "Trucks painted grey so nobody asks what is in them.",
     CATEGORY_TIER, 15000.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT, 0.0,
     "Grey trucks spotted everywhere; officials 'see nothing grey'.",
     True, 0.0],
    [WARTIME_LOGISTICS_2, "🚛",
     "Routes through three neutral countries and one confused one.",
     CATEGORY_TIER, 30000.0, 0.0, 0.0, 0, "", 0.0, WARTIME_LOGISTICS_1, 0.0,
     "Shipments now arrive via a country nobody can find on a map.",
     True, 0.0],
    [WARTIME_LOGISTICS_3, "🚛",
     "A fleet of ships that are legally somewhere else.",
     CATEGORY_TIER, 60000.0, 0.0, 0.0, 0, "", 0.0, WARTIME_LOGISTICS_2, 0.0,
     "Tankers 'switch off their GPS for privacy reasons'.",
     True, 0.0],
    [WARTIME_LOGISTICS_4, "🚛",
     "Goods so laundered they come out smelling of lavender.",
     CATEGORY_TIER, 120000.0, 0.0, 0.0, 0, "", 0.0, WARTIME_LOGISTICS_3,
     0.0, "Customs officers praise imports for 'their clean paperwork'.",
     True, 0.0],
    [WARTIME_LOGISTICS_5, "🚛",
     "A supply quota signed by someone at a Ministry, probably.",
     CATEGORY_TIER, 250000.0, 0.0, 0.0, 0, "", 0.0, WARTIME_LOGISTICS_4,
     0.0, "Ministry denies signing quota; quota continues anyway.",
     True, 0.0],
    [PRIVATE_SECURITY, "🛡️",
     "A charter for our own security force. For the boxes, of course.",
     CATEGORY_UNLOCK, 200000.0, 0.0, 0.0, 0, "", 0.0, WARTIME_LOGISTICS_3,
     0.0,      "Warehouse guards now wear berets; ministry 'takes note'.",
     True, 0.0],
    [SUPPLIER_SEARCH, "🔎",
     "Procurement calls every wholesaler in Pellucia and Vesk that still "
     + "answers.",
     CATEGORY_WORKAROUND, 5000.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT,
     0.0, "Pellucian wholesalers report a surge of calls from 'old friends'.",
     True, WORKAROUND_RECOVERY],
    [PAYMENT_AGENTS, "💱",
     "Our banks are cut off, so payments travel through three agents.",
     CATEGORY_WORKAROUND, 12000.0, 0.0, 0.0, 0, "", 0.0, PARALLEL_IMPORTS,
     0.0, "Payment agents in Vesk report record commissions; nobody asks.",
     True, WORKAROUND_RECOVERY],
    [RADAR_NET, "📡",
     "Radars on the roof, and an intern who watches them all night.",
     CATEGORY_AIR_DEFENSE, 6000.0, 0.0, 0.0, 0, "", 0.0, NO_REQUIREMENT,
     0.0, "Warehouse radar spots incoming drones and two confused geese.",
     True, 0.0],
    [CREW_DRILLS, "🎖️",
     "Defense crews practise until they can reload in their sleep.",
     CATEGORY_AIR_DEFENSE, 15000.0, 0.0, 0.0, 0, "", 0.0, RADAR_NET,
     0.0, "Crews now reload in their sleep; HR calls it 'overtime'.",
     True, 0.0],
    [EW_JAMMERS, "📶",
     "Jammers that confuse guided missiles, and the office Wi-Fi.",
     CATEGORY_AIR_DEFENSE, 35000.0, 0.0, 0.0, 0, "", 0.0, CREW_DRILLS,
     0.0, "Missiles lose their way near the warehouse; so do couriers.",
     True, 0.0],
    [LAYERED_DOCTRINE, "🧅",
     "Short, medium, and long range defenses that cover each other's gaps.",
     CATEGORY_AIR_DEFENSE, 80000.0, 0.0, 0.0, 0, "", 0.0, EW_JAMMERS,
     0.0, "Military analysts call the warehouse 'a fortress with a gift "
     + "shop'.",
     True, 0.0],
]

# ---------------------------------------------------------------------------
# Acquisitions: companies the player can buy
# ---------------------------------------------------------------------------

PAGE_ACQUISITIONS = "acquisitions"

# A supplier gives one goods type its income bonus. A logistics company
# adds customers to the market. A media company raises the loyalty target.
# A bank shields part of every Government confiscation.
SECTOR_SUPPLIER = "supplier"
SECTOR_LOGISTICS = "logistics"
SECTOR_BANK = "bank"
SECTOR_MEDIA = "media"

# A company's kind (column 12 of COMPANY_ROWS). High-tech companies
# (sanctioned goods) owned when the war starts keep their goods exempt
# from sanctions. Essentials (everyday goods) pay their bonus only in
# wartime, when shortages make them valuable.
COMPANY_PLAIN = "plain"
COMPANY_HIGH_TECH = "high-tech"
COMPANY_ESSENTIAL = "essential"
EXEMPTION_NEWS = ("Owned locally, sanctions-proof: your high-tech "
                  + "suppliers keep their goods on the shelves.")

# Each row: name, emoji, description, sector, cost, effect amount (an
# income bonus fraction for suppliers, customers for logistics, loyalty
# target points for media, the fraction of confiscations shielded for
# banks), the goods type a supplier supplies ("" for other sectors), the
# research it requires (NO_REQUIREMENT if none), whether it only comes up
# for sale once the war starts (its foreign owners are fleeing, or the
# chaos puts it on the market), the Government opinion it costs (every
# acquisition needs the State's blessing; a negative cost means the
# Government is grateful), its upkeep in money per second (arms bailouts:
# the company keeps them running), the company that must be owned first
# ("" for none), and its kind (a COMPANY_ constant).
#
# Peacetime offers about four companies: two essentials (Cleanex,
# Tushonka), Voltik (high-tech), and Granit Arms, plus Maison Lux
# (high-tech) after Import Licenses.
#
# Arms bailouts: Bronik's CEO emails an offer once the Defense Procurement
# License is researched. Buying Bronik raises opinion, and the Government
# then warns that further arms bailouts (Zhuzh, Kovalev) cost opinion.
#
# Wartime food target: with every Canned Food supplier (Tushonka, Gourmond,
# Brunsvik) and every Canned Food research (Canned Food Jingle Campaign,
# Dynamic Goods Pricing, Expiry Date Flexibility Study), Canned Food earns
# +55% income. Reaching it sends John Johnson's food empire email.
BRONIK_ARMOR = "Bronik Armor Factory"
COMPANY_ROWS = [
    ["Cleanex Home Products", "🧴",
     "Makes one soap and forty labels for it.",
     SECTOR_SUPPLIER, 1500.0, 0.05, HOUSEHOLD_GOODS, NO_REQUIREMENT,
     False, 2.0, 0.0, "",
     COMPANY_ESSENTIAL],
    ["Tushonka Canning Co.", "🥫",
     "Own the cans, own the soup, own the supply chain of soup.",
     SECTOR_SUPPLIER, 4000.0, 0.10, CANNED_FOOD, NO_REQUIREMENT,
     False, 5.0, 0.0, "",
     COMPANY_ESSENTIAL],
    ["Voltik Electronics Plant", "🔌",
     "Every television is tested by being switched on once.",
     SECTOR_SUPPLIER, 8000.0, 0.15, ELECTRONICS, NO_REQUIREMENT,
     False, 5.0, 0.0, "",
     COMPANY_HIGH_TECH],
    ["Granit Arms Works", "🏭",
     "Its brochure says 'agricultural machinery'. Its machinery does not.",
     SECTOR_SUPPLIER, 15000.0, 1.00, WAR_SUPPLIES, NO_REQUIREMENT,
     False, 10.0, 0.0, "",
     COMPANY_PLAIN],
    ["Maison Lux Importers", "👜",
     "Handbags with a waiting list and a customs problem.",
     SECTOR_SUPPLIER, 12000.0, 0.25, IMPORTED_LUXURIES, IMPORT_LICENSES,
     False, 5.0, 0.0, "",
     COMPANY_HIGH_TECH],
    [BRONIK_ARMOR, "🦺",
     "Formerly made raincoats. Now makes body armor, and losses.",
     SECTOR_SUPPLIER, 10000.0, 0.60, BODY_ARMOR, DEFENSE_LICENSE,
     False, -15.0, 8.0, "",
     COMPANY_PLAIN],
    ["Zhuzh Drone Works", "🛸",
     "A toy company that read the news and pivoted. Payroll is due Friday.",
     SECTOR_SUPPLIER, 15000.0, 0.80, DRONE_COMPONENTS, DEFENSE_LICENSE,
     False, 15.0, 12.0, BRONIK_ARMOR,
     COMPANY_PLAIN],
    ["Boxly Logistics", "📦",
     "Buy the competition, then politely forget it ever existed.",
     SECTOR_LOGISTICS, 25000.0, 50, "", NO_REQUIREMENT,
     True, 10.0, 0.0, "",
     COMPANY_PLAIN],
    ["Libra Today", "📰",
     "A newspaper with strong opinions, soon to be yours.",
     SECTOR_MEDIA, 10000.0, 5, "", NO_REQUIREMENT,
     True, 15.0, 0.0, "",
     COMPANY_PLAIN],
    ["Narodny Savings Bank", "🏦",
     "Has never lost a deposit, mostly by never returning one.",
     SECTOR_BANK, 20000.0, 0.25, "", NO_REQUIREMENT,
     True, 10.0, 0.0, "",
     COMPANY_PLAIN],
    ["Gourmond Foods Libra", "🧀",
     "Its Swiss owners left a note: 'back after the war'.",
     SECTOR_SUPPLIER, 12000.0, 0.10, CANNED_FOOD, NO_REQUIREMENT,
     True, 10.0, 0.0, "",
     COMPANY_ESSENTIAL],
    ["Brunsvik Preserves", "🫙",
     "Pickles, jam, and a CEO who now lives abroad.",
     SECTOR_SUPPLIER, 8000.0, 0.05, CANNED_FOOD, NO_REQUIREMENT,
     True, 5.0, 0.0, "",
     COMPANY_ESSENTIAL],
    ["ParcelPro", "🏃",
     "Its foreign owners left in a hurry. Their customers did not.",
     SECTOR_LOGISTICS, 30000.0, 40, "", NO_REQUIREMENT,
     True, 15.0, 0.0, "",
     COMPANY_PLAIN],
    ["Ozonix Marketplace", "🛒",
     "Patriotic duty requires that we own the second-biggest marketplace.",
     SECTOR_LOGISTICS, 60000.0, 60, "", NO_REQUIREMENT,
     True, 25.0, 0.0, "",
     COMPANY_PLAIN],
    ["Cayman Trust of Libra", "🏝️",
     "Headquartered on a beach. Answers the phone only in July.",
     SECTOR_BANK, 30000.0, 0.25, "", SHELL_COMPANY,
     False, 20.0, 0.0, "",
     COMPANY_PLAIN],
    ["Kovalev Shell Works", "🧨",
     "Has produced one artillery shell since 1989. It was excellent.",
     SECTOR_SUPPLIER, 12000.0, 0.50, WAR_SUPPLIES, DEFENSE_LICENSE,
     False, 15.0, 10.0, BRONIK_ARMOR,
     COMPANY_PLAIN],
]
# Upkeep is never paid out of the last UPKEEP_RESERVE of money, so the
# company can always restock (unpaid upkeep is simply skipped).
UPKEEP_RESERVE = 100.0

# ---------------------------------------------------------------------------
# War: numbers for the war (W1: the war economy)
# ---------------------------------------------------------------------------

PHASE_PEACE = "peace"
PHASE_WAR = "war"
PHASE_WAR_OVER = "war_over"
# Wave 31 (Nationalization) is being fought, then the game has ended.
PHASE_FINALE = "finale"
PHASE_ENDED = "ended"

# The player's warehouse is in HOME_COUNTRY (blue on the map), which
# starts the war by invading ENEMY_COUNTRY (red). Foreign-made gear comes
# from FRIENDLY_COUNTRY (green). All three are fictional.
HOME_COUNTRY = "Libra Federated States"
ENEMY_COUNTRY = "Union of Tokorovka"
FRIENDLY_COUNTRY = "Union of Khamere"
# How foreign-made buy items and defenses are labeled.
FOREIGN_MADE_TEXT = "🌍 Made in Khamere"

# The war breaks out once income per tick reaches WAR_INCOME_THRESHOLD,
# but never before WAR_EARLIEST_MS of play. The news warns
# WAR_WARNING_MS ahead.
WAR_INCOME_THRESHOLD = 300000.0
WAR_EARLIEST_MS = 25 * 60 * 1000
WAR_WARNING_MS = 60000
WAR_WARNING_NEWS = ("Troops mass on the border 'for an exercise'; "
                    + "officials promise nothing happens within the minute.")
WAR_START_NEWS = ("BREAKING: The " + HOME_COUNTRY + " begins a 'special "
                  + "intervention' in the " + ENEMY_COUNTRY
                  + "! Markets 'mildly concerned'.")
SANCTIONS_NEWS = ("Sanctions ban electronics and luxury imports; "
                  + "analysts expect profits to 'halve, at minimum'.")
WAR_GOODS_NEWS = ("Defense ministry thanks retailers in advance: War "
                  + "Supplies may now be sold to the public.")
SIRENS_NEWS = ("Air raid sirens sound citywide. Read the briefing in your "
               + "Inbox before the first attack.")

WAVE_COUNT = 30
# Every 10th wave is a boss wave. Boss waves are tougher, and they (and
# the final wave, in a later phase) can only be started once the war
# contribution reaches their gate.
BOSS_WAVE_EVERY = 10
# The war has three eras of WAVES_PER_ERA waves; each has its own enemies
# (the era column of ATTACKER_ROWS) and its own wave length.
WAVES_PER_ERA = 10
# How long a wave lasts in eras 1, 2, and 3, in real milliseconds.
ERA_WAVE_DURATION_MS = [45000, 60000, 75000]
# War contribution (State.war_contribution) needed before waves 10, 20,
# 30, and 31 can start.
CONTRIBUTION_GATE_WAVES = [10, 20, 30, 31]
CONTRIBUTION_GATES = [2000, 10000, 25000, 40000]
# Each war good sold adds 1 x (1 + wave bonus) to the war contribution.
# Each wave won adds WAVE_WIN_BONUS to the wave bonus, which also raises
# the income from every war goods type being sold by the same fraction.
WAVE_WIN_BONUS = 0.03
# Raise this (e.g. to 10) to make waves and intermissions 10x shorter
# while testing. Keep it at 1 for the real game.
DEBUG_WAR_SPEED = 1

MAX_THREAT = 100.0
# Threat added per second between waves, plus a little more for each war
# good sold in the latest tick (capped). Starting a wave empties the meter.
# Threat never cuts income. Instead, every threat point adds
# THREAT_ATTACKERS attackers to the next wave (rounded down) when it
# starts; any that don't fit under MAX_GENERATED_ATTACKERS add
# THREAT_HP_PER_EXTRA to every attacker's HP instead.
THREAT_PER_SECOND = 0.6
THREAT_PER_WAR_UNIT = 0.01
MAX_THREAT_PER_SECOND = 1.5
THREAT_ATTACKERS = 0.06
THREAT_HP_PER_EXTRA = 0.05
# Civil defense research (once done) and two artifacts (once placed) slow
# the threat meter by these fractions, at most MAX_THREAT_REDUCTION.
MAX_THREAT_REDUCTION = 0.75
DENIAL_DEVICE_ARTIFACT = "Liveleak Footage Denial Device"
INTERCOM_MUSIC_ARTIFACT = ("Very Loud Motivational Music over the "
                           + "Intercoms")
THREAT_GROWTH_REDUCTIONS = {
    SHELTER_RESEARCH: 0.25,
    SIREN_RESEARCH: 0.25,
    DENIAL_DEVICE_ARTIFACT: 0.15,
    INTERCOM_MUSIC_ARTIFACT: 0.25,
}
# Air defense research (once done) raises the damage of every air defense
# by these fractions (research_defense_bonus, used by boosted_dps).
DEFENSE_RESEARCH_BONUSES = {
    RADAR_NET: 0.10,
    CREW_DRILLS: 0.15,
    EW_JAMMERS: 0.20,
    LAYERED_DOCTRINE: 0.25,
}
# When every attacker at one altitude is down, the damage left over there
# hits the attackers at the other altitudes at SPILLOVER_FRACTION, split
# evenly between the altitudes that still have targets (decision D1).
SPILLOVER_FRACTION = 0.5

# --- W2: air defense ---
PAGE_WAR = "war"
ALTITUDE_HIGH = "high"
ALTITUDE_MEDIUM = "medium"
ALTITUDE_LOW = "low"
ALTITUDES = [ALTITUDE_HIGH, ALTITUDE_MEDIUM, ALTITUDE_LOW]

# Attackers per wave: WAVE_BASE_ATTACKERS, plus one more every
# WAVES_PER_EXTRA_ATTACKER waves, plus BOSS_EXTRA_ATTACKERS on boss waves,
# never more than MAX_GENERATED_ATTACKERS. Spawners (see ATTACKER_ROWS)
# can add more during the wave, but a wave never holds more than
# MAX_ATTACKERS.
MAX_ATTACKERS = 30
MAX_GENERATED_ATTACKERS = 24
WAVE_BASE_ATTACKERS = 3
WAVES_PER_EXTRA_ATTACKER = 2
BOSS_EXTRA_ATTACKERS = 5
# Attacker HP grows by this fraction each wave; boss waves multiply it.
WAVE_HP_GROWTH = 0.05
BOSS_HP_MULTIPLIER = 1.5

FIREAXE_NAME = 'KH-109 "Ognenny Topor" cruise missile'
MIRV_NAME = '"Molokh" MIRV warhead'
FPV_NAME = "FPV Drone"
# The enemy's weapons keep their designations and types in English; only
# their nicknames are Russian, romanized (e.g. "Sokol" = Falcon).
# Each row: name, emoji, altitude, the altitude every second attacker of
# this kind flies at instead, base HP, its era (1-3), its pick weight in
# that era (0 = only ever spawned), and what it spawns: the attacker's
# name ("" for none), how many, and after how many ms. A spawner that is
# still alive when its timer runs out adds those attackers to the wave.
ATTACKER_ROWS = [
    ["Converted general aviation carrying 900Kg of TNT", "🛩️",
     ALTITUDE_LOW, ALTITUDE_LOW, 30.0, 1, 5, "", 0, 0],
    ['TKH-7T "Flapingo" cruise missile', "🦩", ALTITUDE_LOW,
     ALTITUDE_MEDIUM, 40.0, 1, 4, "", 0, 0],
    ['TP-360 "Garpun" anti ship missile [land attack]', "🧨",
     ALTITUDE_MEDIUM, ALTITUDE_LOW, 60.0, 1, 3, "", 0, 0],
    ['KH-SALP "Shtormovoy Oryol" stealth cruise missile', "☄️",
     ALTITUDE_HIGH, ALTITUDE_MEDIUM, 150.0, 1, 1, "", 0, 0],
    ['LoM-16 "Sokol" fighter jet', "⚔️", ALTITUDE_HIGH, ALTITUDE_MEDIUM,
     250.0, 2, 2, "", 0, 0],
    ['BoG-52M "Nebesny Zamok" bomber', "✈️", ALTITUDE_HIGH, ALTITUDE_HIGH,
     400.0, 2, 2, "", 0, 0],
    [FIREAXE_NAME, "🚀", ALTITUDE_MEDIUM, ALTITUDE_LOW, 120.0, 2, 5, "", 0, 0],
    ['9M140 "TAKMS" theater ballistic missile', "🎆", ALTITUDE_LOW,
     ALTITUDE_LOW, 90.0, 2, 3, "", 0, 0],
    ['LoM-130 "Akhilles" cargo plane', "🛬", ALTITUDE_HIGH, ALTITUDE_HIGH,
     350.0, 2, 1, FIREAXE_NAME, 3, 10000],
    ['KH-185EUV "Dzh-LRSM" stealth cruise missile', "🥷", ALTITUDE_MEDIUM,
     ALTITUDE_LOW, 300.0, 3, 5, "", 0, 0],
    ['9M183K "Strela" hypersonic missile', "🏹", ALTITUDE_MEDIUM,
     ALTITUDE_HIGH, 1500.0, 3, 2, "", 0, 0],
    ['RS-118 "Molokh" ICBM', "🌠", ALTITUDE_HIGH, ALTITUDE_HIGH,
     1200.0, 3, 1, MIRV_NAME, 4, 8000],
    # The final wave (FINAL_ERA): the Government's own forces. They are
    # domestic, so their names stay in English.
    ["State AGM-800N anti ship missile [land attack]", "⚓", ALTITUDE_LOW,
     ALTITUDE_LOW, 120.0, 4, 5, "", 0, 0],
    ['State F-57 Block 5 "Paker" stealth fighter', "🛫", ALTITUDE_HIGH,
     ALTITUDE_MEDIUM, 300.0, 4, 3, "", 0, 0],
    ['State MGM-723A1 "Islander" ballistic missile', "🏝️",
     ALTITUDE_MEDIUM, ALTITUDE_HIGH, 400.0, 4, 2, "", 0, 0],
    ['State AGM-351G "Caliber" cruise missile', "📐", ALTITUDE_LOW,
     ALTITUDE_MEDIUM, 200.0, 4, 2, "", 0, 0],
    [MIRV_NAME, "💣", ALTITUDE_MEDIUM, ALTITUDE_LOW, 250.0, 3, 0, "", 0, 0],
    # Era 1's truck is easy to kill but releases 8 FPV drones on its
    # first tick (spawn timer 1000 ms); the drones are a jump scare.
    ["Nondescript Truck", "🚚", ALTITUDE_LOW, ALTITUDE_LOW, 20.0, 1, 2,
     FPV_NAME, 8, 1000],
    [FPV_NAME, "🪰", ALTITUDE_LOW, ALTITUDE_LOW, 5.0, 1, 0, "", 0, 0],
]

# Each row: name, emoji, cost, damage per second against high, medium,
# and low altitude attackers, how many the company owns at the start, and
# whether it is foreign-made. Each kind comes in a domestic and a foreign
# version (made in FRIENDLY_COUNTRY, sold under British-sounding names):
# the foreign
# one is always better, but buying it lowers the Government's opinion by
# OPINION_LOSS_PER_FOREIGN_DEFENSE, since the Government wants the money
# to go to the domestic arms industry.
DEFENSE_ROWS = [
    ['FIM-333 "Skybolt" MANPADS', "🧍", 1500.0, 0.0, 8.0, 15.0, 2, False],
    ["Starstruck-N6 HVM MANPADS", "🎯", 2000.0, 0.0, 11.0, 21.0, 0, True],
    ["F-29 Block 28+ fighter", "🛫", 5000.0, 12.0, 12.0, 6.0, 0, False],
    ["Hurricane Tranche 20 stealth fighter", "🦅", 6500.0, 17.0, 17.0,
     8.0, 0, True],
    ['MIN-300 "Grumpy" SAM', "🗼", 8000.0, 40.0, 10.0, 0.0, 0, False],
    ["SkyDome FSA Mk.19 SAM", "🛡️", 10000.0, 56.0, 14.0, 0.0, 0, True],
]
OPINION_LOSS_PER_FOREIGN_DEFENSE = 2.0

# What a failed wave costs: each surviving attacker destroys some stock,
# adds time to an air raid penalty on stocking and delivery, and destroys
# ITEMS_LOST_PER_SURVIVOR owned Company page items (at most
# MAX_ITEMS_LOST_PER_WAVE per wave).
STOCK_LOSS_PER_SURVIVOR = 10
RAID_PENALTY_MS_PER_SURVIVOR = 3000
MAX_RAID_PENALTY_MS = 60000
RAID_PENALTY_MULTIPLIER = 0.6
ITEMS_LOST_PER_SURVIVOR = 1
MAX_ITEMS_LOST_PER_WAVE = 5

# --- W3: the end of the war ---
PAGE_WAR_REPORT = "war_report"
# The war is won by repelling the last (boss) wave.
WAR_WON_NEWS = ("CEASEFIRE: The " + ENEMY_COUNTRY + " agrees to "
                + "'negotiations'! The warehouse is declared a 'national "
                + "hero'.")
WAR_LOST_NEWS = ("CEASEFIRE: The " + HOME_COUNTRY + " withdraws 'as a "
                 + "goodwill gesture'. The warehouse is blamed 'for vibes'.")
# --- Wave 31: Nationalization ---
# After wave 30 the Government moves to seize the company. The lead-up
# emails arrive this many ms after the ceasefire (State.finale_ms); the
# final wave can be started once the last one has arrived and the
# requirements are met (final_wave_checklist).
FINAL_WAVE = WAVE_COUNT + 1
FINAL_WAVE_DURATION_MS = 120000
# The final wave's size before Government opinion is counted, its HP
# multiplier, and its era in ATTACKER_ROWS (the Government's own forces).
FINAL_WAVE_ATTACKERS = 20
FINAL_WAVE_HP_MULTIPLIER = 3.0
FINAL_ERA = 4
# Government opinion at or above FINALE_HIGH_OPINION shrinks the wave (they
# hesitate); below FINALE_LOW_OPINION it grows.
FINALE_HIGH_OPINION = 80.0
FINALE_LOW_OPINION = 20.0
FINALE_HIGH_OPINION_FACTOR = 0.8
FINALE_LOW_OPINION_FACTOR = 1.3
ENDING_WON = "won"
ENDING_LOST = "lost"
COLLAPSE_NEWS = ("The ceasefire crashes the economy; the Government, "
                 + "now broke, 'notices' who is not.")
FINAL_WAVE_NEWS = ("☠️ NATIONALIZATION: The State Warehouse Directorate "
                   + "sends its forces to 'assume management'!")
ENDING_WON_NEWS = ("Untitled Warehouse Inc. repels the State and "
                   + "announces it is, effectively, the State.")
ENDING_LOST_NEWS = ("The State Warehouse Directorate takes over every "
                    + "company you owned. Your desk is kept 'for now'.")
SANCTIONS_LIFTED_NEWS = ("Sanctions lifted! Electronics return to shelves "
                         + "'as if nothing happened'.")

# ---------------------------------------------------------------------------
# Government: opinion, patriotic contributions, and confiscations
# ---------------------------------------------------------------------------

# The Government's opinion of the company, from 0 to 100.
STARTING_OPINION = 60.0
MIN_OPINION = 0.0
MAX_OPINION = 100.0
# Opinion is also a currency: each acquisition costs some (COMPANY_ROWS),
# and some policies drain it while active (STARTING_POLICY_ROWS). It never
# falls on its own. Below this, the opinion chip turns red and the
# Government sends a warning.
LOW_OPINION_WARNING = 20.0
# Opinion lost for each foreign-made unit bought during the war.
OPINION_LOSS_PER_FOREIGN_ITEM = 1.0
# Once the Pellucia Re-Export Corridor is done, the company can supply the
# Government during the war: each tick it hands over this many units from
# stock and gains this much opinion per unit.
GOVERNMENT_SUPPLY_UNITS_PER_TICK = 2
OPINION_PER_SUPPLIED_UNIT = 0.1
# A patriotic contribution raises opinion; each costs more than the last.
CONTRIBUTION_BASE_COST = 2000.0
CONTRIBUTION_COST_GROWTH = 1.5
OPINION_PER_CONTRIBUTION = 10.0
CONTRIBUTION_NEWS = ("Company donates to the war effort; the Ministry "
                     + "replies with a thank-you fax.")
# After every CONFISCATION_EVERY_WAVES waves, the Government takes a share
# of the company's money: CONFISCATION_BASE_FRACTION, plus up to
# CONFISCATION_OPINION_FRACTION more as opinion falls from 100 to 0. Owned
# banks shield part of it (their effect amounts add up, at most 100%).
CONFISCATION_EVERY_WAVES = 5
CONFISCATION_BASE_FRACTION = 0.05
CONFISCATION_OPINION_FRACTION = 0.25
# The same confiscation also takes this fraction of each kind of air
# defense (rounded down). The company is credited war goods sold for
# them: this many per Ŧ1 of the equipment's price.
DEFENSE_CONFISCATION_FRACTION = 0.2
CONTRIBUTION_PER_CONFISCATED_MONEY = 0.05

# ---------------------------------------------------------------------------
# Emails: the inbox and its catalog of templates
# ---------------------------------------------------------------------------

PAGE_INBOX = "inbox"
# The page that shows one opened email.
PAGE_EMAIL = "email"
# The inbox drops its oldest emails beyond this many.
MAX_INBOX_EMAILS = 20
# The air defense briefing is sent when the threat meter first gets here.
BRIEFING_THREAT = 50.0

SENDER_ADVISOR = "John Johnson, Senior Advisor"
SENDER_HQ = "Corporate HQ"
SENDER_GOVERNMENT = "Government of the " + HOME_COUNTRY
SENDER_BRONIK = "Viktor Bronik, CEO, " + BRONIK_ARMOR
SENDER_CURATOR = "Dr. Ilse Varga, Curator, National Museum of Commerce"
SENDER_HR = "Human Resources"

# Trigger keys: send_email(state, key) sends the template with that key.
EMAIL_WELCOME = "welcome"
EMAIL_RESEARCH = "research"
EMAIL_WAR = "war"
EMAIL_FIRST_WAVE = "first wave"
EMAIL_CONFISCATION = "confiscation"
EMAIL_ACQUISITION = "acquisition"
EMAIL_CRASH = "crash"
EMAIL_FOOD_EMPIRE = "food empire"
EMAIL_LOW_OPINION = "low opinion"
EMAIL_BAILOUT_OFFER = "bailout offer"
EMAIL_BAILOUT_WARNING = "bailout warning"
# One email per revealed feature (FEATURE_ROWS).
EMAIL_REVEAL_GOODS = "reveal goods"
EMAIL_REVEAL_POLICIES = "reveal policies"
EMAIL_REVEAL_ACQUISITIONS = "reveal acquisitions"
EMAIL_REVEAL_SPEED = "reveal speed"
EMAIL_REVEAL_ARTIFACTS = "reveal artifacts"
EMAIL_REVEAL_CASINO = "reveal casino"
EMAIL_REVEAL_GOVERNMENT = "reveal government"
EMAIL_HIGH_TECH_HINT = "high-tech hint"
EMAIL_COLLAPSE = "collapse"
EMAIL_NATIONALIZATION = "nationalization"
EMAIL_PMC_ADVICE = "pmc advice"
EMAIL_FINAL_NOTICE = "final notice"

# Each row: trigger key, sender, subject, body, and whether it can be sent
# more than once. "\n" in a body starts a new line on the page.
EMAIL_ROWS = [
    [EMAIL_WELCOME, SENDER_ADVISOR,
     "Welcome aboard (there is no orientation)",
     "Congratulations on your new warehouse. I am John Johnson, your "
     + "Senior Advisor. I advise; you are liable.\n\n"
     + "How the business works, every tick:\n"
     + "1. Procurement (interns, for now) buys goods into the warehouse "
     + "at " + CURRENCY_SYMBOL + str(UNIT_COST) + " each, until it is "
     + "full or you are broke.\n"
     + "2. Delivery (bicycle couriers, for now) carries goods to "
     + "customers. You sell the smallest of three numbers: goods in "
     + "stock, delivery capacity, and customer demand.\n"
     + "3. Demand is your customers times their satisfaction. Marketing "
     + "finds more customers. A higher markup earns more per sale and "
     + "makes customers less satisfied. They get over it, slowly.\n\n"
     + "Start on the Company page: buy an intern and a courier. Then watch "
     + "which number is holding you back, and buy more of that.\n\n"
     + "Regards,\nJohn Johnson\n"
     + "Sent from my desk, which I am told is temporary",
     False],
    [EMAIL_RESEARCH, SENDER_ADVISOR,
     "We have a Research Lab now (it is a cupboard)",
     "Good news: we earned enough that the Board approved the concept of "
     + "'ideas'.\n\n"
     + "The Research button in the top bar opens the Lab. Each project "
     + "is paid for once and works immediately. Some raise stocking or "
     + "delivery, some unlock new equipment, and some reveal whole new "
     + "parts of the business. Start with the Product Catalog.\n\n"
     + "When the Research button glows, there is something new to "
     + "research. More projects appear as lifetime earnings grow.\n\n"
     + "John Johnson",
     False],
    [EMAIL_REVEAL_GOODS, SENDER_HQ,
     "Memo: we now sell more than one kind of box",
     "With the Product Catalog approved, the Business page is open.\n\n"
     + "Tick the goods you want to sell and press Save Goods. Goods earn "
     + "the basic price on their own. Owning a company that supplies them "
     + "(later) adds an income bonus.\n\n"
     + "Please do not sell anything that is not in the catalog. Please do "
     + "not ask what 'War Supplies' are. They stay locked until there is "
     + "a war, which there is not.\n\nCorporate HQ",
     False],
    [EMAIL_REVEAL_POLICIES, SENDER_ADVISOR,
     "Policies (the fine print, now in larger print)",
     "The Governance Handbook says we may now set corporate policies. "
     + "They are on the Business page.\n\n"
     + "Each policy has an upside and a downside. Unpaid overtime stocks "
     + "more goods, and makes staff more likely to strike. Strikes halve "
     + "stocking and delivery for a while. Choose with care, or at least "
     + "choose quickly.\n\nJohn Johnson",
     False],
    [EMAIL_REVEAL_ACQUISITIONS, SENDER_ADVISOR,
     "Re: buying companies (yes, whole ones)",
     "Our new M&A desk has found a few companies willing to be bought. "
     + "Open Acquisitions from the Business page.\n\n"
     + "Suppliers give their goods an income bonus. Logistics companies "
     + "bring customers, media companies make them like us, and banks "
     + "are useful in ways I hope we never need.\n\nJohn Johnson",
     False],
    [EMAIL_REVEAL_SPEED, SENDER_HQ,
     "Memo: the working day has been optimized",
     "Operations Planning is complete. The whole company now runs a "
     + "little faster: every tick of business (stocking, selling, "
     + "everything) comes sooner. The ⏱️ Tick chip shows how long one "
     + "tick takes.\n\n"
     + "Further Operations Planning will follow. Staff are reminded that "
     + "time is a resource, and that it belongs to the company.\n\n"
     + "Corporate HQ",
     False],
    [EMAIL_REVEAL_ARTIFACTS, SENDER_CURATOR,
     "Thank you for your generous sponsorship",
     "Dear sponsor,\n\n"
     + "Thanks to your gift, the museum's basement is open to your "
     + "expeditions. It holds the relics of a thousand failed companies. "
     + "Some of them still work.\n\n"
     + "The Artifacts page sends teams to dig. Place what they find in "
     + "your display grid; only displayed artifacts bring good fortune. "
     + "Please return anything that hums.\n\n"
     + "With gratitude,\nDr. Ilse Varga",
     False],
    [EMAIL_REVEAL_CASINO, SENDER_HR,
     "Team-building is now mandatory (and has a casino)",
     "Following the Corporate Retreat, the hotel casino has agreed to "
     + "keep our tab open. The Casino page is now in the top bar.\n\n"
     + "Games are voluntary. Losses are not reimbursed. Wins are taxed "
     + "by HR, emotionally.\n\nHuman Resources",
     False],
    [EMAIL_REVEAL_GOVERNMENT, SENDER_GOVERNMENT,
     "Your registration as a strategic enterprise",
     "Citizen-Enterprise,\n\n"
     + "Your company has been registered as a strategic enterprise of the "
     + HOME_COUNTRY + ". This is an honor. It is not optional.\n\n"
     + "The State's opinion of you is now shown at the top of every page. "
     + "It is a number. Numbers can change. You may raise it with a "
     + "patriotic contribution on the Business page.\n\n"
     + "You may have read things in the news about the " + ENEMY_COUNTRY
     + ". You have not. Thank you for your continued existence.",
     False],
    [EMAIL_WAR, SENDER_GOVERNMENT,
     "NOTICE: a special intervention has begun",
     "Citizen-Enterprise,\n\n"
     + "The " + HOME_COUNTRY + " has begun a special intervention in the "
     + ENEMY_COUNTRY + ". It is not a war, and you will not call it one. "
     + "You are instructed to remain calm and operational.\n\n"
     + "Effective immediately:\n"
     + "- Goods marked 🚫 Sanctioned on the Business page may not be "
     + "sold.\n"
     + "- All other trade will be sanctioned by the rest of the world. "
     + "The Government has no comment on this.\n"
     + "- A Defense Procurement License is available in your Research "
     + "Lab. War goods keep the intervention supplied. They also make "
     + "your warehouse more interesting to the enemy.\n\n"
     + "A War page has been issued to you. It is called the War page for "
     + "reasons of brevity. Thank you for your continued existence.",
     False],
    [EMAIL_FIRST_WAVE, SENDER_ADVISOR,
     "URGENT: things in the sky (read before wave 1)",
     "The threat meter is half full, so here is everything I know about "
     + "air defense. The enemy will not attack until you have opened this "
     + "email. I asked; they were surprisingly reasonable about it.\n\n"
     + "- The " + ENEMY_COUNTRY + " is striking back, in "
     + str(WAVE_COUNT) + " waves and three eras of ever sillier weapons, "
     + "more and more of them sent by its friends abroad. You start each "
     + "wave yourself, with the button on the War page. The War page "
     + "also previews the next wave.\n"
     + "- While you wait, the threat meter fills, and the more threat, "
     + "the more attackers join the next wave. Starting a wave empties "
     + "it. Selling war goods fills it faster.\n"
     + "- Attackers fly high, medium, or low. Each defense is good at "
     + "some altitudes and useless at others. Imported defenses are "
     + "better, but the Government would rather you funded the domestic "
     + "arms industry, and it notices who you buy from.\n"
     + "- Shoot down every attacker before the wave's timer runs out, or "
     + "the survivors destroy stock and equipment and cut production.\n"
     + "- Every " + str(BOSS_WAVE_EVERY) + "th wave is a boss wave. The "
     + "front will not let you start it until your war contribution is "
     + "high enough. Every war good sold adds to it, and every wave you "
     + "repel makes war goods count (and earn) more. Repel wave "
     + str(WAVE_COUNT) + " to win the war.\n"
     + "- Air defense is sold on the War page at any time, even "
     + "mid-wave.\n\n"
     + "I will be advising from the basement.\n\nJohn Johnson",
     False],
    [EMAIL_CONFISCATION, SENDER_GOVERNMENT,
     "Notice of Patriotic Contribution",
     "Citizen-Enterprise,\n\n"
     + "Under the Wartime Logistics Act, a portion of your property has "
     + "been reclassified as 'the State's'. This includes some of your "
     + "air defense, which the front needs more than your roof does. "
     + "Its value has been credited to your war contribution.\n\n"
     + "No action is required on your part. No action is possible on your "
     + "part. A receipt will be issued after the war, subject to the "
     + "outcome of the war.\n\n"
     + "The size of future contributions will reflect the State's opinion "
     + "of you. Banks are, regrettably, harder to search.",
     True],
    [EMAIL_ACQUISITION, SENDER_HQ,
     "Fwd: Re: Re: we appear to own a company",
     "Congratulations on your first acquisition. Legal confirms that we "
     + "bought it on purpose.\n\n"
     + "For the avoidance of doubt:\n"
     + "- Suppliers give the goods they make an income bonus. Goods "
     + "without a supplier earn only the basic price.\n"
     + "- Logistics companies bring their customers with them.\n"
     + "- Media companies make people like us, at scale.\n\n"
     + "More companies come up for sale as research is completed. Staff "
     + "of acquired companies have been told that nothing will change, "
     + "which is the first thing that changed.\n\nCorporate HQ",
     False],
    [EMAIL_CRASH, SENDER_ADVISOR,
     "Our profits have been halved (by our own Government)",
     "Sanctions took effect this morning. Every sale now keeps about a "
     + "third of the profit it made yesterday, and electronics and luxury "
     + "imports "
     + "may no longer be sold. The Government calls this 'shared "
     + "sacrifice'. I checked, and we are the ones doing the sharing.\n\n"
     + "Here is my advice, which you are free to ignore and be wrong:\n"
     + "1. Food. People still eat during a war, and our foreign rivals "
     + "are fleeing. Acquisitions now lists their food companies "
     + "(Gourmond, Brunsvik) and their delivery networks (ParcelPro, "
     + "Ozonix) at fire-sale prices. Then research Dynamic Goods Pricing "
     + "in the Lab. Own every canned food supplier and finish the canned "
     + "food research, and food becomes our best business.\n"
     + "2. 'Creative compliance'. The Lab lists five steps, in order: "
     + "find suppliers in neutral Pellucia and Vesk, re-export through "
     + "Pellucia, pay through agents (our banks are cut off), move "
     + "ownership offshore, and relabel what arrives. Each step wins back "
     + "part of the income we lost. The Government knows, and "
     + "has decided not to know, especially if some of what we import "
     + "ends up in its own warehouses.\n"
     + "3. The Government. Its opinion of us is now a number on every "
     + "page, and unofficially a second currency: every acquisition needs "
     + "its blessing, which costs opinion. Raise it with a patriotic "
     + "contribution, or by supplying it from our stock once the "
     + "Re-Export Corridor is running (both on the Business page). Some "
     + "policies cost opinion while they are active. The lower it goes, "
     + "the more it 'borrows' from us every " + str(CONFISCATION_EVERY_WAVES)
     + " waves.\n\n"
     + "John Johnson",
     False],
    [EMAIL_COLLAPSE, SENDER_ADVISOR,
     "The economy has collapsed (we are fine, for now)",
     "The ceasefire did what the war could not: it crashed the economy. "
     + "Nobody needs body armor, the Government needs money, and we have "
     + "money. You can see where this goes.\n\n"
     + "I have started sleeping in the server room. It has a lock.\n\n"
     + "John Johnson",
     False],
    [EMAIL_NATIONALIZATION, SENDER_GOVERNMENT,
     "Notice of Intent to Nationalize",
     "Citizen-Enterprise,\n\n"
     + "In recognition of your outstanding service, the State Warehouse "
     + "Directorate will assume management of your strategic assets, "
     + "namely all of them. This is an honor. Refusal is also an honor, "
     + "but a shorter one.\n\n"
     + "Further notice will follow.",
     False],
    [EMAIL_PMC_ADVICE, SENDER_ADVISOR,
     "Re: Notice of Intent (do not reply to it)",
     "They are coming for the companies. We can say no, but only with "
     + "help. Before the Government arrives we need:\n"
     + "1. The Private Security Charter (research). Our own army, with "
     + "a mission statement.\n"
     + "2. A bank, so the money is somewhere they can't reach.\n"
     + "3. A media company, so the story is ours.\n"
     + "4. A war contribution of " + str(CONTRIBUTION_GATES[3]) + ", so "
     + "the generals remember whose drones they used.\n\n"
     + "One more thing: the more the Government likes us, the fewer "
     + "troops it sends. Opinion is cheaper than tanks.\n\n"
     + "The War page has the checklist.\n\nJohn Johnson",
     False],
    [EMAIL_FINAL_NOTICE, SENDER_GOVERNMENT,
     "FINAL NOTICE",
     "Citizen-Enterprise,\n\n"
     + "Our forces stand ready. Out of respect for procedure, they will "
     + "wait until you are ready too. Please start the meeting from your "
     + "War page at your convenience.\n\n"
     + "Bring the keys.",
     False],
    [EMAIL_HIGH_TECH_HINT, SENDER_HQ,
     "Board minutes (abridged, nervous)",
     "Minutes of the quarterly Board meeting.\n\n"
     + "Item 1: Some of our board members are buying chip fabs. They seem "
     + "nervous. Asked why, one said 'no reason' four times.\n"
     + "Item 2: Legal notes that a company owned at home is hard to "
     + "sanction from abroad. Legal did not say why it was looking.\n"
     + "Item 3: The coffee machine. Tabled again.\n\n"
     + "Action: none. Acquisitions remain at management's discretion."
     + "\n\nCorporate HQ",
     False],
    [EMAIL_FOOD_EMPIRE, SENDER_ADVISOR,
     "Re: Food (we are now the food)",
     "Every canned food supplier in the country is ours, and the research "
     + "is done. Canned food now earns more per can than it ever has. "
     + "Customers complain about the prices, then buy two.\n\n"
     + "Some numbers, for the Board: we feed the army, the hospitals, and "
     + "the people writing angry letters about our prices. Nobody can "
     + "switch suppliers, because there are no other suppliers. That was "
     + "the plan. I want that noted.\n\n"
     + "Next, I suggest we keep the Government happy. A monopoly is only "
     + "safe as long as the people with tanks like it.\n\n"
     + "John Johnson\nSenior Advisor, Food Security (self-appointed)",
     False],
    [EMAIL_LOW_OPINION, SENDER_GOVERNMENT,
     "NOTICE: your standing with the State",
     "Citizen-Enterprise,\n\n"
     + "Your recent conduct has been noted, filed, and discussed at a "
     + "meeting you were not invited to.\n\n"
     + "The State's opinion of you is low. Acquisitions require its "
     + "blessing, which you can no longer easily afford, and future "
     + "confiscations will be larger. Patriotic "
     + "contributions are accepted on the Business page and are entirely "
     + "voluntary, in the sense that you may choose the amount, provided "
     + "it is the amount we choose.",
     False],
    [EMAIL_BAILOUT_OFFER, SENDER_BRONIK,
     "An acquisition opportunity (please read before Friday)",
     "Dear future owner,\n\n"
     + "Congratulations on your Defense Procurement License. I write as "
     + "the CEO of " + BRONIK_ARMOR + ", the nation's leading maker of "
     + "body armor, and until recently of raincoats.\n\n"
     + "We have orders from the army, a factory full of workers, and no "
     + "money to pay any of them. The army pays in 'promissory notes'. "
     + "The bank stopped answering after the second note.\n\n"
     + "I offer you the whole company for a reasonable sum. You would "
     + "also cover our running costs, as we have none of our own. In "
     + "return: every vest you sell earns more, and the Ministry of "
     + "Defense, which very much needs us to stay open, would be "
     + "grateful to whoever keeps us open. Gratitude from the Ministry "
     + "is rare. I have seen it once.\n\n"
     + "You will find us on your Acquisitions page.\n\n"
     + "With hope, and an overdue electricity bill,\nViktor Bronik",
     False],
    [EMAIL_BAILOUT_WARNING, SENDER_GOVERNMENT,
     "RE: your rescue of the arms industry",
     "Citizen-Enterprise,\n\n"
     + "The Ministry of Defense thanks you for saving " + BRONIK_ARMOR
     + ". Its production lines are vital to the war effort, and so, "
     + "for now, are you.\n\n"
     + "Please note: the rest of the arms industry is a matter of "
     + "national security. Further arms acquisitions will require the "
     + "State's blessing, priced in its opinion of you, like any other "
     + "acquisition. The State also expects every factory you buy to "
     + "stay open, at your expense.\n\n"
     + "Thank you for your continued patriotism.",
     False],
]

# ---------------------------------------------------------------------------
# Reveals: the pre-war tutorial shows one new mechanic at a time
# ---------------------------------------------------------------------------

FEATURE_RESEARCH = "research"
FEATURE_GOODS = "goods"
FEATURE_POLICIES = "policies"
FEATURE_ACQUISITIONS = "acquisitions"
FEATURE_SPEED = "speed"
FEATURE_ARTIFACTS = "artifacts"
FEATURE_CASINO = "casino"
FEATURE_GOVERNMENT = "government"
FEATURE_WAR = "war"
# Each row: feature key, its display name, the research that reveals it
# (NO_REQUIREMENT if something else does), and the email that explains it.
# A hidden feature's nav button, cards, and chips are not shown.
# State.unlocked_features holds the keys revealed so far, so it can never
# hold more than these rows.
FEATURE_ROWS = [
    # Revealed once lifetime earnings reach REVEAL_RESEARCH_EARNED.
    [FEATURE_RESEARCH, "the Research Lab", NO_REQUIREMENT, EMAIL_RESEARCH],
    [FEATURE_GOODS, "the Business page", PRODUCT_CATALOG,
     EMAIL_REVEAL_GOODS],
    [FEATURE_POLICIES, "corporate policies", GOVERNANCE_HANDBOOK,
     EMAIL_REVEAL_POLICIES],
    [FEATURE_ACQUISITIONS, "acquisitions", MERGERS_DESK,
     EMAIL_REVEAL_ACQUISITIONS],
    [FEATURE_SPEED, "tick speed", OPERATIONS_PLANNING_1, EMAIL_REVEAL_SPEED],
    [FEATURE_ARTIFACTS, "artifacts", MUSEUM_SPONSORSHIP,
     EMAIL_REVEAL_ARTIFACTS],
    [FEATURE_CASINO, "the casino", CORPORATE_RETREAT, EMAIL_REVEAL_CASINO],
    # Revealed after FORESHADOW_MS of play: the war is coming.
    [FEATURE_GOVERNMENT, "Government relations", NO_REQUIREMENT,
     EMAIL_REVEAL_GOVERNMENT],
    # Revealed by start_war.
    [FEATURE_WAR, "the war", NO_REQUIREMENT, EMAIL_WAR],
]
REVEAL_RESEARCH_EARNED = 1000.0
FORESHADOW_MS = 20 * 60 * 1000
# The Wave 31 lead-up: each row is ms after the ceasefire and the email
# sent then. The last one lets the final wave start.
FINALE_EMAIL_TIMES = [
    [0, EMAIL_COLLAPSE],
    [60000, EMAIL_NATIONALIZATION],
    [120000, EMAIL_PMC_ADVICE],
    [180000, EMAIL_FINAL_NOTICE],
]

# ---------------------------------------------------------------------------
# Events and news: warned-about events and random flavor headlines
# ---------------------------------------------------------------------------

# An event is announced in the news EVENT_WARNING_MS before it starts.
EVENT_WARNING_MS = 60000
# The first event is announced after EVENT_FIRST_MS of play; after an
# event ends, the next is announced EVENT_MIN_GAP_MS later.
EVENT_FIRST_MS = 5 * 60 * 1000
EVENT_MIN_GAP_MS = 3 * 60 * 1000
# A flavor headline is posted every FLAVOR_NEWS_INTERVAL_MS.
FLAVOR_NEWS_INTERVAL_MS = 45000

EVENT_PORT_STRIKE = "port strike"
EVENT_FUEL_SHORTAGE = "fuel shortage"
EVENT_CUSTOMS_RAID = "customs raid"
EVENT_BORDER_CLOSURE = "border closure"
EVENT_RAIL_STRUCK = "rail struck"
# Each row: key, emoji, name, length in ms, whether it only happens in
# wartime (otherwise only in peacetime), the warning headline, the
# headline when it starts, the headline when it ends, what it multiplies
# the stocking rate by, and what it multiplies the cost of buying goods
# by. Supply events only hit stocking: goods already in the warehouse
# still sell, so a player who stockpiled keeps their income.
EVENT_ROWS = [
    [EVENT_PORT_STRIKE, "⚓", "Port strike", 60000, False,
     "Dockworkers threaten to strike within the minute; stock up now.",
     "PORT STRIKE: no goods are coming in. Sell from stock.",
     "Port strike ends after dockworkers are promised 'a feeling'.",
     0.0, 1.0],
    [EVENT_FUEL_SHORTAGE, "⛽", "Fuel shortage", 60000, False,
     "Analysts expect a fuel shortage within the minute.",
     "FUEL SHORTAGE: buying goods now costs three times as much.",
     "Fuel shortage over; drivers stop siphoning the CEO's car.",
     1.0, 3.0],
    [EVENT_CUSTOMS_RAID, "🛃", "Customs raid", 45000, False,
     "Customs officers seen buying clipboards; a raid is expected soon.",
     "CUSTOMS RAID: inspectors hold half of all incoming goods.",
     "Customs raid ends; inspectors leave with 'samples'.",
     0.5, 1.0],
    [EVENT_BORDER_CLOSURE, "🚧", "Border closure", 90000, True,
     "The Ministry hints that the borders will close 'shortly'.",
     "BORDERS CLOSED: imports stop. Sell from stock.",
     "Borders reopen 'for humanitarian goods', meaning ours.",
     0.0, 1.0],
    [EVENT_RAIL_STRUCK, "🛤️", "Rail line struck", 60000, True,
     "Air defense warns of drones heading for the rail line.",
     "RAIL LINE STRUCK: half the goods get through, at double the cost.",
     "Rail line repaired with tape and patriotism.",
     0.5, 2.0],
]

FLAVOR_NEWS_PEACE = [
    "Survey: 9 in 10 boxes prefer being full.",
    "City council debates whether forklifts count as pets.",
    "Local man buys one item online; receives it in four boxes.",
    "Economists predict 'more economy' next quarter.",
    "Influencer reviews a cardboard box; calls it 'very boxy'.",
    "Study finds bubble wrap reduces stress by 40%, then increases it.",
    "Warehouse workers form a choir; it only sings inventory numbers.",
    "Delivery van wins local parking ticket record, again.",
]
# Mixed in after FORESHADOW_MS, when the war is coming.
FLAVOR_NEWS_FORESHADOW = [
    "Ministry denies troop movements; calls them 'long walks'.",
    "State TV airs a documentary on how 'historically ours' things are.",
    "Army orders 40,000 sleeping bags 'for a camping trip'.",
    "Officials: tension with the " + ENEMY_COUNTRY + " is 'a vibe'.",
    "Fuel prices rise for reasons 'nobody needs to know'.",
]
FLAVOR_NEWS_WAR = [
    "State TV: the special intervention is 'going extremely well'.",
    "Ministry renames 'retreat' to 'advancing in another direction'.",
    "Bread prices rise; officials blame 'enemy bread'.",
    "Citizens urged to report anyone saying the word 'war'.",
    "Air raid siren drill interrupted by an actual air raid.",
    "Government confirms the front line is 'roughly over there'.",
    "Black market now accepts canned food as currency.",
    "Draft office opens a loyalty card program.",
]

# ---------------------------------------------------------------------------
# Debug: shortcuts for demos and play-testing
# ---------------------------------------------------------------------------

# Set to False before submitting to hide the 🐞 Debug page.
DEBUG_TOOLS = True
PAGE_DEBUG = "debug"
DEBUG_MONEY_AMOUNTS = [10000, 100000, 1000000]
DEBUG_JUMP_PEACE = "peace"
DEBUG_JUMP_RESEARCH = "research"
DEBUG_JUMP_WAR = "war"
DEBUG_JUMP_THREAT = "threat"
DEBUG_JUMP_WAVE = "wave"
DEBUG_JUMP_BOSS = "boss"
DEBUG_JUMP_LAST = "last"
DEBUG_JUMP_WIN = "win"
DEBUG_JUMP_LOSE = "lose"
DEBUG_JUMP_CONFISCATION = "confiscation"
DEBUG_JUMP_OPINION = "opinion"
DEBUG_JUMP_UNLOCK = "unlock"
DEBUG_JUMP_EVENT = "event"
DEBUG_JUMP_CONTRIBUTION = "contribution"
DEBUG_JUMP_FINALE = "finale"
# Opinion added by the debug button.
DEBUG_OPINION_AMOUNT = 50.0
# Lifetime earnings that make every peacetime research appear.
DEBUG_RESEARCH_EARNED = 25000.0

STRIKE_DURATION_TICKS = 5
# Stocking and delivery are multiplied by this during a strike.
STRIKE_PENALTY_MULTIPLIER = 0.5
STRIKE_NEWS = "Warehouse staff walk out! Management calls it 'unplanned rest'."

RARITY_COMMON = "common"
RARITY_RARE = "rare"
RARITY_LEGENDARY = "legendary"
RARITY_MYTHIC = "mythic"
# Each row: rarity and its weight. Weights add up to 10000, so 100 is 1%:
# rare 13%, legendary 0.1% (1 in 1000), mythic 0.01% (1 in 10000), and
# common the rest.
RARITY_WEIGHTS = [
    [RARITY_COMMON, 8689],
    [RARITY_RARE, 1300],
    [RARITY_LEGENDARY, 10],
    [RARITY_MYTHIC, 1],
]

# The stats an artifact can boost, in the order of each row's bonus list.
STAT_PROCUREMENT = 0
STAT_DELIVERY = 1
STAT_MARKETING = 2
STAT_INCOME = 3
STAT_WAR = 4
# What each stat is called in effect text, in the same order. Procurement
# raises stocking, Marketing raises customers, War raises defense damage.
STAT_LABELS = ["stocking", "delivery", "customers", "income", "defense"]

# Legendary abilities (Artifact.ability); "" means none.
ABILITY_NONE = ""
ABILITY_CASINO_WIN = "casino_win"
CASINO_WIN_TEXT = ("Ability: opens Divine Sight in the casino (find the "
                   + "off-color tile to win).")
NOTHING_LEFT_TEXT = "Nothing left to find."

# Each row: emoji, name, rarity, bonuses as fractions in STAT_ order
# [procurement, delivery, marketing, income, war], description, ability.
# 15 common (one small stat), 10 rare (one larger stat or two small ones),
# 5 legendary (big boosts), and 1 mythic (every stat). The player owns
# at most one of each.
ARTIFACT_ROWS = [
    ["📎", "Clippers Desktop Assistant", RARITY_COMMON, [0.03, 0, 0, 0, 0],
     "He's trying his best.",
     ABILITY_NONE],
    ["🪑", "RGB Gaming Chair", RARITY_COMMON, [0.04, 0, 0, 0, 0],
     "If you change the color to all red it goes faster.",
     ABILITY_NONE],
    ["☕", "Coffee Additives", RARITY_COMMON, [0, 0.03, 0, 0, 0],
     "The recipe came to us in a dream.", ABILITY_NONE],
    ["🧿", "Work Performance Monitoring Camera", RARITY_COMMON,
     [0, 0.04, 0, 0, 0],
     "Caught in 4K Ultra HD with HDR.", ABILITY_NONE],
    ["🏷️", "210% Markup Sticker", RARITY_COMMON, [0, 0, 0.03, 0, 0],
     "Everything must go!", ABILITY_NONE],
    ["🥉", "Medal", RARITY_COMMON, [0, 0, 0.04, 0, 0],
     "This is a medal.", ABILITY_NONE],
    ["🧾", "Paperwork Generator", RARITY_COMMON, [0, 0, 0, 0.02, 0],
     "ChatWarehouse please fill these forms make no mistakes.",
     ABILITY_NONE],
    ["🖊️", "Very Smooth Writing Pen", RARITY_COMMON, [0, 0, 0, 0.03, 0],
     "Prevents carpal tunnel.", ABILITY_NONE],
    ["🏆", "W Works", RARITY_COMMON, [0, 0, 0, 0.03, 0],
     "Idk bro use it to gaslight your investors. It looks cool.",
     ABILITY_NONE],
    ["🧯", "OSHA Compliant Safety Equipment", RARITY_COMMON,
     [0, 0, 0, 0, 0.05],
     "Helps us not end up on a LSCSB video.", ABILITY_NONE],
    ["🔭", "Looking Glass", RARITY_COMMON, [0, 0, 0, 0, 0.05],
     "Has 28 separate markings for ranging stuff.",
     ABILITY_NONE],
    ["🗿", "Folk", RARITY_RARE, [0, 0, 0, 0.06, 0],
     "From folk valley.",
     ABILITY_NONE],
    ["😺", "Hi (It Was Revealed by Scientists)", RARITY_RARE,
     [0, 0.08, 0, 0, 0],
     "Scientists reveal the hi.",
     ABILITY_NONE],
    ["🪿", "Untitled Goose", RARITY_RARE, [0.05, 0.03, 0, 0, 0],
     "This joke stopped being funny 8 years ago.",
     ABILITY_NONE],
    ["🥈", "Impressive Medal", RARITY_RARE, [0, 0, 0.05, 0.04, 0],
     "There is more. Dear god.", ABILITY_NONE],
    # These two also slow the war's threat meter while placed
    # (THREAT_GROWTH_REDUCTIONS).
    ["🪖", DENIAL_DEVICE_ARTIFACT, RARITY_RARE, [0, 0, 0, 0, 0.10],
     "Good for PR.",
     ABILITY_NONE],
    ["📻", INTERCOM_MUSIC_ARTIFACT, RARITY_RARE, [0, 0, 0.06, 0, 0],
     "I'm not sure if this is actually effective.",
     ABILITY_NONE],
    ["👑", "Hat for Aura or Something", RARITY_LEGENDARY,
     [0, 0.10, 0.15, 0, 0],
     '"Once you unlock image perms you own the chat."',
     ABILITY_NONE],
    ["💼", "Briefcase that Never Gets Disorganized", RARITY_LEGENDARY,
     [0.10, 0, 0, 0.20, 0],
     "I would kill to have this in real life.",
     ABILITY_NONE],
    ["🐉", "Divine Guardians of the Eastern Wind", RARITY_LEGENDARY,
     [0, 0, 0, 0, 0.20],
     "Chinese Pool.", ABILITY_CASINO_WIN],
    ["🥇", "Very Impressive Medal", RARITY_LEGENDARY, [0, 0, 0.15, 0.10, 0],
     "This is getting ridiculous.", ABILITY_NONE],
    ["🏅", "The Medal", RARITY_MYTHIC, [0.10, 0.10, 0.10, 0.10, 0.10],
     "Oh my god, finally.", ABILITY_NONE],
    # Military salvage: every one raises air defense damage.
    ["🏏", "Anti FPV Stick", RARITY_COMMON, [0, 0, 0, 0, 0.05],
     "It works in real life.", ABILITY_NONE],
    ["🥽", "Red Colored Gen 1 Thermals", RARITY_COMMON, [0, 0, 0, 0, 0.04],
     "Second to none!", ABILITY_NONE],
    ["⚙️", "Off Center Rotary Cannon Pivot Mount", RARITY_COMMON,
     [0, 0, 0, 0, 0.04],
     "Spin me right round.", ABILITY_NONE],
    ["🧢", "Slightly Soaked Paratrooper's Beret", RARITY_COMMON,
     [0, 0, 0, 0, 0.04],
     "And a bouquet for the paratroopers.", ABILITY_NONE],
    ["📡", "1/295th of an AESA Radar", RARITY_RARE, [0, 0, 0, 0, 0.08],
     "SPY-1/295D", ABILITY_NONE],
    ["🕹️", "LoM-35 Cockpit Parts", RARITY_RARE, [0, 0, 0, 0, 0.10],
     "Do not send aircraft parts through the postal service.", ABILITY_NONE],
    ["🎯", "Anti Air Recoilless Rifle", RARITY_RARE, [0, 0, 0, 0, 0.08],
     "Sends a countermass out the back, clear backblast!",
     ABILITY_NONE],
    ["📶", "ECCCCCCCCCCCCCCCM", RARITY_RARE, [0, 0, 0, 0, 0.09],
     "To counter ECCCCCCCCCCCCCCM.",
     ABILITY_NONE],
    ["⚡", "The Macrowave", RARITY_LEGENDARY, [0, 0, 0, 0, 0.25],
     "It's a weird modified microwave.",
     ABILITY_NONE],
]

EXPEDITION_AMOUNTS = [1, 5, 10, 100]
EXPEDITION_BASE_COST = 500.0
# Each expedition costs this much more than the one before it.
EXPEDITION_COST_GROWTH = 1.06

GRID_ROWS = 2
GRID_COLUMNS = 6
GRID_SLOT_COUNT = GRID_ROWS * GRID_COLUMNS
EMPTY_SLOT = "(empty)"
# Artifact.slot holds this when the artifact isn't in the grid.
NOT_PLACED = -1
# What the linear search returns when it finds nothing.
NOT_FOUND = -1

PAGE_CASINO = "casino"
# The casino's games. GAME_NONE means no game is on the table.
GAME_NONE = ""
GAME_TYPING = "typing"
GAME_HIGHER_LOWER = "higher_lower"
GAME_WORDLE = "wordle"
GAME_TRIVIA = "trivia"
GAME_TRICK = "trick"
# The Divine Sight screen of the Divine Guardians of the Eastern Wind
# (not a game on the menu, so it is not in GAME_ROWS).
GAME_GUARDIAN = "guardian"
# Each row: game, title, and the rules shown on its card.
GAME_ROWS = [
    [GAME_TYPING, "⌨️ Typing Test",
     "Type the prompt exactly. Accuracy and speed multiply the bet."],
    [GAME_HIGHER_LOWER, "🃏 Higher or Lower",
     "Guess whether the next card is higher or lower. Each right guess adds "
     "x0.5; a tie loses. Cash out any time."],
    [GAME_WORDLE, "🔤 One-Letter Wordle",
     "Find the secret letter in 5 guesses. Each hint says earlier or later "
     "in the alphabet. Fewer guesses pay more."],
    [GAME_TRIVIA, "🎓 Corporate Trivia",
     "Answer one question. The examiners grade at their own discretion."],
    [GAME_TRICK, "🧠 97.5% Get This Right",
     "One trick question. A small prize and a large embarrassment."],
]

# Bets are minutes of the current income. The ▼ and ▲ buttons move
# State.bet_minutes from one step to the next.
BET_MINUTE_STEPS = [1, 2, 3, 5, 10, 15, 20, 30, 45, 60]
# The smallest bet, used while income is still tiny.
MIN_BET = 10
# A bet can be at most this fraction of the player's current money.
CASINO_MAX_BET_FRACTION = 0.8
CHARACTERS_PER_WORD = 5
INVALID_BET_MESSAGE = "The casino rejects that bet. Check the limit."
BUSY_MESSAGE = "Finish the game on the table first."

# Typing faster than this (words per minute) counts as pasting: no payout.
MAX_HUMAN_WPM = 200
FOUL_PLAY_TEXT = " The casino suspects foul play."
# The shown prompt gets an invisible character after every this many
# letters, so pasted text no longer matches the stored prompt.
ZERO_WIDTH_EVERY = 3
# ADVANCED: "\u200b" is a Unicode escape for the zero-width space, a
# character that takes up no room on screen but is still part of the text.
ZERO_WIDTH_SPACE = "\u200b"

# Each row: lowest value that earns the tier, and its payout multiplier.
# Rows must go from lowest to highest.
ACCURACY_TIERS = [[0.0, 0.0], [0.8, 0.5], [0.95, 1.0], [1.0, 1.5]]
# The values here are words per minute.
SPEED_TIERS = [[0.0, 0.5], [20.0, 1.0], [40.0, 1.5], [70.0, 2.0]]

# One pool for everyone, so the reward is the same for every player.
TYPING_PROMPTS = [
    "the box is on the big truck and the van is out",
    "we move the goods to the store and then go back",
    "please pack each order and put it near the door",
    "all of our workers are happy and that is a rule",
    "Our Q4 Outlook is 100% positive and 0% audited.",
    "Overtime is Optional, and Optional means 60 hours.",
    "Our Office has an Open door policy and 0 doors.",
    "Profits rose 200% once we stopped buying chairs and desks.",
]

# Higher or Lower: cards run from ace (1) to king (13).
CARD_NAMES = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q",
              "K"]
GUESS_HIGHER = "higher"
GUESS_LOWER = "lower"
# Each right guess adds this to the cash-out multiplier (x1 at the start).
HIGHER_LOWER_STEP = 0.5

# One-Letter Wordle.
ALPHABET = "abcdefghijklmnopqrstuvwxyz"
# The payout multiplier for a win on guess 1, 2, 3, 4, or 5. Halving the
# range each guess (binary search) always finds the letter by guess 5.
WORDLE_MULTIPLIERS = [8.0, 4.0, 2.0, 1.2, 0.6]

# Trivia: RNG decides whether an answer counts, whatever was picked.
TRIVIA_WIN_PERCENT = 50
TRIVIA_MULTIPLIER = 1.9
# Each row: the question and its four answers.
TRIVIA_QUESTIONS = [
    ["In what year was the first warehouse built?",
     ["3000 BC", "1066", "1999", "Last Tuesday"]],
    ["How many boxes can a forklift carry, emotionally?",
     ["One", "Twelve", "None", "All of them"]],
    ["Which department approves the approval forms?",
     ["Compliance", "Legal", "The Approvals Department", "Nobody"]],
    ["What does the 'Inc.' in Untitled Warehouse Inc. stand for?",
     ["Incorporated", "Incoming", "Incomplete", "Incognito"]],
    ["What is the top speed of an unladen delivery drone?",
     ["40 km/h", "Classified", "It depends on the drone", "Yes"]],
    ["Who moved the cheese in the staff fridge?",
     ["Logistics", "Human Resources", "You did", "The Government"]],
]

# The Trick Quiz pays this multiple of the bet for a right answer.
TRICK_MULTIPLIER = 1.3
# Each row: the question, its four answers, and the right answer's index.
TRICK_QUESTIONS = [
    ["A truck holds 10 boxes. You load 10, then unload 3. How many boxes "
     "did you load?", ["7", "10", "13", "3"], 1],
    ["Which weighs more: 500 kg of feathers or 500 kg of bricks?",
     ["The bricks", "The feathers", "They weigh the same", "The pallet"],
     2],
    ["In a forklift race, you pass the driver in 2nd place. What place "
     "are you in now?", ["1st", "2nd", "3rd", "Fired"], 1],
    ["Spell 'warehouse' backwards.",
     ["esuoherawr", "esuohraew", "esuoheraw", "warehouse"], 2],
    ["The memo says: 'Do not read this sentence.' Did you obey?",
     ["Yes", "No", "I can't read", "Only on weekends"], 1],
    ["A shift starts at 9:00 and lasts 8 hours with no breaks (policy). "
     "When does it end?", ["17:00", "16:00", "18:00", "Never"], 0],
    ["How many letters are in 'the alphabet'?", ["26", "11", "8", "3"], 1],
    ["Which month has a letter Q in its name?",
     ["June", "None of them", "October", "Quarterly"], 1],
    ["What is 2 + 2 x 2?", ["8", "6", "4", "2"], 1],
    ["You have 3 crates and take away 2. How many crates do you have?",
     ["1", "2", "3", "5"], 1],
    ["At Untitled Warehouse Inc., what goes up but never comes down?",
     ["Prices", "Wages", "Morale", "The elevator"], 0],
    ["Click the smallest number.", ["0.5", "0.25", "0.125", "1"], 2],
    ["How many times can you subtract 5 from 25?",
     ["5", "Once", "4", "20"], 1],
    ["Which of these is not a fruit?",
     ["Tomato", "Banana", "Forklift", "Apple"], 2],
    ["A rooster lays an egg on the warehouse roof. Which way does it "
     "roll?", ["Left", "Right", "Down", "Roosters don't lay eggs"], 3],
]

# With the Divine Guardians of the Eastern Wind placed, starting a game
# opens the Divine Sight screen: a GUARDIAN_GRID_SIZE x GUARDIAN_GRID_SIZE
# grid of tiles, one slightly off-color. Picking it wins the game and pays
# GUARDIAN_MULTIPLIER x the bet; a wrong tile deals the game normally.
GUARDIAN_MULTIPLIER = 2.0
GUARDIAN_GRID_SIZE = 6
# How many color sets the grid can use (THEME_CSS .sight-0 to .sight-3).
GUARDIAN_PALETTES = 4
SIGHT_START_TEXT = ("🐉 The Divine Guardians open your eyes. One tile is "
                    + "not like the others.")
GUARDIAN_MISS_TEXT = ("The Guardians look away: wrong tile. Your game is "
                      + "dealt normally.")


# ---------------------------------------------------------------------------
# Theme: colors and layout for every page
# ---------------------------------------------------------------------------

# Each row: button text, route, the page it shows, and the feature that
# must be revealed before the button appears ("" = always shown).
NAV_ROWS = [
    ["Company", "company_page", PAGE_COMPANY, ""],
    ["Research", "research_page", PAGE_RESEARCH, FEATURE_RESEARCH],
    ["Business", "business_page", PAGE_BUSINESS, FEATURE_GOODS],
    ["Artifacts", "artifacts_page", PAGE_ARTIFACTS, FEATURE_ARTIFACTS],
    ["Casino", "casino_page", PAGE_CASINO, FEATURE_CASINO],
    ["War", "war_page", PAGE_WAR, FEATURE_WAR],
    ["Inbox", "inbox_page", PAGE_INBOX, ""],
]

# ADVANCED: This is CSS, the language browsers use to style a page. Each
# rule names a CSS class (".card") and sets its colors, spacing, and layout.
# Components get those class names through classes="..." in the page
# helpers. "display: grid" and "display: flex" line things up in rows and
# columns; the @media rule stacks the columns on narrow (phone) screens.
# @keyframes describes an animation: the Inbox button's gentle pulse.
THEME_CSS = """
:root {
  --ink: #1f2933;
  --muted: #5f6b7a;
  --paper: #eef0f2;
  --card: #ffffff;
  --line: #d8dde3;
  --slate: #1f2a37;
  --slate-light: #2d3b4d;
  --amber: #f5b301;
  --amber-dark: #c98f00;
  --warn: #c0392b;
  --track-procurement: #2e86de;
  --track-delivery: #27ae60;
  --track-warehouse: #8e5cc4;
  --track-marketing: #e67e22;
  --track-other: #95a5a6;
  --sight-0: #c0392b;
  --sight-0-odd: #cb4437;
  --sight-1: #2e86de;
  --sight-1-odd: #3c90e2;
  --sight-2: #27ae60;
  --sight-2-odd: #2fb869;
  --sight-3: #8e5cc4;
  --sight-3-odd: #9867cb;
}
html, body {
  background: var(--paper);
}
body .drafter-frame-- {
  max-width: none;
  margin: 0;
}
body .drafter-body-- {
  font-family: system-ui, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  font-size: 15px;
  line-height: 1.4;
  color: var(--ink);
  padding: 0 0 24px 0;
}
body .drafter-body-- h1 {
  font-size: 1.2rem !important;
  letter-spacing: 0 !important;
  margin: 0;
}
body .drafter-body-- h2 {
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
  margin: 0;
}
body .drafter-body-- button {
  font: inherit;
  font-size: 0.9rem;
  padding: 5px 11px;
  margin: 2px;
  border-radius: 6px;
  border: 1px solid var(--slate);
  background: var(--slate);
  color: #ffffff;
  box-shadow: none;
}
body .drafter-body-- button:hover {
  background: var(--slate-light);
}
body .drafter-body-- input,
body .drafter-body-- select,
body .drafter-body-- textarea {
  font: inherit;
  padding: 5px 8px;
  margin: 2px 0;
  border: 1px solid var(--line);
  border-radius: 6px;
  background: #ffffff;
  color: var(--ink);
}
body .drafter-body-- input[type=checkbox] {
  transform: none;
  width: 18px;
  height: 18px;
  margin: 0;
  accent-color: var(--amber-dark);
}
body .drafter-body-- ul {
  margin: 0;
  padding-left: 18px;
}
body .drafter-body-- li {
  margin: 3px 0;
}
.topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  background: var(--slate);
  color: #ffffff;
  padding: 8px 16px 10px 16px;
  border-bottom: 4px solid var(--amber);
}
.topbar-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 16px;
  max-width: 1100px;
  margin: 0 auto;
}
.topbar-row h1 {
  color: #ffffff;
  margin-right: auto;
}
body .drafter-body-- .nav button {
  background: transparent;
  border-color: transparent;
  color: #c9d2dc;
}
body .drafter-body-- .nav button:hover {
  background: var(--slate-light);
}
body .drafter-body-- .nav button.current {
  background: var(--amber);
  border-color: var(--amber);
  color: var(--slate);
  font-weight: 600;
}
body .drafter-body-- .nav button.nav-alert {
  color: var(--amber);
  border-color: var(--amber);
}
body .drafter-body-- .nav button.nav-alert.current {
  color: var(--slate);
}
body .drafter-body-- .nav button.nav-pulse {
  animation: nav-pulse 2s ease-in-out infinite;
}
@keyframes nav-pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(245, 179, 1, 0); }
  50% { box-shadow: 0 0 0 4px rgba(245, 179, 1, 0.45); }
}
#live_numbers {
  max-width: 1100px;
  margin: 0 auto;
}
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}
.chip {
  display: flex;
  flex-direction: column;
  min-width: 88px;
  padding: 3px 9px;
  border-radius: 6px;
  background: var(--slate-light);
}
.chip-label {
  font-size: 0.68rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #a9b4c1;
}
.chip-value {
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.chip.money {
  background: var(--amber);
  color: var(--slate);
}
.chip.money .chip-label {
  color: var(--slate);
}
.chip.money .chip-value {
  font-size: 1.15rem;
}
.chip.warn {
  background: var(--warn);
}
.topbar.static {
  position: static;
}
.topbar .card {
  color: var(--ink);
}
.war-board {
  display: grid;
  gap: 10px;
  max-width: 1100px;
  margin: 10px auto 0 auto;
}
.scroll-list {
  max-height: 260px;
  overflow-y: auto;
}
.list-row {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  padding: 4px 0;
  border-bottom: 1px solid var(--line);
  font-variant-numeric: tabular-nums;
}
.list-row.destroyed {
  color: var(--muted);
  text-decoration: line-through;
}
.chip.warn .chip-label {
  color: #ffd7d2;
}
.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 6px;
}
.tag {
  font-size: 0.8rem;
  padding: 1px 8px;
  border-radius: 999px;
  border: 1px solid var(--amber);
  color: var(--amber);
}
.fx {
  font-weight: 700;
}
.tag .fx {
  color: #ffffff;
}
.page {
  max-width: 1100px;
  margin: 0 auto;
  padding: 16px 16px 0 16px;
}
/* #live_area is only a container for tick Fragments. display: contents
   removes its box from the layout, so the sticky top bar sticks to the
   whole page instead of only to #live_area. */
#live_area {
  display: contents;
}
.email-body {
  white-space: pre-line;
  margin: 10px 0;
}
.news-scroll {
  max-height: 7.5em;
  overflow-y: auto;
}
.dashboard,
.two-col {
  display: grid;
  grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
  gap: 16px;
  align-items: start;
}
.two-col {
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
}
.card {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 12px 14px;
  margin-bottom: 16px;
}
.card.narrow {
  max-width: 640px;
}
.card-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
}
.muted {
  color: var(--muted);
  font-size: 0.85rem;
}
.big-number {
  font-size: 1.5rem;
  font-weight: 600;
}
.button-row {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-top: 6px;
}
body .drafter-body-- .segmented button {
  background: #ffffff;
  border-color: var(--line);
  color: var(--ink);
  min-width: 44px;
}
body .drafter-body-- .segmented button.current {
  background: var(--slate);
  border-color: var(--slate);
  color: #ffffff;
}
.buy-row {
  display: grid;
  grid-template-columns: 32px minmax(0, 1fr) auto;
  align-items: center;
  gap: 10px;
  padding: 7px 0;
  border-top: 1px solid var(--line);
}
.buy-row.track-procurement { border-left: 4px solid var(--track-procurement); }
.buy-row.track-delivery { border-left: 4px solid var(--track-delivery); }
.buy-row.track-warehouse { border-left: 4px solid var(--track-warehouse); }
.buy-row.track-marketing { border-left: 4px solid var(--track-marketing); }
.buy-row.track-other { border-left: 4px solid var(--track-other); }
.buy-row[class*="track-"] {
  padding-left: 8px;
}
.sight-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 6px;
  max-width: 360px;
  margin: 8px auto;
}
body .drafter-body-- button.sight-tile {
  aspect-ratio: 1;
  width: 100%;
  margin: 0;
  padding: 0;
  border: none;
}
body .drafter-body-- button.sight-0,
body .drafter-body-- button.sight-0:hover {
  background: var(--sight-0);
}
body .drafter-body-- button.sight-0.sight-odd,
body .drafter-body-- button.sight-0.sight-odd:hover {
  background: var(--sight-0-odd);
}
body .drafter-body-- button.sight-1,
body .drafter-body-- button.sight-1:hover {
  background: var(--sight-1);
}
body .drafter-body-- button.sight-1.sight-odd,
body .drafter-body-- button.sight-1.sight-odd:hover {
  background: var(--sight-1-odd);
}
body .drafter-body-- button.sight-2,
body .drafter-body-- button.sight-2:hover {
  background: var(--sight-2);
}
body .drafter-body-- button.sight-2.sight-odd,
body .drafter-body-- button.sight-2.sight-odd:hover {
  background: var(--sight-2-odd);
}
body .drafter-body-- button.sight-3,
body .drafter-body-- button.sight-3:hover {
  background: var(--sight-3);
}
body .drafter-body-- button.sight-3.sight-odd,
body .drafter-body-- button.sight-3.sight-odd:hover {
  background: var(--sight-3-odd);
}
.track-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 0.85rem;
  color: var(--muted);
}
.track-legend span {
  padding-left: 6px;
}
.track-legend .track-procurement {
  border-left: 4px solid var(--track-procurement);
}
.track-legend .track-delivery {
  border-left: 4px solid var(--track-delivery);
}
.track-legend .track-warehouse {
  border-left: 4px solid var(--track-warehouse);
}
.track-legend .track-marketing {
  border-left: 4px solid var(--track-marketing);
}
.emoji {
  font-size: 1.4rem;
  text-align: center;
}
.item-name {
  font-weight: 600;
}
/* Gray until affordable; build_afford_css turns them amber. */
body .drafter-body-- .buy-row button,
body .drafter-body-- .expedition button {
  font-weight: 600;
  min-width: 150px;
}
.afford-marker {
  display: none;
}
body .drafter-body-- .check-row input[type=checkbox] {
  flex-shrink: 0;
}
.check-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 7px 0;
  border-top: 1px solid var(--line);
}
body .drafter-body-- .artifact-grid table {
  width: 100%;
  table-layout: fixed;
  margin: 4px 0 0 0;
  box-shadow: none;
}
body .drafter-body-- .artifact-grid td {
  padding: 8px 4px;
  text-align: center;
  font-size: 0.8rem;
  border: 1px solid var(--line);
}
.slot-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 8px;
}
body .drafter-body-- .slot-grid select {
  width: 100%;
}
.form-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin: 6px 0;
}
.world-map {
  display: block;
  width: 100%;
  height: auto;
  border-radius: 8px;
  margin: 8px 0;
}
.location-row {
  margin: 4px 0;
  text-align: left;
}
.map-card .world-map {
  max-width: 480px;
}
.prompt {
  user-select: none;
  font-family: ui-monospace, Consolas, monospace;
  background: var(--paper);
  border-left: 4px solid var(--amber);
  padding: 8px 10px;
  margin: 6px 0;
}
body .drafter-body-- textarea {
  width: 100%;
  min-height: 90px;
  box-sizing: border-box;
}
.result:empty {
  display: none;
}
.result {
  font-weight: 600;
  margin-bottom: 8px;
}
.card.start {
  max-width: 460px;
  margin: 12vh auto 0 auto;
  text-align: center;
}
body .drafter-body-- .card.start h1 {
  font-size: 1.7rem !important;
  margin-bottom: 6px;
}
@media (max-width: 760px) {
  .dashboard,
  .two-col {
    grid-template-columns: minmax(0, 1fr);
  }
  .slot-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .chip {
    min-width: 0;
    padding: 2px 7px;
  }
  .chip-label {
    font-size: 0.6rem;
  }
  .chip-value,
  .chip.money .chip-value {
    font-size: 0.85rem;
  }
  .tag {
    font-size: 0.72rem;
  }
  body .drafter-body-- .buy-row button {
    min-width: 0;
    font-size: 0.82rem;
  }
  .topbar {
    padding: 6px 10px 8px 10px;
  }
  .page {
    padding: 12px 10px 0 10px;
  }
}
"""


def afford_css_keys(item_count: int) -> list[str]:
    """List every key a button's need- class can have.

    Args:
        item_count: How many buy items the catalog has.

    Returns:
        "item-0" to "item-(item_count - 1)", then "exped-" plus each
        EXPEDITION_AMOUNTS entry.
    """
    keys = []
    for item_index in range(item_count):
        keys.append("item-" + str(item_index))
    for count in EXPEDITION_AMOUNTS:
        keys.append("exped-" + str(count))
    return keys


assert_equal(afford_css_keys(2), ["item-0", "item-1", "exped-1", "exped-5",
                                  "exped-10", "exped-100"])


def afford_selectors(keys: list[str], suffix: str) -> str:
    """Join one CSS selector per key into a selector list.

    Args:
        keys: Keys from afford_css_keys.
        suffix: Added to each selector (":hover" or "").

    Returns:
        The selectors, separated by commas.
    """
    selectors = ""
    for key in keys:
        if selectors != "":
            selectors = selectors + ",\n"
        # ADVANCED: ":has(...)" is CSS that matches an element containing
        # something. Here the page body matches while the hidden marker
        # in #live_numbers has the "afford-" class, so the button with the
        # same "need-" class turns amber without ever being redrawn.
        selectors = (selectors + "body:has(.afford-" + key + ") "
                     + ".drafter-body-- button.need-" + key + suffix)
    return selectors


assert_equal(afford_selectors(["item-0"], ":hover"),
             "body:has(.afford-item-0) .drafter-body-- "
             + "button.need-item-0:hover")


def build_afford_css(keys: list[str]) -> str:
    """Build the CSS that colors affordable buttons amber.

    Args:
        keys: Every key from afford_css_keys.

    Returns:
        Two CSS rules: amber for affordable buttons, darker on hover.
    """
    return (afford_selectors(keys, "") + " {\n"
            + "  background: var(--amber);\n"
            + "  border-color: var(--amber-dark);\n"
            + "  color: var(--slate);\n}\n"
            + afford_selectors(keys, ":hover") + " {\n"
            + "  background: var(--amber-dark);\n}\n")


assert_equal(build_afford_css(["exped-5"])[:59],
             "body:has(.afford-exped-5) .drafter-body-- button.need-exped")


add_website_css(THEME_CSS
                + build_afford_css(afford_css_keys(len(STARTING_ITEM_ROWS))))


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------

@dataclass
class BuyItem:
    """One thing the player can purchase on the company page.

    Attributes:
        name: The item's display name.
        emoji: A placeholder picture for the item.
        base_cost: The price of the first unit.
        effect_kind: Which stat it improves (an EFFECT_ constant).
        effect_amount: How much each owned unit improves that stat.
        is_one_time: Whether it can only be bought once.
        required_research: Research needed for it to appear ("" = none).
        is_foreign: Whether it is foreign-made (buying it during the war
            lowers the Government's opinion).
        owned: How many units the player has bought.
    """
    name: str
    emoji: str
    base_cost: float
    effect_kind: str
    effect_amount: int
    is_one_time: bool
    required_research: str
    is_foreign: bool
    owned: int


@dataclass
class GoodsType:
    """One kind of goods the company can choose to sell.

    Attributes:
        name: The goods type's display name.
        emoji: A placeholder picture for the goods type.
        input_name: The name of its CheckBox on the Business page.
        required_research: Research needed for it to appear ("" = none).
        is_war_good: Whether its sales count as war goods sold.
        is_sanctioned: Whether wartime sanctions stop it being sold.
        is_selling: Whether the company currently sells it.
    """
    name: str
    emoji: str
    input_name: str
    required_research: str
    is_war_good: bool
    is_sanctioned: bool
    is_selling: bool


@dataclass
class Policy:
    """One corporate policy with upsides and downsides.

    Attributes:
        name: The policy's display name.
        emoji: A placeholder picture for the policy.
        input_name: The name of its CheckBox on the Business page.
        stocking_bonus: Extra stocking rate as a fraction.
        delivery_bonus: Extra delivery capacity as a fraction.
        income_bonus: Extra income as a fraction.
        loyalty_change: Amount added to the loyalty target.
        strike_risk: Added chance of a strike each tick, from 0 to 1.
        needs_unlock: Whether an unlock purchase is required first.
        required_research: Research needed before it can be used ("" =
            none).
        opinion_drain: Government opinion lost per second while active.
        is_active: Whether the policy is currently in force.
    """
    name: str
    emoji: str
    input_name: str
    stocking_bonus: float
    delivery_bonus: float
    income_bonus: float
    loyalty_change: float
    strike_risk: float
    needs_unlock: bool
    required_research: str
    opinion_drain: float
    is_active: bool


@dataclass
class Research:
    """One research project the player can pay for once.

    Attributes:
        name: The research's display name.
        emoji: A placeholder picture for the research.
        description: The funny corporate flavor text.
        category: One of the CATEGORY_ constants.
        cost: The money it costs to complete.
        stocking_bonus: Extra stocking rate as a fraction once done.
        delivery_bonus: Extra delivery capacity as a fraction once done.
        market_bonus: Customers added to the market size once done.
        goods_name: The goods type whose bonus it raises ("" for none).
        goods_bonus: The income bonus it adds to that goods type.
        prerequisite: Research that must be done first ("" for none).
        unlock_at_earned: Lifetime earnings needed for it to appear.
        headline: The World News headline posted when it is done.
        requires_war: Whether it only appears once the war has started.
        sanction_recovery: Income multiplier won back from sanctions once
            done (0 for research that isn't a workaround).
        is_done: Whether the player has completed it.
    """
    name: str
    emoji: str
    description: str
    category: str
    cost: float
    stocking_bonus: float
    delivery_bonus: float
    market_bonus: int
    goods_name: str
    goods_bonus: float
    prerequisite: str
    unlock_at_earned: float
    headline: str
    requires_war: bool
    sanction_recovery: float
    is_done: bool


@dataclass
class Company:
    """One company the player can acquire (buy once).

    Attributes:
        name: The company's display name.
        emoji: A placeholder picture for the company.
        description: The funny corporate flavor text.
        sector: One of the SECTOR_ constants; decides what it does.
        cost: The money it costs to acquire.
        effect_amount: How big its effect is: an income bonus fraction
            (supplier), customers (logistics), loyalty points (media), or
            the fraction of confiscations it shields (bank).
        goods_name: The goods type a supplier supplies ("" for others).
        required_research: Research needed for it to appear ("" = none).
        requires_war: Whether it only comes up for sale once the war
            starts.
        opinion_cost: The Government opinion it costs to acquire
            (negative: the Government's opinion rises instead).
        upkeep: Money it costs per second while owned (arms bailouts).
        required_company: A company that must be owned before this one
            comes up for sale ("" for none).
        kind: One of the COMPANY_ constants (high-tech, essential, plain).
        is_owned: Whether the player has acquired it.
        is_exempt: Whether its goods are exempt from sanctions (a
            high-tech company owned when the war started).
    """
    name: str
    emoji: str
    description: str
    sector: str
    cost: float
    effect_amount: float
    goods_name: str
    required_research: str
    requires_war: bool
    opinion_cost: float
    upkeep: float
    required_company: str
    kind: str
    is_owned: bool
    is_exempt: bool


@dataclass
class Artifact:
    """An artifact the player owns.

    Attributes:
        emoji: The placeholder picture.
        name: The artifact's name.
        rarity: One of the RARITY_ constants.
        procurement_bonus: Extra stocking while placed, as a fraction.
        delivery_bonus: Extra delivery while placed, as a fraction.
        marketing_bonus: Extra customers while placed, as a fraction.
        income_bonus: Extra income while placed, as a fraction.
        war_bonus: Extra air defense damage while placed, as a fraction.
        description: The funny corporate flavor text.
        ability: A legendary ability (ABILITY_ constant), or ABILITY_NONE.
        slot: The grid slot it sits in (0-11), or NOT_PLACED.
    """
    emoji: str
    name: str
    rarity: str
    procurement_bonus: float
    delivery_bonus: float
    marketing_bonus: float
    income_bonus: float
    war_bonus: float
    description: str
    ability: str
    slot: int


@dataclass
class Attacker:
    """One enemy drone, missile, or bomber in the current wave.

    Attributes:
        name: The attacker's display name.
        emoji: A placeholder picture.
        altitude: One of the ALTITUDE_ constants.
        max_hp: Its starting HP.
        hp: HP left; 0 means it was shot down.
        spawn_name: The attacker it spawns ("" if it spawns nothing).
        spawn_count: How many it spawns.
        spawn_ms_left: Milliseconds until it spawns (0 once it has, or
            if it never does).
    """
    name: str
    emoji: str
    altitude: str
    max_hp: float
    hp: float
    spawn_name: str
    spawn_count: int
    spawn_ms_left: int


@dataclass
class DefenseEquipment:
    """One kind of air defense the company can buy and keep.

    Attributes:
        name: The equipment's display name.
        emoji: A placeholder picture.
        cost: The price of one unit.
        dps_high: Damage per second against high altitude attackers.
        dps_medium: Damage per second against medium altitude attackers.
        dps_low: Damage per second against low altitude attackers.
        owned: How many units the company owns.
        is_foreign: Whether it is foreign-made (buying it lowers the
            Government's opinion).
    """
    name: str
    emoji: str
    cost: float
    dps_high: float
    dps_medium: float
    dps_low: float
    owned: int
    is_foreign: bool


@dataclass
class TypingRound:
    """One typing test, from when it starts until it is submitted.

    Attributes:
        prompt: The text to type; empty when no round is running.
        bet: The money already paid to enter this round.
        start_time: The clock reading (in seconds) when the round began.
    """
    prompt: str
    bet: int
    start_time: float


@dataclass
class CasinoRound:
    """One game of Higher or Lower, One-Letter Wordle, Trivia, or Trick Quiz.

    Attributes:
        game: One of the GAME_ constants; GAME_NONE when no game is running.
        bet: The money already paid to play.
        number: The current card (Higher or Lower), the secret letter's
            position in ALPHABET (Wordle), or the question's row (Trivia
            and Trick Quiz).
        guesses: Right guesses so far (Higher or Lower) or wrong guesses
            used (Wordle).
    """
    game: str
    bet: int
    number: int
    guesses: int


@dataclass
class Email:
    """One email in the player's inbox, copied from a row of EMAIL_ROWS.

    Attributes:
        key: The EMAIL_ trigger key of the template it was built from.
        sender: Who the email is from.
        subject: The subject line.
        body: The full text; "\\n" starts a new line.
        tick_received: The value of State.tick_count when it arrived.
        is_read: Whether the player has opened it.
    """
    key: str
    sender: str
    subject: str
    body: str
    tick_received: int
    is_read: bool


@dataclass
class GameEvent:
    """An event announced in the news before it starts (or none).

    Attributes:
        key: The EVENT_ key of its row in EVENT_ROWS ("" = no event).
        warning_ms_left: Milliseconds until it starts (0 once started).
        active_ms_left: Milliseconds it lasts once started.
    """
    key: str
    warning_ms_left: int
    active_ms_left: int


@dataclass
class State:
    """Holds everything the website remembers between pages.

    Attributes:
        company_name: The name the player chose.
        money: Spendable money.
        total_earned: All income ever earned; used to unlock items.
        goods_in_stock: Units currently in the warehouse.
        loyalty: Customer loyalty from 0 to 100; sets demand.
        markup: Sale price multiplier applied to the unit cost.
        buy_amount: How many units one Buy click purchases.
        buy_items: Every purchasable item and how many are owned.
        goods_stocked_last_tick: Units bought in the latest tick.
        goods_sold_last_tick: Units sold in the latest tick.
        income_last_tick: Money earned in the latest tick.
        news_feed: Recent World News headlines, newest first.
        goods_types: Every goods type and whether it is being sold.
        policies: Every corporate policy and whether it is active.
        sells_war_supplies: Whether War Supplies are being sold.
        strike_ticks_left: Ticks until the current strike ends (0 = none).
        current_page: Which PAGE_ constant the player is viewing.
        owned_artifacts: Every artifact found so far.
        expeditions_bought: Expeditions ever bought; raises their price.
        last_expedition_finds: One line per artifact from the last batch.
        controls_signature: Summary of the buttons the last tick drew.
        tick_count: Ticks since the game began; dates each email.
        start_location: The chosen LOCATION_ constant (NO_LOCATION before
            the player chooses).
        typing_round: The casino typing test in progress, if any.
        casino_round: The other casino game in progress, if any.
        bet_minutes: How many minutes of income a casino game bets (one
            of BET_MINUTE_STEPS).
        guardian_game: The game chosen while the Divine Sight screen is
            open (GAME_NONE otherwise).
        last_casino_result: The message from the latest casino action.
        research: Every research project and whether it is done.
        game_phase: One of the PHASE_ constants (peace, war, war over).
        war_goods_sold: War goods sold since the war started.
        war_contribution: The war contribution that gates boss waves
            (war goods sold, worth more after each wave won, plus
            confiscated air defense).
        finale_ms: Milliseconds since the ceasefire (times the Wave 31
            lead-up emails).
        ending: "" until Wave 31 is fought, then ENDING_WON or
            ENDING_LOST.
        peak_income: The highest income in one tick so far (for the
            ending's stats).
        threat: How close the next enemy attack is, from 0 to MAX_THREAT.
        attackers: The attackers in the current wave (empty between waves).
        next_wave: The attackers of the next wave, generated when the
            previous wave ends (empty once the last wave has started).
        defenses: Every kind of air defense and how many are owned.
        wave_number: The number of waves started so far.
        wave_ms_left: Milliseconds left in the current wave (0 = no wave).
        waves_defended: How many waves were destroyed in time.
        raid_ms_left: Milliseconds left of the air raid production penalty.
        last_wave_report: A summary of how the latest wave ended.
        war_won: Whether the last wave was repelled (decides the war).
        inbox: The newest MAX_INBOX_EMAILS emails, newest first.
        sent_email_keys: The key of every template sent so far, so a
            once-only email is never sent twice (one entry per template).
        companies: Every company that can be acquired, and whether it is.
        government_opinion: The Government's opinion of the company,
            from 0 to 100; also spent to acquire companies.
        contributions_made: Patriotic contributions paid so far; raises
            the price of the next one.
        supplies_government: Whether the company hands some stock to the
            Government each wartime tick.
        unlocked_features: The FEATURE_ key of every revealed feature
            (at most one entry per row of FEATURE_ROWS).
        speed_level: How many speed research upgrades are done; picks the
            tick length from TICK_SPEED_LEVELS_MS.
        play_ms: Real milliseconds played (the sum of every tick's length).
        event: The upcoming or running event (key "" = none).
        ms_until_event: Milliseconds until the next event is announced.
        ms_until_flavor_news: Milliseconds until the next flavor headline.
        war_warning_ms_left: Milliseconds until the announced war starts
            (0 = not announced).
        stockpile_mode: Whether stocking fills the warehouse (True) or
            only restocks what can be sold (False).
    """
    company_name: str
    money: float
    total_earned: float
    goods_in_stock: int
    loyalty: float
    markup: float
    buy_amount: int
    buy_items: list[BuyItem]
    goods_stocked_last_tick: int
    goods_sold_last_tick: int
    income_last_tick: float
    news_feed: list[str]
    goods_types: list[GoodsType]
    policies: list[Policy]
    sells_war_supplies: bool
    strike_ticks_left: int
    current_page: str
    owned_artifacts: list[Artifact]
    expeditions_bought: int
    last_expedition_finds: list[str]
    controls_signature: str
    tick_count: int
    start_location: str
    typing_round: TypingRound
    casino_round: CasinoRound
    bet_minutes: int
    guardian_game: str
    last_casino_result: str
    research: list[Research]
    game_phase: str
    war_goods_sold: int
    war_contribution: float
    finale_ms: int
    ending: str
    peak_income: float
    threat: float
    attackers: list[Attacker]
    next_wave: list[Attacker]
    defenses: list[DefenseEquipment]
    wave_number: int
    wave_ms_left: int
    waves_defended: int
    raid_ms_left: int
    last_wave_report: str
    war_won: bool
    inbox: list[Email]
    sent_email_keys: list[str]
    companies: list[Company]
    government_opinion: float
    contributions_made: int
    supplies_government: bool
    unlocked_features: list[str]
    speed_level: int
    play_ms: int
    event: GameEvent
    ms_until_event: int
    ms_until_flavor_news: int
    war_warning_ms_left: int
    stockpile_mode: bool


def make_no_typing_round() -> TypingRound:
    """Build the placeholder that means no typing test is running.

    Returns:
        A TypingRound with an empty prompt.
    """
    return TypingRound("", 0, 0.0)


def make_no_casino_round() -> CasinoRound:
    """Build the placeholder that means no other casino game is running.

    Returns:
        A CasinoRound whose game is GAME_NONE.
    """
    return CasinoRound(GAME_NONE, 0, 0, 0)


def make_no_event() -> GameEvent:
    """Build the placeholder that means no event is announced or running.

    Returns:
        A GameEvent with an empty key.
    """
    return GameEvent("", 0, 0)


def make_starting_items() -> list[BuyItem]:
    """Build fresh BuyItems so the global rows are never modified.

    Returns:
        A new list with one unowned BuyItem per row of STARTING_ITEM_ROWS.
    """
    items = []
    for row in STARTING_ITEM_ROWS:
        items.append(BuyItem(row[0], row[1], row[2], row[3], row[4], row[5],
                             row[6], row[7], 0))
    return items


def make_starting_goods() -> list[GoodsType]:
    """Build fresh GoodsTypes so the global rows are never modified.

    Returns:
        A new list with one unselected GoodsType per goods row.
    """
    goods_types = []
    for row in STARTING_GOODS_ROWS:
        goods_types.append(GoodsType(row[0], row[1], row[2], row[3], row[4],
                                     row[5], False))
    return goods_types


def make_starting_policies() -> list[Policy]:
    """Build fresh Policies so the global rows are never modified.

    Returns:
        A new list with one inactive Policy per policy row.
    """
    policies = []
    for row in STARTING_POLICY_ROWS:
        policies.append(Policy(row[0], row[1], row[2], row[3], row[4], row[5],
                               row[6], row[7], row[8], row[9], row[10],
                               False))
    return policies


def make_starting_research() -> list[Research]:
    """Build fresh Research so the global rows are never modified.

    Returns:
        A new list with one unfinished Research per row of RESEARCH_ROWS.
    """
    research = []
    for row in RESEARCH_ROWS:
        research.append(Research(row[0], row[1], row[2], row[3], row[4],
                                 row[5], row[6], row[7], row[8], row[9],
                                 row[10], row[11], row[12], row[13],
                                 row[14], False))
    return research


def make_starting_companies() -> list[Company]:
    """Build fresh Companies so the global rows are never modified.

    Returns:
        A new list with one unowned Company per row of COMPANY_ROWS.
    """
    companies = []
    for row in COMPANY_ROWS:
        companies.append(Company(row[0], row[1], row[2], row[3], row[4],
                                 row[5], row[6], row[7], row[8], row[9],
                                 row[10], row[11], row[12], False,
                                 False))
    return companies


def make_starting_defenses() -> list[DefenseEquipment]:
    """Build fresh DefenseEquipment so the global rows are never modified.

    Returns:
        A new list with one DefenseEquipment per row of DEFENSE_ROWS.
    """
    defenses = []
    for row in DEFENSE_ROWS:
        defenses.append(DefenseEquipment(row[0], row[1], row[2], row[3],
                                         row[4], row[5], row[6], row[7]))
    return defenses


def make_new_state() -> State:
    """Build the State that a brand new game starts with.

    Returns:
        A new State holding the starting values.
    """
    return State(
        company_name=DEFAULT_COMPANY_NAME,
        money=STARTING_MONEY,
        total_earned=0.0,
        goods_in_stock=0,
        loyalty=STARTING_LOYALTY,
        markup=STARTING_MARKUP,
        buy_amount=STARTING_BUY_AMOUNT,
        buy_items=make_starting_items(),
        goods_stocked_last_tick=0,
        goods_sold_last_tick=0,
        income_last_tick=0.0,
        news_feed=STARTING_NEWS[:],
        goods_types=make_starting_goods(),
        policies=make_starting_policies(),
        sells_war_supplies=False,
        strike_ticks_left=0,
        current_page=PAGE_COMPANY,
        owned_artifacts=[],
        expeditions_bought=0,
        last_expedition_finds=[],
        controls_signature="",
        tick_count=0,
        start_location=NO_LOCATION,
        typing_round=make_no_typing_round(),
        casino_round=make_no_casino_round(),
        bet_minutes=BET_MINUTE_STEPS[0],
        guardian_game=GAME_NONE,
        last_casino_result="",
        research=make_starting_research(),
        game_phase=PHASE_PEACE,
        war_goods_sold=0,
        war_contribution=0.0,
        finale_ms=0,
        ending="",
        peak_income=0.0,
        threat=0.0,
        attackers=[],
        next_wave=[],
        defenses=make_starting_defenses(),
        wave_number=0,
        wave_ms_left=0,
        waves_defended=0,
        raid_ms_left=0,
        last_wave_report="",
        war_won=False,
        inbox=[],
        sent_email_keys=[],
        companies=make_starting_companies(),
        government_opinion=STARTING_OPINION,
        contributions_made=0,
        supplies_government=False,
        unlocked_features=[],
        speed_level=0,
        play_ms=0,
        event=make_no_event(),
        ms_until_event=EVENT_FIRST_MS,
        ms_until_flavor_news=FLAVOR_NEWS_INTERVAL_MS,
        war_warning_ms_left=0,
        stockpile_mode=False,
    )


# ---------------------------------------------------------------------------
# Test helpers: sample data shared by the tests below
# ---------------------------------------------------------------------------

def make_speedy_state(speed_level: int) -> State:
    """Build a new game at a given speed level.

    Args:
        speed_level: A position in TICK_SPEED_LEVELS_MS.

    Returns:
        A new-game State with that speed level.
    """
    state = make_new_state()
    state.speed_level = speed_level
    return state


def make_revealed_state(features: list[str]) -> State:
    """Build a new game with some features already revealed (no emails).

    Args:
        features: The FEATURE_ keys to reveal.

    Returns:
        A new-game State whose unlocked_features is a copy of features.
    """
    state = make_new_state()
    state.unlocked_features = features[:]
    return state


def make_test_item(effect_kind: str, effect_amount: int,
                   owned: int) -> BuyItem:
    """Build a simple 100-cost item for the helper tests.

    Args:
        effect_kind: Which stat the item improves.
        effect_amount: How much each owned unit improves that stat.
        owned: How many units are already owned.

    Returns:
        A repeatable BuyItem that needs no research.
    """
    return BuyItem("Test", "T", 100.0, effect_kind, effect_amount, False,
                   NO_REQUIREMENT, False, owned)


def make_one_time_item(owned: int) -> BuyItem:
    """Build a simple one-time item for the helper tests.

    Args:
        owned: How many units are already owned (0 or 1).

    Returns:
        A one-time BuyItem that is always unlocked.
    """
    return BuyItem("Once", "O", 100.0, EFFECT_UNLOCK, 1, True,
                   NO_REQUIREMENT, False, owned)


def make_test_goods(is_selling: bool) -> GoodsType:
    """Build a simple goods type named "Test" for the helper tests.

    Args:
        is_selling: Whether it is being sold.

    Returns:
        A GoodsType with that value.
    """
    return GoodsType("Test", "T", "sell_test", NO_REQUIREMENT, False, False,
                     is_selling)


def make_test_company(sector: str, effect_amount: float,
                      is_owned: bool) -> Company:
    """Build a simple company for the helper tests.

    Args:
        sector: One of the SECTOR_ constants.
        effect_amount: How big its effect is.
        is_owned: Whether the player owns it.

    Returns:
        A 100-cost Company; a supplier supplies the "Test" goods type.
    """
    goods_name = ""
    if sector == SECTOR_SUPPLIER:
        goods_name = "Test"
    return Company("Test Co.", "C", "Testing.", sector, 100.0,
                   effect_amount, goods_name, NO_REQUIREMENT, False, 5.0,
                   0.0, "", COMPANY_PLAIN, is_owned, False)


def make_exempt_state() -> State:
    """Build a war State that owned Voltik when the war started.

    Returns:
        A war State whose Voltik Electronics Plant (index 2) is owned and
        exempt from sanctions.
    """
    state = make_war_state()
    state.companies[2].is_owned = True
    state.companies[2].is_exempt = True
    return state


def make_owner_state(company_index: int) -> State:
    """Build a new-game State that already owns one company.

    Args:
        company_index: The company's position in state.companies.

    Returns:
        A new-game State where that company is owned.
    """
    state = make_new_state()
    state.companies[company_index].is_owned = True
    return state


def make_acquisitions_state() -> State:
    """Build a State viewing the Acquisitions page with 5000 money.

    Returns:
        A State that can afford the first two companies.
    """
    state = make_new_state()
    state.money = 5000.0
    state.goods_in_stock = 10
    state.current_page = PAGE_ACQUISITIONS
    return state


def expected_after_buying_cleanex() -> State:
    """Build the State expected after acquiring the first company.

    Returns:
        The acquisitions State owning Cleanex, with the money and
        opinion paid, the headline posted, and the first-acquisition email
        sent.
    """
    state = make_acquisitions_state()
    state.money = 5000.0 - COMPANY_ROWS[0][4]
    state.government_opinion = STARTING_OPINION - COMPANY_ROWS[0][9]
    state.companies[0].is_owned = True
    state.news_feed = add_news(state.news_feed,
                               acquisition_headline(state.companies[0]))
    send_email(state, EMAIL_ACQUISITION)
    return state


def make_bailout_state() -> State:
    """Build a war State on the Acquisitions page that can buy arms makers.

    Returns:
        A war State with the Defense Procurement License done, 50000
        money, and 10 units in stock.
    """
    state = make_war_state()
    state.research[8].is_done = True
    state.money = 50000.0
    state.goods_in_stock = 10
    state.current_page = PAGE_ACQUISITIONS
    return state


def expected_after_buying_bronik() -> State:
    """Build the State expected after the bailout of Bronik Armor Factory.

    Returns:
        The bailout State owning Bronik: money paid, opinion raised, the
        headline posted, and the acquisition and warning emails sent.
    """
    state = make_bailout_state()
    state.money = 50000.0 - COMPANY_ROWS[5][4]
    state.government_opinion = STARTING_OPINION - COMPANY_ROWS[5][9]
    state.companies[5].is_owned = True
    state.news_feed = add_news(state.news_feed,
                               acquisition_headline(state.companies[5]))
    send_email(state, EMAIL_ACQUISITION)
    send_email(state, EMAIL_BAILOUT_WARNING)
    return state


def make_distrusted_state() -> State:
    """Build the acquisitions State after it spent all its opinion.

    Returns:
        The acquisitions State with 1 opinion, less than any company costs.
    """
    state = make_acquisitions_state()
    state.government_opinion = 1.0
    return state


def make_contribution_state() -> State:
    """Build a State on the Business page that can afford a contribution.

    Returns:
        A new-game State with 5000 money and 10 units in stock.
    """
    state = make_new_state()
    state.money = 5000.0
    state.goods_in_stock = 10
    state.current_page = PAGE_BUSINESS
    return state


def expected_after_contribution() -> State:
    """Build the State expected after one patriotic contribution.

    Returns:
        The contribution State after paying, with higher opinion.
    """
    state = make_contribution_state()
    state.money = 5000.0 - CONTRIBUTION_BASE_COST
    state.contributions_made = 1
    state.government_opinion = STARTING_OPINION + OPINION_PER_CONTRIBUTION
    state.news_feed = add_news(state.news_feed, CONTRIBUTION_NEWS)
    return state


def make_beloved_state() -> State:
    """Build the contribution State with the best possible opinion.

    Returns:
        The contribution State with opinion at MAX_OPINION.
    """
    state = make_contribution_state()
    state.government_opinion = MAX_OPINION
    return state


def make_test_policy(is_active: bool) -> Policy:
    """Build a policy with one known value for every effect.

    Args:
        is_active: Whether the policy is in force.

    Returns:
        A Policy that does not need an unlock.
    """
    return Policy("Test", "T", "test_policy", 0.5, 0.25, 0.1, -5.0, 0.03,
                  False, NO_REQUIREMENT, 0.0, is_active)


def make_locked_policy() -> Policy:
    """Build an inactive policy that needs an unlock purchase.

    Returns:
        A locked Policy with no effects.
    """
    return Policy("Locked", "L", "locked_policy", 0.0, 0.0, 0.0, 0.0, 0.0,
                  True, NO_REQUIREMENT, 0.0, False)


def make_striking_state(ticks_left: int) -> State:
    """Build a new-game State in the middle of a strike.

    Args:
        ticks_left: How many strike ticks remain.

    Returns:
        A new-game State with that strike.
    """
    state = make_new_state()
    state.strike_ticks_left = ticks_left
    return state


def make_certain_strike_state() -> State:
    """Build a State whose only policy makes a strike certain.

    Returns:
        A new-game State whose next strike roll must succeed.
    """
    state = make_new_state()
    state.policies = [Policy("Riot", "R", "riot", 0.0, 0.0, 0.0, 0.0, 1.0,
                             False, NO_REQUIREMENT, 0.0, True)]
    return state


def make_test_artifact(name: str, income_bonus: float,
                       slot: int) -> Artifact:
    """Build a simple common Artifact for tests that only boosts income.

    Args:
        name: The artifact's name.
        income_bonus: The income bonus while placed.
        slot: The grid slot, or NOT_PLACED.

    Returns:
        A new common Artifact with the emoji "A".
    """
    return Artifact("A", name, RARITY_COMMON, 0.0, 0.0, 0.0, income_bonus,
                    0.0, "Test", ABILITY_NONE, slot)


def make_war_artifact(slot: int) -> Artifact:
    """Build a legendary test Artifact with +50% defense and the casino win.

    Args:
        slot: The grid slot, or NOT_PLACED.

    Returns:
        A new legendary Artifact named "Guard".
    """
    return Artifact("G", "Guard", RARITY_LEGENDARY, 0.0, 0.0, 0.0, 0.0, 0.5,
                    "Test", ABILITY_CASINO_WIN, slot)


# The clock reading (in seconds) at which test typing rounds begin.
TEST_START_TIME = 1000.0


def make_typing_state() -> State:
    """Build a Casino page State with a typing round running.

    The round began at the clock reading TEST_START_TIME.

    Returns:
        A State with Ŧ400 left after betting 100 on the easy prompt "hello".
    """
    state = make_new_state()
    state.current_page = PAGE_CASINO
    state.money = 400.0
    state.typing_round = TypingRound("hello", 100, TEST_START_TIME)
    return state


def make_round_state(game: str, number: int, guesses: int) -> State:
    """Build a Casino page State with a Ŧ100 game on the table.

    Args:
        game: One of the GAME_ constants.
        number: The round's card, letter position, or question row.
        guesses: The round's right or wrong guesses so far.

    Returns:
        A State with Ŧ400 left after betting 100.
    """
    state = make_new_state()
    state.current_page = PAGE_CASINO
    state.money = 400.0
    state.casino_round = CasinoRound(game, 100, number, guesses)
    return state


def make_rich_state() -> State:
    """Build a new-game State that can afford anything.

    Returns:
        A new-game State with a huge amount of money.
    """
    state = make_new_state()
    state.money = 1000000000.0
    return state


def make_artifact_state() -> State:
    """Build a State owning two artifacts, with only Alpha placed.

    Returns:
        A new-game State where Alpha (+10%) is in slot 0 and Beta (+50%)
        is not placed.
    """
    state = make_new_state()
    state.owned_artifacts = [make_test_artifact("Alpha", 0.1, 0),
                             make_test_artifact("Beta", 0.5, NOT_PLACED)]
    return state


def make_state_with_income_bonuses() -> State:
    """Build a State selling Electronics with Aggressive Upselling active.

    It owns the Electronics supplier, which gives the goods their bonus.

    Returns:
        A new-game State with +15% from goods and +15% from policy.
    """
    state = make_owner_state(2)
    state.goods_types[2].is_selling = True
    state.policies[1].is_active = True
    return state


def state_after_strikes(state: State) -> State:
    """Run the strike step and hand back the State so tests can check it.

    Args:
        state: The game state to update.

    Returns:
        The same State after run_strikes.
    """
    run_strikes(state)
    return state


def expected_after_named_start() -> State:
    """Build the State expected after starting Boxes at Port Aldmouth.

    Returns:
        A new-game State with the company name, location, and the welcome
        email.
    """
    state = make_new_state()
    state.company_name = "Boxes"
    state.start_location = LOCATION_PORT
    send_email(state, EMAIL_WELCOME)
    return state


def make_stockpile_state() -> State:
    """Build a new game in "Stockpile" mode.

    Returns:
        A new-game State with stockpile_mode on.
    """
    state = make_new_state()
    state.stockpile_mode = True
    return state


def make_business_state() -> State:
    """Build a new-game State that is viewing the Business page.

    Returns:
        A new-game State whose current page is the Business page.
    """
    state = make_new_state()
    state.current_page = PAGE_BUSINESS
    return state


def expected_after_selling_war_supplies() -> State:
    """Build the war State expected after choosing only War Supplies.

    Returns:
        A wartime Business page State selling only War Supplies, with the
        flag set.
    """
    state = make_war_state()
    state.current_page = PAGE_BUSINESS
    for goods in state.goods_types:
        goods.is_selling = False
    state.goods_types[3].is_selling = True
    state.sells_war_supplies = True
    return state


def expected_after_overtime() -> State:
    """Build the State expected after choosing only Unpaid Overtime.

    Returns:
        A Business page State with Unpaid Overtime active.
    """
    state = make_business_state()
    state.policies[0].is_active = True
    return state


def make_unlocked_state() -> State:
    """Build a new-game State that owns the policy unlock item.

    Returns:
        A new-game State with Next Generation Corporate Organization.
    """
    state = make_new_state()
    state.buy_items[40].owned = 1
    return state


def expected_after_quotas() -> State:
    """Build the State expected after enabling the unlocked policy.

    Returns:
        A Business page State with Algorithmic Route Quotas active.
    """
    state = make_unlocked_state()
    state.current_page = PAGE_BUSINESS
    state.policies[2].is_active = True
    return state


def make_artifacts_view_state() -> State:
    """Build the artifact test State while it views the Artifacts page.

    Returns:
        The artifact test State with the Artifacts page showing.
    """
    state = make_artifact_state()
    state.current_page = PAGE_ARTIFACTS
    return state


def make_organize_view_state() -> State:
    """Build the artifact test State while it views the Organize page.

    Returns:
        The artifact test State with the Organize page showing.
    """
    state = make_artifact_state()
    state.current_page = PAGE_ORGANIZE
    return state


def expected_after_moving_beta() -> State:
    """Build the State expected after swapping Alpha out for Beta.

    Returns:
        An Artifacts page State with only Beta placed, in slot 12.
    """
    state = make_artifacts_view_state()
    state.owned_artifacts[0].slot = NOT_PLACED
    state.owned_artifacts[1].slot = 11
    return state


def make_casino_view_state(message: str) -> State:
    """Build a new-game State viewing the Casino page.

    Args:
        message: The casino result message to show.

    Returns:
        A new-game State with the Casino page showing and that message.
    """
    state = make_new_state()
    state.current_page = PAGE_CASINO
    state.last_casino_result = message
    return state


def expected_after_typing(payout: float, message: str) -> State:
    """Build the State expected after finishing the test typing round.

    Args:
        payout: The money the round should pay.
        message: The result message that should be shown.

    Returns:
        The typing State with the payout added and the round finished.
    """
    state = make_typing_state()
    state.money = state.money + payout
    state.typing_round = make_no_typing_round()
    state.last_casino_result = message
    return state


def expected_after_round(payout: float, message: str) -> State:
    """Build the State expected after a Ŧ100 game ends (make_round_state).

    Args:
        payout: The money the game should pay.
        message: The result message that should be shown.

    Returns:
        A Casino page State with Ŧ400 plus the payout and no game running.
    """
    state = make_casino_view_state(message)
    state.money = 400.0 + payout
    return state


def make_guardian_casino_state() -> State:
    """Build a Casino page State with the casino-win artifact placed.

    Returns:
        A new-game State on the Casino page whose grid holds the Guard.
    """
    state = make_casino_view_state("")
    state.owned_artifacts = [make_war_artifact(0)]
    return state


def expected_with_buy_amount(amount: int) -> State:
    """Build a new-game State that has the given buy amount.

    Args:
        amount: The buy amount to set.

    Returns:
        A new-game State with that buy amount.
    """
    state = make_new_state()
    state.buy_amount = amount
    return state


def expected_after_buying_courier() -> State:
    """Build the State expected after buying one Bicycle Courier (item 1).

    Returns:
        A new-game State with one courier bought and paid for.
    """
    state = make_new_state()
    state.money = STARTING_MONEY - STARTING_ITEM_ROWS[1][2]
    state.buy_items[1].owned = 1
    return state


def make_broke_state() -> State:
    """Build a new-game State that cannot afford anything.

    Returns:
        A new-game State with almost no money.
    """
    state = make_new_state()
    state.money = 1.0
    return state


def make_nearly_stranded_state() -> State:
    """Build a State where buying a courier would leave too little to stock.

    Returns:
        A new-game State with an empty warehouse and 40 money (a courier
        costs 30, which would leave less than one unit's cost).
    """
    state = make_new_state()
    state.money = 40.0
    return state


def expected_with_markup(markup: float) -> State:
    """Build a new-game State that has the given markup.

    Args:
        markup: The markup to set.

    Returns:
        A new-game State with that markup.
    """
    state = make_new_state()
    state.markup = markup
    return state


def expected_after_first_tick() -> State:
    """Build the State expected after one tick of a brand new game.

    Returns:
        A new-game State updated by one tick's stocking and selling.
    """
    state = make_new_state()
    state.money = 207.5
    state.total_earned = 22.5
    state.goods_stocked_last_tick = 1
    state.goods_sold_last_tick = 1
    state.income_last_tick = 22.5
    state.peak_income = 22.5
    state.tick_count = 1
    state.play_ms = BASE_TICK_MS
    state.ms_until_event = EVENT_FIRST_MS - BASE_TICK_MS
    state.ms_until_flavor_news = FLAVOR_NEWS_INTERVAL_MS - BASE_TICK_MS
    state.controls_signature = controls_signature(state)
    return state


def make_settled_state() -> State:
    """Build a new game whose buttons already match the next tick's.

    Returns:
        A new-game State holding the signature its first tick will produce.
    """
    state = make_new_state()
    state.controls_signature = expected_after_first_tick().controls_signature
    return state


def expected_business_tick() -> State:
    """Build the State expected after one tick on the Business page.

    Returns:
        The first-tick State, with the Business page showing.
    """
    state = expected_after_first_tick()
    state.current_page = PAGE_BUSINESS
    return state


def make_war_due_state() -> State:
    """Build a peacetime State that has earned and played enough for war.

    Returns:
        A new-game State with income at WAR_INCOME_THRESHOLD and
        WAR_EARLIEST_MS played.
    """
    state = make_new_state()
    state.income_last_tick = WAR_INCOME_THRESHOLD
    state.play_ms = WAR_EARLIEST_MS
    return state


def make_rich_early_state() -> State:
    """Build a peacetime State with war-level income but too little play.

    Returns:
        The war-due State with no play time.
    """
    state = make_war_due_state()
    state.play_ms = 0
    return state


def make_war_imminent_state() -> State:
    """Build a peacetime State whose war warning runs out within 1000 ms.

    Returns:
        A new-game State with 1000 ms left on the war warning.
    """
    state = make_new_state()
    state.war_warning_ms_left = 1000
    return state


def make_veteran_state() -> State:
    """Build a new-game State that has earned enough to unlock every item.

    Returns:
        A new-game State with huge lifetime earnings.
    """
    state = make_new_state()
    state.total_earned = 1000000000.0
    return state


def make_test_research(name: str, prerequisite: str,
                       is_done: bool) -> Research:
    """Build a research project with one known value for every effect.

    Args:
        name: The research's name.
        prerequisite: The research needed first ("" for none).
        is_done: Whether it is already completed.

    Returns:
        A 100-cost Research that appears at 100 earned and boosts "Test".
    """
    return Research(name, "R", "Testing.", CATEGORY_STAT, 100.0, 0.1, 0.2,
                    10, "Test", 0.5, prerequisite, 100.0, "Test done.",
                    False, 0.0, is_done)


def make_research_state() -> State:
    """Build a State viewing the Research page with 2000 money, 1000 earned.

    Returns:
        A State that can afford the first research (Lean Procurement).
    """
    state = make_new_state()
    state.money = 2000.0
    state.total_earned = 1000.0
    state.goods_in_stock = 10
    state.current_page = PAGE_RESEARCH
    return state


def make_lab_state() -> State:
    """Build the research State with the Research Lab revealed.

    Returns:
        The research State, with FEATURE_RESEARCH unlocked.
    """
    state = make_research_state()
    state.unlocked_features = [FEATURE_RESEARCH]
    return state


def make_event_state(warning_ms_left: int, active_ms_left: int) -> State:
    """Build a new game with a port strike announced or running.

    Args:
        warning_ms_left: Milliseconds until it starts (0 = running).
        active_ms_left: Milliseconds it lasts once started.

    Returns:
        A new-game State holding that event.
    """
    state = make_new_state()
    state.event = GameEvent(EVENT_PORT_STRIKE, warning_ms_left,
                            active_ms_left)
    return state


def make_planning_state() -> State:
    """Build a rich Research page State where Operations Planning I is open.

    Returns:
        The research State with the Product Catalog done, 10000 earned,
        and 5000 money.
    """
    state = make_research_state()
    state.money = 5000.0
    state.total_earned = 10000.0
    state.research[19].is_done = True
    return state


def expected_after_planning() -> State:
    """Build the State expected after researching Operations Planning I.

    Returns:
        The planning State with Operations Planning I done: one speed
        level faster, tick speed revealed, and its email sent.
    """
    state = make_planning_state()
    state.money = 5000.0 - RESEARCH_ROWS[22][4]
    state.research[22].is_done = True
    state.news_feed = add_news(state.news_feed, RESEARCH_ROWS[22][12])
    state.speed_level = 1
    unlock_feature(state, FEATURE_SPEED)
    return state


def make_fuel_shortage_state() -> State:
    """Build a new game during a running fuel shortage.

    Returns:
        A new-game State whose fuel shortage has 30000 ms left.
    """
    state = make_new_state()
    state.event = GameEvent(EVENT_FUEL_SHORTAGE, 0, 30000)
    return state


def make_flyer_state() -> State:
    """Build a new game that owns three Flyers on Lampposts.

    Returns:
        A new-game State with buy_items[3].owned set to 3.
    """
    state = make_new_state()
    state.buy_items[3].owned = 3
    return state


def make_poor_research_state() -> State:
    """Build the research State with too little money for any research.

    Returns:
        The research State holding only 100 money.
    """
    state = make_research_state()
    state.money = 100.0
    return state


def expected_after_lean_procurement() -> State:
    """Build the State expected after buying Lean Procurement.

    Returns:
        The research State with Lean Procurement done and paid for.
    """
    state = make_research_state()
    state.money = 2000.0 - RESEARCH_ROWS[0][4]
    state.research[0].is_done = True
    state.news_feed = add_news(state.news_feed, RESEARCH_ROWS[0][12])
    return state


def make_finished_research_state(research_index: int) -> State:
    """Build a new-game State with one research already completed.

    Args:
        research_index: The position of the research in state.research.

    Returns:
        A new-game State where that research is done.
    """
    state = make_new_state()
    state.research[research_index].is_done = True
    return state


def expected_after_luxuries() -> State:
    """Build the State expected after selling the unlocked luxuries.

    Returns:
        A Business page State with Import Licenses done, selling luxuries.
    """
    state = make_finished_research_state(4)
    state.current_page = PAGE_BUSINESS
    state.goods_types[4].is_selling = True
    return state


def make_veteran_electronics_state() -> State:
    """Build the veteran State while it sells Electronics, before the war.

    Returns:
        A peacetime State that will start the war and is selling
        Electronics.
    """
    state = make_war_imminent_state()
    state.goods_types[2].is_selling = True
    return state


def make_war_state() -> State:
    """Build a State in the war that sells War Supplies and Household Goods.

    Returns:
        A wartime State with 10 units sold in the latest tick.
    """
    state = make_new_state()
    state.game_phase = PHASE_WAR
    state.goods_types[0].is_selling = True
    state.goods_types[3].is_selling = True
    state.goods_sold_last_tick = 10
    return state


def make_workaround_state() -> State:
    """Build the war State with all three sanction workarounds researched.

    Returns:
        A war State where every CATEGORY_WORKAROUND research is done.
    """
    state = make_war_state()
    for project in state.research:
        if project.category == CATEGORY_WORKAROUND:
            project.is_done = True
    return state


def make_prewar_tycoon_state() -> State:
    """Build the pre-war example from the sanctions comment (constants).

    Returns:
        A peacetime State owning the four peacetime suppliers and selling
        their four goods types.
    """
    state = make_new_state()
    for index in range(4):
        state.companies[index].is_owned = True
        state.goods_types[index].is_selling = True
    return state


def make_crashed_tycoon_state() -> State:
    """Build the pre-war example just after the war starts.

    Returns:
        The pre-war example State after start_war.
    """
    state = make_prewar_tycoon_state()
    start_war(state)
    return state


def make_war_tycoon_state() -> State:
    """Build the wartime example from the sanctions comment (constants).

    Returns:
        The crashed example with every workaround and the Defense
        Procurement License done, also owning and selling Body Armor and
        Drone Components.
    """
    state = make_crashed_tycoon_state()
    for project in state.research:
        if (project.category == CATEGORY_WORKAROUND
                or project.name == DEFENSE_LICENSE):
            project.is_done = True
    for index in range(2, 7):
        if index != 4:
            state.companies[index].is_owned = True
            state.goods_types[index].is_selling = True
    return state


def make_food_empire_state() -> State:
    """Build a war State owning all the canned food and its research.

    Returns:
        A war State with every Canned Food supplier owned and every
        Canned Food research done.
    """
    state = make_war_state()
    for company in state.companies:
        if company.goods_name == CANNED_FOOD:
            company.is_owned = True
    for project in state.research:
        if project.goods_name == CANNED_FOOD:
            project.is_done = True
    return state


def make_gouging_state() -> State:
    """Build a new-game State with Wartime Price Gouging active.

    Returns:
        A new-game State whose active policy drains 0.15 opinion/s.
    """
    state = make_new_state()
    state.policies[4].is_active = True
    return state


def make_supplier_state(goods_in_stock: int) -> State:
    """Build a war State that supplies the Government.

    Args:
        goods_in_stock: Units in the warehouse.

    Returns:
        The workaround war State with Government supply switched on.
    """
    state = make_workaround_state()
    state.supplies_government = True
    state.goods_in_stock = goods_in_stock
    return state


def make_confiscation_wave_state() -> State:
    """Build a war State about to win wave 5, holding 1000 money.

    Returns:
        A wave State whose wave ends in a confiscation.
    """
    state = make_wave_state()
    state.wave_number = CONFISCATION_EVERY_WAVES
    state.money = 1000.0
    return state


def make_nearly_threatened_state() -> State:
    """Build the war State with the threat meter almost full.

    Returns:
        The war State with the threat half a point below full (one
        second of threat growth fills it).
    """
    state = make_war_state()
    state.threat = MAX_THREAT - 0.5
    return state


def make_boss_ready_state(war_contribution: float) -> State:
    """Build a briefed war State waiting before boss wave 10.

    Args:
        war_contribution: The war contribution so far.

    Returns:
        A war State after wave 9 with an empty threat meter (so starting
        the wave adds no random attackers) and a stored next wave (built
        from fixed rolls).
    """
    state = make_war_state()
    skip_briefing(state)
    state.wave_number = 9
    state.war_contribution = war_contribution
    state.next_wave = build_wave(10, [0, 5, 9, 12])
    return state


def make_test_attacker(altitude: str, hp: float) -> Attacker:
    """Build an attacker with the given altitude and HP for tests.

    Args:
        altitude: One of the ALTITUDE_ constants.
        hp: Its HP (also its max HP).

    Returns:
        An Attacker named "Test".
    """
    return Attacker("Test", "T", altitude, hp, hp, "", 0, 0)


def make_briefed_threat_state() -> State:
    """Build the nearly threatened war State after the War briefing.

    Returns:
        A war State whose next tick fills the meter (no wave starts by
        itself).
    """
    state = make_nearly_threatened_state()
    skip_briefing(state)
    return state


def make_unbriefed_war_state() -> State:
    """Build the war State with the air defense briefing still unread.

    Returns:
        A war State whose first wave is waiting for the player.
    """
    state = make_war_state()
    send_email(state, EMAIL_FIRST_WAVE)
    return state


def make_inbox_state() -> State:
    """Build a new-game State with two unread emails, viewing the Inbox.

    Returns:
        A State on the Inbox page: research email first, then welcome.
    """
    state = make_new_state()
    state.current_page = PAGE_INBOX
    send_email(state, EMAIL_WELCOME)
    send_email(state, EMAIL_RESEARCH)
    return state


def expected_after_opening_welcome() -> State:
    """Build the State expected after opening the older of two emails.

    Returns:
        The inbox State showing the welcome email, which is now read.
    """
    state = make_inbox_state()
    state.current_page = PAGE_EMAIL
    state.inbox[1].is_read = True
    return state


def make_wave_state() -> State:
    """Build a war State in wave 1 with one weak drone left.

    The 2 starting MANPADS deal 30 low damage per second.

    Returns:
        A war State whose next 1000 ms tick wins the wave.
    """
    state = make_war_state()
    skip_briefing(state)
    state.wave_number = 1
    state.wave_ms_left = 1000
    state.attackers = [make_test_attacker(ALTITUDE_LOW, 5.0)]
    return state


def make_losing_wave_state() -> State:
    """Build a war State in wave 1 that its defenses can't win.

    Returns:
        A war State with a strong bomber, 500 ms left, 50 in stock, and 3
        Interns With a Clipboard.
    """
    state = make_wave_state()
    state.wave_ms_left = 500
    state.goods_in_stock = 50
    state.buy_items[0].owned = 3
    state.attackers = [make_test_attacker(ALTITUDE_HIGH, 500.0)]
    return state


def make_rich_war_state() -> State:
    """Build the war State with 10000 money and some stock.

    Returns:
        A war State that can afford any air defense.
    """
    state = make_war_state()
    state.money = 10000.0
    state.goods_in_stock = 10
    return state


def expected_after_buying_manpads() -> State:
    """Build the State expected after buying one MANPADS on the War page.

    Returns:
        The rich war State on the War page, with a third MANPADS.
    """
    state = make_rich_war_state()
    state.current_page = PAGE_WAR
    state.money = 10000.0 - DEFENSE_ROWS[0][2]
    state.defenses[0].owned = 3
    return state


def make_last_wave_state(is_winning: bool) -> State:
    """Build a war State fighting the last wave.

    Args:
        is_winning: Whether the defenses win it in the next 1000 ms tick
            (one weak drone left) or lose it (a strong bomber, 500 ms
            left).

    Returns:
        A war State in wave WAVE_COUNT.
    """
    if is_winning:
        state = make_wave_state()
    else:
        state = make_losing_wave_state()
    state.wave_number = WAVE_COUNT
    state.waves_defended = WAVE_COUNT - 1
    return state


def make_finished_war_state(is_won: bool) -> State:
    """Build a State whose war is over.

    Args:
        is_won: Whether the last wave was repelled.

    Returns:
        A war-over State after all WAVE_COUNT waves.
    """
    state = make_war_state()
    state.game_phase = PHASE_WAR_OVER
    skip_briefing(state)
    state.wave_number = WAVE_COUNT
    state.waves_defended = 25
    state.war_goods_sold = 100
    state.war_won = is_won
    return state


def make_ended_state(ending: str) -> State:
    """Build a game that has fought Wave 31.

    Args:
        ending: ENDING_WON or ENDING_LOST.

    Returns:
        A finished war State in the ended phase with that ending.
    """
    state = make_finished_war_state(ending == ENDING_WON)
    state.game_phase = PHASE_ENDED
    state.wave_number = FINAL_WAVE
    state.ending = ending
    return state


def make_ended_view_state(ending: str) -> State:
    """Build the ended game while it views the ending screen.

    Args:
        ending: ENDING_WON or ENDING_LOST.

    Returns:
        make_ended_state(ending) with the report page showing.
    """
    state = make_ended_state(ending)
    state.current_page = PAGE_WAR_REPORT
    return state


def make_report_view_state(is_won: bool) -> State:
    """Build the finished war State while it views the war report.

    Args:
        is_won: Whether the last wave was repelled.

    Returns:
        The finished war State with the war report page showing.
    """
    state = make_finished_war_state(is_won)
    state.current_page = PAGE_WAR_REPORT
    return state


def make_war_view_state() -> State:
    """Build the war State while it views the War page.

    Returns:
        The war State with the War page showing.
    """
    state = make_war_state()
    state.current_page = PAGE_WAR
    return state


def make_boss_view_state() -> State:
    """Build the boss-ready State (no war goods) while it views the War page.

    Returns:
        make_boss_ready_state(0) with the War page showing.
    """
    state = make_boss_ready_state(0)
    state.current_page = PAGE_WAR
    return state


def expected_after_starting_boss() -> State:
    """Build the State expected after starting boss wave 10.

    Returns:
        The boss-ready State, on the War page, fighting its stored wave.
    """
    state = make_boss_ready_state(CONTRIBUTION_GATES[0])
    state.current_page = PAGE_WAR
    state.wave_number = 10
    state.attackers = make_boss_ready_state(0).next_wave
    state.next_wave = []
    state.wave_ms_left = wave_duration_ms(10)
    state.threat = 0.0
    state.news_feed = add_news(state.news_feed, wave_start_headline(
        10, len(state.attackers)))
    return state


def make_debug_state() -> State:
    """Build a new-game State that is viewing the Debug page.

    Returns:
        A new-game State whose current page is the Debug page.
    """
    state = make_new_state()
    state.current_page = PAGE_DEBUG
    return state


def expected_after_gig_policy() -> State:
    """Build the State expected after enabling the researched policy.

    Returns:
        A Business page State with Gig Worker Reclassification active.
    """
    state = make_finished_research_state(5)
    state.current_page = PAGE_BUSINESS
    state.policies[3].is_active = True
    return state


# ---------------------------------------------------------------------------
# Starting locations: an upside now and a consequence later
# ---------------------------------------------------------------------------

def location_names() -> list[str]:
    """List the starting locations for the start page's SelectBox.

    Returns:
        The first column of LOCATION_ROWS.
    """
    names = []
    for row in LOCATION_ROWS:
        names.append(row[0])
    return names


assert_equal(location_names(), [LOCATION_PORT, LOCATION_CAPITAL,
                                LOCATION_BORDER, LOCATION_NORTH])


def location_stocking_bonus(location: str) -> float:
    """Find the starting location's stocking bonus.

    Args:
        location: The starting location.

    Returns:
        PORT_STOCKING_BONUS at Port Aldmouth, otherwise 0.
    """
    if location == LOCATION_PORT:
        return PORT_STOCKING_BONUS
    return 0.0


assert_equal(location_stocking_bonus(LOCATION_PORT), 0.25)
assert_equal(location_stocking_bonus(LOCATION_NORTH), 0.0)


def location_market_bonus(location: str) -> int:
    """Find how many customers the starting location adds or removes.

    Args:
        location: The starting location.

    Returns:
        CAPITAL_MARKET_BONUS in Concordia, NORTH_MARKET_PENALTY in
        Northhold, otherwise 0.
    """
    if location == LOCATION_CAPITAL:
        return CAPITAL_MARKET_BONUS
    elif location == LOCATION_NORTH:
        return NORTH_MARKET_PENALTY
    return 0


assert_equal(location_market_bonus(LOCATION_CAPITAL), 3)
assert_equal(location_market_bonus(LOCATION_NORTH), -1)
assert_equal(location_market_bonus(NO_LOCATION), 0)


def location_capacity_multiplier(location: str) -> float:
    """Find what the starting location multiplies warehouse capacity by.

    Args:
        location: The starting location.

    Returns:
        1 + BORDER_CAPACITY_BONUS in Ironreach, otherwise 1.
    """
    if location == LOCATION_BORDER:
        return 1 + BORDER_CAPACITY_BONUS
    return 1.0


assert_equal(location_capacity_multiplier(LOCATION_BORDER), 1.3)
assert_equal(location_capacity_multiplier(LOCATION_PORT), 1.0)


def location_threat_increase(location: str) -> float:
    """Find how much faster threat fills because of the starting location.

    Args:
        location: The starting location.

    Returns:
        BORDER_THREAT_INCREASE in Ironreach, otherwise 0.
    """
    if location == LOCATION_BORDER:
        return BORDER_THREAT_INCREASE
    return 0.0


assert_equal(location_threat_increase(LOCATION_BORDER), 0.25)
assert_equal(location_threat_increase(LOCATION_CAPITAL), 0.0)


def blockade_penalty(location: str, research: list[Research],
                     game_phase: str) -> float:
    """Find the Port Aldmouth blockade's extra cut to wartime profit.

    The blockade lasts until the first sanctions workaround is done.

    Args:
        location: The starting location.
        research: Every research project.
        game_phase: One of the PHASE_ constants.

    Returns:
        PORT_BLOCKADE_PENALTY while it applies, otherwise 0.
    """
    if location != LOCATION_PORT or game_phase != PHASE_WAR:
        return 0.0
    for project in research:
        if project.is_done and project.sanction_recovery > 0:
            return 0.0
    return PORT_BLOCKADE_PENALTY


assert_equal(blockade_penalty(LOCATION_PORT, make_war_state().research,
                              PHASE_WAR), 0.1)
assert_equal(blockade_penalty(LOCATION_PORT, make_war_state().research,
                              PHASE_PEACE), 0.0)
assert_equal(blockade_penalty(LOCATION_NORTH, make_war_state().research,
                              PHASE_WAR), 0.0)
# A finished workaround lifts the blockade.
assert_equal(blockade_penalty(LOCATION_PORT, make_workaround_state().research,
                              PHASE_WAR), 0.0)


def final_wave_duration_ms(location: str) -> int:
    """Find how long Wave 31 lasts (in game time) for a starting location.

    Args:
        location: The starting location.

    Returns:
        FINAL_WAVE_DURATION_MS, cut by CAPITAL_FINAL_WAVE_TIME in Concordia.
    """
    if location == LOCATION_CAPITAL:
        return int(FINAL_WAVE_DURATION_MS * CAPITAL_FINAL_WAVE_TIME)
    return FINAL_WAVE_DURATION_MS


assert_equal(final_wave_duration_ms(LOCATION_CAPITAL), 90000)
assert_equal(final_wave_duration_ms(LOCATION_PORT), FINAL_WAVE_DURATION_MS)


def trim_wave_rolls(rolls: list[int], location: str) -> list[int]:
    """Drop some of a wave's attacker rolls in Northhold.

    Args:
        rolls: One roll per attacker.
        location: The starting location.

    Returns:
        The first NORTH_ATTACKER_FRACTION of the rolls in Northhold
        (rounded down, at least 1), otherwise all of them.
    """
    if location != LOCATION_NORTH or len(rolls) == 0:
        return rolls
    keep = int(len(rolls) * NORTH_ATTACKER_FRACTION)
    if keep < 1:
        keep = 1
    trimmed = []
    for index in range(keep):
        trimmed.append(rolls[index])
    return trimmed


assert_equal(trim_wave_rolls([1, 2, 3, 4, 5], LOCATION_NORTH), [1, 2, 3, 4])
assert_equal(trim_wave_rolls([7], LOCATION_NORTH), [7])
assert_equal(trim_wave_rolls([1, 2, 3, 4, 5], LOCATION_PORT),
             [1, 2, 3, 4, 5])


def apply_start_location(state: State, location: str) -> None:
    """Record the starting location and apply its one-time upsides.

    The prices changed here are State's own copies of the catalogs, so
    the global rows are never modified.

    Args:
        state: The game state to update.
        location: The chosen starting location.
    """
    state.start_location = location
    if location == LOCATION_CAPITAL:
        state.government_opinion = (state.government_opinion
                                    + CAPITAL_OPINION_BONUS)
    elif location == LOCATION_BORDER:
        for defense in state.defenses:
            defense.cost = defense.cost * BORDER_DEFENSE_PRICE
    elif location == LOCATION_NORTH:
        for item in state.buy_items:
            item.base_cost = item.base_cost * NORTH_ITEM_PRICE


def state_at_location(location: str) -> State:
    """Build a new-game State that started at a location.

    Args:
        location: The starting location.

    Returns:
        A new-game State after apply_start_location.
    """
    state = make_new_state()
    apply_start_location(state, location)
    return state


assert_equal(state_at_location(LOCATION_CAPITAL).government_opinion,
             STARTING_OPINION + 20)
assert_equal(state_at_location(LOCATION_BORDER).defenses[0].cost,
             make_new_state().defenses[0].cost * 0.8)
assert_equal(state_at_location(LOCATION_NORTH).buy_items[0].base_cost,
             make_new_state().buy_items[0].base_cost * 0.85)
assert_equal(state_at_location(LOCATION_PORT).start_location, LOCATION_PORT)


# ---------------------------------------------------------------------------
# Business: goods, policy, and company helper functions
# ---------------------------------------------------------------------------

def total_policy_stocking_bonus(policies: list[Policy]) -> float:
    """Add up the stocking bonus of every active policy.

    Args:
        policies: The policies to add up.

    Returns:
        The combined stocking bonus as a fraction.
    """
    total = 0.0
    for policy in policies:
        if policy.is_active:
            total = total + policy.stocking_bonus
    return total


assert_equal(total_policy_stocking_bonus(
    [make_test_policy(True), make_test_policy(False)]), 0.5)


def total_policy_delivery_bonus(policies: list[Policy]) -> float:
    """Add up the delivery bonus of every active policy.

    Args:
        policies: The policies to add up.

    Returns:
        The combined delivery bonus as a fraction.
    """
    total = 0.0
    for policy in policies:
        if policy.is_active:
            total = total + policy.delivery_bonus
    return total


assert_equal(total_policy_delivery_bonus(
    [make_test_policy(True), make_test_policy(False)]), 0.25)


def total_policy_income_bonus(policies: list[Policy]) -> float:
    """Add up the income bonus of every active policy.

    Args:
        policies: The policies to add up.

    Returns:
        The combined income bonus as a fraction.
    """
    total = 0.0
    for policy in policies:
        if policy.is_active:
            total = total + policy.income_bonus
    return total


assert_equal(total_policy_income_bonus(
    [make_test_policy(True), make_test_policy(False)]), 0.1)


def total_policy_loyalty_change(policies: list[Policy]) -> float:
    """Add up the loyalty target change of every active policy.

    Args:
        policies: The policies to add up.

    Returns:
        The combined change to the loyalty target.
    """
    total = 0.0
    for policy in policies:
        if policy.is_active:
            total = total + policy.loyalty_change
    return total


assert_equal(total_policy_loyalty_change(
    [make_test_policy(True), make_test_policy(False)]), -5.0)


def total_policy_opinion_drain(policies: list[Policy]) -> float:
    """Add up the Government opinion every active policy drains.

    Args:
        policies: The policies to add up.

    Returns:
        The opinion lost per second.
    """
    total = 0.0
    for policy in policies:
        if policy.is_active:
            total = total + policy.opinion_drain
    return total


assert_equal(total_policy_opinion_drain(make_new_state().policies), 0.0)
assert_equal(total_policy_opinion_drain(make_gouging_state().policies), 0.15)


def total_strike_risk(policies: list[Policy]) -> float:
    """Add up the strike risk of every active policy.

    Args:
        policies: The policies to add up.

    Returns:
        The chance of a strike each tick, from 0 to 1.
    """
    total = 0.0
    for policy in policies:
        if policy.is_active:
            total = total + policy.strike_risk
    return total


assert_equal(total_strike_risk(
    [make_test_policy(True), make_test_policy(False)]), 0.03)


def is_war_goods_locked(goods: GoodsType, game_phase: str) -> bool:
    """Check whether a war good can't be sold yet because it is peacetime.

    Args:
        goods: The goods type.
        game_phase: One of the PHASE_ constants.

    Returns:
        True for a war good before the war starts.
    """
    return goods.is_war_good and game_phase == PHASE_PEACE


# War Supplies (index 3) waits for the war; Household Goods never does.
assert_equal(is_war_goods_locked(make_new_state().goods_types[3],
                                 PHASE_PEACE), True)
assert_equal(is_war_goods_locked(make_new_state().goods_types[3],
                                 PHASE_WAR), False)
assert_equal(is_war_goods_locked(make_new_state().goods_types[0],
                                 PHASE_PEACE), False)


def set_goods_choices(state: State, choices: list[bool]) -> None:
    """Record which goods types the player chose to sell.

    Goods whose required research isn't done, war goods in peacetime,
    and goods that sanctions ban stay unsold.

    Args:
        state: The game state to update.
        choices: One True or False per goods type, in the same order.
    """
    for index, goods in enumerate(state.goods_types):
        goods.is_selling = (choices[index]
                            and is_requirement_met(goods.required_research,
                                                   state.research)
                            and not is_war_goods_locked(goods,
                                                        state.game_phase)
                            and not is_sanctioned_now(goods, state.research,
                                                      state.companies,
                                                      state.game_phase))


def strike_multiplier(strike_ticks_left: int) -> float:
    """Find the multiplier a strike applies to stocking and delivery.

    Args:
        strike_ticks_left: Ticks until the current strike ends.

    Returns:
        The strike penalty during a strike, otherwise 1.0.
    """
    if strike_ticks_left > 0:
        return STRIKE_PENALTY_MULTIPLIER
    return 1.0


assert_equal(strike_multiplier(0), 1.0)
assert_equal(strike_multiplier(3), STRIKE_PENALTY_MULTIPLIER)


def roll_strike(strike_risk: float) -> bool:
    """Randomly decide whether a strike begins this tick.

    Args:
        strike_risk: The chance of a strike, from 0 to 1.

    Returns:
        True if a strike begins.
    """
    # ADVANCED: random.random() gives a decimal from 0 up to (but not
    # including) 1, so it lands below strike_risk with that probability.
    return random.random() < strike_risk


# Risks of exactly 0 and 1 give the same answer on every roll.
assert_equal(roll_strike(0.0), False)
assert_equal(roll_strike(1.0), True)


def add_news(news_feed: list[str], headline: str) -> list[str]:
    """Put a headline first, dropping the oldest if the feed is full.

    Args:
        news_feed: The current headlines, newest first.
        headline: The new headline.

    Returns:
        A new list of at most MAX_NEWS_ITEMS headlines.
    """
    return [headline] + news_feed[:MAX_NEWS_ITEMS - 1]


assert_equal(add_news(["old"], "new"), ["new", "old"])
# ADVANCED: A list times a number repeats it: ["x"] * 3 is
# ["x", "x", "x"]. Tests use it to build long sample lists quickly.
assert_equal(len(add_news(["x"] * MAX_NEWS_ITEMS, "new")), MAX_NEWS_ITEMS)


def total_company_effect(companies: list[Company], sector: str) -> float:
    """Add up the effect of every owned company in one sector.

    Args:
        companies: Every company.
        sector: One of the SECTOR_ constants.

    Returns:
        The combined effect amount of the owned companies in that sector.
    """
    total = 0.0
    for company in companies:
        if company.is_owned and company.sector == sector:
            total = total + company.effect_amount
    return total


assert_equal(total_company_effect([], SECTOR_MEDIA), 0.0)
assert_equal(total_company_effect(
    [make_test_company(SECTOR_MEDIA, 5.0, True),
     make_test_company(SECTOR_MEDIA, 3.0, False),
     make_test_company(SECTOR_LOGISTICS, 50.0, True)], SECTOR_MEDIA), 5.0)


# ---------------------------------------------------------------------------
# Emails: sending, counting, and reading the inbox
# ---------------------------------------------------------------------------

def find_email_row(key: str) -> list:
    """Find the email template with a trigger key (a linear search).

    Args:
        key: One of the EMAIL_ trigger keys.

    Returns:
        The matching row of EMAIL_ROWS, or an empty list if none matches.
    """
    for row in EMAIL_ROWS:
        if row[0] == key:
            return row
    return []


assert_equal(find_email_row(EMAIL_WELCOME)[1], SENDER_ADVISOR)
assert_equal(find_email_row("no such key"), [])


def add_email(inbox: list[Email], email: Email) -> list[Email]:
    """Put an email first, dropping the oldest if the inbox is full.

    Args:
        inbox: The current emails, newest first.
        email: The new email.

    Returns:
        A new list of at most MAX_INBOX_EMAILS emails.
    """
    return [email] + inbox[:MAX_INBOX_EMAILS - 1]


assert_equal(add_email([], Email("k", "a", "b", "c", 0, False)),
             [Email("k", "a", "b", "c", 0, False)])
assert_equal(len(add_email([Email("k", "a", "b", "c", 0, False)]
                           * MAX_INBOX_EMAILS,
                           Email("new", "a", "b", "c", 1, False))),
             MAX_INBOX_EMAILS)


def send_email(state: State, key: str) -> None:
    """Add the email with a trigger key to the inbox, unread.

    A template is sent only once, unless its row marks it repeatable.

    Args:
        state: The game state to update.
        key: One of the EMAIL_ trigger keys.
    """
    row = find_email_row(key)
    was_sent = key in state.sent_email_keys
    if row and (row[4] or not was_sent):
        if not was_sent:
            state.sent_email_keys.append(key)
        state.inbox = add_email(state.inbox, Email(
            row[0], row[1], row[2], row[3], state.tick_count, False))


def state_after_emails(keys: list[str]) -> State:
    """Send several emails to a new-game State and return it.

    Args:
        keys: The EMAIL_ trigger keys to send, in order.

    Returns:
        A new-game State after send_email for each key.
    """
    state = make_new_state()
    for key in keys:
        send_email(state, key)
    return state


assert_equal(state_after_emails([EMAIL_WELCOME]).inbox[0].sender,
             SENDER_ADVISOR)
assert_equal(state_after_emails([EMAIL_WELCOME]).inbox[0].is_read, False)
# The newest email comes first.
assert_equal(state_after_emails(
    [EMAIL_WELCOME, EMAIL_RESEARCH]).inbox[0].key, EMAIL_RESEARCH)
# A once-only email is not sent twice; a repeatable one is.
assert_equal(len(state_after_emails([EMAIL_WELCOME, EMAIL_WELCOME]).inbox),
             1)
assert_equal(len(state_after_emails(
    [EMAIL_CONFISCATION, EMAIL_CONFISCATION]).inbox), 2)
assert_equal(state_after_emails(
    [EMAIL_CONFISCATION, EMAIL_CONFISCATION]).sent_email_keys,
    [EMAIL_CONFISCATION])
# The inbox never grows past its maximum size.
assert_equal(len(state_after_emails(
    [EMAIL_CONFISCATION] * (MAX_INBOX_EMAILS + 5)).inbox), MAX_INBOX_EMAILS)


def count_unread(inbox: list[Email]) -> int:
    """Count the emails the player hasn't opened.

    Args:
        inbox: The emails to count.

    Returns:
        How many are unread.
    """
    count = 0
    for email in inbox:
        if not email.is_read:
            count = count + 1
    return count


assert_equal(count_unread([]), 0)
assert_equal(count_unread(make_inbox_state().inbox), 2)
assert_equal(count_unread(expected_after_opening_welcome().inbox), 1)


def is_email_unread(inbox: list[Email], key: str) -> bool:
    """Check whether an email with a trigger key is waiting to be read.

    Args:
        inbox: The emails to search.
        key: One of the EMAIL_ trigger keys.

    Returns:
        True if the inbox holds an unread email with that key.
    """
    for email in inbox:
        if email.key == key and not email.is_read:
            return True
    return False


assert_equal(is_email_unread([], EMAIL_FIRST_WAVE), False)
assert_equal(is_email_unread(make_unbriefed_war_state().inbox,
                             EMAIL_FIRST_WAVE), True)


def skip_briefing(state: State) -> None:
    """Deliver the air defense briefing (if needed) and mark it read.

    Used by the debug jumps and by tests, so waves can start right away.

    Args:
        state: The game state to update.
    """
    send_email(state, EMAIL_FIRST_WAVE)
    for email in state.inbox:
        if email.key == EMAIL_FIRST_WAVE:
            email.is_read = True


# make_wave_state uses skip_briefing: its briefing is delivered and read.
assert_equal(len(make_wave_state().inbox), 1)
assert_equal(is_email_unread(make_wave_state().inbox, EMAIL_FIRST_WAVE),
             False)


def inbox_badge(inbox: list[Email]) -> str:
    """Build the unread count shown on the Inbox nav button.

    It depends only on the inbox (never on money), so the nav buttons are
    redrawn only when an email arrives or is opened.

    Args:
        inbox: The player's emails.

    Returns:
        Text like " (2)", or "" when everything is read.
    """
    unread = count_unread(inbox)
    if unread == 0:
        return ""
    return " (" + str(unread) + ")"


assert_equal(inbox_badge([]), "")
assert_equal(inbox_badge(make_inbox_state().inbox), " (2)")


def can_open_email(inbox: list[Email], email_index: int) -> bool:
    """Check that a position in the inbox holds an email.

    Args:
        inbox: The player's emails.
        email_index: The position to check.

    Returns:
        True if the index is inside the inbox.
    """
    return 0 <= email_index and email_index < len(inbox)


assert_equal(can_open_email(make_inbox_state().inbox, 1), True)
assert_equal(can_open_email(make_inbox_state().inbox, 2), False)
assert_equal(can_open_email([], 0), False)


# ---------------------------------------------------------------------------
# Government: opinion, patriotic contributions, and confiscations
# ---------------------------------------------------------------------------

def clamp_opinion(opinion: float) -> float:
    """Keep the Government's opinion between MIN_OPINION and MAX_OPINION.

    Args:
        opinion: An opinion value that may be out of range.

    Returns:
        The opinion, limited to the allowed range.
    """
    if opinion < MIN_OPINION:
        return MIN_OPINION
    if opinion > MAX_OPINION:
        return MAX_OPINION
    return opinion


assert_equal(clamp_opinion(-5.0), MIN_OPINION)
assert_equal(clamp_opinion(150.0), MAX_OPINION)
assert_equal(clamp_opinion(42.0), 42.0)


def change_opinion(state: State, amount: float) -> None:
    """Raise (or, with a negative amount, lower) the Government's opinion.

    Args:
        state: The game state to update.
        amount: How much to add to the opinion.
    """
    state.government_opinion = clamp_opinion(state.government_opinion
                                             + amount)


def foreign_purchase_opinion_loss(item: BuyItem, quantity: int,
                                  game_phase: str) -> float:
    """Find how much opinion a purchase of buy items costs.

    Args:
        item: The item being bought.
        quantity: How many units are being bought.
        game_phase: One of the PHASE_ constants.

    Returns:
        OPINION_LOSS_PER_FOREIGN_ITEM per unit for a foreign-made item
        during the war, otherwise 0.
    """
    if item.is_foreign and game_phase == PHASE_WAR:
        return OPINION_LOSS_PER_FOREIGN_ITEM * quantity
    return 0.0


# The Upgraded Pickup Truck (item 9) is foreign-made.
assert_equal(foreign_purchase_opinion_loss(make_new_state().buy_items[9], 5,
                                           PHASE_WAR),
             5 * OPINION_LOSS_PER_FOREIGN_ITEM)
# Domestic vans, or foreign trucks before the war: no loss.
assert_equal(foreign_purchase_opinion_loss(make_new_state().buy_items[5], 5,
                                           PHASE_WAR), 0.0)
assert_equal(foreign_purchase_opinion_loss(make_new_state().buy_items[9], 5,
                                           PHASE_PEACE), 0.0)


def run_policy_opinion_drain(state: State, interval_ms: int) -> None:
    """Lower the Government's opinion for active opinion-draining policies.

    Args:
        state: The game state to update.
        interval_ms: The length of one tick in milliseconds.
    """
    drain = total_policy_opinion_drain(state.policies) * interval_ms / 1000
    change_opinion(state, -drain)


def state_after_policy_drain(state: State) -> State:
    """Run one 1000 ms tick of policy opinion drain and return the State.

    Args:
        state: The State to update.

    Returns:
        The same State, after run_policy_opinion_drain.
    """
    run_policy_opinion_drain(state, 1000)
    return state


# Opinion never falls on its own, only through policies.
assert_equal(state_after_policy_drain(make_new_state()).government_opinion,
             STARTING_OPINION)
assert_equal(round(state_after_policy_drain(
    make_gouging_state()).government_opinion, 2), STARTING_OPINION - 0.15)


def government_supply_units(goods_in_stock: int, opinion: float) -> int:
    """Find how many units the company hands the Government this tick.

    Args:
        goods_in_stock: Units in the warehouse.
        opinion: The Government's current opinion.

    Returns:
        GOVERNMENT_SUPPLY_UNITS_PER_TICK, or less if stock is short, or 0
        once opinion is already at MAX_OPINION.
    """
    if opinion >= MAX_OPINION:
        return 0
    return min(goods_in_stock, GOVERNMENT_SUPPLY_UNITS_PER_TICK)


assert_equal(government_supply_units(10, 50.0),
             GOVERNMENT_SUPPLY_UNITS_PER_TICK)
assert_equal(government_supply_units(1, 50.0), 1)
assert_equal(government_supply_units(10, MAX_OPINION), 0)


def run_government_supply(state: State) -> None:
    """Hand stock to the Government during the war, if switched on.

    The toggle_government_supply route only switches it on after the
    Pellucia Re-Export Corridor, so this doesn't check the research.

    Args:
        state: The game state to update.
    """
    if state.supplies_government and state.game_phase == PHASE_WAR:
        units = government_supply_units(state.goods_in_stock,
                                        state.government_opinion)
        state.goods_in_stock = state.goods_in_stock - units
        change_opinion(state, units * OPINION_PER_SUPPLIED_UNIT)


def state_after_supply(state: State) -> State:
    """Run one tick of Government supply and return the State.

    Args:
        state: The State to update.

    Returns:
        The same State, after run_government_supply.
    """
    run_government_supply(state)
    return state


assert_equal(state_after_supply(make_supplier_state(10)).goods_in_stock,
             10 - GOVERNMENT_SUPPLY_UNITS_PER_TICK)
assert_equal(round(state_after_supply(
    make_supplier_state(10)).government_opinion, 2),
    STARTING_OPINION
    + GOVERNMENT_SUPPLY_UNITS_PER_TICK * OPINION_PER_SUPPLIED_UNIT)
# An empty warehouse gives nothing; switched off, nothing is taken.
assert_equal(state_after_supply(make_supplier_state(0)).government_opinion,
             STARTING_OPINION)
assert_equal(state_after_supply(make_workaround_state()).goods_in_stock,
             make_workaround_state().goods_in_stock)


def contribution_cost(contributions_made: int) -> float:
    """Find the price of the next patriotic contribution.

    Args:
        contributions_made: Contributions paid so far.

    Returns:
        CONTRIBUTION_BASE_COST, raised by CONTRIBUTION_COST_GROWTH for
        each earlier contribution.
    """
    return (CONTRIBUTION_BASE_COST
            * CONTRIBUTION_COST_GROWTH ** contributions_made)


assert_equal(contribution_cost(0), CONTRIBUTION_BASE_COST)
assert_equal(contribution_cost(2), CONTRIBUTION_BASE_COST
             * CONTRIBUTION_COST_GROWTH * CONTRIBUTION_COST_GROWTH)


def bank_protection(companies: list[Company]) -> float:
    """Find the fraction of each confiscation that owned banks shield.

    Args:
        companies: Every company.

    Returns:
        The owned banks' effect amounts added up, at most 1.0.
    """
    return min(1.0, total_company_effect(companies, SECTOR_BANK))


assert_equal(bank_protection(make_new_state().companies), 0.0)
assert_equal(bank_protection([make_test_company(SECTOR_BANK, 0.75, True),
                              make_test_company(SECTOR_BANK, 0.75, True)]),
             1.0)


def confiscation_fraction(opinion: float, companies: list[Company]) -> float:
    """Find the share of money the Government takes in a confiscation.

    Args:
        opinion: The Government's opinion, from 0 to 100.
        companies: Every company; owned banks shield part of it.

    Returns:
        The fraction of money taken.
    """
    distrust = (MAX_OPINION - opinion) / MAX_OPINION
    fraction = (CONFISCATION_BASE_FRACTION
                + distrust * CONFISCATION_OPINION_FRACTION)
    return fraction * (1 - bank_protection(companies))


assert_equal(confiscation_fraction(MAX_OPINION, []),
             CONFISCATION_BASE_FRACTION)
assert_equal(confiscation_fraction(MIN_OPINION, []),
             CONFISCATION_BASE_FRACTION + CONFISCATION_OPINION_FRACTION)
# A bank that shields half halves it.
assert_equal(confiscation_fraction(
    MAX_OPINION, [make_test_company(SECTOR_BANK, 0.5, True)]),
    CONFISCATION_BASE_FRACTION / 2)


def is_confiscation_wave(wave_number: int) -> bool:
    """Check whether the Government confiscates money after this wave.

    Args:
        wave_number: The wave that just ended.

    Returns:
        True after every CONFISCATION_EVERY_WAVES waves.
    """
    return wave_number % CONFISCATION_EVERY_WAVES == 0


assert_equal(is_confiscation_wave(CONFISCATION_EVERY_WAVES), True)
assert_equal(is_confiscation_wave(1), False)


def confiscate_defenses(defenses: list[DefenseEquipment]) -> float:
    """Take DEFENSE_CONFISCATION_FRACTION of each kind of air defense.

    Args:
        defenses: Every kind of air defense.

    Returns:
        The total price of the units taken.
    """
    value = 0.0
    for defense in defenses:
        taken = int(defense.owned * DEFENSE_CONFISCATION_FRACTION)
        defense.owned = defense.owned - taken
        value = value + taken * defense.cost
    return value


# 2 MANPADS: int(0.4) = 0 taken. 10 SAMs costing 100: 2 taken, worth 200.
assert_equal(confiscate_defenses(make_new_state().defenses), 0.0)
assert_equal(confiscate_defenses([DefenseEquipment("S", "S", 100.0, 1.0, 1.0,
                                                   1.0, 10, False)]), 200.0)


def confiscated_contribution(value: float) -> int:
    """Find the war contribution credited for confiscated air defense.

    Args:
        value: The total price of the confiscated units.

    Returns:
        CONTRIBUTION_PER_CONFISCATED_MONEY per Ŧ1, rounded down.
    """
    return int(value * CONTRIBUTION_PER_CONFISCATED_MONEY)


assert_equal(confiscated_contribution(2000.0),
             int(2000 * CONTRIBUTION_PER_CONFISCATED_MONEY))


def confiscate(state: State) -> None:
    """Take a share of money and air defense, and send the notice.

    The company's war contribution is credited for the air defense taken.

    Args:
        state: The game state to update.
    """
    amount = state.money * confiscation_fraction(state.government_opinion,
                                                 state.companies)
    state.money = state.money - amount
    credit = confiscated_contribution(confiscate_defenses(state.defenses))
    state.war_contribution = state.war_contribution + credit
    state.news_feed = add_news(
        state.news_feed, "The Government 'borrows' " + CURRENCY_SYMBOL
        + str(round(amount)) + " and some air defense for the war effort ("
        + "+" + str(credit) + " war contribution credited).")
    send_email(state, EMAIL_CONFISCATION)


def make_armed_state() -> State:
    """Build a new-game State that owns 10 domestic SAMs.

    Returns:
        A new State with 10 MIN-300 "Grumpy" SAMs.
    """
    state = make_new_state()
    state.defenses[4].owned = 10
    return state


def state_after_confiscation(state: State) -> State:
    """Run one confiscation and return the State.

    Args:
        state: The State to update.

    Returns:
        The same State, after confiscate.
    """
    confiscate(state)
    return state


# A new game (opinion 60, no banks) loses 5% + 40% of 25% = 15%.
assert_equal(round(state_after_confiscation(make_new_state()).money, 2),
             STARTING_MONEY * 0.85)
assert_equal(state_after_confiscation(make_new_state()).inbox[0].key,
             EMAIL_CONFISCATION)
# 2 of 10 SAMs are taken and credited as war contribution.
assert_equal(state_after_confiscation(make_armed_state()).defenses[4].owned,
             8)
assert_equal(state_after_confiscation(make_armed_state()).war_contribution,
             float(confiscated_contribution(2 * DEFENSE_ROWS[4][2])))


# ---------------------------------------------------------------------------
# Reveals: showing one new mechanic at a time
# ---------------------------------------------------------------------------

def is_unlocked(state: State, feature: str) -> bool:
    """Check whether a feature has been revealed to the player.

    Args:
        state: The current game state.
        feature: One of the FEATURE_ keys.

    Returns:
        True if the feature is in state.unlocked_features.
    """
    return feature in state.unlocked_features


assert_equal(is_unlocked(make_new_state(), FEATURE_RESEARCH), False)
assert_equal(is_unlocked(make_revealed_state([FEATURE_RESEARCH]),
                         FEATURE_RESEARCH), True)


def find_feature_row(feature: str) -> list:
    """Find a feature's row in FEATURE_ROWS (a linear search).

    Args:
        feature: One of the FEATURE_ keys.

    Returns:
        Its row, or an empty list if there is no such feature.
    """
    for row in FEATURE_ROWS:
        if row[0] == feature:
            return row
    return []


assert_equal(find_feature_row(FEATURE_CASINO)[2], CORPORATE_RETREAT)
assert_equal(find_feature_row("nothing"), [])


def unlock_feature(state: State, feature: str) -> None:
    """Reveal a feature and send the email that explains it (only once).

    Args:
        state: The game state to update.
        feature: One of the FEATURE_ keys.
    """
    row = find_feature_row(feature)
    if row and not is_unlocked(state, feature):
        state.unlocked_features.append(feature)
        send_email(state, row[3])


def state_after_unlocking(features: list[str]) -> State:
    """Unlock some features in a new game and return the State.

    Args:
        features: The FEATURE_ keys to unlock, in order.

    Returns:
        A new-game State after unlock_feature was called for each.
    """
    state = make_new_state()
    for feature in features:
        unlock_feature(state, feature)
    return state


assert_equal(state_after_unlocking([FEATURE_GOODS]).unlocked_features,
             [FEATURE_GOODS])
assert_equal(state_after_unlocking([FEATURE_GOODS]).inbox[0].key,
             EMAIL_REVEAL_GOODS)
# Unlocking twice changes nothing the second time.
assert_equal(len(state_after_unlocking([FEATURE_GOODS,
                                        FEATURE_GOODS]).inbox), 1)
# An unknown key is ignored, so the list stays bounded by FEATURE_ROWS.
assert_equal(state_after_unlocking(["nothing"]).unlocked_features, [])


def reveal_for_research(state: State, research_name: str) -> None:
    """Reveal every feature that a just-completed research reveals.

    Args:
        state: The game state to update.
        research_name: The name of the completed research.
    """
    for row in FEATURE_ROWS:
        if row[2] != NO_REQUIREMENT and row[2] == research_name:
            unlock_feature(state, row[0])


def state_after_research_reveal(research_name: str) -> State:
    """Run reveal_for_research on a new game and return the State.

    Args:
        research_name: The name of the completed research.

    Returns:
        The updated new-game State.
    """
    state = make_new_state()
    reveal_for_research(state, research_name)
    return state


assert_equal(state_after_research_reveal(MERGERS_DESK).unlocked_features,
             [FEATURE_ACQUISITIONS])
assert_equal(state_after_research_reveal(LEAN_PROCUREMENT).unlocked_features,
             [])


def run_reveals(state: State) -> None:
    """Reveal the features that depend on earnings or play time.

    Called every tick. The Research Lab appears once lifetime earnings
    reach REVEAL_RESEARCH_EARNED, and Government relations (the war's
    foreshadowing) after FORESHADOW_MS of play, with Corporate HQ's hint
    to buy high-tech companies (in peacetime). Research reveals the rest.

    Args:
        state: The game state to update.
    """
    if state.total_earned >= REVEAL_RESEARCH_EARNED:
        unlock_feature(state, FEATURE_RESEARCH)
    if state.play_ms >= FORESHADOW_MS:
        unlock_feature(state, FEATURE_GOVERNMENT)
        if state.game_phase == PHASE_PEACE:
            send_email(state, EMAIL_HIGH_TECH_HINT)


def state_after_reveals(total_earned: float, play_ms: int) -> State:
    """Run the reveals on a new game with some earnings and play time.

    Args:
        total_earned: The lifetime earnings to give the State.
        play_ms: The play time to give the State.

    Returns:
        The State after run_reveals.
    """
    state = make_new_state()
    state.total_earned = total_earned
    state.play_ms = play_ms
    run_reveals(state)
    return state


assert_equal(state_after_reveals(0.0, 0).unlocked_features, [])
assert_equal(state_after_reveals(REVEAL_RESEARCH_EARNED,
                                 0).unlocked_features, [FEATURE_RESEARCH])
assert_equal(state_after_reveals(REVEAL_RESEARCH_EARNED, 0).inbox[0].key,
             EMAIL_RESEARCH)
assert_equal(state_after_reveals(0.0, FORESHADOW_MS).unlocked_features,
             [FEATURE_GOVERNMENT])
assert_equal(state_after_reveals(0.0, FORESHADOW_MS).inbox[0].key,
             EMAIL_HIGH_TECH_HINT)


def next_speed_level(speed_level: int) -> int:
    """Find the speed level after one more speed research.

    Args:
        speed_level: The current speed level.

    Returns:
        One level higher, but never past the last TICK_SPEED_LEVELS_MS.
    """
    return min(speed_level + 1, len(TICK_SPEED_LEVELS_MS) - 1)


assert_equal(next_speed_level(0), 1)
assert_equal(next_speed_level(len(TICK_SPEED_LEVELS_MS) - 1),
             len(TICK_SPEED_LEVELS_MS) - 1)


# ---------------------------------------------------------------------------
# Events and news: warned-about events and flavor headlines
# ---------------------------------------------------------------------------

def find_event_row(key: str) -> list:
    """Find an event's row in EVENT_ROWS (a linear search).

    Args:
        key: One of the EVENT_ keys.

    Returns:
        Its row, or an empty list if there is no such event.
    """
    for row in EVENT_ROWS:
        if row[0] == key:
            return row
    return []


assert_equal(find_event_row(EVENT_FUEL_SHORTAGE)[2], "Fuel shortage")
assert_equal(find_event_row(""), [])


def event_pool(game_phase: str) -> list[str]:
    """List the events that can happen in a game phase.

    Args:
        game_phase: One of the PHASE_ constants.

    Returns:
        The keys of the wartime events during the war, otherwise the
        keys of the peacetime events.
    """
    keys = []
    for row in EVENT_ROWS:
        if row[4] == (game_phase == PHASE_WAR):
            keys.append(row[0])
    return keys


assert_equal(event_pool(PHASE_PEACE),
             [EVENT_PORT_STRIKE, EVENT_FUEL_SHORTAGE, EVENT_CUSTOMS_RAID])
assert_equal(event_pool(PHASE_WAR), [EVENT_BORDER_CLOSURE, EVENT_RAIL_STRUCK])


def roll_list_item(options: list[str]) -> str:
    """Pick one item of a list at random.

    Args:
        options: The list to pick from; must not be empty.

    Returns:
        One of its items, each equally likely.
    """
    return options[random.randint(0, len(options) - 1)]


# With one option, the roll always gives it.
assert_equal(roll_list_item(["only"]), "only")


def schedule_event(state: State, key: str) -> None:
    """Announce an event, which starts EVENT_WARNING_MS from now.

    Args:
        state: The game state to update.
        key: One of the EVENT_ keys.
    """
    row = find_event_row(key)
    if row:
        state.event = GameEvent(key, EVENT_WARNING_MS, row[3])
        state.news_feed = add_news(state.news_feed, row[5])


def begin_event(state: State) -> None:
    """Start the announced event now and post its headline.

    Args:
        state: The game state to update.
    """
    state.event.warning_ms_left = 0
    state.news_feed = add_news(state.news_feed,
                               find_event_row(state.event.key)[6])


def finish_event(state: State) -> None:
    """End the running event, post its headline, and wait for the next.

    Args:
        state: The game state to update.
    """
    state.news_feed = add_news(state.news_feed,
                               find_event_row(state.event.key)[7])
    state.event = make_no_event()
    state.ms_until_event = EVENT_MIN_GAP_MS


def run_events(state: State, interval_ms: int) -> None:
    """Announce, start, and end events; called every tick.

    Uses randomness (roll_list_item) only when a new event is announced.

    Args:
        state: The game state to update.
        interval_ms: The length of one tick in milliseconds.
    """
    if state.event.key == "":
        state.ms_until_event = state.ms_until_event - interval_ms
        if state.ms_until_event <= 0:
            schedule_event(state, roll_list_item(event_pool(
                state.game_phase)))
    elif state.event.warning_ms_left > 0:
        state.event.warning_ms_left = max(
            0, state.event.warning_ms_left - interval_ms)
        if state.event.warning_ms_left == 0:
            begin_event(state)
    else:
        state.event.active_ms_left = max(
            0, state.event.active_ms_left - interval_ms)
        if state.event.active_ms_left == 0:
            finish_event(state)


def state_after_events(event: GameEvent, ms_until_event: int,
                       interval_ms: int) -> State:
    """Run the events once on a new game with a given event and timer.

    Args:
        event: The event to give the State.
        ms_until_event: Milliseconds until the next event is announced.
        interval_ms: The tick length to run with.

    Returns:
        The State after run_events.
    """
    state = make_new_state()
    state.event = event
    state.ms_until_event = ms_until_event
    run_events(state, interval_ms)
    return state


# No event yet: the timer counts down.
assert_equal(state_after_events(make_no_event(), 5000, 2000).ms_until_event,
             3000)
# The timer runs out: a peacetime event is announced with its warning.
assert_equal(state_after_events(make_no_event(), 1000,
                                2000).event.key in event_pool(PHASE_PEACE),
             True)
assert_equal(state_after_events(make_no_event(), 1000,
                                2000).event.warning_ms_left, EVENT_WARNING_MS)
# The warning counts down, then the event starts with a headline.
assert_equal(state_after_events(GameEvent(EVENT_PORT_STRIKE, 5000, 60000), 0,
                                2000).event,
             GameEvent(EVENT_PORT_STRIKE, 3000, 60000))
assert_equal(state_after_events(GameEvent(EVENT_PORT_STRIKE, 1000, 60000), 0,
                                2000).news_feed[0], EVENT_ROWS[0][6])
# A running event counts down, then ends and restarts the timer.
assert_equal(state_after_events(GameEvent(EVENT_PORT_STRIKE, 0, 60000), 0,
                                2000).event,
             GameEvent(EVENT_PORT_STRIKE, 0, 58000))
assert_equal(state_after_events(GameEvent(EVENT_PORT_STRIKE, 0, 1000), 0,
                                2000).event, make_no_event())
assert_equal(state_after_events(GameEvent(EVENT_PORT_STRIKE, 0, 1000), 0,
                                2000).ms_until_event, EVENT_MIN_GAP_MS)


def is_event_running(state: State, key: str) -> bool:
    """Check whether a given event has started and not yet ended.

    Args:
        state: The current game state.
        key: One of the EVENT_ keys.

    Returns:
        True if that event is the current one and its warning is over.
    """
    return state.event.key == key and state.event.warning_ms_left == 0


assert_equal(is_event_running(make_new_state(), EVENT_PORT_STRIKE), False)
assert_equal(is_event_running(state_after_events(
    GameEvent(EVENT_PORT_STRIKE, 1000, 60000), 0, 2000), EVENT_PORT_STRIKE),
    True)


def flavor_pool(state: State) -> list[str]:
    """Choose the flavor headlines that fit the moment.

    Args:
        state: The current game state.

    Returns:
        The wartime headlines during the war; otherwise the peacetime
        headlines, plus the war's foreshadowing once Government relations
        are revealed.
    """
    if state.game_phase == PHASE_WAR:
        return FLAVOR_NEWS_WAR
    if is_unlocked(state, FEATURE_GOVERNMENT):
        return FLAVOR_NEWS_PEACE + FLAVOR_NEWS_FORESHADOW
    return FLAVOR_NEWS_PEACE


assert_equal(flavor_pool(make_new_state()), FLAVOR_NEWS_PEACE)
assert_equal(flavor_pool(make_revealed_state([FEATURE_GOVERNMENT])),
             FLAVOR_NEWS_PEACE + FLAVOR_NEWS_FORESHADOW)
assert_equal(flavor_pool(make_war_state()), FLAVOR_NEWS_WAR)


def run_flavor_news(state: State, interval_ms: int) -> None:
    """Post a random flavor headline every FLAVOR_NEWS_INTERVAL_MS.

    Uses randomness (roll_list_item) to pick the headline.

    Args:
        state: The game state to update.
        interval_ms: The length of one tick in milliseconds.
    """
    state.ms_until_flavor_news = state.ms_until_flavor_news - interval_ms
    if state.ms_until_flavor_news <= 0:
        state.news_feed = add_news(state.news_feed,
                                   roll_list_item(flavor_pool(state)))
        state.ms_until_flavor_news = FLAVOR_NEWS_INTERVAL_MS


def state_after_flavor_news(ms_until_flavor_news: int) -> State:
    """Run the flavor news once (2000 ms tick) on a new game.

    Args:
        ms_until_flavor_news: The timer to give the State.

    Returns:
        The State after run_flavor_news.
    """
    state = make_new_state()
    state.ms_until_flavor_news = ms_until_flavor_news
    run_flavor_news(state, 2000)
    return state


assert_equal(state_after_flavor_news(5000).ms_until_flavor_news, 3000)
assert_equal(state_after_flavor_news(5000).news_feed, STARTING_NEWS)
assert_equal(state_after_flavor_news(1000).news_feed[0] in FLAVOR_NEWS_PEACE,
             True)
assert_equal(state_after_flavor_news(1000).ms_until_flavor_news,
             FLAVOR_NEWS_INTERVAL_MS)


# ---------------------------------------------------------------------------
# War: the war economy (sanctions, war goods, and the threat meter)
# ---------------------------------------------------------------------------

def is_wartime(game_phase: str) -> bool:
    """Check whether the war has started (it may already be over).

    War research, war companies, and the War page stay after the war
    ends. Sanctions do not: sanctions_multiplier lifts them once the war
    is over.

    Args:
        game_phase: One of the PHASE_ constants.

    Returns:
        True unless the game is still at peace.
    """
    return game_phase != PHASE_PEACE


assert_equal(is_wartime(PHASE_PEACE), False)
assert_equal(is_wartime(PHASE_WAR), True)
assert_equal(is_wartime(PHASE_WAR_OVER), True)


def war_units_sold(units_sold: int, goods_types: list[GoodsType]) -> int:
    """Estimate how many of the units sold were war goods.

    Sales are one combined number, so the war goods' share is the number
    of war goods types being sold out of all goods types being sold.

    Args:
        units_sold: Units sold in a tick.
        goods_types: Every goods type.

    Returns:
        The war goods' share of the units, rounded down.
    """
    selling_count = 0
    war_count = 0
    for goods in goods_types:
        if goods.is_selling:
            selling_count = selling_count + 1
            if goods.is_war_good:
                war_count = war_count + 1
    if selling_count == 0:
        return 0
    return units_sold * war_count // selling_count


assert_equal(war_units_sold(10, make_war_state().goods_types), 5)
assert_equal(war_units_sold(10, make_new_state().goods_types), 0)


def threat_per_second(war_units: int, reduction: float) -> float:
    """Calculate how fast the threat meter fills.

    Args:
        war_units: War goods sold in the latest tick.
        reduction: The threat_growth_reduction fraction.

    Returns:
        Threat points per second, capped, shrunk by the reduction, and
        times DEBUG_WAR_SPEED.
    """
    rate = THREAT_PER_SECOND + war_units * THREAT_PER_WAR_UNIT
    if rate > MAX_THREAT_PER_SECOND:
        rate = MAX_THREAT_PER_SECOND
    return rate * (1 - reduction) * DEBUG_WAR_SPEED


assert_equal(threat_per_second(0, 0.0), THREAT_PER_SECOND * DEBUG_WAR_SPEED)
assert_equal(round(threat_per_second(20, 0.0), 2),
             round((THREAT_PER_SECOND + 0.2) * DEBUG_WAR_SPEED, 2))
assert_equal(threat_per_second(100000, 0.0),
             MAX_THREAT_PER_SECOND * DEBUG_WAR_SPEED)
assert_equal(threat_per_second(100000, 0.5),
             MAX_THREAT_PER_SECOND * 0.5 * DEBUG_WAR_SPEED)


def add_threat(threat: float, per_second: float, interval_ms: int) -> float:
    """Fill the threat meter for one tick, stopping at MAX_THREAT.

    Using the tick length in milliseconds keeps the fill speed the same
    in real seconds even if ticks get faster.

    Args:
        threat: The current threat.
        per_second: Threat points added per second.
        interval_ms: The length of one tick in milliseconds.

    Returns:
        The new threat value.
    """
    new_threat = threat + per_second * interval_ms / 1000
    if new_threat > MAX_THREAT:
        return MAX_THREAT
    return new_threat


assert_equal(add_threat(10.0, 2.0, 500), 11.0)
assert_equal(add_threat(99.5, 2.0, 1000), MAX_THREAT)


def is_boss_wave(wave_number: int) -> bool:
    """Check whether a wave is a boss wave (every BOSS_WAVE_EVERY-th).

    Args:
        wave_number: The wave's number, starting at 1.

    Returns:
        True for a boss wave.
    """
    return wave_number % BOSS_WAVE_EVERY == 0


assert_equal(is_boss_wave(9), False)
assert_equal(is_boss_wave(10), True)
assert_equal(is_boss_wave(WAVE_COUNT), True)


def era_for_wave(wave_number: int) -> int:
    """Find which era of the war a wave belongs to.

    Args:
        wave_number: The wave's number, starting at 1.

    Returns:
        1 for waves 1-10, 2 for waves 11-20, 3 for waves 21-30 (never
        less than 1 or more than the number of eras).
    """
    era = (wave_number - 1) // WAVES_PER_ERA + 1
    if era < 1:
        return 1
    if era > len(ERA_WAVE_DURATION_MS):
        return len(ERA_WAVE_DURATION_MS)
    return era


assert_equal(era_for_wave(0), 1)
assert_equal(era_for_wave(10), 1)
assert_equal(era_for_wave(11), 2)
assert_equal(era_for_wave(WAVE_COUNT), 3)


def contribution_gate(wave_number: int) -> float:
    """Find the war contribution needed before a wave can be started.

    Args:
        wave_number: The wave's number, starting at 1.

    Returns:
        The wave's CONTRIBUTION_GATES entry, or 0 if it has no gate.
    """
    for index in range(len(CONTRIBUTION_GATE_WAVES)):
        if CONTRIBUTION_GATE_WAVES[index] == wave_number:
            return CONTRIBUTION_GATES[index]
    return 0


assert_equal(contribution_gate(9), 0)
assert_equal(contribution_gate(10), CONTRIBUTION_GATES[0])
assert_equal(contribution_gate(30), CONTRIBUTION_GATES[2])
assert_equal(contribution_gate(31), CONTRIBUTION_GATES[3])


def next_contribution_gate(wave_number: int) -> float:
    """Find the next contribution gate after the waves already started.

    Args:
        wave_number: The number of waves started so far.

    Returns:
        The gate of the first gated wave after wave_number, or 0 if none
        is left.
    """
    for index in range(len(CONTRIBUTION_GATE_WAVES)):
        if CONTRIBUTION_GATE_WAVES[index] > wave_number:
            return CONTRIBUTION_GATES[index]
    return 0


assert_equal(next_contribution_gate(0), CONTRIBUTION_GATES[0])
assert_equal(next_contribution_gate(10), CONTRIBUTION_GATES[1])
assert_equal(next_contribution_gate(31), 0)


def wave_bonus(waves_defended: int) -> float:
    """Find the bonus earned by repelling waves.

    It multiplies the contribution of each war good sold and raises the
    income from war goods.

    Args:
        waves_defended: How many waves have been repelled.

    Returns:
        WAVE_WIN_BONUS per wave repelled, as a fraction.
    """
    return waves_defended * WAVE_WIN_BONUS


assert_equal(wave_bonus(0), 0.0)
assert_equal(round(wave_bonus(10), 2), 0.3)


def contribution_for_sales(war_units: int, waves_defended: int) -> float:
    """Find the war contribution that some war goods sold add.

    Args:
        war_units: War goods sold.
        waves_defended: How many waves have been repelled.

    Returns:
        1 x (1 + wave bonus) per war good.
    """
    return war_units * (1 + wave_bonus(waves_defended))


assert_equal(contribution_for_sales(10, 0), 10.0)
assert_equal(round(contribution_for_sales(10, 10), 2), 13.0)


def attacker_count(wave_number: int) -> int:
    """Calculate how many attackers a wave starts with.

    Args:
        wave_number: The wave's number, starting at 1.

    Returns:
        The number of attackers, never more than MAX_GENERATED_ATTACKERS.
    """
    count = WAVE_BASE_ATTACKERS + wave_number // WAVES_PER_EXTRA_ATTACKER
    if is_boss_wave(wave_number):
        count = count + BOSS_EXTRA_ATTACKERS
    return min(count, MAX_GENERATED_ATTACKERS)


assert_equal(attacker_count(1), 3)
assert_equal(attacker_count(10), 13)
assert_equal(attacker_count(WAVE_COUNT), 23)


def wave_hp_multiplier(wave_number: int) -> float:
    """Calculate how much tougher a wave's attackers are than wave 1's.

    Args:
        wave_number: The wave's number, starting at 1.

    Returns:
        The HP multiplier, bigger on boss waves.
    """
    multiplier = 1 + WAVE_HP_GROWTH * (wave_number - 1)
    if is_boss_wave(wave_number):
        multiplier = multiplier * BOSS_HP_MULTIPLIER
    return multiplier


assert_equal(wave_hp_multiplier(1), 1.0)
assert_equal(round(wave_hp_multiplier(3), 2), 1.1)
assert_equal(round(wave_hp_multiplier(10), 3), 2.175)


def attacker_rows_for_era(era: int) -> list[list]:
    """Find the kinds of attackers a wave of this era can be built from.

    Args:
        era: The war's era, from 1 to 3.

    Returns:
        The rows of ATTACKER_ROWS from that era with a pick weight above
        0 (spawned-only attackers like MIRV warheads are left out).
    """
    rows = []
    for row in ATTACKER_ROWS:
        if row[5] == era and row[6] > 0:
            rows.append(row)
    return rows


assert_equal(len(attacker_rows_for_era(1)), 5)
assert_equal(len(attacker_rows_for_era(2)), 5)
assert_equal(len(attacker_rows_for_era(3)), 3)


def total_pick_weight(rows: list[list]) -> int:
    """Add up the pick weights of some attacker rows.

    Args:
        rows: Rows of ATTACKER_ROWS.

    Returns:
        The sum of their weights.
    """
    total = 0
    for row in rows:
        total = total + row[6]
    return total


assert_equal(total_pick_weight(attacker_rows_for_era(1)), 15)


def pick_row_index(rows: list[list], roll: int) -> int:
    """Turn a roll into a weighted choice of attacker row.

    A row with weight 5 covers 5 roll values, so it is picked 5 times as
    often as a row with weight 1.

    Args:
        rows: Rows of ATTACKER_ROWS to choose from.
        roll: A number from 0 up to (but not including) their total weight.

    Returns:
        The index of the chosen row in rows.
    """
    for index in range(len(rows)):
        if roll < rows[index][6]:
            return index
        roll = roll - rows[index][6]
    return len(rows) - 1


# Era 1 weights are 5, 4, 3, 1: rolls 0-4 pick the first row, 12 the last.
assert_equal(pick_row_index(attacker_rows_for_era(1), 0), 0)
assert_equal(pick_row_index(attacker_rows_for_era(1), 4), 0)
assert_equal(pick_row_index(attacker_rows_for_era(1), 5), 1)
assert_equal(pick_row_index(attacker_rows_for_era(1), 12), 3)


def roll_wave_choices(wave_number: int) -> list[int]:
    """Randomly roll one weighted pick for each attacker in a wave.

    Uses randomness, so it has no unit test (build_wave is tested with
    hand-picked rolls).

    Args:
        wave_number: The wave's number, starting at 1.

    Returns:
        attacker_count(wave_number) rolls, each from 0 up to the era's
        total pick weight.
    """
    total = total_pick_weight(attacker_rows_for_era(era_for_wave(wave_number)))
    rolls = []
    for index in range(attacker_count(wave_number)):
        # ADVANCED: random.randint(a, b) picks a whole number from a to b,
        # including both ends.
        rolls.append(random.randint(0, total - 1))
    return rolls


def make_attacker(row: list, copy_number: int,
                  hp_multiplier: float) -> Attacker:
    """Build one attacker from a row of ATTACKER_ROWS.

    Args:
        row: The attacker's row.
        copy_number: Its position in the wave; every second one flies at
            the row's second altitude.
        hp_multiplier: The wave's HP multiplier.

    Returns:
        A new Attacker at full HP, with its spawn timer (if any) sped up
        by DEBUG_WAR_SPEED.
    """
    altitude = row[2]
    if copy_number % 2 == 1:
        altitude = row[3]
    hp = float(round(row[4] * hp_multiplier))
    return Attacker(row[0], row[1], altitude, hp, hp, row[7], row[8],
                    row[9] // DEBUG_WAR_SPEED)


assert_equal(make_attacker(ATTACKER_ROWS[2], 0, 2.0).altitude,
             ALTITUDE_MEDIUM)
assert_equal(make_attacker(ATTACKER_ROWS[2], 1, 2.0).altitude, ALTITUDE_LOW)
assert_equal(make_attacker(ATTACKER_ROWS[2], 1, 2.0).hp, 120.0)
# The cargo plane spawns Fireaxe cruise missiles.
assert_equal(make_attacker(ATTACKER_ROWS[8], 0, 1.0).spawn_name,
             FIREAXE_NAME)


def build_wave(wave_number: int, rolls: list[int]) -> list[Attacker]:
    """Build a wave's attackers from its number and one roll per attacker.

    Keeping the rolls separate (see roll_wave_choices) means this
    function has no randomness and can be tested.

    Args:
        wave_number: The wave's number, starting at 1.
        rolls: One weighted roll per attacker.

    Returns:
        The wave's attackers, from its era's catalog.
    """
    rows = attacker_rows_for_era(era_for_wave(wave_number))
    hp_multiplier = wave_hp_multiplier(wave_number)
    attackers = []
    for index, roll in enumerate(rolls):
        row = rows[pick_row_index(rows, roll)]
        attackers.append(make_attacker(row, index, hp_multiplier))
    return attackers


assert_equal(build_wave(1, [0, 0, 0])[0], make_attacker(ATTACKER_ROWS[0], 0,
                                                       1.0))
assert_equal(len(build_wave(1, [0, 0, 0])), 3)
# Era 2 rolls 0 and 14 pick the fighter jet and the cargo plane.
assert_equal(build_wave(11, [0, 14])[1].name,
             'LoM-130 "Akhilles" cargo plane')
assert_equal(len(build_wave(WAVE_COUNT, [0] * attacker_count(WAVE_COUNT))),
             attacker_count(WAVE_COUNT))


def generate_next_wave(state: State) -> None:
    """Randomly generate the wave after the current one and store it.

    Uses randomness (through roll_wave_choices), so it has no unit test
    of the attackers it picks.

    Args:
        state: The game state to update.
    """
    next_number = state.wave_number + 1
    if next_number > WAVE_COUNT:
        state.next_wave = []
    else:
        rolls = trim_wave_rolls(roll_wave_choices(next_number),
                                state.start_location)
        state.next_wave = build_wave(next_number, rolls)


def find_attacker_row(name: str) -> int:
    """Search ATTACKER_ROWS for an attacker by name (linear search).

    Args:
        name: The attacker's name.

    Returns:
        Its index in ATTACKER_ROWS, or NOT_FOUND.
    """
    for index in range(len(ATTACKER_ROWS)):
        if ATTACKER_ROWS[index][0] == name:
            return index
    return NOT_FOUND


assert_equal(find_attacker_row(MIRV_NAME), len(ATTACKER_ROWS) - 3)
assert_equal(find_attacker_row("Nope"), NOT_FOUND)


def spawn_attackers(attackers: list[Attacker], spawner: Attacker,
                    hp_multiplier: float) -> int:
    """Add the attackers a spawner launches, never past MAX_ATTACKERS.

    Args:
        attackers: The wave's attackers (the new ones are added here).
        spawner: The attacker whose timer ran out.
        hp_multiplier: The wave's HP multiplier.

    Returns:
        How many attackers were added.
    """
    row_index = find_attacker_row(spawner.spawn_name)
    if row_index == NOT_FOUND:
        return 0
    added = 0
    while added < spawner.spawn_count and len(attackers) < MAX_ATTACKERS:
        attackers.append(make_attacker(ATTACKER_ROWS[row_index],
                                       len(attackers), hp_multiplier))
        added = added + 1
    return added


def make_spawner_wave(spawner_hp: float, ms_left: int) -> list[Attacker]:
    """Build a test wave holding one ICBM with the given HP and timer.

    Args:
        spawner_hp: The ICBM's HP (0 means it was shot down).
        ms_left: Milliseconds until it spawns its warheads.

    Returns:
        A one-attacker wave.
    """
    icbm = make_attacker(ATTACKER_ROWS[11], 0, 1.0)
    icbm.hp = spawner_hp
    icbm.spawn_ms_left = ms_left
    return [icbm]


assert_equal(spawn_attackers(make_spawner_wave(10.0, 0),
                             make_spawner_wave(10.0, 0)[0], 1.0), 4)
# A full wave has no room left.
assert_equal(spawn_attackers(make_spawner_wave(10.0, 0) * MAX_ATTACKERS,
                             make_spawner_wave(10.0, 0)[0], 1.0), 0)


def run_spawners(attackers: list[Attacker], interval_ms: int,
                 hp_multiplier: float) -> None:
    """Count down every living spawner and launch what its timer releases.

    Only the attackers present at the start of the tick are checked, so
    attackers spawned this tick wait until the next one.

    Args:
        attackers: The wave's attackers.
        interval_ms: The length of one tick in milliseconds.
        hp_multiplier: The wave's HP multiplier.
    """
    start_count = len(attackers)
    for index in range(start_count):
        attacker = attackers[index]
        if attacker.hp > 0 and attacker.spawn_ms_left > 0:
            attacker.spawn_ms_left = attacker.spawn_ms_left - interval_ms
            if attacker.spawn_ms_left <= 0:
                attacker.spawn_ms_left = 0
                spawn_attackers(attackers, attacker, hp_multiplier)


def spawner_wave_after(spawner_hp: float, ms_left: int) -> list[Attacker]:
    """Run one 1000 ms tick of spawners on a one-ICBM test wave.

    Args:
        spawner_hp: The ICBM's HP.
        ms_left: Milliseconds until it spawns.

    Returns:
        The test wave after the tick.
    """
    attackers = make_spawner_wave(spawner_hp, ms_left)
    run_spawners(attackers, 1000, 1.0)
    return attackers


# A living ICBM whose timer runs out releases 4 MIRV warheads.
assert_equal(len(spawner_wave_after(10.0, 1000)), 5)
assert_equal(spawner_wave_after(10.0, 1000)[4].name, MIRV_NAME)
# Not yet, or already shot down: nothing is added.
assert_equal(len(spawner_wave_after(10.0, 3000)), 1)
assert_equal(spawner_wave_after(10.0, 3000)[0].spawn_ms_left, 2000)
assert_equal(len(spawner_wave_after(0.0, 1000)), 1)


def wave_duration_ms(wave_number: int) -> int:
    """Find how long a wave lasts, sped up by DEBUG_WAR_SPEED.

    Args:
        wave_number: The wave's number, starting at 1.

    Returns:
        Its era's ERA_WAVE_DURATION_MS, in milliseconds.
    """
    return ERA_WAVE_DURATION_MS[era_for_wave(wave_number) - 1] // \
        DEBUG_WAR_SPEED


assert_equal(wave_duration_ms(1), ERA_WAVE_DURATION_MS[0] // DEBUG_WAR_SPEED)
assert_equal(wave_duration_ms(21),
             ERA_WAVE_DURATION_MS[2] // DEBUG_WAR_SPEED)


def threat_growth_reduction(research: list[Research],
                            artifacts: list[Artifact]) -> float:
    """Add up how much research and placed artifacts slow the threat.

    Args:
        research: Every research project.
        artifacts: The player's artifacts (only placed ones count).

    Returns:
        The reduction as a fraction, at most MAX_THREAT_REDUCTION.
    """
    total = 0.0
    for project in research:
        if project.is_done and project.name in THREAT_GROWTH_REDUCTIONS:
            total = total + THREAT_GROWTH_REDUCTIONS[project.name]
    for artifact in artifacts:
        is_placed = artifact.slot != NOT_PLACED
        if is_placed and artifact.name in THREAT_GROWTH_REDUCTIONS:
            total = total + THREAT_GROWTH_REDUCTIONS[artifact.name]
    return min(total, MAX_THREAT_REDUCTION)


assert_equal(threat_growth_reduction(make_new_state().research, []), 0.0)
# Done research counts; an artifact counts only once it is placed.
assert_equal(threat_growth_reduction(
    [make_test_research(SHELTER_RESEARCH, "", True)],
    [make_test_artifact(INTERCOM_MUSIC_ARTIFACT, 0.1, NOT_PLACED)]), 0.25)
assert_equal(threat_growth_reduction(
    [make_test_research(SHELTER_RESEARCH, "", True)],
    [make_test_artifact(INTERCOM_MUSIC_ARTIFACT, 0.1, 0)]), 0.5)


def effective_threat_reduction(state: State) -> float:
    """Combine what slows the threat meter with what speeds it up.

    Args:
        state: The current game state.

    Returns:
        threat_growth_reduction minus the starting location's increase
        (negative means threat fills faster than normal).
    """
    return (threat_growth_reduction(state.research, state.owned_artifacts)
            - location_threat_increase(state.start_location))


assert_equal(effective_threat_reduction(make_new_state()), 0.0)
assert_equal(effective_threat_reduction(state_at_location(LOCATION_BORDER)),
             -0.25)


def threat_extra_attackers(threat: float, wave_size: int) -> list[int]:
    """Split the threat's extra attackers into added ones and overflow.

    Args:
        threat: The threat meter, from 0 to MAX_THREAT.
        wave_size: How many attackers the wave already has.

    Returns:
        [attackers added, attackers that don't fit]. Those that don't fit
        under MAX_GENERATED_ATTACKERS raise HP instead.
    """
    extra = int(threat * THREAT_ATTACKERS)
    room = max(0, MAX_GENERATED_ATTACKERS - wave_size)
    added = min(extra, room)
    return [added, extra - added]


assert_equal(threat_extra_attackers(0.0, 3), [0, 0])
assert_equal(threat_extra_attackers(MAX_THREAT, 3), [6, 0])
assert_equal(threat_extra_attackers(MAX_THREAT,
                                    MAX_GENERATED_ATTACKERS - 2), [2, 4])


def threat_preview_text(threat: float, wave_size: int) -> str:
    """Describe what the threat adds to the next wave if it starts now.

    Args:
        threat: The threat meter, from 0 to MAX_THREAT.
        wave_size: How many attackers the next wave already has.

    Returns:
        Text like "+3 attackers" or "+2 attackers, +20% HP".
    """
    split = threat_extra_attackers(threat, wave_size)
    text = "+" + str(split[0]) + " attackers"
    if split[1] > 0:
        text = (text + ", +"
                + str(round(split[1] * THREAT_HP_PER_EXTRA * 100)) + "% HP")
    return text


assert_equal(threat_preview_text(MAX_THREAT, 3), "+6 attackers")
assert_equal(threat_preview_text(MAX_THREAT, MAX_GENERATED_ATTACKERS - 2),
             "+2 attackers, +20% HP")


def roll_extra_choices(wave_number: int, count: int) -> list[int]:
    """Randomly roll one weighted pick for each extra threat attacker.

    Uses randomness, so it has no unit test (add_threat_attackers is
    tested with hand-picked rolls).

    Args:
        wave_number: The wave's number, starting at 1.
        count: How many extra attackers to roll.

    Returns:
        count rolls, each from 0 up to the era's total pick weight.
    """
    total = total_pick_weight(attacker_rows_for_era(era_for_wave(wave_number)))
    rolls = []
    for index in range(count):
        rolls.append(random.randint(0, total - 1))
    return rolls


def add_threat_attackers(attackers: list[Attacker], wave_number: int,
                         rolls: list[int], overflow: int) -> None:
    """Add the threat's extra attackers to a wave and toughen it.

    Args:
        attackers: The wave's attackers (the new ones are added here).
        wave_number: The wave's number, starting at 1.
        rolls: One weighted roll per extra attacker.
        overflow: Extra attackers that didn't fit; each adds
            THREAT_HP_PER_EXTRA to every attacker's HP.
    """
    rows = attacker_rows_for_era(era_for_wave(wave_number))
    hp_multiplier = wave_hp_multiplier(wave_number)
    for roll in rolls:
        row = rows[pick_row_index(rows, roll)]
        attackers.append(make_attacker(row, len(attackers), hp_multiplier))
    if overflow > 0:
        boost = 1 + overflow * THREAT_HP_PER_EXTRA
        for attacker in attackers:
            attacker.max_hp = float(round(attacker.max_hp * boost))
            attacker.hp = attacker.max_hp


def wave_after_threat(rolls: list[int], overflow: int) -> list[Attacker]:
    """Add threat attackers to a one-drone wave 1 (for tests).

    Args:
        rolls: One weighted roll per extra attacker.
        overflow: Extra attackers that didn't fit.

    Returns:
        The test wave after add_threat_attackers.
    """
    attackers = build_wave(1, [0])
    add_threat_attackers(attackers, 1, rolls, overflow)
    return attackers


assert_equal(len(wave_after_threat([0, 12], 0)), 3)
assert_equal(wave_after_threat([0, 12], 0)[2].name,
             'KH-SALP "Shtormovoy Oryol" stealth cruise missile')
# Two that didn't fit: every attacker gets +10% HP (30 -> 33).
assert_equal(wave_after_threat([], 2)[0].hp, 33.0)


def defense_dps(defense: DefenseEquipment, altitude: str) -> float:
    """Find one unit's damage per second against an altitude.

    Args:
        defense: The equipment.
        altitude: One of the ALTITUDE_ constants.

    Returns:
        Its damage per second at that altitude.
    """
    if altitude == ALTITUDE_HIGH:
        return defense.dps_high
    if altitude == ALTITUDE_MEDIUM:
        return defense.dps_medium
    return defense.dps_low


assert_equal(defense_dps(make_new_state().defenses[4], ALTITUDE_HIGH), 40.0)
assert_equal(defense_dps(make_new_state().defenses[0], ALTITUDE_LOW), 15.0)


def total_dps(defenses: list[DefenseEquipment], altitude: str) -> float:
    """Add up the damage per second of every owned defense at an altitude.

    Args:
        defenses: Every kind of air defense.
        altitude: One of the ALTITUDE_ constants.

    Returns:
        The combined damage per second.
    """
    total = 0.0
    for defense in defenses:
        total = total + defense.owned * defense_dps(defense, altitude)
    return total


# A new game owns 2 MANPADS: 2 x 15 low and 2 x 8 medium.
assert_equal(total_dps(make_new_state().defenses, ALTITUDE_LOW), 30.0)
assert_equal(total_dps(make_new_state().defenses, ALTITUDE_MEDIUM), 16.0)
assert_equal(total_dps(make_new_state().defenses, ALTITUDE_HIGH), 0.0)


def artifact_stat_bonus(artifact: Artifact, stat: int) -> float:
    """Read how much an artifact boosts one stat.

    Args:
        artifact: The artifact to measure.
        stat: One of the STAT_ constants.

    Returns:
        The bonus as a fraction, where 0.5 means +50%.
    """
    if stat == STAT_PROCUREMENT:
        return artifact.procurement_bonus
    elif stat == STAT_DELIVERY:
        return artifact.delivery_bonus
    elif stat == STAT_MARKETING:
        return artifact.marketing_bonus
    elif stat == STAT_INCOME:
        return artifact.income_bonus
    return artifact.war_bonus


assert_equal(artifact_stat_bonus(make_test_artifact("A", 0.1, 0),
                                 STAT_INCOME), 0.1)
assert_equal(artifact_stat_bonus(make_test_artifact("A", 0.1, 0),
                                 STAT_WAR), 0.0)
assert_equal(artifact_stat_bonus(make_war_artifact(0), STAT_WAR), 0.5)


def total_artifact_bonus(owned_artifacts: list[Artifact], stat: int) -> float:
    """Total one stat's bonuses from the artifacts placed in the grid.

    REQUIREMENT: This is the project's main loop over a list of dataclass
    instances. It visits each Artifact in state.owned_artifacts, skips any
    that aren't in the grid, and adds the rest into the chosen bonus.

    Args:
        owned_artifacts: Every artifact the player owns.
        stat: One of the STAT_ constants.

    Returns:
        The combined bonus as a fraction.
    """
    total = 0.0
    for artifact in owned_artifacts:
        if artifact.slot != NOT_PLACED:
            total = total + artifact_stat_bonus(artifact, stat)
    return total


assert_equal(total_artifact_bonus([], STAT_INCOME), 0.0)
# Only Alpha is placed, so Beta's +50% must not count.
assert_equal(total_artifact_bonus(make_artifact_state().owned_artifacts,
                                  STAT_INCOME), 0.1)
assert_equal(total_artifact_bonus(make_artifact_state().owned_artifacts,
                                  STAT_WAR), 0.0)


def research_defense_bonus(research: list[Research]) -> float:
    """Add up the damage bonus of every finished air defense research.

    Args:
        research: Every research project.

    Returns:
        The total fraction (0.10 = +10% damage).
    """
    total = 0.0
    for project in research:
        if project.is_done and project.name in DEFENSE_RESEARCH_BONUSES:
            total = total + DEFENSE_RESEARCH_BONUSES[project.name]
    return total


assert_equal(research_defense_bonus(make_new_state().research), 0.0)
assert_equal(research_defense_bonus(
    [make_test_research(RADAR_NET, "", True),
     make_test_research(CREW_DRILLS, "", True),
     make_test_research(EW_JAMMERS, "", False)]), 0.25)


def boosted_dps(state: State, altitude: str) -> float:
    """Find the air defense damage per second, raised by bonuses.

    Args:
        state: The current game state.
        altitude: One of the ALTITUDE_ constants.

    Returns:
        total_dps x (1 + the placed artifacts' war effectiveness + the
        air defense research bonus).
    """
    war_bonus = (total_artifact_bonus(state.owned_artifacts, STAT_WAR)
                 + research_defense_bonus(state.research))
    return total_dps(state.defenses, altitude) * (1 + war_bonus)


def make_war_artifact_state() -> State:
    """Build a new-game State with a +50% defense artifact placed.

    Returns:
        A new-game State whose grid holds the test Guard artifact.
    """
    state = make_new_state()
    state.owned_artifacts = [make_war_artifact(0)]
    return state


assert_equal(boosted_dps(make_new_state(), ALTITUDE_LOW), 30.0)
assert_equal(boosted_dps(make_war_artifact_state(), ALTITUDE_LOW), 45.0)


def damage_attackers(attackers: list[Attacker], altitude: str,
                     damage: float) -> float:
    """Hit the first living attacker at an altitude, carrying over leftovers.

    Args:
        attackers: The wave's attackers.
        altitude: The altitude this damage can reach.
        damage: The damage to deal this tick.

    Returns:
        The damage left over once every attacker there is down.
    """
    for attacker in attackers:
        if damage <= 0:
            return 0.0
        if attacker.altitude == altitude and attacker.hp > 0:
            hit = min(attacker.hp, damage)
            attacker.hp = attacker.hp - hit
            damage = damage - hit
    return damage


def attackers_after_damage(damage: float) -> list[Attacker]:
    """Deal low altitude damage to a small test wave.

    Args:
        damage: The damage to deal.

    Returns:
        The test wave (10 HP low, 50 HP high, 10 HP low) after the damage.
    """
    attackers = [make_test_attacker(ALTITUDE_LOW, 10.0),
                 make_test_attacker(ALTITUDE_HIGH, 50.0),
                 make_test_attacker(ALTITUDE_LOW, 10.0)]
    damage_attackers(attackers, ALTITUDE_LOW, damage)
    return attackers


# 15 damage kills the first drone and carries 5 to the next low one; the
# high attacker is out of reach.
assert_equal(attackers_after_damage(15.0)[0].hp, 0.0)
assert_equal(attackers_after_damage(15.0)[1].hp, 50.0)
assert_equal(attackers_after_damage(15.0)[2].hp, 5.0)


def enemy_hp(attackers: list[Attacker], altitude: str) -> float:
    """Add up the HP left of the attackers at an altitude.

    Args:
        attackers: The wave's attackers.
        altitude: One of the ALTITUDE_ constants.

    Returns:
        The total HP left at that altitude.
    """
    total = 0.0
    for attacker in attackers:
        if attacker.altitude == altitude:
            total = total + attacker.hp
    return total


assert_equal(enemy_hp(attackers_after_damage(15.0), ALTITUDE_LOW), 5.0)


def spill_damage(attackers: list[Attacker], leftovers: list[float]) -> None:
    """Send leftover damage to the other altitudes at SPILLOVER_FRACTION.

    Each altitude's leftover (only there once all its attackers are down)
    is shrunk to SPILLOVER_FRACTION and split evenly between the other
    altitudes that still have living attackers.

    Args:
        attackers: The wave's attackers.
        leftovers: Leftover damage for each of ALTITUDES, in order.
    """
    for index in range(len(ALTITUDES)):
        targets = []
        for other in ALTITUDES:
            if other != ALTITUDES[index] and enemy_hp(attackers, other) > 0:
                targets.append(other)
        if leftovers[index] > 0 and len(targets) > 0:
            share = leftovers[index] * SPILLOVER_FRACTION / len(targets)
            for target in targets:
                damage_attackers(attackers, target, share)


def attackers_after_spill(high_leftover: float) -> list[Attacker]:
    """Spill high altitude leftovers onto a small test wave.

    Args:
        high_leftover: Damage left over at high altitude.

    Returns:
        The test wave (10 HP low, 50 HP high, 10 HP low) after the spill.
    """
    attackers = attackers_after_damage(0.0)
    attackers[1].hp = 0.0
    spill_damage(attackers, [high_leftover, 0.0, 0.0])
    return attackers


# 20 left over at high altitude: 10 reaches the low drones (no medium
# attackers), killing the first one.
assert_equal(attackers_after_spill(20.0)[0].hp, 0.0)
assert_equal(attackers_after_spill(20.0)[2].hp, 10.0)
assert_equal(attackers_after_spill(0.0)[0].hp, 10.0)


def count_survivors(attackers: list[Attacker]) -> int:
    """Count the attackers that haven't been shot down.

    Args:
        attackers: The wave's attackers.

    Returns:
        How many have HP left.
    """
    count = 0
    for attacker in attackers:
        if attacker.hp > 0:
            count = count + 1
    return count


assert_equal(count_survivors(attackers_after_damage(15.0)), 2)
assert_equal(count_survivors([]), 0)


def is_wave_active(state: State) -> bool:
    """Check whether a wave is being fought right now.

    Args:
        state: The current game state.

    Returns:
        True if the current wave still has time left.
    """
    return state.wave_ms_left > 0


assert_equal(is_wave_active(make_new_state()), False)
assert_equal(is_wave_active(make_wave_state()), True)


def war_badge(state: State) -> str:
    """Build the badge for the War nav button.

    Args:
        state: The current game state.

    Returns:
        " ⚠️" during a wave, " 📜" after the war, " 🏁" after Wave 31,
        else "".
    """
    if state.game_phase == PHASE_WAR_OVER:
        return " 📜"
    if state.game_phase == PHASE_ENDED:
        return " 🏁"
    if is_wave_active(state):
        return " ⚠️"
    return ""


assert_equal(war_badge(make_new_state()), "")
assert_equal(war_badge(make_war_state()), "")
assert_equal(war_badge(make_wave_state()), " ⚠️")
assert_equal(war_badge(make_finished_war_state(True)), " 📜")


def wave_blocker(state: State) -> str:
    """Find what stops the player from starting the next wave.

    Args:
        state: The current game state.

    Returns:
        A short reason, or "" if the next wave can be started now.
    """
    if state.game_phase != PHASE_WAR:
        return "No war is being fought."
    if is_wave_active(state):
        return "A wave is already being fought."
    if state.wave_number >= WAVE_COUNT:
        return "The last wave has been fought."
    if EMAIL_FIRST_WAVE not in state.sent_email_keys:
        return ("The air defense briefing arrives at "
                + str(int(BRIEFING_THREAT)) + "% threat.")
    if is_email_unread(state.inbox, EMAIL_FIRST_WAVE):
        return "Read the air defense briefing in your Inbox first."
    needed = contribution_gate(state.wave_number + 1)
    if state.war_contribution < needed:
        return ("Boss wave: raise the war contribution to " + str(needed)
                + " first (" + str(int(state.war_contribution))
                + " so far).")
    return ""


assert_equal(wave_blocker(make_new_state()), "No war is being fought.")
assert_equal(wave_blocker(make_war_state()),
             "The air defense briefing arrives at "
             + str(int(BRIEFING_THREAT)) + "% threat.")
assert_equal(wave_blocker(make_unbriefed_war_state()),
             "Read the air defense briefing in your Inbox first.")
assert_equal(wave_blocker(make_boss_ready_state(0)),
             "Boss wave: raise the war contribution to "
             + str(CONTRIBUTION_GATES[0]) + " first (0 so far).")
assert_equal(wave_blocker(make_boss_ready_state(CONTRIBUTION_GATES[0])), "")


def wave_start_headline(wave_number: int, count: int) -> str:
    """Build the World News headline for a wave starting.

    Args:
        wave_number: The wave's number.
        count: How many attackers it has.

    Returns:
        The headline, louder for a boss wave.
    """
    text = ("Wave " + str(wave_number) + "/" + str(WAVE_COUNT) + ": "
            + str(count) + " attackers inbound from the " + ENEMY_COUNTRY
            + "!")
    if is_boss_wave(wave_number):
        return "☠️ BOSS " + text
    return "🚨 " + text


assert_equal(wave_start_headline(1, 3),
             "🚨 Wave 1/" + str(WAVE_COUNT) + ": 3 attackers inbound from the "
             + ENEMY_COUNTRY + "!")
assert_equal("BOSS Wave 10/" in wave_start_headline(10, 13), True)


def start_wave(state: State) -> None:
    """Start the stored next wave and empty the threat meter.

    If no next wave is stored yet, one is generated first (randomly). The
    threat adds extra attackers (randomly picked) or HP first.

    Args:
        state: The game state to update.
    """
    if len(state.next_wave) == 0:
        generate_next_wave(state)
    number = state.wave_number + 1
    split = threat_extra_attackers(state.threat, len(state.next_wave))
    add_threat_attackers(state.next_wave, number,
                         roll_extra_choices(number, split[0]), split[1])
    state.wave_number = number
    state.attackers = state.next_wave
    state.next_wave = []
    state.wave_ms_left = wave_duration_ms(number)
    state.threat = 0.0
    state.news_feed = add_news(state.news_feed, wave_start_headline(
        state.wave_number, len(state.attackers)))


def state_after_starting_wave(state: State) -> State:
    """Start the stored next wave and return the State.

    Args:
        state: The State to update.

    Returns:
        The same State, after start_wave.
    """
    start_wave(state)
    return state


# The stored preview becomes the wave, and the meter empties.
assert_equal(state_after_starting_wave(make_boss_ready_state(0)).attackers,
             make_boss_ready_state(0).next_wave)
assert_equal(state_after_starting_wave(make_boss_ready_state(0)).next_wave, [])
assert_equal(state_after_starting_wave(make_boss_ready_state(0)).threat, 0.0)
assert_equal(state_after_starting_wave(
    make_boss_ready_state(0)).wave_number, 10)


def finish_war(state: State) -> None:
    """End the war: switch to the war-over phase and post the outcome.

    The economy keeps running afterwards, and sanctions are lifted. The
    outcome was decided by the last wave (state.war_won).

    Args:
        state: The game state to update.
    """
    state.game_phase = PHASE_WAR_OVER
    state.attackers = []
    state.next_wave = []
    state.wave_ms_left = 0
    state.threat = 0.0
    state.news_feed = add_news(state.news_feed, SANCTIONS_LIFTED_NEWS)
    if state.war_won:
        state.news_feed = add_news(state.news_feed, WAR_WON_NEWS)
    else:
        state.news_feed = add_news(state.news_feed, WAR_LOST_NEWS)


def raid_multiplier(raid_ms_left: int) -> float:
    """Find the multiplier air raid damage applies to stocking and delivery.

    Args:
        raid_ms_left: Milliseconds left of the air raid penalty.

    Returns:
        RAID_PENALTY_MULTIPLIER during the penalty, otherwise 1.0.
    """
    if raid_ms_left > 0:
        return RAID_PENALTY_MULTIPLIER
    return 1.0


assert_equal(raid_multiplier(0), 1.0)
assert_equal(raid_multiplier(500), RAID_PENALTY_MULTIPLIER)


def most_owned_item_index(items: list[BuyItem]) -> int:
    """Find the repeatable buy item the company owns the most of.

    One-time unlocks are never chosen.

    Args:
        items: The player's buy items.

    Returns:
        Its index in items, or NOT_FOUND if none is owned.
    """
    best_index = NOT_FOUND
    best_owned = 0
    for index, item in enumerate(items):
        if not item.is_one_time and item.owned > best_owned:
            best_index = index
            best_owned = item.owned
    return best_index


assert_equal(most_owned_item_index(make_new_state().buy_items), NOT_FOUND)
assert_equal(most_owned_item_index([make_test_item(EFFECT_STOCKING, 1, 2),
                                    make_test_item(EFFECT_DELIVERY, 1, 5)]),
             1)


def lose_company_items(items: list[BuyItem], count: int) -> int:
    """Destroy owned Company page items, one at a time.

    Each unit lost comes from the repeatable item owned the most.

    Args:
        items: The player's buy items.
        count: How many units to destroy (kept small by
            MAX_ITEMS_LOST_PER_WAVE).

    Returns:
        How many units were actually destroyed.
    """
    lost = 0
    for unit in range(count):
        index = most_owned_item_index(items)
        if index == NOT_FOUND:
            return lost
        items[index].owned = items[index].owned - 1
        lost = lost + 1
    return lost


assert_equal(lose_company_items(make_new_state().buy_items, 3), 0)
assert_equal(lose_company_items([make_test_item(EFFECT_STOCKING, 1, 2),
                                 make_test_item(EFFECT_DELIVERY, 1, 3)], 3),
             3)


def items_lost_for(survivors: int) -> int:
    """Find how many Company page items a failed wave destroys.

    Args:
        survivors: How many attackers got through.

    Returns:
        ITEMS_LOST_PER_SURVIVOR per survivor, at most
        MAX_ITEMS_LOST_PER_WAVE.
    """
    return min(survivors * ITEMS_LOST_PER_SURVIVOR, MAX_ITEMS_LOST_PER_WAVE)


assert_equal(items_lost_for(2), 2 * ITEMS_LOST_PER_SURVIVOR)
assert_equal(items_lost_for(100), MAX_ITEMS_LOST_PER_WAVE)


def apply_raid_damage(state: State, survivors: int) -> str:
    """Apply the damage done by attackers that got through.

    Each survivor destroys some stock, adds to the production penalty,
    and destroys owned Company page items (capped).

    Args:
        state: The game state to update.
        survivors: How many attackers got through.

    Returns:
        A short description of the damage.
    """
    stock_lost = min(state.goods_in_stock, survivors * STOCK_LOSS_PER_SURVIVOR)
    state.goods_in_stock = state.goods_in_stock - stock_lost
    state.raid_ms_left = min(MAX_RAID_PENALTY_MS, state.raid_ms_left
                             + survivors * RAID_PENALTY_MS_PER_SURVIVOR)
    items_lost = lose_company_items(state.buy_items, items_lost_for(survivors))
    return (str(stock_lost) + " units and " + str(items_lost)
            + " equipment destroyed, production cut for "
            + str(state.raid_ms_left // 1000) + "s")


def end_wave(state: State) -> None:
    """Finish the current wave: record a win, or apply the raid damage.

    Every CONFISCATION_EVERY_WAVES waves, the Government then confiscates
    money and air defense. After the last wave, this ends the war (won if
    that wave was repelled); otherwise it generates the next wave. After
    Wave 31 it ends the game instead (finish_final_wave).

    Args:
        state: The game state to update.
    """
    survivors = count_survivors(state.attackers)
    label = "Wave " + str(state.wave_number)
    if survivors == 0:
        state.waves_defended = state.waves_defended + 1
        state.last_wave_report = (label + " repelled: every attacker was "
                                  + "shot down.")
    else:
        damage = apply_raid_damage(state, survivors)
        state.last_wave_report = (label + " broke through: "
                                  + str(survivors) + " attackers hit the "
                                  + "warehouse (" + damage + ").")
    state.news_feed = add_news(state.news_feed, state.last_wave_report)
    state.attackers = []
    state.wave_ms_left = 0
    if state.wave_number == FINAL_WAVE:
        finish_final_wave(state, survivors == 0)
        return
    if is_confiscation_wave(state.wave_number):
        confiscate(state)
    if state.wave_number >= WAVE_COUNT:
        state.war_won = survivors == 0
        finish_war(state)
    else:
        generate_next_wave(state)


def run_wave(state: State, interval_ms: int) -> None:
    """Fight the current wave for one tick.

    Each altitude's total damage this tick hits that altitude's attackers;
    damage left over where every attacker is down spills to the other
    altitudes (spill_damage). Then living spawners count down and may
    add attackers. The wave ends when all are shot down or its time runs
    out.

    Args:
        state: The game state to update.
        interval_ms: The length of one tick in milliseconds.
    """
    leftovers = []
    for altitude in ALTITUDES:
        damage = boosted_dps(state, altitude) * interval_ms / 1000
        leftovers.append(damage_attackers(state.attackers, altitude, damage))
    spill_damage(state.attackers, leftovers)
    run_spawners(state.attackers, interval_ms,
                 wave_hp_multiplier(state.wave_number))
    state.wave_ms_left = state.wave_ms_left - interval_ms
    if count_survivors(state.attackers) == 0 or state.wave_ms_left <= 0:
        end_wave(state)


def state_after_wave_tick(state: State) -> State:
    """Fight one 1000 ms tick of a wave and return the State.

    Args:
        state: The State to update.

    Returns:
        The same State, after run_wave.
    """
    run_wave(state, 1000)
    return state


# The MANPADS shoot down the last drone: the wave is won, and wave 2 is
# generated for the preview.
assert_equal(state_after_wave_tick(make_wave_state()).waves_defended, 1)
assert_equal(state_after_wave_tick(make_wave_state()).wave_ms_left, 0)
assert_equal(len(state_after_wave_tick(make_wave_state()).next_wave),
             attacker_count(2))
# The bomber survives the time limit: stock and an Intern are
# lost, and production is cut.
assert_equal(state_after_wave_tick(make_losing_wave_state()).goods_in_stock,
             40)
assert_equal(state_after_wave_tick(
    make_losing_wave_state()).buy_items[0].owned, 2)
assert_equal(state_after_wave_tick(make_losing_wave_state()).raid_ms_left,
             RAID_PENALTY_MS_PER_SURVIVOR)
assert_equal(state_after_wave_tick(make_losing_wave_state()).waves_defended,
             0)
# Ending the last wave ends the war: repelling it wins.
assert_equal(state_after_wave_tick(make_last_wave_state(True)).game_phase,
             PHASE_WAR_OVER)
assert_equal(state_after_wave_tick(make_last_wave_state(True)).news_feed[0],
             WAR_WON_NEWS)
assert_equal(state_after_wave_tick(make_last_wave_state(False)).news_feed[0],
             WAR_LOST_NEWS)
assert_equal(state_after_wave_tick(make_last_wave_state(True)).next_wave, [])
# Wave 5 ends in a confiscation: opinion 60 and no banks take 15%.
assert_equal(round(state_after_wave_tick(
    make_confiscation_wave_state()).money, 2), 850.0)
assert_equal(state_after_wave_tick(make_wave_state()).money, STARTING_MONEY)


def run_intermission(state: State, war_units: int, interval_ms: int) -> None:
    """Fill the threat meter between waves (adding to the next wave).

    The air defense briefing email is sent once the meter reaches
    BRIEFING_THREAT. Waves never start on their own: the player starts
    them with the Start button (start_next_wave).

    Args:
        state: The game state to update.
        war_units: War goods sold in the latest tick.
        interval_ms: The length of one tick in milliseconds.
    """
    old_threat = state.threat
    reduction = effective_threat_reduction(state)
    state.threat = add_threat(old_threat,
                              threat_per_second(war_units, reduction),
                              interval_ms)
    if state.threat >= BRIEFING_THREAT:
        send_email(state, EMAIL_FIRST_WAVE)
    is_unread = is_email_unread(state.inbox, EMAIL_FIRST_WAVE)
    if state.threat == MAX_THREAT and old_threat < MAX_THREAT and is_unread:
        state.news_feed = add_news(state.news_feed, SIRENS_NEWS)


def mark_exempt_companies(companies: list[Company]) -> int:
    """Make every owned high-tech company's goods exempt from sanctions.

    Called by start_war: only companies owned when the war starts count.

    Args:
        companies: Every company.

    Returns:
        How many companies became exempt.
    """
    count = 0
    for company in companies:
        if company.is_owned and company.kind == COMPANY_HIGH_TECH:
            company.is_exempt = True
            count = count + 1
    return count


assert_equal(mark_exempt_companies(make_new_state().companies), 0)
assert_equal(mark_exempt_companies(make_owner_state(2).companies), 1)
# An essential is never exempt.
assert_equal(mark_exempt_companies(make_owner_state(1).companies), 0)


def is_goods_exempt(companies: list[Company], goods_name: str) -> bool:
    """Check whether an exempt company supplies one goods type.

    Args:
        companies: Every company.
        goods_name: The name of the goods type.

    Returns:
        True if an owned, exempt company supplies it.
    """
    for company in companies:
        if (company.is_owned and company.is_exempt
                and company.goods_name == goods_name):
            return True
    return False


assert_equal(is_goods_exempt(make_new_state().companies, ELECTRONICS), False)
assert_equal(is_goods_exempt(make_exempt_state().companies, ELECTRONICS),
             True)


def start_war(state: State) -> None:
    """Start the war: change the phase, apply sanctions, post the news.

    High-tech companies owned now make their goods exempt from sanctions.
    Also generates wave 1 (randomly), so the War page can preview it.

    Args:
        state: The game state to update.
    """
    state.game_phase = PHASE_WAR
    if mark_exempt_companies(state.companies) > 0:
        state.news_feed = add_news(state.news_feed, EXEMPTION_NEWS)
    for goods in state.goods_types:
        if (goods.is_sanctioned
                and not is_goods_exempt(state.companies, goods.name)):
            goods.is_selling = False
    state.news_feed = add_news(state.news_feed, SANCTIONS_NEWS)
    state.news_feed = add_news(state.news_feed, WAR_GOODS_NEWS)
    state.news_feed = add_news(state.news_feed, WAR_START_NEWS)
    unlock_feature(state, FEATURE_WAR)
    send_email(state, EMAIL_CRASH)
    generate_next_wave(state)


def is_war_due(state: State) -> bool:
    """Check whether the war is ready to be announced.

    Args:
        state: The current game state.

    Returns:
        True once income per tick reaches WAR_INCOME_THRESHOLD and at
        least WAR_EARLIEST_MS have been played.
    """
    return (state.income_last_tick >= WAR_INCOME_THRESHOLD
            and state.play_ms >= WAR_EARLIEST_MS)


assert_equal(is_war_due(make_new_state()), False)
assert_equal(is_war_due(make_war_due_state()), True)
# Rich too early: no war yet.
assert_equal(is_war_due(make_rich_early_state()), False)


def run_war_countdown(state: State, interval_ms: int) -> None:
    """Warn that the war is coming, then start it WAR_WARNING_MS later.

    Once the warning is posted, the war comes even if income dips.

    Args:
        state: The game state to update.
        interval_ms: The length of one tick in milliseconds.
    """
    if state.war_warning_ms_left > 0:
        state.war_warning_ms_left = max(
            0, state.war_warning_ms_left - interval_ms)
        if state.war_warning_ms_left == 0:
            start_war(state)
    elif is_war_due(state):
        state.war_warning_ms_left = WAR_WARNING_MS
        state.news_feed = add_news(state.news_feed, WAR_WARNING_NEWS)


def run_war_economy(state: State, interval_ms: int) -> None:
    """Count down to the war, or run the war's economy.

    During the war, this counts war goods sold, then either fights the
    current wave or fills the threat meter between waves (it uses
    goods_sold_last_tick, so call it after run_selling). After the war,
    the air raid penalty keeps counting down, the Wave 31 lead-up runs,
    and then Wave 31 is fought.

    Args:
        state: The game state to update.
        interval_ms: The length of one tick in milliseconds.
    """
    if state.game_phase == PHASE_PEACE:
        run_war_countdown(state, interval_ms)
    elif state.game_phase != PHASE_WAR:
        state.raid_ms_left = max(0, state.raid_ms_left - interval_ms)
        if state.game_phase == PHASE_WAR_OVER:
            run_finale_lead_up(state, interval_ms)
        elif state.game_phase == PHASE_FINALE and is_wave_active(state):
            run_wave(state, interval_ms)
    else:
        war_units = war_units_sold(state.goods_sold_last_tick,
                                   state.goods_types)
        state.war_goods_sold = state.war_goods_sold + war_units
        state.war_contribution = (state.war_contribution
                                  + contribution_for_sales(
                                      war_units, state.waves_defended))
        state.raid_ms_left = max(0, state.raid_ms_left - interval_ms)
        if is_wave_active(state):
            run_wave(state, interval_ms)
        else:
            run_intermission(state, war_units, interval_ms)


def state_after_war_economy(state: State) -> State:
    """Run the war economy for one 1000 ms tick and return the State.

    Args:
        state: The State to update.

    Returns:
        The same State, after run_war_economy.
    """
    run_war_economy(state, 1000)
    return state


# Too little income: still at peace.
assert_equal(state_after_war_economy(make_new_state()).game_phase,
             PHASE_PEACE)
# Income high enough, late enough: the news warns, but no war yet.
assert_equal(state_after_war_economy(make_war_due_state()).game_phase,
             PHASE_PEACE)
assert_equal(state_after_war_economy(make_war_due_state()).news_feed[0],
             WAR_WARNING_NEWS)
assert_equal(state_after_war_economy(
    make_war_due_state()).war_warning_ms_left, WAR_WARNING_MS)
# The warning runs out: war starts, and the news says so.
assert_equal(state_after_war_economy(make_war_imminent_state()).game_phase,
             PHASE_WAR)
assert_equal(state_after_war_economy(make_war_imminent_state()).news_feed[0],
             WAR_START_NEWS)
# The war starts with wave 1 already generated for the preview.
assert_equal(len(state_after_war_economy(
    make_war_imminent_state()).next_wave), attacker_count(1))
# During the war: 5 of 10 units were war goods, and the threat fills.
assert_equal(state_after_war_economy(make_war_state()).war_goods_sold, 5)
assert_equal(state_after_war_economy(make_war_state()).war_contribution,
             5.0)
assert_equal(state_after_war_economy(make_war_state()).threat,
             threat_per_second(5, 0.0))
# The meter tops out at MAX_THREAT and the sirens headline is posted once.
assert_equal(state_after_war_economy(make_nearly_threatened_state()).threat,
             MAX_THREAT)
assert_equal(state_after_war_economy(
    make_nearly_threatened_state()).news_feed[0], SIRENS_NEWS)
# The war email arrives when the war starts, then the sanctions crash email.
assert_equal(state_after_war_economy(make_war_imminent_state()).inbox[1].key,
             EMAIL_WAR)
assert_equal(state_after_war_economy(make_war_imminent_state()).inbox[0].key,
             EMAIL_CRASH)
# The briefing email arrives unread at BRIEFING_THREAT.
assert_equal(is_email_unread(state_after_war_economy(
    make_nearly_threatened_state()).inbox, EMAIL_FIRST_WAVE), True)
# A full meter never starts a wave by itself, even after the briefing.
assert_equal(state_after_war_economy(make_briefed_threat_state()).wave_number,
             0)
assert_equal(state_after_war_economy(make_briefed_threat_state()).threat,
             MAX_THREAT)
# During a wave, the defenses fight it (here they win).
assert_equal(state_after_war_economy(make_wave_state()).waves_defended, 1)
# Sanctioned goods selected before the war stop being sold (and lose their
# bonus) the moment it starts.
assert_equal(state_after_war_economy(
    make_veteran_electronics_state()).goods_types[2].is_selling, False)


# ---------------------------------------------------------------------------
# Research: one-time projects that add bonuses and unlock new options
# ---------------------------------------------------------------------------

def is_research_done(research: list[Research], name: str) -> bool:
    """Search the research list for a project and check if it is done.

    Args:
        research: Every research project.
        name: The name of the project to look for.

    Returns:
        True if a project with that name exists and is completed.
    """
    for project in research:
        if project.name == name:
            return project.is_done
    return False


assert_equal(is_research_done([make_test_research("A", "", True)], "A"),
             True)
assert_equal(is_research_done([make_test_research("A", "", False)], "A"),
             False)
assert_equal(is_research_done([make_test_research("A", "", True)], "B"),
             False)


def is_requirement_met(required_research: str,
                       research: list[Research]) -> bool:
    """Check whether a required research (if any) has been completed.

    Args:
        required_research: The research needed, or NO_REQUIREMENT.
        research: Every research project.

    Returns:
        True if nothing is required or the required research is done.
    """
    if required_research == NO_REQUIREMENT:
        return True
    return is_research_done(research, required_research)


assert_equal(is_requirement_met(NO_REQUIREMENT, []), True)
assert_equal(is_requirement_met("A", [make_test_research("A", "", True)]),
             True)
assert_equal(is_requirement_met("A", [make_test_research("A", "", False)]),
             False)


def is_research_available(project: Research, research: list[Research],
                          total_earned: float, game_phase: str) -> bool:
    """Check whether a project can be researched now, ignoring money.

    Args:
        project: The project to check.
        research: Every research project, to look up the prerequisite.
        total_earned: The player's lifetime earnings.
        game_phase: One of the PHASE_ constants.

    Returns:
        True if it is unfinished, its prerequisite is done, the player
        has earned enough, and (for war research) the war has started.
    """
    return (not project.is_done
            and total_earned >= project.unlock_at_earned
            and is_requirement_met(project.prerequisite, research)
            and (not project.requires_war or is_wartime(game_phase)))


assert_equal(is_research_available(make_test_research("A", "", False), [],
                                   99.0, PHASE_PEACE), False)
assert_equal(is_research_available(make_test_research("A", "", False), [],
                                   100.0, PHASE_PEACE), True)
assert_equal(is_research_available(make_test_research("A", "", True), [],
                                   100.0, PHASE_PEACE), False)
assert_equal(is_research_available(
    make_test_research("B", "A", False),
    [make_test_research("A", "", False)], 100.0, PHASE_PEACE), False)
# The Defense Procurement License only appears once the war starts.
assert_equal(is_research_available(make_new_state().research[8], [],
                                   0.0, PHASE_PEACE), False)
assert_equal(is_research_available(make_new_state().research[8], [],
                                   0.0, PHASE_WAR), True)


def count_available_research(research: list[Research], total_earned: float,
                             game_phase: str) -> int:
    """Count the projects that can be researched now, ignoring money.

    The 🔬 Research chip shows this number, and the Research nav button
    glows when it is above 0. It ignores money so the nav buttons never
    redraw when money changes.

    Args:
        research: Every research project.
        total_earned: The player's lifetime earnings.
        game_phase: One of the PHASE_ constants.

    Returns:
        How many projects are available.
    """
    count = 0
    for project in research:
        if is_research_available(project, research, total_earned,
                                 game_phase):
            count = count + 1
    return count


# Only the Product Catalog needs no earnings (the Lab itself is hidden
# until REVEAL_RESEARCH_EARNED).
assert_equal(count_available_research(make_new_state().research, 0.0,
                                      PHASE_PEACE), 1)
# Lean Procurement, Route Optimization, Marketing Playbook, Zoning
# Permit, Product Catalog, and Supply Chain Tier 2.
assert_equal(count_available_research(make_new_state().research, 1000.0,
                                      PHASE_PEACE), 6)


def is_food_empire_complete(state: State) -> bool:
    """Check whether the player owns all the canned food and its research.

    Args:
        state: The current game state.

    Returns:
        True if every Canned Food supplier is owned and every research
        that boosts Canned Food is done.
    """
    for company in state.companies:
        if company.goods_name == CANNED_FOOD and not company.is_owned:
            return False
    for project in state.research:
        if project.goods_name == CANNED_FOOD and not project.is_done:
            return False
    return True


assert_equal(is_food_empire_complete(make_new_state()), False)
assert_equal(is_food_empire_complete(make_food_empire_state()), True)


def run_email_triggers(state: State) -> None:
    """Send the emails that depend on game progress; called every tick.

    Checked here: the food empire, low Government opinion, and the arms
    bailout offer (once the Defense Procurement License is done). The war
    emails are sent by start_war and run_intermission, the welcome email
    by start_game, and one email per revealed feature by unlock_feature.

    Args:
        state: The game state to update.
    """
    sent = state.sent_email_keys
    if EMAIL_FOOD_EMPIRE not in sent and is_food_empire_complete(state):
        send_email(state, EMAIL_FOOD_EMPIRE)
    if (EMAIL_LOW_OPINION not in sent
            and state.government_opinion < LOW_OPINION_WARNING):
        send_email(state, EMAIL_LOW_OPINION)
    if (EMAIL_BAILOUT_OFFER not in sent
            and is_research_done(state.research, DEFENSE_LICENSE)):
        send_email(state, EMAIL_BAILOUT_OFFER)


def state_after_email_triggers(state: State) -> State:
    """Run the email triggers once and return the State.

    Args:
        state: The State to update.

    Returns:
        The same State, after run_email_triggers.
    """
    run_email_triggers(state)
    return state


# Nothing has happened in a new game, so no email is sent.
assert_equal(state_after_email_triggers(make_new_state()).inbox, [])
assert_equal(state_after_email_triggers(
    make_food_empire_state()).inbox[0].key, EMAIL_FOOD_EMPIRE)
assert_equal(state_after_email_triggers(
    make_distrusted_state()).inbox[0].key, EMAIL_LOW_OPINION)
assert_equal(state_after_email_triggers(
    make_bailout_state()).inbox[0].key, EMAIL_BAILOUT_OFFER)


def safe_money_required(cost: float, goods_in_stock: int) -> float:
    """Calculate the money needed to safely pay for research or defenses.

    Like money_required, it keeps enough money to restock an empty
    warehouse, so research can never end the game.

    Args:
        cost: The research's price.
        goods_in_stock: Units currently in the warehouse.

    Returns:
        The price, plus one unit's cost if the warehouse is empty.
    """
    if goods_in_stock == 0:
        return cost + UNIT_COST
    return cost


assert_equal(safe_money_required(800.0, 5), 800.0)
assert_equal(safe_money_required(800.0, 0), 800.0 + UNIT_COST)


def is_valid_index(index: int, count: int) -> bool:
    """Check that a position from a Button really exists in a list.

    Buttons only send real positions, but a hand-typed URL could send any
    number (Python would read a negative one from the end of the list).

    Args:
        index: The position to check.
        count: How many items the list holds.

    Returns:
        True if 0 <= index < count.
    """
    return 0 <= index and index < count


assert_equal(is_valid_index(0, 3), True)
assert_equal(is_valid_index(3, 3), False)
assert_equal(is_valid_index(-1, 3), False)


def can_buy_research(state: State, research_index: int) -> bool:
    """Check whether a research project can be bought right now.

    Args:
        state: The current game state.
        research_index: The project's position in state.research.

    Returns:
        True if it exists, is available, and the player can afford it.
    """
    if not is_valid_index(research_index, len(state.research)):
        return False
    project = state.research[research_index]
    required = safe_money_required(project.cost, state.goods_in_stock)
    available = is_research_available(project, state.research,
                                      state.total_earned, state.game_phase)
    return available and required <= state.money


assert_equal(can_buy_research(make_research_state(), 0), True)
assert_equal(can_buy_research(make_poor_research_state(), 0), False)
assert_equal(can_buy_research(make_new_state(), 0), False)
assert_equal(can_buy_research(make_research_state(), 99), False)


def can_buy_defense(state: State, defense_index: int) -> bool:
    """Check whether one unit of air defense can be bought right now.

    Equipment can be bought during a wave as well as between waves.

    Args:
        state: The current game state.
        defense_index: The equipment's position in state.defenses.

    Returns:
        True if the equipment exists, the war has started, and the
        player can afford it.
    """
    if not is_valid_index(defense_index, len(state.defenses)):
        return False
    cost = state.defenses[defense_index].cost
    required = safe_money_required(cost, state.goods_in_stock)
    return is_wartime(state.game_phase) and required <= state.money


assert_equal(can_buy_defense(make_rich_war_state(), 0), True)
assert_equal(can_buy_defense(make_war_state(), 0), False)
assert_equal(can_buy_defense(make_rich_state(), 0), False)
assert_equal(can_buy_defense(make_rich_war_state(), -1), False)


def complete_research(state: State, research_index: int) -> None:
    """Pay for a research project, mark it done, and apply its effects.

    Posts its headline, speeds up the tick (speed research), and reveals
    any feature it reveals.

    Args:
        state: The game state to update.
        research_index: The project's position in state.research.
    """
    project = state.research[research_index]
    state.money = state.money - project.cost
    project.is_done = True
    state.news_feed = add_news(state.news_feed, project.headline)
    if project.category == CATEGORY_SPEED:
        state.speed_level = next_speed_level(state.speed_level)
    reveal_for_research(state, project.name)


def total_research_stocking_bonus(research: list[Research]) -> float:
    """Add up the stocking bonus of every completed research.

    Args:
        research: Every research project.

    Returns:
        The combined stocking bonus as a fraction.
    """
    total = 0.0
    for project in research:
        if project.is_done:
            total = total + project.stocking_bonus
    return total


assert_equal(total_research_stocking_bonus(
    [make_test_research("A", "", True), make_test_research("B", "", False)]),
    0.1)


def total_research_delivery_bonus(research: list[Research]) -> float:
    """Add up the delivery bonus of every completed research.

    Args:
        research: Every research project.

    Returns:
        The combined delivery bonus as a fraction.
    """
    total = 0.0
    for project in research:
        if project.is_done:
            total = total + project.delivery_bonus
    return total


assert_equal(total_research_delivery_bonus(
    [make_test_research("A", "", True), make_test_research("B", "", False)]),
    0.2)


def total_research_market_bonus(research: list[Research]) -> int:
    """Add up the customers every completed research adds to the market.

    Args:
        research: Every research project.

    Returns:
        The number of extra customers.
    """
    total = 0
    for project in research:
        if project.is_done:
            total = total + project.market_bonus
    return total


assert_equal(total_research_market_bonus(
    [make_test_research("A", "", True), make_test_research("B", "", True)]),
    20)


# ---------------------------------------------------------------------------
# War: sanctions and the workarounds that get around them
# ---------------------------------------------------------------------------

def is_sanctioned_now(goods: GoodsType, research: list[Research],
                      companies: list[Company], game_phase: str) -> bool:
    """Check whether sanctions stop a goods type from being sold.

    Args:
        goods: The goods type.
        research: Every research project.
        companies: Every company (an exempt supplier lifts sanctions).
        game_phase: One of the PHASE_ constants.

    Returns:
        True if it is a sanctioned goods type, the war is on (sanctions
        lift when it ends), the Pellucia Re-Export Corridor hasn't been
        researched, and no exempt company supplies it.
    """
    return (goods.is_sanctioned and game_phase == PHASE_WAR
            and not is_research_done(research, PARALLEL_IMPORTS)
            and not is_goods_exempt(companies, goods.name))


assert_equal(is_sanctioned_now(make_new_state().goods_types[2],
                               make_new_state().research, [], PHASE_PEACE),
             False)
assert_equal(is_sanctioned_now(make_new_state().goods_types[2],
                               make_war_state().research, [], PHASE_WAR),
             True)
# Parallel imports bring Electronics back.
assert_equal(is_sanctioned_now(make_new_state().goods_types[2],
                               make_workaround_state().research, [],
                               PHASE_WAR),
             False)
# Sanctions lift when the war is over.
assert_equal(is_sanctioned_now(make_new_state().goods_types[2],
                               make_war_state().research, [], PHASE_WAR_OVER),
             False)
# Owning Voltik when the war started keeps Electronics on sale.
assert_equal(is_sanctioned_now(make_new_state().goods_types[2],
                               make_war_state().research,
                               make_exempt_state().companies, PHASE_WAR),
             False)
# Household Goods are never sanctioned.
assert_equal(is_sanctioned_now(make_new_state().goods_types[0],
                               make_war_state().research, [], PHASE_WAR),
             False)


def sanctions_multiplier(research: list[Research], game_phase: str) -> float:
    """Find what sanctions multiply the profit on each sale by.

    Args:
        research: Every research project.
        game_phase: One of the PHASE_ constants.

    Returns:
        During the war, SANCTIONS_INCOME_MULTIPLIER plus the recovery of
        each completed workaround; 1.0 before and after the war.
    """
    if game_phase != PHASE_WAR:
        return 1.0
    total = SANCTIONS_INCOME_MULTIPLIER
    for project in research:
        if project.is_done:
            total = total + project.sanction_recovery
    return total


assert_equal(sanctions_multiplier(make_new_state().research, PHASE_PEACE),
             1.0)
assert_equal(sanctions_multiplier(make_war_state().research, PHASE_WAR),
             SANCTIONS_INCOME_MULTIPLIER)
assert_equal(sanctions_multiplier(make_war_state().research, PHASE_WAR_OVER),
             1.0)
assert_equal(round(sanctions_multiplier(make_workaround_state().research,
                                        PHASE_WAR), 2),
             round(SANCTIONS_INCOME_MULTIPLIER + 5 * WORKAROUND_RECOVERY, 2))


def profit_multiplier(state: State) -> float:
    """Combine everything that cuts the profit on each sale.

    Args:
        state: The current game state.

    Returns:
        The sanctions multiplier (1.0 in peace), minus the Port Aldmouth
        blockade while it lasts.
    """
    return (sanctions_multiplier(state.research, state.game_phase)
            - blockade_penalty(state.start_location, state.research,
                               state.game_phase))


assert_equal(profit_multiplier(make_new_state()), 1.0)
# In wartime, only sanctions cut the profit.
assert_equal(profit_multiplier(make_war_state()),
             SANCTIONS_INCOME_MULTIPLIER)


# ---------------------------------------------------------------------------
# War: Wave 31 (Nationalization) and the ending
# ---------------------------------------------------------------------------

def run_finale_lead_up(state: State, interval_ms: int) -> None:
    """Count the time since the ceasefire and send the lead-up emails.

    Args:
        state: The game state to update.
        interval_ms: The length of one tick in milliseconds.
    """
    if state.finale_ms == 0:
        state.news_feed = add_news(state.news_feed, COLLAPSE_NEWS)
    for row in FINALE_EMAIL_TIMES:
        if state.finale_ms >= row[0]:
            send_email(state, row[1])
    state.finale_ms = state.finale_ms + interval_ms


def state_after_lead_up(finale_ms: int) -> State:
    """Run the lead-up once on a finished war at some time after it.

    Args:
        finale_ms: Milliseconds since the ceasefire.

    Returns:
        A finished-war State after run_finale_lead_up.
    """
    state = make_finished_war_state(True)
    state.finale_ms = finale_ms
    run_finale_lead_up(state, 1000)
    return state


# Right after the ceasefire: the collapse email and headline.
assert_equal(state_after_lead_up(0).inbox[0].key, EMAIL_COLLAPSE)
assert_equal(state_after_lead_up(0).news_feed[0], COLLAPSE_NEWS)
assert_equal(state_after_lead_up(0).finale_ms, 1000)
# Three minutes later, every lead-up email has arrived.
assert_equal(state_after_lead_up(180000).inbox[0].key, EMAIL_FINAL_NOTICE)
assert_equal(EMAIL_PMC_ADVICE in state_after_lead_up(180000).sent_email_keys,
             True)


def final_wave_size(opinion: float) -> int:
    """Find how many attackers the final wave brings.

    Args:
        opinion: The Government's opinion, from 0 to 100.

    Returns:
        FINAL_WAVE_ATTACKERS, shrunk at high opinion and grown at low
        opinion, never more than MAX_ATTACKERS.
    """
    factor = 1.0
    if opinion >= FINALE_HIGH_OPINION:
        factor = FINALE_HIGH_OPINION_FACTOR
    elif opinion < FINALE_LOW_OPINION:
        factor = FINALE_LOW_OPINION_FACTOR
    return min(round(FINAL_WAVE_ATTACKERS * factor), MAX_ATTACKERS)


assert_equal(final_wave_size(60.0), FINAL_WAVE_ATTACKERS)
assert_equal(final_wave_size(80.0), 16)
assert_equal(final_wave_size(10.0), 26)


def roll_final_choices(count: int) -> list[int]:
    """Randomly roll one weighted pick for each final wave attacker.

    Uses randomness, so it has no unit test (build_final_wave is tested
    with hand-picked rolls).

    Args:
        count: How many attackers to roll.

    Returns:
        count rolls, each from 0 up to the final era's total pick weight.
    """
    total = total_pick_weight(attacker_rows_for_era(FINAL_ERA))
    rolls = []
    for index in range(count):
        rolls.append(random.randint(0, total - 1))
    return rolls


def build_final_wave(rolls: list[int]) -> list[Attacker]:
    """Build the final wave's attackers from one roll per attacker.

    Args:
        rolls: One weighted roll per attacker.

    Returns:
        The Government's forces, at FINAL_WAVE_HP_MULTIPLIER x HP.
    """
    rows = attacker_rows_for_era(FINAL_ERA)
    attackers = []
    for index, roll in enumerate(rolls):
        row = rows[pick_row_index(rows, roll)]
        attackers.append(make_attacker(row, index,
                                       FINAL_WAVE_HP_MULTIPLIER))
    return attackers


assert_equal(len(build_final_wave([0, 5, 8])), 3)
assert_equal(build_final_wave([0, 5, 8])[1].name,
             'State F-57 Block 5 "Paker" stealth fighter')
assert_equal(build_final_wave([0])[0].hp, 360.0)


def owns_sector(companies: list[Company], sector: str) -> bool:
    """Check whether the player owns any company of one sector.

    Args:
        companies: Every company.
        sector: One of the SECTOR_ constants.

    Returns:
        True if an owned company is in that sector.
    """
    for company in companies:
        if company.is_owned and company.sector == sector:
            return True
    return False


assert_equal(owns_sector(make_new_state().companies, SECTOR_BANK), False)
assert_equal(owns_sector(make_owner_state(9).companies, SECTOR_BANK), True)


def final_wave_checklist(state: State) -> list[list]:
    """List the requirements for starting the final wave.

    Args:
        state: The current game state.

    Returns:
        One [label, is_met] pair per requirement.
    """
    gate = contribution_gate(FINAL_WAVE)
    return [
        ["📨 The Government's final notice has arrived",
         EMAIL_FINAL_NOTICE in state.sent_email_keys],
        ["🎖️ War contribution of " + str(gate),
         state.war_contribution >= gate],
        ["🛡️ Research the " + PRIVATE_SECURITY,
         is_research_done(state.research, PRIVATE_SECURITY)],
        ["🏦 Own a bank", owns_sector(state.companies, SECTOR_BANK)],
        ["📰 Own a media company",
         owns_sector(state.companies, SECTOR_MEDIA)],
    ]


def is_final_wave_ready(state: State) -> bool:
    """Check whether the final wave can be started now.

    Args:
        state: The current game state.

    Returns:
        True after the war, before Wave 31, with every requirement met.
    """
    if state.game_phase != PHASE_WAR_OVER:
        return False
    for requirement in final_wave_checklist(state):
        if not requirement[1]:
            return False
    return True


def make_finale_ready_state() -> State:
    """Build a finished war with every Wave 31 requirement met.

    Returns:
        A won, finished war after the final notice, with the contribution
        gate, the Private Security Charter, a bank, and a media company.
    """
    state = make_finished_war_state(True)
    state.finale_ms = FINALE_EMAIL_TIMES[-1][0]
    run_finale_lead_up(state, 1000)
    state.war_contribution = contribution_gate(FINAL_WAVE)
    for project in state.research:
        if project.name == PRIVATE_SECURITY:
            project.is_done = True
    state.companies[8].is_owned = True
    state.companies[9].is_owned = True
    return state


assert_equal(final_wave_checklist(make_finished_war_state(True))[0],
             ["📨 The Government's final notice has arrived", False])
assert_equal(is_final_wave_ready(make_finished_war_state(True)), False)
assert_equal(is_final_wave_ready(make_finale_ready_state()), True)
# Still at war: the final wave must wait.
assert_equal(is_final_wave_ready(make_war_state()), False)


def begin_final_wave(state: State) -> None:
    """Start the final wave, sized by the Government's opinion.

    Uses randomness through roll_final_choices.

    Args:
        state: The game state to update.
    """
    count = final_wave_size(state.government_opinion)
    state.game_phase = PHASE_FINALE
    state.wave_number = FINAL_WAVE
    state.attackers = build_final_wave(roll_final_choices(count))
    state.next_wave = []
    state.wave_ms_left = (final_wave_duration_ms(state.start_location)
                          // DEBUG_WAR_SPEED)
    state.threat = 0.0
    state.news_feed = add_news(state.news_feed, FINAL_WAVE_NEWS)


def state_after_final_wave_start() -> State:
    """Start the final wave from the ready State.

    Returns:
        The ready State after begin_final_wave.
    """
    state = make_finale_ready_state()
    begin_final_wave(state)
    return state


# The attackers are random; their number, the phase, and the timer aren't.
assert_equal(state_after_final_wave_start().game_phase, PHASE_FINALE)
assert_equal(len(state_after_final_wave_start().attackers),
             final_wave_size(STARTING_OPINION))
assert_equal(state_after_final_wave_start().wave_ms_left,
             FINAL_WAVE_DURATION_MS // DEBUG_WAR_SPEED)


def finish_final_wave(state: State, is_won: bool) -> None:
    """End the game after Wave 31.

    Losing hands every owned company to the State.

    Args:
        state: The game state to update.
        is_won: Whether every attacker was shot down.
    """
    state.game_phase = PHASE_ENDED
    if is_won:
        state.ending = ENDING_WON
        state.news_feed = add_news(state.news_feed, ENDING_WON_NEWS)
    else:
        state.ending = ENDING_LOST
        for company in state.companies:
            company.is_owned = False
        state.news_feed = add_news(state.news_feed, ENDING_LOST_NEWS)


def make_final_wave_state(is_won: bool) -> State:
    """Build the final wave 500 ms before its end.

    Args:
        is_won: Whether the last attacker can be shot down this tick.

    Returns:
        A final-wave State with one weak (or one very strong) attacker.
    """
    state = make_finale_ready_state()
    state.game_phase = PHASE_FINALE
    state.wave_number = FINAL_WAVE
    state.wave_ms_left = 500
    if is_won:
        state.attackers = [make_test_attacker(ALTITUDE_LOW, 1.0)]
    else:
        state.attackers = [make_test_attacker(ALTITUDE_HIGH, 99999.0)]
    return state


assert_equal(state_after_wave_tick(make_final_wave_state(True)).ending,
             ENDING_WON)
assert_equal(state_after_wave_tick(make_final_wave_state(True)).game_phase,
             PHASE_ENDED)
assert_equal(state_after_wave_tick(make_final_wave_state(False)).ending,
             ENDING_LOST)
# Losing nationalizes every company.
assert_equal(owns_sector(state_after_wave_tick(
    make_final_wave_state(False)).companies, SECTOR_BANK), False)
assert_equal(owns_sector(state_after_wave_tick(
    make_final_wave_state(True)).companies, SECTOR_BANK), True)


# ---------------------------------------------------------------------------
# Acquisitions: companies that give goods bonuses, customers, and loyalty
# ---------------------------------------------------------------------------

def supplier_bonus(companies: list[Company], goods_name: str,
                   game_phase: str) -> float:
    """Add up the income bonus owned suppliers give one goods type.

    Essential suppliers only pay their bonus in wartime.

    Args:
        companies: Every company.
        goods_name: The name of the goods type.
        game_phase: One of the PHASE_ constants.

    Returns:
        The income bonus as a fraction (0 with no owned supplier).
    """
    total = 0.0
    for company in companies:
        if (company.is_owned and company.sector == SECTOR_SUPPLIER
                and company.goods_name == goods_name
                and (company.kind != COMPANY_ESSENTIAL
                     or is_wartime(game_phase))):
            total = total + company.effect_amount
    return total


assert_equal(supplier_bonus(
    [make_test_company(SECTOR_SUPPLIER, 0.25, True)], "Test", PHASE_PEACE),
    0.25)
assert_equal(supplier_bonus(
    [make_test_company(SECTOR_SUPPLIER, 0.25, False)], "Test", PHASE_PEACE),
    0.0)
assert_equal(supplier_bonus(
    [make_test_company(SECTOR_SUPPLIER, 0.25, True)], "Other", PHASE_PEACE),
    0.0)
# Every goods type in a new game has exactly one supplier for sale.
assert_equal(len(make_new_state().goods_types), 7)
# Tushonka (index 1) is an essential: no bonus until the war.
assert_equal(supplier_bonus(make_owner_state(1).companies, CANNED_FOOD,
                            PHASE_PEACE), 0.0)
assert_equal(supplier_bonus(make_owner_state(1).companies, CANNED_FOOD,
                            PHASE_WAR), 0.10)
# Voltik (index 2) is high-tech: its bonus counts in peacetime too.
assert_equal(supplier_bonus(make_owner_state(2).companies, ELECTRONICS,
                            PHASE_PEACE), 0.15)


def owns_supplier(companies: list[Company], goods_name: str) -> bool:
    """Check whether the player owns any supplier of one goods type.

    Args:
        companies: Every company.
        goods_name: The name of the goods type.

    Returns:
        True if an owned supplier supplies that goods type.
    """
    for company in companies:
        if (company.is_owned and company.sector == SECTOR_SUPPLIER
                and company.goods_name == goods_name):
            return True
    return False


assert_equal(owns_supplier(make_owner_state(1).companies, CANNED_FOOD), True)
assert_equal(owns_supplier(make_new_state().companies, CANNED_FOOD), False)


def is_company_owned(companies: list[Company], name: str) -> bool:
    """Search the companies for one by name and check if it is owned.

    Args:
        companies: Every company.
        name: The name of the company to look for.

    Returns:
        True if a company with that name exists and is owned.
    """
    for company in companies:
        if company.name == name:
            return company.is_owned
    return False


assert_equal(is_company_owned(make_owner_state(5).companies, BRONIK_ARMOR),
             True)
assert_equal(is_company_owned(make_new_state().companies, BRONIK_ARMOR),
             False)
assert_equal(is_company_owned(make_new_state().companies, "Nobody"), False)


def is_company_for_sale(company: Company, companies: list[Company],
                        research: list[Research], game_phase: str) -> bool:
    """Check whether a company is shown on the Acquisitions list.

    Args:
        company: The company to check.
        companies: Every company, to look up the required company.
        research: Every research project.
        game_phase: One of the PHASE_ constants.

    Returns:
        True if it isn't owned yet, its required research is done, its
        required company (if any) is owned, and (for a fleeing wartime
        company) the war has started.
    """
    return (not company.is_owned
            and is_requirement_met(company.required_research, research)
            and (company.required_company == ""
                 or is_company_owned(companies, company.required_company))
            and (not company.requires_war or is_wartime(game_phase)))


assert_equal(is_company_for_sale(make_new_state().companies[0], [], [],
                                 PHASE_PEACE), True)
assert_equal(is_company_for_sale(make_owner_state(0).companies[0], [], [],
                                 PHASE_PEACE), False)
# Maison Lux Importers needs the Import Licenses research (index 4).
assert_equal(is_company_for_sale(make_new_state().companies[4], [],
                                 make_new_state().research, PHASE_PEACE),
             False)
assert_equal(is_company_for_sale(
    make_new_state().companies[4], [],
    make_finished_research_state(4).research, PHASE_PEACE), True)
# Gourmond Foods (index 10) only comes up for sale once the war starts.
assert_equal(is_company_for_sale(make_new_state().companies[10], [], [],
                                 PHASE_PEACE), False)
assert_equal(is_company_for_sale(make_new_state().companies[10], [], [],
                                 PHASE_WAR), True)
# Zhuzh Drone Works (index 6) only comes up once Bronik is rescued.
assert_equal(is_company_for_sale(make_bailout_state().companies[6],
                                 make_bailout_state().companies,
                                 make_bailout_state().research, PHASE_WAR),
             False)
assert_equal(is_company_for_sale(make_new_state().companies[6],
                                 make_owner_state(5).companies,
                                 make_bailout_state().research, PHASE_WAR),
             True)


def can_buy_company(state: State, company_index: int) -> bool:
    """Check whether a company can be acquired right now.

    Args:
        state: The current game state.
        company_index: The company's position in state.companies.

    Returns:
        True if it exists, is for sale, the Government's opinion covers
        its opinion cost, and the player can afford it (keeping enough
        money to restock an empty warehouse).
    """
    if not is_valid_index(company_index, len(state.companies)):
        return False
    company = state.companies[company_index]
    required = safe_money_required(company.cost, state.goods_in_stock)
    return (is_company_for_sale(company, state.companies, state.research,
                                state.game_phase)
            and state.government_opinion >= company.opinion_cost
            and required <= state.money)


assert_equal(can_buy_company(make_acquisitions_state(), 0), True)
# Too expensive, research missing, or no such company.
assert_equal(can_buy_company(make_acquisitions_state(), 3), False)
assert_equal(can_buy_company(make_acquisitions_state(), 4), False)
assert_equal(can_buy_company(make_acquisitions_state(), 99), False)
# Not enough Government opinion to pay for the Government's blessing.
assert_equal(can_buy_company(make_distrusted_state(), 0), False)


def acquisition_headline(company: Company) -> str:
    """Build the World News headline for an acquisition.

    Args:
        company: The company that was acquired.

    Returns:
        The headline text.
    """
    return ("ACQUIRED: " + company.name + " joins the family. Its staff "
            + "were informed by memo.")


assert_equal(acquisition_headline(make_test_company(SECTOR_MEDIA, 5.0, True)),
             "ACQUIRED: Test Co. joins the family. Its staff were informed "
             + "by memo.")
# A company that is already owned can't be bought again.
assert_equal(can_buy_company(expected_after_buying_cleanex(), 0), False)


def acquire_company(state: State, company_index: int) -> None:
    """Pay for a company in money and opinion, mark it owned, announce it.

    The first acquisition also sends an email explaining the sectors, and
    the first arms bailout (a company with upkeep) sends the Government's
    warning that further ones cost opinion.

    Args:
        state: The game state to update.
        company_index: The company's position in state.companies.
    """
    company = state.companies[company_index]
    state.money = state.money - company.cost
    change_opinion(state, -company.opinion_cost)
    company.is_owned = True
    state.news_feed = add_news(state.news_feed, acquisition_headline(company))
    send_email(state, EMAIL_ACQUISITION)
    if company.upkeep > 0:
        send_email(state, EMAIL_BAILOUT_WARNING)


def total_company_upkeep(companies: list[Company]) -> float:
    """Add up the upkeep of every owned company.

    Args:
        companies: Every company.

    Returns:
        The money owed per second.
    """
    total = 0.0
    for company in companies:
        if company.is_owned:
            total = total + company.upkeep
    return total


assert_equal(total_company_upkeep(make_new_state().companies), 0.0)
assert_equal(total_company_upkeep(make_owner_state(5).companies),
             COMPANY_ROWS[5][10])


def upkeep_payment(money: float, upkeep_due: float) -> float:
    """Find how much upkeep can be paid without touching the reserve.

    Args:
        money: The company's money.
        upkeep_due: The upkeep owed this tick.

    Returns:
        The upkeep due, or less so that UPKEEP_RESERVE is kept.
    """
    return min(upkeep_due, max(0.0, money - UPKEEP_RESERVE))


assert_equal(upkeep_payment(1000.0, 8.0), 8.0)
assert_equal(upkeep_payment(UPKEEP_RESERVE + 3.0, 8.0), 3.0)
assert_equal(upkeep_payment(50.0, 8.0), 0.0)


def run_company_upkeep(state: State, interval_ms: int) -> None:
    """Pay the upkeep of owned companies for one tick.

    Args:
        state: The game state to update.
        interval_ms: The length of one tick in milliseconds.
    """
    upkeep_due = total_company_upkeep(state.companies) * interval_ms / 1000
    state.money = state.money - upkeep_payment(state.money, upkeep_due)


def state_after_upkeep(state: State) -> State:
    """Run one 1000 ms tick of company upkeep and return the State.

    Args:
        state: The State to update.

    Returns:
        The same State, after run_company_upkeep.
    """
    run_company_upkeep(state, 1000)
    return state


assert_equal(state_after_upkeep(expected_after_buying_bronik()).money,
             expected_after_buying_bronik().money - COMPANY_ROWS[5][10])
assert_equal(state_after_upkeep(make_bailout_state()).money, 50000.0)


def describe_company_effect(company: Company) -> str:
    """Describe what owning a company does, for the Acquisitions page.

    Args:
        company: The company to describe.

    Returns:
        Text like "+15% income from Electronics".
    """
    if company.sector == SECTOR_SUPPLIER:
        return (percent_text(company.effect_amount) + " income from "
                + company.goods_name)
    if company.sector == SECTOR_LOGISTICS:
        return "+" + str(int(company.effect_amount)) + " customers"
    if company.sector == SECTOR_MEDIA:
        return "+" + str(int(company.effect_amount)) + " satisfaction"
    if company.sector == SECTOR_BANK:
        return percent_text(-company.effect_amount) + " confiscations"
    return ""


def goods_income_bonus(goods: GoodsType, research: list[Research],
                       companies: list[Company], game_phase: str) -> float:
    """Find a goods type's income bonus from every source.

    A goods type has no bonus of its own: the player earns it by owning
    the supplier and by completing advertising research.

    Args:
        goods: The goods type.
        research: Every research project.
        companies: Every company.
        game_phase: One of the PHASE_ constants.

    Returns:
        Its owned suppliers' bonus, plus each completed research for it.
    """
    total = supplier_bonus(companies, goods.name, game_phase)
    for project in research:
        if project.is_done and project.goods_name == goods.name:
            total = total + project.goods_bonus
    return total


# No supplier and no research: no bonus.
assert_equal(goods_income_bonus(make_test_goods(True), [], [], PHASE_PEACE),
             0.0)
assert_equal(goods_income_bonus(
    make_test_goods(True), [make_test_research("A", "", True)],
    [make_test_company(SECTOR_SUPPLIER, 0.25, True)], PHASE_PEACE), 0.75)
assert_equal(goods_income_bonus(
    make_test_goods(True), [make_test_research("A", "", False)],
    [make_test_company(SECTOR_SUPPLIER, 0.25, True)], PHASE_PEACE), 0.25)
# The war gives no free bonus: Canned Food still needs its supplier.
assert_equal(goods_income_bonus(make_new_state().goods_types[1], [], [],
                                PHASE_WAR), 0.0)
# The wartime food target from the constants block: +55% for Canned Food.
assert_equal(round(goods_income_bonus(
    make_food_empire_state().goods_types[1], make_food_empire_state().research,
    make_food_empire_state().companies, PHASE_WAR), 2), 0.55)


def total_goods_income_bonus(state: State) -> float:
    """Add up the income bonus of every goods type being sold.

    Each war goods type also earns the wave bonus (wave_bonus).

    Args:
        state: The current game state.

    Returns:
        The combined income bonus, as a fraction.
    """
    total = 0.0
    for goods in state.goods_types:
        if goods.is_selling:
            total = total + goods_income_bonus(
                goods, state.research, state.companies, state.game_phase)
            if goods.is_war_good:
                total = total + wave_bonus(state.waves_defended)
    return total


assert_equal(total_goods_income_bonus(make_new_state()), 0.0)
# Owning a supplier does nothing until its goods are being sold.
assert_equal(total_goods_income_bonus(make_owner_state(2)), 0.0)
assert_equal(total_goods_income_bonus(make_state_with_income_bonuses()),
             0.15)
# In wartime, goods without a supplier still earn no bonus.
assert_equal(total_goods_income_bonus(make_war_state()), 0.0)


# ---------------------------------------------------------------------------
# Artifacts: expeditions, copies, and the grid
# ---------------------------------------------------------------------------

def expedition_cost(expeditions_bought: int) -> float:
    """Calculate the price of the next single expedition.

    Args:
        expeditions_bought: Expeditions bought before this one.

    Returns:
        The price of one expedition.
    """
    return EXPEDITION_BASE_COST * EXPEDITION_COST_GROWTH ** expeditions_bought


assert_equal(expedition_cost(0), EXPEDITION_BASE_COST)
assert_equal(round(expedition_cost(1), 2), 530.0)


def expedition_batch_cost(expeditions_bought: int, count: int) -> float:
    """Add up the price of several expeditions bought together.

    Args:
        expeditions_bought: Expeditions bought before this batch.
        count: How many expeditions are in the batch.

    Returns:
        The total price of the batch.
    """
    total = 0.0
    for index in range(count):
        total = total + expedition_cost(expeditions_bought + index)
    return total


assert_equal(expedition_batch_cost(0, 0), 0.0)
assert_equal(round(expedition_batch_cost(0, 2), 2), 1030.0)


def expedition_money_required(expeditions_bought: int, count: int,
                              goods_in_stock: int) -> float:
    """Calculate the money needed to safely buy an expedition batch.

    Like money_required, this stops the player spending the last of their
    money with an empty warehouse, which would end the game.

    Args:
        expeditions_bought: Expeditions bought before this batch.
        count: How many expeditions are in the batch.
        goods_in_stock: Units currently in the warehouse.

    Returns:
        The batch price, plus one unit's cost if the warehouse is empty.
    """
    price = expedition_batch_cost(expeditions_bought, count)
    if goods_in_stock == 0:
        return price + UNIT_COST
    return price


assert_equal(expedition_money_required(0, 1, 5), 500.0)
assert_equal(expedition_money_required(0, 1, 0), 500.0 + UNIT_COST)


def can_afford_expedition(state: State, count: int) -> bool:
    """Check whether a whole expedition batch can be bought right now.

    Args:
        state: The current game state.
        count: How many expeditions are in the batch.

    Returns:
        True if the player has enough money for the batch.
    """
    required = expedition_money_required(state.expeditions_bought, count,
                                         state.goods_in_stock)
    return required <= state.money


# A new game has 500 money and an empty warehouse, so it is 15 short.
assert_equal(can_afford_expedition(make_new_state(), 1), False)


def total_rarity_weight() -> int:
    """Add up the weights of every rarity.

    Returns:
        The sum of the weights in RARITY_WEIGHTS.
    """
    total = 0
    for row in RARITY_WEIGHTS:
        total = total + row[1]
    return total


assert_equal(total_rarity_weight(), 10000)


def rarity_for_roll(roll: int) -> str:
    """Turn a number from 1 to the total weight into a rarity.

    Args:
        roll: The number rolled.

    Returns:
        The rarity whose share of the weights contains the roll.
    """
    weight_so_far = 0
    for row in RARITY_WEIGHTS:
        weight_so_far = weight_so_far + row[1]
        if roll <= weight_so_far:
            return row[0]
    return RARITY_COMMON


# Rolls 1-8689 are common, 8690-9989 rare, 9990-9999 legendary, and
# only 10000 is mythic.
assert_equal(rarity_for_roll(1), RARITY_COMMON)
assert_equal(rarity_for_roll(8689), RARITY_COMMON)
assert_equal(rarity_for_roll(8690), RARITY_RARE)
assert_equal(rarity_for_roll(9989), RARITY_RARE)
assert_equal(rarity_for_roll(9990), RARITY_LEGENDARY)
assert_equal(rarity_for_roll(9999), RARITY_LEGENDARY)
assert_equal(rarity_for_roll(10000), RARITY_MYTHIC)


def roll_rarity() -> str:
    """Randomly choose a rarity using the weighted odds.

    Uses randomness, so it has no unit test (rarity_for_roll is tested).

    Returns:
        One of the RARITY_ constants.
    """
    return rarity_for_roll(random.randint(1, total_rarity_weight()))


def is_artifact_owned(owned_artifacts: list[Artifact], name: str) -> bool:
    """Check whether the player already owns the artifact with a name.

    Args:
        owned_artifacts: Every artifact the player owns.
        name: The artifact name to look for.

    Returns:
        True if an owned artifact has that name.
    """
    for artifact in owned_artifacts:
        if artifact.name == name:
            return True
    return False


assert_equal(is_artifact_owned(make_artifact_state().owned_artifacts,
                               "Beta"), True)
assert_equal(is_artifact_owned([], "Beta"), False)


def unowned_rows_of_rarity(owned_artifacts: list[Artifact],
                           rarity: str) -> list[list]:
    """Find the catalog rows of a rarity that the player doesn't own yet.

    Args:
        owned_artifacts: Every artifact the player owns.
        rarity: The rarity to look for.

    Returns:
        A list of the matching rows from ARTIFACT_ROWS.
    """
    matching_rows = []
    for row in ARTIFACT_ROWS:
        if row[2] == rarity and not is_artifact_owned(owned_artifacts,
                                                       row[1]):
            matching_rows.append(row)
    return matching_rows


assert_equal(len(unowned_rows_of_rarity([], RARITY_COMMON)), 15)
assert_equal(len(unowned_rows_of_rarity([], RARITY_RARE)), 10)
assert_equal(len(unowned_rows_of_rarity([], RARITY_LEGENDARY)), 5)
assert_equal(len(unowned_rows_of_rarity([], RARITY_MYTHIC)), 1)
assert_equal(unowned_rows_of_rarity([], "imaginary"), [])
# Owning the Propaganda Radio leaves 5 rare artifacts to find.
assert_equal(len(unowned_rows_of_rarity(
    [make_test_artifact(INTERCOM_MUSIC_ARTIFACT, 0.0, NOT_PLACED)],
    RARITY_RARE)), 9)


def count_unowned_artifacts(owned_artifacts: list[Artifact]) -> int:
    """Count the catalog artifacts the player hasn't found yet.

    Args:
        owned_artifacts: Every artifact the player owns.

    Returns:
        How many ARTIFACT_ROWS are not owned.
    """
    count = 0
    for row in ARTIFACT_ROWS:
        if not is_artifact_owned(owned_artifacts, row[1]):
            count = count + 1
    return count


assert_equal(count_unowned_artifacts([]), len(ARTIFACT_ROWS))
assert_equal(count_unowned_artifacts(
    [make_test_artifact(INTERCOM_MUSIC_ARTIFACT, 0.0, NOT_PLACED)]),
    len(ARTIFACT_ROWS) - 1)


def own_every_artifact_of(rarity: str) -> list[Artifact]:
    """Build a collection holding every catalog artifact of one rarity.

    Args:
        rarity: The rarity to collect.

    Returns:
        One unplaced test artifact per catalog row of that rarity.
    """
    owned_artifacts = []
    for row in unowned_rows_of_rarity([], rarity):
        owned_artifacts.append(make_test_artifact(row[1], 0.0, NOT_PLACED))
    return owned_artifacts


def available_rarity(owned_artifacts: list[Artifact], rarity: str) -> str:
    """Pick the rarity an expedition finds, skipping fully found ones.

    If every artifact of the rolled rarity is owned, the next rarity in
    RARITY_WEIGHTS that still has one is used instead (wrapping around).

    Args:
        owned_artifacts: Every artifact the player owns.
        rarity: The rarity that was rolled.

    Returns:
        A rarity with an unowned artifact, or "" if every one is owned.
    """
    start = 0
    for index in range(len(RARITY_WEIGHTS)):
        if RARITY_WEIGHTS[index][0] == rarity:
            start = index
    for step in range(len(RARITY_WEIGHTS)):
        row = RARITY_WEIGHTS[(start + step) % len(RARITY_WEIGHTS)]
        if len(unowned_rows_of_rarity(owned_artifacts, row[0])) > 0:
            return row[0]
    return ""


assert_equal(available_rarity([], RARITY_RARE), RARITY_RARE)
# Every common is owned, so a common roll finds a rare one instead.
assert_equal(available_rarity(own_every_artifact_of(RARITY_COMMON),
                              RARITY_COMMON), RARITY_RARE)
# Every legendary is owned, so the search moves on to mythic.
assert_equal(available_rarity(own_every_artifact_of(RARITY_LEGENDARY),
                              RARITY_LEGENDARY), RARITY_MYTHIC)
# Every mythic is owned, so the search wraps around to common.
assert_equal(available_rarity(own_every_artifact_of(RARITY_MYTHIC),
                              RARITY_MYTHIC), RARITY_COMMON)


def own_every_artifact() -> list[Artifact]:
    """Build a collection holding every catalog artifact.

    Returns:
        One unplaced test artifact per row of ARTIFACT_ROWS.
    """
    return (own_every_artifact_of(RARITY_COMMON)
            + own_every_artifact_of(RARITY_RARE)
            + own_every_artifact_of(RARITY_LEGENDARY)
            + own_every_artifact_of(RARITY_MYTHIC))


assert_equal(available_rarity(own_every_artifact(), RARITY_COMMON), "")


def expedition_batch_size(owned_artifacts: list[Artifact],
                          count: int) -> int:
    """Shrink an expedition batch to the artifacts still left to find.

    Args:
        owned_artifacts: Every artifact the player owns.
        count: How many expeditions the player asked for.

    Returns:
        The smaller of count and the number of unowned artifacts.
    """
    left = count_unowned_artifacts(owned_artifacts)
    if count > left:
        return left
    return count


assert_equal(expedition_batch_size([], 5), 5)
assert_equal(expedition_batch_size([], 100), len(ARTIFACT_ROWS))
assert_equal(expedition_batch_size(own_every_artifact(), 1), 0)


def roll_artifact_row(owned_artifacts: list[Artifact], rarity: str) -> list:
    """Randomly choose one unowned catalog row of the given rarity.

    Uses randomness, so it has no unit test.

    Args:
        owned_artifacts: Every artifact the player owns.
        rarity: The rarity to choose from; it must have an unowned row.

    Returns:
        One row from ARTIFACT_ROWS.
    """
    rows = unowned_rows_of_rarity(owned_artifacts, rarity)
    return rows[random.randint(0, len(rows) - 1)]


def has_placed_ability(owned_artifacts: list[Artifact],
                       ability: str) -> bool:
    """Check whether a placed artifact gives a legendary ability.

    Args:
        owned_artifacts: Every artifact the player owns.
        ability: One of the ABILITY_ constants.

    Returns:
        True if an artifact in the grid has that ability.
    """
    for artifact in owned_artifacts:
        if artifact.slot != NOT_PLACED and artifact.ability == ability:
            return True
    return False


assert_equal(has_placed_ability([make_war_artifact(0)], ABILITY_CASINO_WIN),
             True)
assert_equal(has_placed_ability([make_war_artifact(NOT_PLACED)],
                                ABILITY_CASINO_WIN), False)


def artifact_label(artifact: Artifact) -> str:
    """Build the text that identifies an artifact in menus and the grid.

    Args:
        artifact: The artifact to label.

    Returns:
        The artifact's emoji and name.
    """
    return artifact.emoji + " " + artifact.name


assert_equal(artifact_label(make_test_artifact("Alpha", 0.1, 0)), "A Alpha")


def find_artifact_index(owned_artifacts: list[Artifact], label: str) -> int:
    """Linear search for the artifact with a given label.

    Args:
        owned_artifacts: Every artifact the player owns.
        label: The artifact_label to look for.

    Returns:
        The artifact's position in the list, or NOT_FOUND.
    """
    for index in range(len(owned_artifacts)):
        if artifact_label(owned_artifacts[index]) == label:
            return index
    return NOT_FOUND


assert_equal(find_artifact_index(make_artifact_state().owned_artifacts,
                                 "A Beta"), 1)
assert_equal(find_artifact_index([], "A Beta"), NOT_FOUND)


def artifact_from_row(row: list) -> Artifact:
    """Build an unplaced Artifact from a catalog row.

    Args:
        row: One row of ARTIFACT_ROWS.

    Returns:
        A new Artifact, so the global row is never modified.
    """
    bonuses = row[3]
    return Artifact(row[0], row[1], row[2], bonuses[STAT_PROCUREMENT],
                    bonuses[STAT_DELIVERY], bonuses[STAT_MARKETING],
                    bonuses[STAT_INCOME], bonuses[STAT_WAR], row[4], row[5],
                    NOT_PLACED)


assert_equal(artifact_from_row(["A", "Alpha", RARITY_COMMON,
                                [0.0, 0.0, 0.0, 0.1, 0.0], "Test",
                                ABILITY_NONE]),
             make_test_artifact("Alpha", 0.1, NOT_PLACED))


def collect_expedition_finds(state: State, count: int) -> None:
    """Roll each expedition in a batch and record what was found.

    Every expedition finds an artifact the player doesn't own yet.

    Uses randomness, so it has no unit test.

    Args:
        state: The current game state; its artifacts and finds are updated.
        count: How many expeditions to roll.
    """
    find_texts = []
    for expedition in range(count):
        rarity = available_rarity(state.owned_artifacts, roll_rarity())
        if rarity != "":
            row = roll_artifact_row(state.owned_artifacts, rarity)
            state.owned_artifacts.append(artifact_from_row(row))
            find_texts.append(row[0] + " " + row[1] + " (" + rarity + ")")
    state.last_expedition_finds = find_texts


def slot_choice(owned_artifacts: list[Artifact], slot: int) -> str:
    """Find the label of whatever occupies a grid slot.

    Args:
        owned_artifacts: Every artifact the player owns.
        slot: The grid slot number.

    Returns:
        The artifact's label, or EMPTY_SLOT if nothing is there.
    """
    for artifact in owned_artifacts:
        if artifact.slot == slot:
            return artifact_label(artifact)
    return EMPTY_SLOT


assert_equal(slot_choice(make_artifact_state().owned_artifacts, 0), "A Alpha")
assert_equal(slot_choice(make_artifact_state().owned_artifacts, 1), EMPTY_SLOT)


def slot_options(owned_artifacts: list[Artifact]) -> list[str]:
    """List the choices shown in each grid slot's SelectBox.

    Args:
        owned_artifacts: Every artifact the player owns.

    Returns:
        EMPTY_SLOT followed by the label of each owned artifact.
    """
    options = [EMPTY_SLOT]
    for artifact in owned_artifacts:
        options.append(artifact_label(artifact))
    return options


assert_equal(slot_options(make_artifact_state().owned_artifacts),
             [EMPTY_SLOT, "A Alpha", "A Beta"])


def place_artifacts(owned_artifacts: list[Artifact],
                    choices: list[str]) -> None:
    """Rearrange the grid to match the player's SelectBox choices.

    Each artifact fits in one slot, so if it was chosen more than once,
    the earliest slot keeps it and the later ones stay empty.

    Args:
        owned_artifacts: Every artifact the player owns; updated here.
        choices: The label chosen for each slot, in slot order.
    """
    for artifact in owned_artifacts:
        artifact.slot = NOT_PLACED
    for slot in range(len(choices)):
        index = find_artifact_index(owned_artifacts, choices[slot])
        if index != NOT_FOUND and owned_artifacts[index].slot == NOT_PLACED:
            owned_artifacts[index].slot = slot


def artifacts_after_placing(choices: list[str]) -> list[Artifact]:
    """Apply slot choices to the test artifacts.

    Args:
        choices: The label chosen for each slot, in slot order.

    Returns:
        The rearranged test artifacts.
    """
    owned_artifacts = make_artifact_state().owned_artifacts
    place_artifacts(owned_artifacts, choices)
    return owned_artifacts


# Choosing Beta moves it in, and Alpha is taken out of the grid.
assert_equal(artifacts_after_placing(["A Beta", EMPTY_SLOT]),
             [make_test_artifact("Alpha", 0.1, NOT_PLACED),
              make_test_artifact("Beta", 0.5, 0)])
# An artifact chosen twice stays in the earliest slot.
assert_equal(artifacts_after_placing([EMPTY_SLOT, "A Beta", "A Beta"]),
             [make_test_artifact("Alpha", 0.1, NOT_PLACED),
              make_test_artifact("Beta", 0.5, 1)])


# ---------------------------------------------------------------------------
# Economy: pure helper functions
# ---------------------------------------------------------------------------

def tick_interval(state: State) -> int:
    """Find the time between ticks, which speed research shortens.

    Everything measured in real time (waves, spawn timers, upkeep and
    opinion drain per second, the threat meter, events, flavor news) is
    scaled by this, so a faster tick never changes how long they last.

    Args:
        state: The current game state.

    Returns:
        The number of milliseconds between ticks.
    """
    return TICK_SPEED_LEVELS_MS[state.speed_level]


assert_equal(tick_interval(make_new_state()), BASE_TICK_MS)
assert_equal(tick_interval(make_speedy_state(2)), TICK_SPEED_LEVELS_MS[2])


def total_item_effect(items: list[BuyItem], effect_kind: str) -> int:
    """Add up the effect of every owned item of the given kind.

    Args:
        items: The items to add up.
        effect_kind: The EFFECT_ constant to count.

    Returns:
        The combined effect of all owned units of that kind.
    """
    total = 0
    for item in items:
        if item.effect_kind == effect_kind:
            total = total + item.owned * item.effect_amount
    return total


assert_equal(total_item_effect([], EFFECT_STOCKING), 0)
assert_equal(total_item_effect([make_test_item(EFFECT_STOCKING, 5, 2),
                                make_test_item(EFFECT_DELIVERY, 9, 9),
                                make_test_item(EFFECT_STOCKING, 1, 3)],
                               EFFECT_STOCKING), 13)


def calculate_stocking_rate(items: list[BuyItem]) -> int:
    """Calculate how many goods can be bought per tick.

    Args:
        items: The player's buy items.

    Returns:
        The base stocking rate plus the bonus from owned items.
    """
    return BASE_STOCKING_RATE + total_item_effect(items, EFFECT_STOCKING)


assert_equal(calculate_stocking_rate([make_test_item(EFFECT_STOCKING, 5, 2)]),
             BASE_STOCKING_RATE + 10)


def calculate_delivery_capacity(items: list[BuyItem]) -> int:
    """Calculate how many goods can be delivered per tick.

    Args:
        items: The player's buy items.

    Returns:
        The base delivery capacity plus the bonus from owned items.
    """
    return BASE_DELIVERY_CAPACITY + total_item_effect(items, EFFECT_DELIVERY)


assert_equal(calculate_delivery_capacity(
    [make_test_item(EFFECT_DELIVERY, 1, 3)]), BASE_DELIVERY_CAPACITY + 3)


def calculate_warehouse_capacity(items: list[BuyItem]) -> int:
    """Calculate how many goods the warehouse can hold.

    Args:
        items: The player's buy items.

    Returns:
        The base warehouse capacity plus the bonus from owned items.
    """
    return BASE_WAREHOUSE_CAPACITY + total_item_effect(items, EFFECT_CAPACITY)


assert_equal(calculate_warehouse_capacity(
    [make_test_item(EFFECT_CAPACITY, 50, 2)]), BASE_WAREHOUSE_CAPACITY + 100)


def warehouse_capacity(state: State) -> int:
    """Find the warehouse capacity, including the starting location.

    Args:
        state: The current game state.

    Returns:
        calculate_warehouse_capacity times the location's multiplier,
        rounded down.
    """
    return int(calculate_warehouse_capacity(state.buy_items)
               * location_capacity_multiplier(state.start_location))


assert_equal(warehouse_capacity(make_new_state()), BASE_WAREHOUSE_CAPACITY)
assert_equal(warehouse_capacity(state_at_location(LOCATION_BORDER)),
             int(BASE_WAREHOUSE_CAPACITY * 1.3))


def apply_rate_modifiers(base_rate: int, bonus_fraction: float,
                         penalty_multiplier: float) -> int:
    """Apply percentage bonuses and any penalties to a per-tick rate.

    Args:
        base_rate: The rate before modifiers.
        bonus_fraction: The combined policy, research, and item bonus.
        penalty_multiplier: Strike and air raid penalties (1.0 = none).

    Returns:
        The final rate, rounded down to a whole number of units.
    """
    multiplier = (1 + bonus_fraction) * penalty_multiplier
    return int(round(base_rate * multiplier, 2))


assert_equal(apply_rate_modifiers(10, 0.0, 1.0), 10)
assert_equal(apply_rate_modifiers(10, 0.5, 1.0), 15)
assert_equal(apply_rate_modifiers(10, 0.5, 0.5), 7)


def rate_penalty(state: State) -> float:
    """Combine the strike and air raid penalties on stocking and delivery.

    Args:
        state: The current game state.

    Returns:
        The multiplier, from 1.0 (no penalty) down.
    """
    return (strike_multiplier(state.strike_ticks_left)
            * raid_multiplier(state.raid_ms_left))


assert_equal(rate_penalty(make_new_state()), 1.0)
assert_equal(rate_penalty(make_striking_state(1)), STRIKE_PENALTY_MULTIPLIER)


def item_delivery_boost(items: list[BuyItem]) -> float:
    """Add up the percentage delivery boost from owned items.

    Args:
        items: The player's buy items.

    Returns:
        The boost as a fraction (each effect_amount is a percent).
    """
    return total_item_effect(items, EFFECT_DELIVERY_BOOST) / 100


assert_equal(item_delivery_boost(
    [make_test_item(EFFECT_DELIVERY_BOOST, 5, 2)]), 0.1)


def total_stocking_bonus(state: State) -> float:
    """Add the stocking bonuses: policies, research, artifacts, location.

    Args:
        state: The current game state.

    Returns:
        The combined stocking bonus as a fraction.
    """
    return (total_policy_stocking_bonus(state.policies)
            + total_research_stocking_bonus(state.research)
            + total_artifact_bonus(state.owned_artifacts, STAT_PROCUREMENT)
            + location_stocking_bonus(state.start_location))


assert_equal(total_stocking_bonus(make_new_state()), 0.0)
assert_equal(total_stocking_bonus(make_finished_research_state(0)), 0.1)


def total_delivery_bonus(state: State) -> float:
    """Add the percentage delivery bonuses: policies, research, items,
    and placed artifacts.

    Args:
        state: The current game state.

    Returns:
        The combined delivery bonus as a fraction.
    """
    return (total_policy_delivery_bonus(state.policies)
            + total_research_delivery_bonus(state.research)
            + item_delivery_boost(state.buy_items)
            + total_artifact_bonus(state.owned_artifacts, STAT_DELIVERY))


assert_equal(total_delivery_bonus(make_new_state()), 0.0)
assert_equal(total_delivery_bonus(make_finished_research_state(1)), 0.1)


def event_effect(state: State, column: int) -> float:
    """Read one effect multiplier of the running event.

    Args:
        state: The current game state.
        column: The EVENT_ROWS column to read (8 = stocking, 9 = cost).

    Returns:
        That multiplier while an event is running, otherwise 1.0.
    """
    if state.event.key == "" or state.event.warning_ms_left > 0:
        return 1.0
    return find_event_row(state.event.key)[column]


def event_stocking_multiplier(state: State) -> float:
    """Find what the running supply event multiplies stocking by.

    Args:
        state: The current game state.

    Returns:
        The event's stocking multiplier, or 1.0 with no event running.
    """
    return event_effect(state, 8)


assert_equal(event_stocking_multiplier(make_new_state()), 1.0)
# Only announced, not started yet: no effect.
assert_equal(event_stocking_multiplier(make_event_state(5000, 60000)), 1.0)
assert_equal(event_stocking_multiplier(make_event_state(0, 60000)), 0.0)


def current_unit_cost(state: State) -> float:
    """Find what buying one unit of goods costs right now.

    Args:
        state: The current game state.

    Returns:
        UNIT_COST times the running event's cost multiplier.
    """
    return UNIT_COST * event_effect(state, 9)


assert_equal(current_unit_cost(make_new_state()), UNIT_COST * 1.0)
assert_equal(current_unit_cost(make_fuel_shortage_state()), UNIT_COST * 3.0)


def effective_stocking_rate(state: State) -> int:
    """Calculate the most goods that can be stocked each tick right now.

    Args:
        state: The current game state.

    Returns:
        The stocking rate after policies, research, strikes, air raids,
        and supply events.
    """
    return apply_rate_modifiers(calculate_stocking_rate(state.buy_items),
                                total_stocking_bonus(state),
                                rate_penalty(state)
                                * event_stocking_multiplier(state))


assert_equal(effective_stocking_rate(make_new_state()), BASE_STOCKING_RATE)
assert_equal(effective_stocking_rate(make_striking_state(1)),
             BASE_STOCKING_RATE // 2)
# A port strike stops stocking altogether.
assert_equal(effective_stocking_rate(make_event_state(0, 30000)), 0)


def effective_delivery_capacity(state: State) -> int:
    """Calculate the most goods that can be delivered each tick right now.

    Args:
        state: The current game state.

    Returns:
        The delivery capacity after policies, research, items, and strikes.
    """
    return apply_rate_modifiers(calculate_delivery_capacity(state.buy_items),
                                total_delivery_bonus(state),
                                rate_penalty(state))


assert_equal(effective_delivery_capacity(make_new_state()),
             BASE_DELIVERY_CAPACITY)
assert_equal(effective_delivery_capacity(make_striking_state(1)),
             BASE_DELIVERY_CAPACITY // 2)


def calculate_units_stocked(stocking_rate: int, goods_in_stock: int,
                            warehouse_capacity: int, money: float,
                            unit_cost: float) -> int:
    """Calculate units bought, limited by rate, free space, and money.

    Args:
        stocking_rate: The most goods that can be bought per tick.
        goods_in_stock: Units already in the warehouse.
        warehouse_capacity: The most units the warehouse can hold.
        money: The money available to spend.
        unit_cost: The price of one unit right now.

    Returns:
        The number of units bought this tick (never negative).
    """
    free_space = warehouse_capacity - goods_in_stock
    affordable_units = int(money // unit_cost)
    return max(0, min(stocking_rate, free_space, affordable_units))


assert_equal(calculate_units_stocked(5, 0, 100, 500.0, 15.0), 5)
assert_equal(calculate_units_stocked(5, 98, 100, 500.0, 15.0), 2)
assert_equal(calculate_units_stocked(5, 0, 100, 44.0, 15.0), 2)
assert_equal(calculate_units_stocked(5, 100, 100, 500.0, 15.0), 0)
# During a fuel shortage each unit costs 45, so 100 money buys 2.
assert_equal(calculate_units_stocked(5, 0, 100, 100.0, 45.0), 2)
# A raid can leave more stock than the capacity: buy nothing.
assert_equal(calculate_units_stocked(5, 120, 100, 500.0, 15.0), 0)


def restock_rate(stocking_rate: int, goods_in_stock: int, sell_limit: int,
                 stockpile_mode: bool) -> int:
    """Choose how many goods stocking tries to buy this tick.

    "Restock normally" only tops the warehouse up to what can be sold
    this tick, so no money sits in unsold boxes. "Stockpile" buys at the
    full rate, filling the warehouse for when supply is cut off.

    Args:
        stocking_rate: The most goods that can be bought per tick.
        goods_in_stock: Units already in the warehouse.
        sell_limit: The most units that can be sold this tick (the
            smaller of delivery capacity and demand).
        stockpile_mode: Whether the player chose to stockpile.

    Returns:
        The number of units to try to buy (space and money still limit
        it in calculate_units_stocked).
    """
    if stockpile_mode:
        return stocking_rate
    return max(0, min(stocking_rate, sell_limit - goods_in_stock))


assert_equal(restock_rate(10, 0, 4, False), 4)
assert_equal(restock_rate(10, 3, 4, False), 1)
assert_equal(restock_rate(10, 9, 4, False), 0)
assert_equal(restock_rate(2, 0, 4, False), 2)
assert_equal(restock_rate(10, 9, 4, True), 10)


def current_market_size(state: State) -> int:
    """Find how many customers the market holds.

    Args:
        state: The current game state.

    Returns:
        MARKET_SIZE plus the customers added by Marketing items, completed
        research, owned logistics companies, and the starting location,
        then raised by the placed artifacts' marketing bonus (rounded down).
    """
    customers = (MARKET_SIZE
                 + total_item_effect(state.buy_items, EFFECT_MARKET)
                 + total_research_market_bonus(state.research)
                 + int(total_company_effect(state.companies,
                                            SECTOR_LOGISTICS))
                 + location_market_bonus(state.start_location))
    marketing = total_artifact_bonus(state.owned_artifacts, STAT_MARKETING)
    return int(customers * (1 + marketing))


assert_equal(current_market_size(make_new_state()), MARKET_SIZE)
# Three Flyers on Lampposts (item 3) bring 3 customers each.
assert_equal(current_market_size(make_flyer_state()), MARKET_SIZE + 9)
# Boxly Logistics (company 7) brings 50 customers.
assert_equal(current_market_size(make_owner_state(7)), MARKET_SIZE + 50)
# ParcelPro (company 12) brings 40 more.
assert_equal(current_market_size(make_owner_state(12)), MARKET_SIZE + 40)


def calculate_demand(loyalty: float, market_size: int) -> int:
    """Calculate how many units customers want to buy this tick.

    Args:
        loyalty: Customer loyalty from 0 to 100.
        market_size: How many customers the market holds.

    Returns:
        The number of units customers want, rounded down.
    """
    # Drifting loyalty stops just short of its target (like 59.9999), so
    # round first or // would drop a whole unit of demand.
    return int(market_size * round(loyalty, 2) // 100)


assert_equal(calculate_demand(50.0, 100), 50)
assert_equal(calculate_demand(0.0, 100), 0)
assert_equal(calculate_demand(59.9999, 100), 60)
assert_equal(calculate_demand(59.5, 100), 59)
assert_equal(calculate_demand(50.0, 150), 75)


def calculate_units_sold(goods_in_stock: int, delivery_capacity: int,
                         demand: int) -> int:
    """Calculate units sold: the smallest of stock, delivery, and demand.

    Args:
        goods_in_stock: Units available in the warehouse.
        delivery_capacity: The most units that can be delivered.
        demand: The number of units customers want.

    Returns:
        The number of units sold this tick.
    """
    return min(goods_in_stock, delivery_capacity, demand)


assert_equal(calculate_units_sold(3, 5, 50), 3)
assert_equal(calculate_units_sold(30, 5, 50), 5)
assert_equal(calculate_units_sold(30, 50, 7), 7)


def calculate_sale_price(markup: float) -> float:
    """Calculate the price customers pay for one unit.

    Args:
        markup: The multiplier applied to the unit cost.

    Returns:
        The sale price of one unit.
    """
    return UNIT_COST * markup


assert_equal(calculate_sale_price(2.0), 30.0)


def calculate_total_bonus(state: State) -> float:
    """Add the income bonuses from goods, policies, and artifacts.

    Args:
        state: The current game state.

    Returns:
        The bonus as a fraction, where 0.5 means +50%.
    """
    return (total_goods_income_bonus(state)
            + total_policy_income_bonus(state.policies)
            + total_artifact_bonus(state.owned_artifacts, STAT_INCOME))


assert_equal(calculate_total_bonus(make_new_state()), 0.0)
assert_equal(round(calculate_total_bonus(make_state_with_income_bonuses()), 2),
             0.3)
assert_equal(calculate_total_bonus(make_artifact_state()), 0.1)


def calculate_income(units_sold: int, sale_price: float,
                     total_bonus: float, multiplier: float) -> float:
    """Calculate the money earned from a tick's sales.

    Sanctions only cut the profit: each sale always earns back UNIT_COST,
    so stocking and selling can never lose money.

    Args:
        units_sold: The number of units sold.
        sale_price: The price of one unit.
        total_bonus: The income bonus as a fraction.
        multiplier: What sanctions multiply the profit by (1.0 in peace).

    Returns:
        The income from these sales.
    """
    earned_per_unit = sale_price * (1 + total_bonus)
    profit_per_unit = earned_per_unit - UNIT_COST
    return units_sold * (UNIT_COST + profit_per_unit * multiplier)


# In peace (multiplier 1.0), income is the full sale price plus bonus.
assert_equal(calculate_income(4, 30.0, 0.0, 1.0), 120.0)
assert_equal(calculate_income(4, 30.0, 0.5, 1.0), 180.0)
# Sanctions cut only the profit: 4 x (15 + 15 x 0.2).
assert_equal(calculate_income(4, 30.0, 0.0, 0.2), 72.0)
# Even at the lowest markup and no bonus, a sanctioned sale earns back
# at least what the unit cost.
assert_equal(calculate_income(1, calculate_sale_price(MIN_MARKUP), 0.0,
                              SANCTIONS_INCOME_MULTIPLIER) >= UNIT_COST,
             True)


def example_income_ratio(state: State) -> float:
    """Compare one sale's income with the pre-war example's (for tests).

    Both are measured at STARTING_MARKUP, like the worked example.

    Args:
        state: The State to compare.

    Returns:
        Its income per sale divided by make_prewar_tycoon_state's.
    """
    price = calculate_sale_price(STARTING_MARKUP)
    prewar = calculate_income(1, price, calculate_total_bonus(
        make_prewar_tycoon_state()), 1.0)
    return calculate_income(1, price, calculate_total_bonus(state),
                            sanctions_multiplier(state.research,
                                                 state.game_phase)) / prewar


# The worked example in the constants block: the war crashes income to
# about 54% of pre-war, and the workarounds plus the war goods suppliers
# lift it to about 1.16x.
assert_equal(round(example_income_ratio(make_crashed_tycoon_state()), 2),
             0.54)
assert_equal(round(example_income_ratio(make_war_tycoon_state()), 2), 1.16)


def max_income_per_tick(state: State) -> float:
    """Calculate the income if every delivery slot sold a unit.

    Args:
        state: The current game state.

    Returns:
        The income from a tick at full delivery capacity.
    """
    return calculate_income(effective_delivery_capacity(state),
                            calculate_sale_price(state.markup),
                            calculate_total_bonus(state),
                            profit_multiplier(state))


assert_equal(max_income_per_tick(make_new_state()),
             BASE_DELIVERY_CAPACITY * UNIT_COST * STARTING_MARKUP)


def clamp_loyalty(loyalty: float) -> float:
    """Keep a loyalty value between MIN_LOYALTY and MAX_LOYALTY.

    Args:
        loyalty: The value to limit.

    Returns:
        The value, moved inside the allowed range if needed.
    """
    if loyalty < MIN_LOYALTY:
        return MIN_LOYALTY
    if loyalty > MAX_LOYALTY:
        return MAX_LOYALTY
    return loyalty


assert_equal(clamp_loyalty(-5.0), MIN_LOYALTY)
assert_equal(clamp_loyalty(105.0), MAX_LOYALTY)
assert_equal(clamp_loyalty(42.0), 42.0)


def calculate_loyalty_target(markup: float, policies: list[Policy],
                             companies: list[Company]) -> float:
    """Calculate the customer satisfaction that customers drift toward.

    Satisfaction (loyalty) is a 0-100% share of the market that buys.
    Marketing adds customers instead (current_market_size), so only
    markup, policies, and media companies move satisfaction.

    Args:
        markup: The current markup.
        policies: The player's corporate policies.
        companies: Every company; owned media companies raise the target.

    Returns:
        The loyalty value that customers drift toward.
    """
    penalty = (markup - MIN_MARKUP) * MARKUP_LOYALTY_PENALTY
    policy_change = total_policy_loyalty_change(policies)
    media = total_company_effect(companies, SECTOR_MEDIA)
    return clamp_loyalty(BASE_LOYALTY_TARGET - penalty + policy_change
                         + media)


assert_equal(calculate_loyalty_target(1.0, [], []), BASE_LOYALTY_TARGET)
assert_equal(calculate_loyalty_target(1.5, [], []), 50.0)
assert_equal(calculate_loyalty_target(5.0, [], []), 0.0)
assert_equal(calculate_loyalty_target(1.0, [make_test_policy(True)], []),
             BASE_LOYALTY_TARGET - 5.0)
assert_equal(calculate_loyalty_target(
    1.0, [], [make_test_company(SECTOR_MEDIA, 5.0, True)]),
    BASE_LOYALTY_TARGET + 5.0)


def drift_loyalty(loyalty: float, target: float) -> float:
    """Move loyalty part of the way toward its target.

    Args:
        loyalty: The current loyalty.
        target: The loyalty being drifted toward.

    Returns:
        The new loyalty after one tick of drifting.
    """
    return clamp_loyalty(loyalty + (target - loyalty) * LOYALTY_DRIFT_FRACTION)


assert_equal(drift_loyalty(50.0, 60.0), 51.0)
assert_equal(drift_loyalty(50.0, 40.0), 49.0)
assert_equal(drift_loyalty(50.0, 50.0), 50.0)


def change_markup(markup: float, change: float) -> float:
    """Apply a markup change, keeping the result in the allowed range.

    Args:
        markup: The current markup.
        change: The amount to add (negative to lower it).

    Returns:
        The new markup, rounded to two decimal places.
    """
    new_markup = round(markup + change, 2)
    if new_markup < MIN_MARKUP:
        return MIN_MARKUP
    if new_markup > MAX_MARKUP:
        return MAX_MARKUP
    return new_markup


assert_equal(change_markup(1.5, 0.1), 1.6)
assert_equal(change_markup(1.0, -0.1), MIN_MARKUP)
assert_equal(change_markup(5.0, 0.1), MAX_MARKUP)


def clean_company_name(company_name: str) -> str:
    """Strip spaces from a name, using the default if it is blank.

    Args:
        company_name: The name the player typed.

    Returns:
        The cleaned name, or DEFAULT_COMPANY_NAME if nothing was typed.
    """
    cleaned_name = company_name.strip()
    if not cleaned_name:
        return DEFAULT_COMPANY_NAME
    return cleaned_name


assert_equal(clean_company_name("  Boxes  "), "Boxes")
assert_equal(clean_company_name("   "), DEFAULT_COMPANY_NAME)


def current_sell_limit(state: State) -> int:
    """Find how many units the warehouse could hand out this tick.

    Args:
        state: The current game state.

    Returns:
        The smaller of delivery capacity and demand, plus the units the
        Government takes when the company supplies it during the war.
    """
    limit = min(effective_delivery_capacity(state),
                calculate_demand(state.loyalty, current_market_size(state)))
    if state.supplies_government and state.game_phase == PHASE_WAR:
        limit = limit + GOVERNMENT_SUPPLY_UNITS_PER_TICK
    return limit


# A new game delivers 1 unit and 2 customers want one: 1.
assert_equal(current_sell_limit(make_new_state()), 1)
assert_equal(current_sell_limit(make_supplier_state(10)),
             min(effective_delivery_capacity(make_supplier_state(10)),
                 calculate_demand(STARTING_LOYALTY, MARKET_SIZE))
             + GOVERNMENT_SUPPLY_UNITS_PER_TICK)


def run_stocking(state: State) -> None:
    """Buy goods into the warehouse and pay for them.

    In "Restock normally" mode only what can be sold this tick is bought;
    in "Stockpile" mode the full stocking rate is (see restock_rate).

    Args:
        state: The game state to update.
    """
    rate = restock_rate(effective_stocking_rate(state), state.goods_in_stock,
                        current_sell_limit(state), state.stockpile_mode)
    unit_cost = current_unit_cost(state)
    units = calculate_units_stocked(
        rate,
        state.goods_in_stock,
        warehouse_capacity(state),
        state.money,
        unit_cost,
    )
    state.goods_in_stock = state.goods_in_stock + units
    state.money = state.money - units * unit_cost
    state.goods_stocked_last_tick = units


def run_selling(state: State) -> None:
    """Sell goods to customers and collect the income.

    Args:
        state: The game state to update.
    """
    units = calculate_units_sold(
        state.goods_in_stock,
        effective_delivery_capacity(state),
        calculate_demand(state.loyalty, current_market_size(state)),
    )
    income = calculate_income(units, calculate_sale_price(state.markup),
                              calculate_total_bonus(state),
                              profit_multiplier(state))
    state.goods_in_stock = state.goods_in_stock - units
    state.money = state.money + income
    state.total_earned = state.total_earned + income
    state.goods_sold_last_tick = units
    state.income_last_tick = income


def run_loyalty_drift(state: State) -> None:
    """Move customer loyalty toward its target.

    Args:
        state: The game state to update.
    """
    target = calculate_loyalty_target(state.markup, state.policies,
                                      state.companies)
    state.loyalty = drift_loyalty(state.loyalty, target)


def run_strikes(state: State) -> None:
    """Count down the current strike, or roll for a new one.

    Args:
        state: The game state to update.
    """
    if state.strike_ticks_left > 0:
        state.strike_ticks_left = state.strike_ticks_left - 1
    elif roll_strike(total_strike_risk(state.policies)):
        state.strike_ticks_left = STRIKE_DURATION_TICKS
        state.news_feed = add_news(state.news_feed, STRIKE_NEWS)


assert_equal(state_after_strikes(make_striking_state(3)).strike_ticks_left, 2)
assert_equal(state_after_strikes(make_new_state()).strike_ticks_left, 0)
assert_equal(state_after_strikes(
    make_certain_strike_state()).strike_ticks_left, STRIKE_DURATION_TICKS)
assert_equal(state_after_strikes(make_certain_strike_state()).news_feed[0],
             STRIKE_NEWS)


# ---------------------------------------------------------------------------
# Purchases: pure helper functions
# ---------------------------------------------------------------------------

def item_cost(item: BuyItem, owned_offset: int) -> float:
    """Calculate the price of one unit of an item.

    Args:
        item: The item being priced.
        owned_offset: How many units past those already owned to price.

    Returns:
        The price of that unit after cost growth.
    """
    return item.base_cost * COST_GROWTH ** (item.owned + owned_offset)


assert_equal(item_cost(make_test_item(EFFECT_STOCKING, 1, 0), 0), 100.0)
assert_equal(item_cost(make_test_item(EFFECT_STOCKING, 1, 1), 0),
             100.0 * COST_GROWTH)
assert_equal(item_cost(make_test_item(EFFECT_STOCKING, 1, 1), 1),
             100.0 * COST_GROWTH ** 2)


def purchase_quantity(item: BuyItem, buy_amount: int) -> int:
    """Find how many units one click buys.

    Args:
        item: The item being bought.
        buy_amount: The player's chosen X1, X5, or X10 amount.

    Returns:
        1 for a one-time item, otherwise buy_amount.
    """
    if item.is_one_time:
        return 1
    return buy_amount


assert_equal(purchase_quantity(make_test_item(EFFECT_STOCKING, 1, 0), 5), 5)
assert_equal(purchase_quantity(make_one_time_item(0), 5), 1)


def batch_cost(item: BuyItem, quantity: int) -> float:
    """Calculate the total price of buying several units in a row.

    Args:
        item: The item being bought.
        quantity: How many units to buy.

    Returns:
        The combined price of all the units.
    """
    total = 0.0
    for offset in range(quantity):
        total = total + item_cost(item, offset)
    return total


assert_equal(batch_cost(make_test_item(EFFECT_STOCKING, 1, 0), 0), 0.0)
assert_equal(batch_cost(make_test_item(EFFECT_STOCKING, 1, 0), 2),
             100.0 + 100.0 * COST_GROWTH)


def money_required(item: BuyItem, quantity: int,
                   goods_in_stock: int) -> float:
    """Calculate the money needed to safely buy a batch.

    With an empty warehouse, the player must keep enough money to stock one
    unit. Otherwise nothing could be stocked or sold ever again.

    Args:
        item: The item being bought.
        quantity: How many units to buy.
        goods_in_stock: Units currently in the warehouse.

    Returns:
        The batch price, plus one unit's cost if the warehouse is empty.
    """
    if goods_in_stock == 0:
        return batch_cost(item, quantity) + UNIT_COST
    return batch_cost(item, quantity)


assert_equal(money_required(make_test_item(EFFECT_STOCKING, 1, 0), 1, 3),
             100.0)
assert_equal(money_required(make_test_item(EFFECT_STOCKING, 1, 0), 1, 0),
             100.0 + UNIT_COST)


def is_sold_out(item: BuyItem) -> bool:
    """Check whether a one-time item has already been bought.

    Args:
        item: The item to check.

    Returns:
        True if the item can never be bought again.
    """
    return item.is_one_time and item.owned > 0


assert_equal(is_sold_out(make_one_time_item(0)), False)
assert_equal(is_sold_out(make_one_time_item(1)), True)
assert_equal(is_sold_out(make_test_item(EFFECT_STOCKING, 1, 4)), False)


def can_afford(item: BuyItem, quantity: int, money: float,
               goods_in_stock: int) -> bool:
    """Check whether the full batch can be purchased right now.

    Args:
        item: The item being bought.
        quantity: How many units to buy.
        money: The money available to spend.
        goods_in_stock: Units currently in the warehouse.

    Returns:
        True if the item is for sale and the whole batch is affordable.
    """
    required = money_required(item, quantity, goods_in_stock)
    return not is_sold_out(item) and required <= money


assert_equal(can_afford(make_test_item(EFFECT_STOCKING, 1, 0), 1, 100.0, 5),
             True)
assert_equal(can_afford(make_test_item(EFFECT_STOCKING, 1, 0), 2, 100.0, 5),
             False)
assert_equal(can_afford(make_test_item(EFFECT_STOCKING, 1, 0), 1, 100.0, 0),
             False)
assert_equal(can_afford(make_test_item(EFFECT_STOCKING, 1, 0), 1, 115.0, 0),
             True)
assert_equal(can_afford(make_one_time_item(1), 1, 9999.0, 5), False)


def is_item_visible(item: BuyItem, research: list[Research]) -> bool:
    """Check whether the item's research is done or it was already bought.

    Items never unlock from earnings alone, only through research, which
    the player buys with a click. So a tick can never make one appear.

    Args:
        item: The item to check.
        research: Every research project.

    Returns:
        True if the item needs no research, its research is done, or it
        is already owned.
    """
    return (item.owned > 0
            or is_requirement_met(item.required_research, research))


assert_equal(is_item_visible(make_test_item(EFFECT_STOCKING, 1, 0), []), True)
# Tier 2 items (like the Procurement Agent, item 4) stay hidden until
# Supply Chain Tier 2 (research 26) is done.
assert_equal(is_item_visible(make_new_state().buy_items[4],
                             make_new_state().research), False)
assert_equal(is_item_visible(make_new_state().buy_items[4],
                             make_finished_research_state(26).research), True)
assert_equal(is_item_visible(make_new_state().buy_items[0],
                             make_new_state().research), True)


def is_unlock_item_owned(policy: Policy, items: list[BuyItem]) -> bool:
    """Check whether a policy's unlock purchase (if any) has been made.

    Args:
        policy: The policy to check.
        items: The player's buy items.

    Returns:
        True if it needs no unlock or an unlock item has been bought.
    """
    return not policy.needs_unlock or total_item_effect(items,
                                                        EFFECT_UNLOCK) > 0


assert_equal(is_unlock_item_owned(make_locked_policy(),
                                  [make_one_time_item(0)]), False)
assert_equal(is_unlock_item_owned(make_locked_policy(),
                                  [make_one_time_item(1)]), True)


def is_policy_unlocked(policy: Policy, items: list[BuyItem],
                       research: list[Research]) -> bool:
    """Check whether a policy can be used yet.

    Args:
        policy: The policy to check.
        items: The player's buy items.
        research: Every research project.

    Returns:
        True if its unlock item (if any) is owned and its research is done.
    """
    return (is_unlock_item_owned(policy, items)
            and is_requirement_met(policy.required_research, research))


assert_equal(is_policy_unlocked(make_test_policy(False), [], []), True)
assert_equal(is_policy_unlocked(make_locked_policy(),
                                [make_one_time_item(0)], []), False)
assert_equal(is_policy_unlocked(make_locked_policy(),
                                [make_one_time_item(1)], []), True)
assert_equal(is_policy_unlocked(make_new_state().policies[3], [],
                                make_new_state().research), False)
assert_equal(is_policy_unlocked(make_new_state().policies[3], [],
                                make_finished_research_state(5).research),
             True)


def set_policy_choices(policies: list[Policy], choices: list[bool],
                       items: list[BuyItem],
                       research: list[Research]) -> None:
    """Record the player's policies, keeping locked ones switched off.

    Args:
        policies: The policies to update.
        choices: One True or False per policy, in the same order.
        items: The player's buy items.
        research: Every research project.
    """
    for index, policy in enumerate(policies):
        policy.is_active = (choices[index]
                            and is_policy_unlocked(policy, items, research))


def policy_unlock_flags(state: State) -> list[bool]:
    """List which policies can be used right now.

    Args:
        state: The current game state.

    Returns:
        One True or False per policy, in the same order.
    """
    flags = []
    for policy in state.policies:
        flags.append(is_policy_unlocked(policy, state.buy_items,
                                        state.research))
    return flags


assert_equal(policy_unlock_flags(make_new_state()),
             [True, True, False, False, False, False])


def announce_new_policies(state: State, unlocked_before: list[bool]) -> None:
    """Post a headline for each policy that has just become usable.

    Nothing is posted until corporate policies are revealed.

    Args:
        state: The game state to update.
        unlocked_before: policy_unlock_flags from before the purchase.
    """
    if not is_unlocked(state, FEATURE_POLICIES):
        return
    for index, policy in enumerate(state.policies):
        if (not unlocked_before[index]
                and is_policy_unlocked(policy, state.buy_items,
                                       state.research)):
            state.news_feed = add_news(state.news_feed,
                                       POLICY_UNLOCK_NEWS + policy.name)


def state_after_policy_news(is_revealed: bool) -> State:
    """Buy the policy unlock item and announce the new policy.

    Args:
        is_revealed: Whether corporate policies are revealed.

    Returns:
        A new game after buying Next Generation Corporate Organization
        and running announce_new_policies.
    """
    state = make_new_state()
    if is_revealed:
        state.unlocked_features.append(FEATURE_POLICIES)
    before = policy_unlock_flags(state)
    state.buy_items[40].owned = 1
    announce_new_policies(state, before)
    return state


assert_equal(state_after_policy_news(True).news_feed[0],
             POLICY_UNLOCK_NEWS + "Algorithmic Route Quotas")
assert_equal(state_after_policy_news(False).news_feed,
             make_new_state().news_feed)


# ---------------------------------------------------------------------------
# Casino: bets and the five games
# ---------------------------------------------------------------------------

def roll_prompt() -> str:
    """Randomly choose a typing test prompt.

    Uses randomness, so it has no unit test.

    Returns:
        The prompt the player must type.
    """
    return TYPING_PROMPTS[random.randint(0, len(TYPING_PROMPTS) - 1)]


def add_zero_width(prompt: str) -> str:
    """Hide a zero-width space after every few letters of a prompt.

    Only the shown prompt gets them; the stored one used for scoring has
    none. Text copied from the screen and pasted therefore has extra
    characters and fails the accuracy check.

    Args:
        prompt: The prompt to show.

    Returns:
        The prompt with ZERO_WIDTH_SPACE after every ZERO_WIDTH_EVERY
        characters (never at the very end).
    """
    shown = ""
    for index in range(len(prompt)):
        shown = shown + prompt[index]
        is_last = index == len(prompt) - 1
        if (index + 1) % ZERO_WIDTH_EVERY == 0 and not is_last:
            shown = shown + ZERO_WIDTH_SPACE
    return shown


assert_equal(add_zero_width("abcdef"), "abc" + ZERO_WIDTH_SPACE + "def")
assert_equal(add_zero_width("abcdefg"), "abc" + ZERO_WIDTH_SPACE + "def"
             + ZERO_WIDTH_SPACE + "g")
assert_equal(add_zero_width(""), "")


def score_accuracy(prompt: str, typed: str) -> float:
    """Compare typed text to the prompt, one position at a time.

    Spaces at the ends of the typed text are ignored. Missing or extra
    characters count as wrong.

    Args:
        prompt: The text the player was asked to type.
        typed: What the player typed.

    Returns:
        The fraction of positions that are correct, from 0 to 1.
    """
    cleaned = typed.strip()
    total = max(len(prompt), len(cleaned))
    if total == 0:
        return 0.0
    correct = 0
    for index in range(min(len(prompt), len(cleaned))):
        if prompt[index] == cleaned[index]:
            correct = correct + 1
    return correct / total


assert_equal(score_accuracy("abcd", "abcd"), 1.0)
assert_equal(score_accuracy("abcd", "  abcd\n"), 1.0)
assert_equal(score_accuracy("abcd", "abXd"), 0.75)
assert_equal(score_accuracy("abcd", "ab"), 0.5)
assert_equal(score_accuracy("abcd", "abcdefgh"), 0.5)
assert_equal(score_accuracy("abcd", "ABCD"), 0.0)
assert_equal(score_accuracy("", ""), 0.0)
# Pasting the shown prompt brings its hidden character along.
assert_equal(round(score_accuracy("abcdef", add_zero_width("abcdef")), 2),
             0.43)


def current_time() -> float:
    """Read the computer's clock.

    The answer changes every time, so it has no unit test; the functions
    that use it take the time as an argument instead.

    Returns:
        The seconds since a fixed moment in 1970 (only differences
        between two readings matter).
    """
    return time.time()


def elapsed_seconds(start_time: float, now: float) -> float:
    """Find how many seconds passed between two clock readings.

    Args:
        start_time: The earlier clock reading, in seconds.
        now: The later clock reading, in seconds.

    Returns:
        The elapsed time in seconds, never below 0.
    """
    return max(0.0, now - start_time)


assert_equal(elapsed_seconds(1000.0, 1002.5), 2.5)
assert_equal(elapsed_seconds(1000.0, 999.0), 0.0)


def words_per_minute(character_count: int, seconds: float) -> float:
    """Calculate typing speed using the standard 5 characters per word.

    Args:
        character_count: How many characters were typed.
        seconds: How long the typing took.

    Returns:
        The speed in words per minute, or 0 if no time was measured.
    """
    if seconds <= 0:
        return 0.0
    return (character_count / CHARACTERS_PER_WORD) / (seconds / 60)


assert_equal(words_per_minute(50, 60.0), 10.0)
assert_equal(words_per_minute(5, 2.0), 30.0)
assert_equal(words_per_minute(50, 0.0), 0.0)


def tier_multiplier(value: float, tiers: list[list[float]]) -> float:
    """Find the multiplier of the highest tier a value reaches.

    Args:
        value: The score to look up.
        tiers: Rows of [lowest value, multiplier], lowest tier first.

    Returns:
        The multiplier for that value.
    """
    multiplier = tiers[0][1]
    for row in tiers:
        if value >= row[0]:
            multiplier = row[1]
    return multiplier


assert_equal(tier_multiplier(0.79, ACCURACY_TIERS), 0.0)
assert_equal(tier_multiplier(0.8, ACCURACY_TIERS), 0.5)
assert_equal(tier_multiplier(1.0, ACCURACY_TIERS), 1.5)
assert_equal(tier_multiplier(0.0, SPEED_TIERS), 0.5)
assert_equal(tier_multiplier(45.0, SPEED_TIERS), 1.5)
assert_equal(tier_multiplier(200.0, SPEED_TIERS), 2.0)


def calculate_payout(bet: int, accuracy: float, speed_wpm: float) -> float:
    """Calculate a typing test's winnings; this is the scoring function.

    Args:
        bet: The money that was bet.
        accuracy: The fraction of characters correct.
        speed_wpm: The typing speed in words per minute.

    Returns:
        The bet times the accuracy and speed multipliers, or 0 if the
        speed is above MAX_HUMAN_WPM (the text was surely pasted).
    """
    if speed_wpm > MAX_HUMAN_WPM:
        return 0.0
    return (bet * tier_multiplier(accuracy, ACCURACY_TIERS)
            * tier_multiplier(speed_wpm, SPEED_TIERS))


assert_equal(calculate_payout(100, 1.0, 30.0), 150.0)
assert_equal(calculate_payout(100, 1.0, 75.0), 300.0)
assert_equal(calculate_payout(100, 0.96, 10.0), 50.0)
# Poor accuracy loses the whole bet, however fast the typing was.
assert_equal(calculate_payout(100, 0.5, 150.0), 0.0)
# Faster than any human: the casino pays nothing.
assert_equal(calculate_payout(100, 1.0, 250.0), 0.0)


def bet_for_minutes(income_per_tick: float, interval_ms: int,
                    minutes: int) -> int:
    """Turn "minutes of income" into a bet.

    Args:
        income_per_tick: The money earned in the latest tick.
        interval_ms: The length of one tick in milliseconds.
        minutes: How many minutes of income to bet.

    Returns:
        The bet rounded down, but never below MIN_BET.
    """
    per_minute = income_per_tick * 60000 / interval_ms
    bet = int(per_minute * minutes)
    if bet < MIN_BET:
        return MIN_BET
    return bet


assert_equal(bet_for_minutes(0.0, 2000, 5), MIN_BET)
assert_equal(bet_for_minutes(100.0, 2000, 1), 3000)
assert_equal(bet_for_minutes(100.0, 1000, 15), 90000)


def current_bet(state: State, minutes: int) -> int:
    """Find the bet for some minutes of the player's current income.

    Args:
        state: The current game state.
        minutes: How many minutes of income to bet.

    Returns:
        The bet, never below MIN_BET.
    """
    return bet_for_minutes(state.income_last_tick, tick_interval(state),
                           minutes)


assert_equal(current_bet(make_new_state(), 15), MIN_BET)


def can_place_bet(bet: int, money: float, goods_in_stock: int) -> bool:
    """Check that a bet is positive, under the cap, and safe.

    With an empty warehouse the player must also keep enough to stock one
    unit, or nothing could be stocked or sold ever again.

    Args:
        bet: The whole-number bet.
        money: The money available.
        goods_in_stock: Units currently in the warehouse.

    Returns:
        True if the bet is allowed.
    """
    if bet <= 0 or bet > money * CASINO_MAX_BET_FRACTION:
        return False
    return goods_in_stock > 0 or bet + UNIT_COST <= money


assert_equal(can_place_bet(0, 500.0, 5), False)
assert_equal(can_place_bet(400, 500.0, 5), True)
assert_equal(can_place_bet(401, 500.0, 5), False)
# Within the 80% cap, but only 10 would be left for restocking.
assert_equal(can_place_bet(40, 50.0, 0), False)
assert_equal(can_place_bet(35, 50.0, 0), True)


def card_name(card: int) -> str:
    """Name a card for Higher or Lower.

    Args:
        card: The card's value, from 1 (ace) to 13 (king).

    Returns:
        Its name, such as "A", "7", or "K".
    """
    return CARD_NAMES[card - 1]


assert_equal(card_name(1), "A")
assert_equal(card_name(10), "10")
assert_equal(card_name(13), "K")


def roll_card() -> int:
    """Draw a random card for Higher or Lower.

    Uses randomness, so it has no unit test.

    Returns:
        A value from 1 to the number of CARD_NAMES.
    """
    return random.randint(1, len(CARD_NAMES))


def is_guess_right(card: int, next_card: int, guess: str) -> bool:
    """Check a Higher or Lower guess. A tie always loses.

    Args:
        card: The card on the table.
        next_card: The card that was drawn next.
        guess: GUESS_HIGHER or GUESS_LOWER.

    Returns:
        True if the next card went the guessed way.
    """
    if guess == GUESS_HIGHER:
        return next_card > card
    if guess == GUESS_LOWER:
        return next_card < card
    return False


assert_equal(is_guess_right(5, 9, GUESS_HIGHER), True)
assert_equal(is_guess_right(5, 2, GUESS_HIGHER), False)
assert_equal(is_guess_right(5, 2, GUESS_LOWER), True)
# The house always wins a tie.
assert_equal(is_guess_right(5, 5, GUESS_HIGHER), False)
assert_equal(is_guess_right(5, 5, GUESS_LOWER), False)


def higher_lower_payout(bet: int, right_guesses: int) -> float:
    """Calculate what cashing out of Higher or Lower pays.

    Args:
        bet: The money that was bet.
        right_guesses: How many guesses in a row were right.

    Returns:
        The bet times (1 + HIGHER_LOWER_STEP per right guess).
    """
    return bet * (1 + HIGHER_LOWER_STEP * right_guesses)


assert_equal(higher_lower_payout(100, 0), 100.0)
assert_equal(higher_lower_payout(100, 3), 250.0)


def letter_position(letter: str) -> int:
    """Linear search for a letter's position in the alphabet.

    Args:
        letter: One lowercase letter.

    Returns:
        Its position (a = 0), or NOT_FOUND if it isn't a letter.
    """
    for index in range(len(ALPHABET)):
        if ALPHABET[index] == letter:
            return index
    return NOT_FOUND


assert_equal(letter_position("a"), 0)
assert_equal(letter_position("z"), 25)
assert_equal(letter_position("?"), NOT_FOUND)


def clean_letter_guess(text: str) -> str:
    """Turn the Wordle TextBox text into one lowercase letter.

    Args:
        text: What the player typed.

    Returns:
        The letter, or "" if the text isn't exactly one letter.
    """
    # ADVANCED: .lower() returns a copy of a string with every capital
    # letter made lowercase, so "M" and "m" count as the same guess.
    cleaned = text.strip().lower()
    if len(cleaned) == 1 and letter_position(cleaned) != NOT_FOUND:
        return cleaned
    return ""


assert_equal(clean_letter_guess(" M "), "m")
assert_equal(clean_letter_guess("mm"), "")
assert_equal(clean_letter_guess("7"), "")
assert_equal(clean_letter_guess(""), "")


def wordle_hint(answer: int, guess: str) -> str:
    """Compare a Wordle guess with the secret letter.

    Args:
        answer: The secret letter's position in ALPHABET.
        guess: One lowercase letter.

    Returns:
        "correct", "earlier" (the secret letter comes before the guess),
        or "later".
    """
    position = letter_position(guess)
    if position == answer:
        return "correct"
    elif answer < position:
        return "earlier"
    return "later"


assert_equal(wordle_hint(2, "c"), "correct")
assert_equal(wordle_hint(2, "m"), "earlier")
assert_equal(wordle_hint(20, "m"), "later")


def wordle_payout(bet: int, guess_number: int) -> float:
    """Calculate what a Wordle win pays.

    Args:
        bet: The money that was bet.
        guess_number: Which guess found the letter (1 to 5).

    Returns:
        The bet times that guess's WORDLE_MULTIPLIERS entry.
    """
    return bet * WORDLE_MULTIPLIERS[guess_number - 1]


assert_equal(wordle_payout(100, 1), 800.0)
assert_equal(wordle_payout(100, 5), 60.0)


def roll_letter() -> int:
    """Choose the secret Wordle letter.

    Uses randomness, so it has no unit test.

    Returns:
        A position in ALPHABET.
    """
    return random.randint(0, len(ALPHABET) - 1)


def roll_question(question_count: int) -> int:
    """Choose a question row for Trivia or the Trick Quiz.

    Uses randomness, so it has no unit test.

    Args:
        question_count: How many questions the pool holds.

    Returns:
        A row index from 0 to question_count - 1.
    """
    return random.randint(0, question_count - 1)


def roll_trivia_correct() -> bool:
    """Let the examiners decide whether a Trivia answer counts.

    Uses randomness, so it has no unit test.

    Returns:
        True TRIVIA_WIN_PERCENT percent of the time.
    """
    return random.randint(1, 100) <= TRIVIA_WIN_PERCENT


def trivia_payout(bet: int, is_correct: bool) -> float:
    """Calculate what a Trivia answer pays.

    Args:
        bet: The money that was bet.
        is_correct: Whether the examiners accepted the answer.

    Returns:
        The bet times TRIVIA_MULTIPLIER, or 0.
    """
    if is_correct:
        return bet * TRIVIA_MULTIPLIER
    return 0.0


assert_equal(trivia_payout(100, True), 190.0)
assert_equal(trivia_payout(100, False), 0.0)


def trick_payout(bet: int, choice: int, right_choice: int) -> float:
    """Calculate what a Trick Quiz answer pays.

    Args:
        bet: The money that was bet.
        choice: The index of the answer picked.
        right_choice: The index of the right answer.

    Returns:
        The bet times TRICK_MULTIPLIER if right, or 0.
    """
    if choice == right_choice:
        return bet * TRICK_MULTIPLIER
    return 0.0


assert_equal(trick_payout(100, 2, 2), 130.0)
assert_equal(trick_payout(100, 1, 2), 0.0)


# ---------------------------------------------------------------------------
# Page helpers
# ---------------------------------------------------------------------------

def format_money(amount: float) -> str:
    """Turn an amount into text with the currency and two decimals.

    Args:
        amount: The amount of money.

    Returns:
        The formatted text, such as "Ŧ22.50".
    """
    cents = round(amount * 100)
    leftover_cents = cents % 100
    cents_text = str(leftover_cents)
    if leftover_cents < 10:
        cents_text = "0" + cents_text
    return CURRENCY_SYMBOL + str(cents // 100) + "." + cents_text


assert_equal(format_money(5.0), "Ŧ5.00")
assert_equal(format_money(22.5), "Ŧ22.50")
assert_equal(format_money(3.07), "Ŧ3.07")


def percent_text(fraction: float) -> str:
    """Turn a fraction into signed percent text.

    Args:
        fraction: The fraction, where 0.5 means 50%.

    Returns:
        The text, such as "+50%" or "-50%".
    """
    if fraction < 0:
        return str(round(fraction * 100)) + "%"
    return "+" + str(round(fraction * 100)) + "%"


assert_equal(percent_text(0.5), "+50%")
assert_equal(percent_text(0.0), "+0%")
assert_equal(percent_text(-0.5), "-50%")


def artifact_effects(artifact: Artifact) -> list[str]:
    """List what one artifact boosts while placed.

    Args:
        artifact: The artifact to describe.

    Returns:
        One text per boosted stat, such as "+3% stocking".
    """
    effects = []
    for stat in range(len(STAT_LABELS)):
        bonus = artifact_stat_bonus(artifact, stat)
        if bonus != 0:
            effects.append(percent_text(bonus) + " " + STAT_LABELS[stat])
    return effects


assert_equal(artifact_effects(make_test_artifact("A", 0.1, 0)),
             ["+10% income"])
assert_equal(artifact_effects(make_war_artifact(0)), ["+50% defense"])


def artifact_summary_effects(owned_artifacts: list[Artifact]) -> list[str]:
    """List the combined bonuses of every placed artifact, one per stat.

    Args:
        owned_artifacts: Every artifact the player owns.

    Returns:
        One text per boosted stat, such as "+12% income".
    """
    effects = []
    for stat in range(len(STAT_LABELS)):
        bonus = total_artifact_bonus(owned_artifacts, stat)
        if bonus != 0:
            effects.append(percent_text(bonus) + " " + STAT_LABELS[stat])
    return effects


assert_equal(artifact_summary_effects([]), [])
assert_equal(artifact_summary_effects(
    [make_test_artifact("A", 0.1, 0), make_war_artifact(1)]),
    ["+10% income", "+50% defense"])


def describe_policy(policy: Policy) -> str:
    """Describe every upside and downside of a policy.

    Args:
        policy: The policy to describe.

    Returns:
        The policy's nonzero effects, separated by commas.
    """
    text = ""
    if policy.stocking_bonus != 0:
        text = text + percent_text(policy.stocking_bonus) + " stocking, "
    if policy.delivery_bonus != 0:
        text = text + percent_text(policy.delivery_bonus) + " delivery, "
    if policy.income_bonus != 0:
        text = text + percent_text(policy.income_bonus) + " income, "
    if policy.loyalty_change != 0:
        text = text + str(round(policy.loyalty_change)) + " loyalty target, "
    if policy.strike_risk != 0:
        text = text + percent_text(policy.strike_risk) + " strike risk/tick, "
    if policy.opinion_drain != 0:
        text = text + "-" + str(policy.opinion_drain) + " opinion/s, "
    return text[:-2]


assert_equal(describe_policy(make_test_policy(False)),
             "+50% stocking, +25% delivery, +10% income, -5 loyalty target, "
             + "+3% strike risk/tick")
assert_equal(describe_policy(make_new_state().policies[4]),
             "+30% income, -10 loyalty target, -0.15 opinion/s")


def describe_effect(item: BuyItem) -> str:
    """Describe what one unit of an item does.

    Args:
        item: The item to describe.

    Returns:
        A short description for the buy list.
    """
    amount_text = "+" + str(item.effect_amount)
    if item.effect_kind == EFFECT_STOCKING:
        return amount_text + " goods stocked/tick"
    if item.effect_kind == EFFECT_DELIVERY:
        return amount_text + " delivery capacity"
    if item.effect_kind == EFFECT_MARKET:
        return amount_text + " customers"
    if item.effect_kind == EFFECT_CAPACITY:
        return amount_text + " warehouse capacity"
    if item.effect_kind == EFFECT_DELIVERY_BOOST:
        return amount_text + "% delivery capacity"
    return "Unlocks a new corporate policy"


assert_equal(describe_effect(make_test_item(EFFECT_DELIVERY, 1, 0)),
             "+1 delivery capacity")
assert_equal(describe_effect(make_one_time_item(0)),
             "Unlocks a new corporate policy")
assert_equal(describe_effect(make_test_item(EFFECT_DELIVERY_BOOST, 5, 0)),
             "+5% delivery capacity")


def describe_research_effect(project: Research) -> str:
    """Describe the number bonuses a research project gives.

    Args:
        project: The research to describe.

    Returns:
        Its nonzero bonuses separated by commas ("" if it has none).
    """
    text = ""
    if project.stocking_bonus != 0:
        text = text + percent_text(project.stocking_bonus) + " stocking, "
    if project.delivery_bonus != 0:
        text = text + percent_text(project.delivery_bonus) + " delivery, "
    if project.market_bonus != 0:
        text = text + "+" + str(project.market_bonus) + " customers, "
    if project.goods_name != "":
        text = (text + percent_text(project.goods_bonus) + " "
                + project.goods_name + " income, ")
    if project.sanction_recovery != 0:
        text = (text + percent_text(project.sanction_recovery)
                + " profit under sanctions, ")
    if project.name == PARALLEL_IMPORTS:
        text = text + "sanctioned goods can be sold, "
    if project.name in THREAT_GROWTH_REDUCTIONS:
        text = (text + percent_text(-THREAT_GROWTH_REDUCTIONS[project.name])
                + " threat growth, ")
    if project.name in DEFENSE_RESEARCH_BONUSES:
        text = (text + percent_text(DEFENSE_RESEARCH_BONUSES[project.name])
                + " air defense damage, ")
    if project.category == CATEGORY_SPEED:
        text = text + "faster ticks, "
    if project.name == PRIVATE_SECURITY:
        text = text + "needed for the final wave, "
    return text[:-2]


assert_equal(describe_research_effect(make_test_research("A", "", False)),
             "+10% stocking, +20% delivery, +10 customers, "
             + "+50% Test income")
assert_equal(describe_research_effect(make_new_state().research[4]), "")
assert_equal(describe_research_effect(make_new_state().research[14]),
             "+6% profit under sanctions, sanctioned goods can be sold")
# The Radar Early Warning Net is the fourth row from the end.
assert_equal(describe_research_effect(
    make_new_state().research[len(RESEARCH_ROWS) - 4]),
             "+10% air defense damage")


def research_unlock_text(project: Research, state: State) -> str:
    """List the buy items, goods, and policies a research unlocks.

    Args:
        project: The research to look up.
        state: The current game state.

    Returns:
        "Unlocks: " and their names, or "" if it unlocks nothing.
    """
    names = ""
    for item in state.buy_items:
        if item.required_research == project.name:
            names = names + item.name + ", "
    for goods in state.goods_types:
        if goods.required_research == project.name:
            names = names + goods.name + " (goods), "
    for policy in state.policies:
        if policy.required_research == project.name:
            names = names + policy.name + " (policy), "
    for row in FEATURE_ROWS:
        if row[2] != NO_REQUIREMENT and row[2] == project.name:
            names = names + row[1] + ", "
    if names == "":
        return ""
    return "Unlocks: " + names[:-2]


assert_equal(research_unlock_text(make_new_state().research[26],
                                  make_new_state()),
             "Unlocks: Procurement Agent, Fordov Delivery Van, Warehouse "
             + "Expansion, Short Form Marketing Campaign")
assert_equal(research_unlock_text(make_new_state().research[0],
                                  make_new_state()), "")
assert_equal(research_unlock_text(make_new_state().research[19],
                                  make_new_state()),
             "Unlocks: the Business page")


def research_effect_text(project: Research, state: State) -> str:
    """Describe a research's bonuses, or what it unlocks.

    Args:
        project: The research to describe.
        state: The current game state.

    Returns:
        Its effect text, like "+10% stocking".
    """
    effect = describe_research_effect(project)
    if effect == "":
        return research_unlock_text(project, state)
    return effect


assert_equal(research_effect_text(make_new_state().research[0],
                                  make_new_state()), "+10% stocking")


def research_summary(project: Research, state: State) -> str:
    """Build the one-line effect summary shown under a research's name.

    Args:
        project: The research to summarize.
        state: The current game state.

    Returns:
        Its category followed by its bonuses or what it unlocks.
    """
    # ADVANCED: .capitalize() returns a copy of the string with its first
    # letter in upper case ("stat" -> "Stat").
    return (project.category.capitalize() + " · "
            + research_effect_text(project, state))


assert_equal(research_summary(make_new_state().research[0], make_new_state()),
             "Stat · +10% stocking")
assert_equal(research_summary(make_new_state().research[4], make_new_state()),
             "Unlock · Unlocks: Imported Luxuries (goods)")
assert_equal(research_summary(make_new_state().research[15],
                              make_new_state()),
             "Workaround · +6% profit under sanctions")


def has_research_alert(state: State) -> bool:
    """Check whether the Research nav button should glow.

    Args:
        state: The current game state.

    Returns:
        True if the Research Lab is revealed and some research is
        available (money is ignored, so it never flickers).
    """
    return (is_unlocked(state, FEATURE_RESEARCH)
            and count_available_research(state.research, state.total_earned,
                                         state.game_phase) > 0)


assert_equal(has_research_alert(make_research_state()), False)
assert_equal(has_research_alert(make_lab_state()), True)


def controls_signature(state: State) -> str:
    """Summarize what decides whether a tick must redraw #live_area.

    The tick compares this text with the previous tick's. If they match,
    it replaces only #live_numbers, which holds no buttons, so it can't
    interrupt a click. Money never counts: buttons stay on screen whether
    or not the player can afford them. Neither do new buy items, which
    only appear through research (a click). The Company page's buttons
    sit outside #live_area, so even a redraw leaves them alone.

    Args:
        state: The current game state.

    Returns:
        Text recording the news, the game phase, the War badge, the Inbox
        badge, the revealed features, and the Research alert, plus the
        available research count when the Research page is open.
    """
    signature = (str(state.news_feed) + state.game_phase + war_badge(state)
                 + inbox_badge(state.inbox) + str(state.unlocked_features)
                 + str(has_research_alert(state)))
    # The Research page lists available projects inside #live_area.
    if state.current_page == PAGE_RESEARCH:
        signature = signature + str(count_available_research(
            state.research, state.total_earned, state.game_phase))
    # After the war, the report page shows the Wave 31 checklist.
    if (state.current_page == PAGE_WAR_REPORT
            and state.game_phase == PHASE_WAR_OVER):
        signature = signature + str(final_wave_checklist(state))
    return signature


# Money and lifetime earnings never change the signature.
assert_equal(controls_signature(make_new_state()),
             controls_signature(make_rich_state()))
assert_equal(controls_signature(make_new_state()),
             controls_signature(make_veteran_state()))
# The war's headlines and new phase do.
assert_equal(controls_signature(make_new_state())
             == controls_signature(make_war_state()), False)
# On the Research page, newly available research does too.
assert_equal(controls_signature(make_new_state())
             == controls_signature(make_research_state()), False)
# So does a newly revealed feature (it adds a nav button).
assert_equal(controls_signature(make_new_state())
             == controls_signature(make_revealed_state([FEATURE_CASINO])),
             False)


def build_chip(label: str, value: str, chip_classes: str) -> Div:
    """Build one small labelled number for the top bar.

    Args:
        label: The small caption above the number.
        value: The number, already formatted as text.
        chip_classes: The CSS classes, such as "chip" or "chip money".

    Returns:
        A Div holding the label and the value.
    """
    return Div(Span(label, classes="chip-label"),
               Span(value, classes="chip-value"), classes=chip_classes)


def per_tick_text(actual: int, most: int) -> str:
    """Show what happened last tick next to the most that was possible.

    Args:
        actual: The amount last tick.
        most: The most possible in one tick.

    Returns:
        Text such as "5 / 10".
    """
    return str(actual) + " / " + str(most)


assert_equal(per_tick_text(5, 10), "5 / 10")


def build_stat_chips(state: State) -> list[Div]:
    """Build the company statistics shown in the top bar.

    Args:
        state: The current game state.

    Returns:
        One chip per statistic.
    """
    capacity = warehouse_capacity(state)
    capacity_percent = state.goods_in_stock * 100 // capacity
    income_text = (format_money(state.income_last_tick) + " / "
                   + format_money(max_income_per_tick(state)))
    warehouse_text = (str(state.goods_in_stock) + " / " + str(capacity)
                      + " (" + str(capacity_percent) + "%)")
    return [
        build_chip("Stocked / tick",
                   per_tick_text(state.goods_stocked_last_tick,
                                 effective_stocking_rate(state)), "chip"),
        build_chip("Sold / tick",
                   per_tick_text(state.goods_sold_last_tick,
                                 effective_delivery_capacity(state)), "chip"),
        build_chip("Income / tick", income_text, "chip"),
        build_chip("Warehouse", warehouse_text, "chip"),
        build_chip("Customer satisfaction",
                   str(round(state.loyalty, 1)) + "%", "chip"),
        build_chip("Demand", str(calculate_demand(
            state.loyalty, current_market_size(state))) + " of "
            + str(current_market_size(state)) + " customers", "chip"),
        build_chip("Income bonus",
                   percent_text(calculate_total_bonus(state)), "chip"),
    ]


def strike_status_text(strike_ticks_left: int) -> str:
    """Describe whether a strike is happening.

    Args:
        strike_ticks_left: Ticks until the current strike ends.

    Returns:
        A line for the bonus summary.
    """
    if strike_ticks_left > 0:
        return ("⚠️ STRIKE: stocking and delivery x"
                + str(STRIKE_PENALTY_MULTIPLIER) + " for "
                + str(strike_ticks_left) + " more ticks")
    return "No strike in progress"


assert_equal(strike_status_text(0), "No strike in progress")
assert_equal(strike_status_text(2),
             "⚠️ STRIKE: stocking and delivery x0.5 for 2 more ticks")


def build_strike_chips(state: State) -> list[Div]:
    """Build the warning chip shown while staff are on strike.

    Args:
        state: The current game state.

    Returns:
        One "Labor unrest" chip during a strike, otherwise none.
    """
    if state.strike_ticks_left > 0:
        return [build_chip("Labor unrest",
                           strike_status_text(state.strike_ticks_left),
                           "chip warn")]
    return []


assert_equal(build_strike_chips(make_new_state()), [])
assert_equal(len(build_strike_chips(make_striking_state(2))), 1)


def join_effects(effects: list[str]) -> str:
    """Join effect texts with commas.

    Args:
        effects: The effect texts, such as "+10% stocking".

    Returns:
        One line like "+10% stocking, +5% delivery" ("" for none).
    """
    text = ""
    for effect in effects:
        if text != "":
            text = text + ", "
        text = text + effect
    return text


assert_equal(join_effects(["+10% stocking", "+5% delivery"]),
             "+10% stocking, +5% delivery")
assert_equal(join_effects([]), "")


def research_summary_effects(research: list[Research]) -> list[str]:
    """List the combined stat bonuses of every completed research.

    Goods bonuses appear in the Goods line and sanction workarounds in
    the Sanctions line, so they are left out here.

    Args:
        research: Every research project.

    Returns:
        The nonzero stocking, delivery, and customer totals.
    """
    effects = []
    stocking = total_research_stocking_bonus(research)
    if stocking != 0:
        effects.append(percent_text(stocking) + " stocking")
    delivery = total_research_delivery_bonus(research)
    if delivery != 0:
        effects.append(percent_text(delivery) + " delivery")
    market = total_research_market_bonus(research)
    if market != 0:
        effects.append("+" + str(market) + " customers")
    return effects


assert_equal(research_summary_effects(make_new_state().research), [])
assert_equal(research_summary_effects(
    make_finished_research_state(0).research), ["+10% stocking"])


def policy_summary_effects(policies: list[Policy]) -> list[str]:
    """List the combined effects of every active policy.

    Args:
        policies: The player's corporate policies.

    Returns:
        The nonzero stocking, delivery, income, satisfaction, strike risk,
        and opinion drain totals.
    """
    effects = []
    stocking = total_policy_stocking_bonus(policies)
    if stocking != 0:
        effects.append(percent_text(stocking) + " stocking")
    delivery = total_policy_delivery_bonus(policies)
    if delivery != 0:
        effects.append(percent_text(delivery) + " delivery")
    income = total_policy_income_bonus(policies)
    if income != 0:
        effects.append(percent_text(income) + " income")
    satisfaction = total_policy_loyalty_change(policies)
    if satisfaction != 0:
        effects.append(str(round(satisfaction)) + " satisfaction")
    strike_risk = total_strike_risk(policies)
    if strike_risk != 0:
        effects.append(percent_text(strike_risk) + " strike risk/tick")
    drain = total_policy_opinion_drain(policies)
    if drain != 0:
        effects.append("-" + str(drain) + " opinion/s")
    return effects


assert_equal(policy_summary_effects([]), [])
assert_equal(policy_summary_effects(make_new_state().policies[1:2]), [])
assert_equal(policy_summary_effects([make_test_policy(True)]),
             ["+50% stocking", "+25% delivery", "+10% income",
              "-5 satisfaction", "+3% strike risk/tick"])


def company_summary_effects(companies: list[Company]) -> list[str]:
    """List the combined effects of every owned company.

    Args:
        companies: Every company.

    Returns:
        How many suppliers are owned (their bonuses are in the Goods
        line), and the nonzero customer, satisfaction, and bank totals.
    """
    effects = []
    suppliers = 0
    for company in companies:
        if company.is_owned and company.sector == SECTOR_SUPPLIER:
            suppliers = suppliers + 1
    if suppliers > 0:
        effects.append(str(suppliers) + " goods suppliers")
    customers = total_company_effect(companies, SECTOR_LOGISTICS)
    if customers != 0:
        effects.append("+" + str(int(customers)) + " customers")
    satisfaction = total_company_effect(companies, SECTOR_MEDIA)
    if satisfaction != 0:
        effects.append("+" + str(int(satisfaction)) + " satisfaction")
    shield = bank_protection(companies)
    if shield != 0:
        effects.append(percent_text(-shield) + " confiscations")
    return effects


assert_equal(company_summary_effects(make_new_state().companies), [])
assert_equal(company_summary_effects(make_owner_state(7).companies),
             ["+50 customers"])
assert_equal(company_summary_effects(make_owner_state(0).companies),
             ["1 goods suppliers"])


def count_owned_companies(companies: list[Company]) -> int:
    """Count the companies the player has acquired.

    Args:
        companies: Every company.

    Returns:
        How many are owned.
    """
    count = 0
    for company in companies:
        if company.is_owned:
            count = count + 1
    return count


assert_equal(count_owned_companies(make_new_state().companies), 0)
assert_equal(count_owned_companies(make_owner_state(7).companies), 1)


def count_placed_artifacts(owned_artifacts: list[Artifact]) -> int:
    """Count the artifacts placed in the grid.

    Args:
        owned_artifacts: Every artifact found so far.

    Returns:
        How many sit in a grid slot.
    """
    count = 0
    for artifact in owned_artifacts:
        if artifact.slot != NOT_PLACED:
            count = count + 1
    return count


assert_equal(count_placed_artifacts([]), 0)
assert_equal(count_placed_artifacts(make_artifact_state().owned_artifacts),
             1)


def count_selling_goods(goods_types: list[GoodsType]) -> int:
    """Count the goods types being sold.

    Args:
        goods_types: Every goods type.

    Returns:
        How many are being sold.
    """
    count = 0
    for goods in goods_types:
        if goods.is_selling:
            count = count + 1
    return count


assert_equal(count_selling_goods(make_new_state().goods_types), 0)
assert_equal(count_selling_goods(make_war_state().goods_types), 2)


def event_summary_effects(state: State) -> list[str]:
    """List what the running supply event does.

    Args:
        state: The current game state.

    Returns:
        Its stocking cut and cost increase (none if no event is running).
    """
    effects = []
    stocking = event_stocking_multiplier(state)
    if stocking != 1.0:
        effects.append(percent_text(stocking - 1) + " stocking")
    cost = event_effect(state, 9)
    if cost != 1.0:
        effects.append("goods cost x" + str(round(cost)))
    return effects


assert_equal(event_summary_effects(make_new_state()), [])
assert_equal(event_summary_effects(make_event_state(0, 30000)),
             ["-100% stocking"])
assert_equal(event_summary_effects(make_fuel_shortage_state()),
             ["goods cost x3"])


def add_summary_line(lines: list[list[str]], label: str,
                     effects: list[str]) -> None:
    """Add one line to the bonus summary, unless it has no effects.

    Args:
        lines: The summary lines so far; each is [label, effects text].
        label: What the line is about, such as "Research".
        effects: The effect texts of that group.
    """
    if len(effects) > 0:
        lines.append([label, join_effects(effects)])


def bonus_summary_lines(state: State) -> list[list[str]]:
    """Group every active bonus and penalty by where it comes from.

    Args:
        state: The current game state.

    Returns:
        One [label, effects] pair per group that has an effect: goods,
        research, artifacts, acquisitions, policies, the running event,
        and in wartime the sanctions, waves repelled, and Government
        supply, plus bailout upkeep.
    """
    lines = []
    if count_selling_goods(state.goods_types) > 0:
        add_summary_line(lines, "🧺 Goods ("
                         + str(count_selling_goods(state.goods_types))
                         + " sold)",
                         [percent_text(total_goods_income_bonus(state))
                          + " income"])
    add_summary_line(lines, "🔬 Research",
                     research_summary_effects(state.research))
    placed = count_placed_artifacts(state.owned_artifacts)
    if placed > 0:
        add_summary_line(lines, "🏺 Artifacts (" + str(placed) + " placed)",
                         artifact_summary_effects(state.owned_artifacts))
    add_summary_line(lines, "🏢 Acquisitions ("
                     + str(count_owned_companies(state.companies))
                     + " owned)", company_summary_effects(state.companies))
    add_summary_line(lines, "📋 Policies",
                     policy_summary_effects(state.policies))
    if state.event.key != "":
        row = find_event_row(state.event.key)
        add_summary_line(lines, row[1] + " " + row[2],
                         event_summary_effects(state))
    if state.game_phase == PHASE_WAR:
        multiplier = profit_multiplier(state)
        add_summary_line(lines, "🚫 Sanctions",
                         [percent_text(multiplier - 1) + " profit"])
        if state.waves_defended > 0:
            add_summary_line(lines, "🎖️ Waves repelled",
                             [percent_text(wave_bonus(state.waves_defended))
                              + " war goods income"])
        if state.supplies_government:
            add_summary_line(lines, "🏛️ Supplying the Government",
                             [str(GOVERNMENT_SUPPLY_UNITS_PER_TICK)
                              + " units/tick"])
    upkeep = total_company_upkeep(state.companies)
    if upkeep > 0:
        add_summary_line(lines, "💸 Bailout upkeep",
                         ["-" + format_money(upkeep) + "/s"])
    return lines


assert_equal(bonus_summary_lines(make_new_state()), [])
assert_equal(bonus_summary_lines(make_finished_research_state(0)),
             [["🔬 Research", "+10% stocking"]])
assert_equal(bonus_summary_lines(make_artifact_state()),
             [["🏺 Artifacts (1 placed)", "+10% income"]])
assert_equal(bonus_summary_lines(make_state_with_income_bonuses()),
             [["🧺 Goods (1 sold)", "+15% income"],
              ["🏢 Acquisitions (1 owned)", "1 goods suppliers"],
              ["📋 Policies", "+15% income, -8 satisfaction"]])
assert_equal(bonus_summary_lines(make_owner_state(7)),
             [["🏢 Acquisitions (1 owned)", "+50 customers"]])
assert_equal(bonus_summary_lines(make_war_state())[-1],
             ["🚫 Sanctions", "-70% profit"])
assert_equal(bonus_summary_lines(make_workaround_state())[-1],
             ["🚫 Sanctions", "-40% profit"])
assert_equal(bonus_summary_lines(expected_after_buying_bronik())[-1],
             ["💸 Bailout upkeep", "-Ŧ8.00/s"])
assert_equal(bonus_summary_lines(make_supplier_state(10))[-1],
             ["🏛️ Supplying the Government",
              str(GOVERNMENT_SUPPLY_UNITS_PER_TICK) + " units/tick"])
assert_equal(bonus_summary_lines(make_event_state(0, 30000)),
             [["⚓ Port strike", "-100% stocking"]])


def build_bonus_summary(state: State) -> Div:
    """Build the bonus summary: one tag per source, with bold effects.

    Args:
        state: The current game state.

    Returns:
        A Div holding one tag per line of bonus_summary_lines (empty if
        nothing is active).
    """
    tags = []
    for line in bonus_summary_lines(state):
        tags.append(Span(Span(line[0] + ": "), Span(line[1], classes="fx"),
                         classes="tag"))
    return Div(tags, classes="tags")


assert_equal(build_bonus_summary(make_new_state()), Div([], classes="tags"))


def threat_text(state: State) -> str:
    """Describe the threat meter and how fast it is filling.

    Args:
        state: The current game state.

    Returns:
        Text like "40% (+2.5/s)".
    """
    war_units = war_units_sold(state.goods_sold_last_tick, state.goods_types)
    rate = threat_per_second(war_units, effective_threat_reduction(state))
    return (str(int(state.threat * 100 // MAX_THREAT)) + "% (+"
            + str(round(rate, 1)) + "/s)")


assert_equal(threat_text(make_nearly_threatened_state()),
             "99% (+" + str(round(threat_per_second(5, 0.0), 1)) + "/s)")


def build_research_chips(state: State) -> list[Div]:
    """Build the chip counting research the player can start now.

    Args:
        state: The current game state.

    Returns:
        One "🔬 Research" chip, or none when nothing is available.
    """
    if not is_unlocked(state, FEATURE_RESEARCH):
        return []
    available = count_available_research(state.research, state.total_earned,
                                         state.game_phase)
    if available == 0:
        return []
    return [build_chip("🔬 Research", str(available) + " available",
                       "chip")]


assert_equal(build_research_chips(make_new_state()), [])
# Hidden until the Research Lab is revealed.
assert_equal(build_research_chips(make_research_state()), [])
assert_equal(build_research_chips(make_lab_state()),
             [build_chip("🔬 Research", "6 available", "chip")])


def seconds_left_text(ms: int) -> str:
    """Turn milliseconds into whole seconds for a countdown, rounding up.

    Args:
        ms: The milliseconds left.

    Returns:
        Text like "42 s".
    """
    return str((ms + 999) // 1000) + " s"


assert_equal(seconds_left_text(42000), "42 s")
assert_equal(seconds_left_text(41001), "42 s")
assert_equal(seconds_left_text(0), "0 s")


def build_event_chips(state: State) -> list[Div]:
    """Build the countdown chip for the upcoming or running event.

    Args:
        state: The current game state.

    Returns:
        One warning chip counting down to the event (or to its end), or
        none when no event is announced.
    """
    if state.event.key == "":
        return []
    row = find_event_row(state.event.key)
    if state.event.warning_ms_left > 0:
        return [build_chip(row[1] + " " + row[2] + " in",
                           seconds_left_text(state.event.warning_ms_left),
                           "chip warn")]
    return [build_chip(row[1] + " " + row[2],
                       seconds_left_text(state.event.active_ms_left)
                       + " left", "chip warn")]


assert_equal(build_event_chips(make_new_state()), [])
assert_equal(build_event_chips(make_event_state(5000, 60000)),
             [build_chip("⚓ Port strike in", "5 s", "chip warn")])
assert_equal(build_event_chips(make_event_state(0, 30000)),
             [build_chip("⚓ Port strike", "30 s left", "chip warn")])


def build_war_warning_chips(state: State) -> list[Div]:
    """Build the countdown chip to the start of the announced war.

    Args:
        state: The current game state.

    Returns:
        One "⚔️ War in" warning chip while the war is announced, else none.
    """
    if state.war_warning_ms_left > 0:
        return [build_chip("⚔️ War in",
                           seconds_left_text(state.war_warning_ms_left),
                           "chip warn")]
    return []


assert_equal(build_war_warning_chips(make_new_state()), [])
assert_equal(build_war_warning_chips(make_war_imminent_state()),
             [build_chip("⚔️ War in", "1 s", "chip warn")])


def build_speed_chips(state: State) -> list[Div]:
    """Build the chip showing how long one tick takes.

    Args:
        state: The current game state.

    Returns:
        One "⏱️ Tick" chip once tick speed is revealed, otherwise none.
    """
    if not is_unlocked(state, FEATURE_SPEED):
        return []
    return [build_chip("⏱️ Tick", str(tick_interval(state) / 1000) + " s",
                       "chip")]


assert_equal(build_speed_chips(make_new_state()), [])
assert_equal(build_speed_chips(make_revealed_state([FEATURE_SPEED])),
             [build_chip("⏱️ Tick", "2.0 s", "chip")])


def is_government_shown(state: State) -> bool:
    """Check whether the Government's opinion is shown to the player yet.

    Args:
        state: The current game state.

    Returns:
        True once Government relations are revealed or the war starts.
    """
    return (is_unlocked(state, FEATURE_GOVERNMENT)
            or is_wartime(state.game_phase))


assert_equal(is_government_shown(make_new_state()), False)
assert_equal(is_government_shown(make_war_state()), True)


def build_opinion_chip(state: State) -> Div:
    """Build the chip showing the Government's opinion of the company.

    Args:
        state: The current game state.

    Returns:
        A "🏛️ Gov. opinion" chip, in the warning color when the opinion is
        below LOW_OPINION_WARNING.
    """
    value = str(round(state.government_opinion)) + "/100"
    if state.government_opinion < LOW_OPINION_WARNING:
        return build_chip("🏛️ Gov. opinion", value, "chip warn")
    return build_chip("🏛️ Gov. opinion", value, "chip")


assert_equal(build_opinion_chip(make_new_state()),
             build_chip("🏛️ Gov. opinion", "60/100", "chip"))
assert_equal(build_opinion_chip(make_distrusted_state()),
             build_chip("🏛️ Gov. opinion", "1/100", "chip warn"))


def build_opinion_chips(state: State) -> list[Div]:
    """Build the opinion chip once the Government is part of the game.

    Args:
        state: The current game state.

    Returns:
        The opinion chip, or none before Government relations are shown.
    """
    if is_government_shown(state):
        return [build_opinion_chip(state)]
    return []


assert_equal(build_opinion_chips(make_new_state()), [])
assert_equal(build_opinion_chips(make_war_state()),
             [build_opinion_chip(make_war_state())])


def build_war_chips(state: State) -> list[Div]:
    """Build the war chips shown on every page once the war starts.

    Args:
        state: The current game state.

    Returns:
        The threat and war contribution chips (none during peace).
    """
    if not is_wartime(state.game_phase):
        return []
    chips = []
    if state.game_phase == PHASE_WAR:
        if state.threat >= MAX_THREAT:
            chips.append(build_chip("⚠️ Threat", threat_text(state),
                                    "chip warn"))
        else:
            chips.append(build_chip("⚠️ Threat", threat_text(state), "chip"))
    chips.append(build_chip("🎖️ War contribution",
                            str(int(state.war_contribution)), "chip"))
    return chips


assert_equal(build_war_chips(make_new_state()), [])
assert_equal(len(build_war_chips(make_war_state())), 2)


def wave_status_text(state: State) -> str:
    """Describe what the war is doing right now.

    Args:
        state: The current game state.

    Returns:
        The wave and its time left, or the countdown to the next wave.
    """
    seconds_left = str((state.wave_ms_left + 999) // 1000) + "s left"
    if is_wave_active(state) and state.wave_number == FINAL_WAVE:
        return "Nationalization · " + seconds_left
    if is_wave_active(state):
        return ("Wave " + str(state.wave_number) + "/" + str(WAVE_COUNT)
                + " · " + seconds_left)
    if state.wave_number >= WAVE_COUNT:
        return "Last wave fought"
    if EMAIL_FIRST_WAVE not in state.sent_email_keys:
        return "Briefing at " + str(int(BRIEFING_THREAT)) + "% threat"
    if is_email_unread(state.inbox, EMAIL_FIRST_WAVE):
        return "Read your Inbox"
    if wave_blocker(state) != "":
        return "Raise war contribution"
    return "Wave " + str(state.wave_number + 1) + " ready to start"


assert_equal(wave_status_text(make_unbriefed_war_state()), "Read your Inbox")
assert_equal(wave_status_text(make_final_wave_state(True)),
             "Nationalization · 1s left")
assert_equal(wave_status_text(make_boss_ready_state(0)),
             "Raise war contribution")
assert_equal(wave_status_text(make_boss_ready_state(CONTRIBUTION_GATES[0])),
             "Wave 10 ready to start")
assert_equal(wave_status_text(make_wave_state()),
             "Wave 1/" + str(WAVE_COUNT) + " · 1s left")


def build_wave_chips(state: State) -> list[Div]:
    """Build the War page chips: wave status, waves defended, raid damage.

    Args:
        state: The current game state.

    Returns:
        The War page's extra chips.
    """
    chips = []
    if is_wave_active(state):
        chips.append(build_chip("Status", wave_status_text(state),
                                "chip warn"))
    else:
        chips.append(build_chip("Status", wave_status_text(state), "chip"))
    chips.append(build_chip("Waves defended", str(state.waves_defended) + " / "
                            + str(state.wave_number), "chip"))
    if state.raid_ms_left > 0:
        penalty = round((1 - RAID_PENALTY_MULTIPLIER) * 100)
        chips.append(build_chip("Air raid damage",
                                "-" + str(penalty) + "% output for "
                                + str((state.raid_ms_left + 999) // 1000)
                                + "s", "chip warn"))
    return chips


assert_equal(len(build_wave_chips(make_war_state())), 2)


def build_attacker_row(attacker: Attacker) -> Div:
    """Build one line of the attacker list.

    Args:
        attacker: The attacker to show.

    Returns:
        A row with its name, altitude, and HP (crossed out if shot down).
    """
    name_text = attacker.emoji + " " + attacker.name
    if attacker.hp <= 0:
        return Div(Span(name_text), Span("💥 shot down"),
                   classes="list-row destroyed")
    return Div(Span(name_text),
               Span(attacker.altitude + " · " + str(round(attacker.hp)) + "/"
                    + str(round(attacker.max_hp)) + " HP"),
               classes="list-row")


def count_attacker_kinds(attackers: list[Attacker]) -> dict:
    """Count how many attackers of each kind a wave holds.

    Args:
        attackers: The wave's attackers.

    Returns:
        A dictionary from "emoji name" to how many there are, in the
        order each kind first appears.
    """
    counts = {}
    for attacker in attackers:
        label = attacker.emoji + " " + attacker.name
        if label in counts:
            counts[label] = counts[label] + 1
        else:
            counts[label] = 1
    return counts


assert_equal(count_attacker_kinds([make_test_attacker(ALTITUDE_LOW, 1.0),
                                   make_test_attacker(ALTITUDE_HIGH, 2.0)]),
             {"T Test": 2})


def spawn_note(attackers: list[Attacker]) -> str:
    """Describe what the first spawner in a wave will launch.

    Args:
        attackers: The wave's attackers.

    Returns:
        A warning naming what it launches and when, or "" if the wave has
        no spawners.
    """
    for attacker in attackers:
        if attacker.spawn_name != "":
            return ("⏱️ Kill spawners fast: each launches "
                    + str(attacker.spawn_count) + " × "
                    + attacker.spawn_name + " after "
                    + str(attacker.spawn_ms_left // 1000) + "s.")
    return ""


assert_equal(spawn_note([]), "")
assert_equal(spawn_note(make_spawner_wave(1.0, 8000)),
             "⏱️ Kill spawners fast: each launches 4 × " + MIRV_NAME
             + " after 8s.")


def build_preview_card(state: State) -> Div:
    """Build the preview of the stored next wave, shown between waves.

    It shows what the threat would add if the wave started now, and for
    a boss wave the war contribution gate and progress.

    Args:
        state: The current game state.

    Returns:
        A card listing each kind of attacker and how many are coming.
    """
    number = state.wave_number + 1
    title = ("Next: wave " + str(number) + "/" + str(WAVE_COUNT) + " · era "
             + str(era_for_wave(number)))
    if is_boss_wave(number):
        title = "☠️ " + title + " · BOSS"
    rows = []
    counts = count_attacker_kinds(state.next_wave)
    for label in counts:
        rows.append(Div(Span(label), Span("× " + str(counts[label])),
                        classes="list-row"))
    note = spawn_note(state.next_wave)
    if note != "":
        rows.append(Div(note, classes="muted"))
    rows.append(Div(Span("⚠️ From threat"),
                    Span(threat_preview_text(state.threat,
                                             len(state.next_wave))),
                    classes="list-row"))
    needed = contribution_gate(number)
    if needed > 0:
        rows.append(Div(Span("🎖️ War contribution needed"),
                        Span(str(int(min(state.war_contribution, needed)))
                             + " / " + str(needed)), classes="list-row"))
    return Div(build_card_head(title, []), Div(rows, classes="scroll-list"),
               classes="card")


def build_attacker_card(state: State) -> Div:
    """Build the scrollable list of the current wave's attackers.

    Args:
        state: The current game state.

    Returns:
        A card listing every attacker, or a note between waves.
    """
    if not is_wave_active(state) and len(state.next_wave) > 0:
        return build_preview_card(state)
    title = ("Incoming (" + str(count_survivors(state.attackers))
             + " left)")
    rows = []
    for attacker in state.attackers:
        rows.append(build_attacker_row(attacker))
    if len(rows) == 0:
        rows.append(Div("Skies are clear.", classes="muted"))
    return Div(build_card_head(title, []), Div(rows, classes="scroll-list"),
               classes="card")


def dps_text(high: float, medium: float, low: float) -> str:
    """Describe damage per second at each altitude.

    Args:
        high: Damage per second against high altitude.
        medium: Damage per second against medium altitude.
        low: Damage per second against low altitude.

    Returns:
        Text like "H 40 · M 10 · L 0 DPS".
    """
    return ("H " + str(round(high)) + " · M " + str(round(medium)) + " · L "
            + str(round(low)) + " DPS")


assert_equal(dps_text(40.0, 10.0, 0.0), "H 40 · M 10 · L 0 DPS")


def build_defender_card(state: State) -> Div:
    """Build the list of owned air defense and its damage per second.

    Args:
        state: The current game state.

    Returns:
        A card with one row per kind of equipment owned.
    """
    rows = []
    for defense in state.defenses:
        if defense.owned > 0:
            rows.append(Div(
                Span(defense.emoji + " " + defense.name + " ×"
                     + str(defense.owned)),
                Span(dps_text(defense.owned * defense.dps_high,
                              defense.owned * defense.dps_medium,
                              defense.owned * defense.dps_low)),
                classes="list-row"))
    if len(rows) == 0:
        rows.append(Div("No air defense! Buy some below.", classes="muted"))
    return Div(build_card_head("Our Air Defense", []), Div(rows),
               classes="card")


def kill_time_text(hp: float, dps: float) -> str:
    """Describe how long our defenses need to clear an altitude.

    Args:
        hp: The enemy HP left at that altitude.
        dps: Our damage per second at that altitude.

    Returns:
        "clear", "out of reach!", or the seconds needed.
    """
    if hp <= 0:
        return "clear"
    if dps <= 0:
        return "out of reach!"
    return "~" + str(round(hp / dps, 1)) + "s"


assert_equal(kill_time_text(0.0, 0.0), "clear")
assert_equal(kill_time_text(50.0, 0.0), "out of reach!")
assert_equal(kill_time_text(50.0, 20.0), "~2.5s")


def build_altitude_summary(state: State) -> Div:
    """Build the enemy HP vs our damage per second for each altitude.

    Args:
        state: The current game state.

    Returns:
        A card with one row per altitude and the latest wave report.
    """
    rows = [build_card_head("Altitude Summary", [])]
    for altitude in ALTITUDES:
        hp = enemy_hp(state.attackers, altitude)
        dps = boosted_dps(state, altitude)
        rows.append(Div(
            Span(altitude.capitalize()),
            Span("enemy " + str(round(hp)) + " HP · ours " + str(round(dps))
                 + " DPS · " + kill_time_text(hp, dps)),
            classes="list-row"))
    if state.last_wave_report != "":
        rows.append(Div(state.last_wave_report, classes="muted"))
    return Div(rows, classes="card")


def build_war_board(state: State) -> Div:
    """Build the battle board that every tick refreshes on the War page.

    It holds no buttons, so a tick can't swallow a click.

    Args:
        state: The current game state.

    Returns:
        The attacker list, defender list, and altitude summary.
    """
    return Div(Div(build_attacker_card(state), build_defender_card(state),
                   classes="two-col"),
               build_altitude_summary(state), classes="war-board")


def defense_origin_text(defense: DefenseEquipment) -> str:
    """Describe where a defense is made and what that costs.

    Args:
        defense: The equipment.

    Returns:
        "🏠 Domestic", or FOREIGN_MADE_TEXT and the opinion cost, such as
        "🌍 Made in Khamere (-2 opinion)", for foreign equipment.
    """
    if defense.is_foreign:
        return (FOREIGN_MADE_TEXT + " (-"
                + str(round(OPINION_LOSS_PER_FOREIGN_DEFENSE)) + " opinion)")
    return "🏠 Domestic"


assert_equal(defense_origin_text(make_new_state().defenses[0]), "🏠 Domestic")
assert_equal(defense_origin_text(make_new_state().defenses[1]),
             "🌍 Made in Khamere (-2 opinion)")


def build_defense_row(defense: DefenseEquipment, defense_index: int) -> Div:
    """Build one row of the air defense shop.

    Args:
        defense: The equipment to sell.
        defense_index: Its position in state.defenses.

    Returns:
        A buy row with the equipment's damage and a Buy button.
    """
    return Div(
        Span(defense.emoji, classes="emoji"),
        Div(Div(defense.name, classes="item-name"),
            Div(defense_origin_text(defense) + " · Each: "
                + dps_text(defense.dps_high, defense.dps_medium,
                           defense.dps_low), classes="muted")),
        Button("Buy for " + format_money(defense.cost), "buy_defense",
               [Argument("defense_index", defense_index)]),
        classes="buy-row",
    )


def build_defense_shop(state: State) -> Div:
    """Build the card for buying air defense.

    Args:
        state: The current game state.

    Returns:
        A card with one buy row per kind of equipment.
    """
    rows = [build_card_head("Air Defense Shop", [])]
    for defense_index, defense in enumerate(state.defenses):
        rows.append(build_defense_row(defense, defense_index))
    return Div(rows, classes="card")


def war_report_lines(state: State) -> list[str]:
    """Summarize the war for the victory and defeat pages.

    Args:
        state: The current game state.

    Returns:
        One line each for waves defended, waves lost, and war goods sold.
    """
    return [
        "Waves defended: " + str(state.waves_defended) + " of "
        + str(state.wave_number),
        "Waves that broke through: "
        + str(state.wave_number - state.waves_defended),
        "War goods sold: " + str(state.war_goods_sold),
    ]


assert_equal(war_report_lines(make_finished_war_state(True))[1],
             "Waves that broke through: 5")


def build_finale_card(state: State) -> Div:
    """Build the card that starts Wave 31, shown after the war.

    It sits outside the live area, so ticks never redraw its button. The
    checklist (build_finale_checklist) is inside the live area.

    Args:
        state: The current game state.

    Returns:
        The Nationalization card.
    """
    return Div(
        build_card_head("🏛️ Nationalization (Wave 31)", []),
        Div("The Government wants your companies. Meet every requirement "
            + "above, then defend them. At your current Government opinion, "
            + str(final_wave_size(state.government_opinion))
            + " of its forces will come (fewer if it likes you, more if "
            + "it doesn't).", classes="muted"),
        Div(Button("⚔️ Defend the company", "start_final_wave"),
            Button("Back to the Company", "company_page"),
            classes="button-row"),
        classes="card",
    )


def build_finale_checklist(state: State) -> Div:
    """Build the checklist of Wave 31 requirements.

    Args:
        state: The current game state.

    Returns:
        A card with one ✅ or ⬜ row per requirement.
    """
    rows = [build_card_head("Before the Government arrives", [])]
    for requirement in final_wave_checklist(state):
        mark = "⬜"
        if requirement[1]:
            mark = "✅"
        rows.append(Div(Span(requirement[0]), Span(mark),
                        classes="list-row"))
    return Div(rows, classes="card")


def play_time_text(play_ms: int) -> str:
    """Write a play time in hours and minutes.

    Args:
        play_ms: The play time in milliseconds.

    Returns:
        Text like "1 h 5 min" or "42 min".
    """
    minutes = play_ms // 60000
    if minutes >= 60:
        return str(minutes // 60) + " h " + str(minutes % 60) + " min"
    return str(minutes) + " min"


assert_equal(play_time_text(42 * 60000), "42 min")
assert_equal(play_time_text(65 * 60000 + 5000), "1 h 5 min")


def ending_stat_lines(state: State) -> list[str]:
    """Summarize the whole game for the ending screen.

    Args:
        state: The current game state.

    Returns:
        One line each for play time, waves won, peak income, and
        artifacts found.
    """
    return [
        "Play time: " + play_time_text(state.play_ms),
        "Waves won: " + str(state.waves_defended) + " of "
        + str(state.wave_number),
        "Peak income: " + format_money(state.peak_income) + " per tick",
        "Artifacts found: " + str(len(state.owned_artifacts)),
    ]


assert_equal(ending_stat_lines(make_finished_war_state(True))[1],
             "Waves won: 25 of " + str(WAVE_COUNT))


def build_ending_content(state: State) -> list:
    """Build the ending screen after Wave 31.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    if state.ending == ENDING_WON:
        title = "🏛️ Untitled Warehouse Inc. is now the Government"
        message = ("The State's forces turned back at the loading dock. "
                   + "The Directorate has been acquired. Its letterhead "
                   + "now carries your logo, slightly off-center.")
    else:
        title = ("📋 You are now a valued employee of the State Warehouse "
                 + "Directorate")
        message = ("Your companies belong to the people, who have asked "
                   + "you to keep running them, for a salary. Please "
                   + "clock in.")
    return [
        Div(build_live_content(state), id="live_area"),
        Div(Div(build_card_head(title, []), Div(message),
                BulletedList(ending_stat_lines(state)),
                Div(Button("Back to the Company", "company_page"),
                    classes="button-row"),
                classes="card"),
            classes="page"),
    ]


def build_war_report_content(state: State, is_victory: bool) -> list:
    """Build the victory or defeat page.

    Args:
        state: The current game state.
        is_victory: Whether to show the victory page.

    Returns:
        A list of the page's components.
    """
    if is_victory:
        title = "🏆 Victory"
        message = ("The final assault was shot down over the loading "
                   + "dock. The " + ENEMY_COUNTRY + " ran out of missiles "
                   + "before the warehouse ran out of war goods.")
    else:
        title = "🏳️ Defeat"
        message = ("The final assault broke through. Somewhere, a "
                   + "spreadsheet says it was not our fault.")
    return [
        Div(build_live_content(state), id="live_area"),
        Div(Div(build_card_head(title, []), Div(message),
                BulletedList(war_report_lines(state)), classes="card"),
            build_finale_card(state),
            classes="page two-col"),
    ]


def build_wave_controls() -> Div:
    """Build the card with the button that starts the next wave.

    It sits outside the live area, so a tick never redraws the button.
    The button is always shown; start_next_wave refuses when a wave can't
    start (the reason shows in the preview and the Status chip).

    Returns:
        The Command Post card.
    """
    return Div(build_card_head("🎖️ Command Post", []),
               Div("Starting a wave empties the threat meter. The longer "
                   + "you wait, the more attackers join the next wave.",
                   classes="muted"),
               Div(Button("🚨 Start the next wave", "start_next_wave"),
                   classes="button-row"),
               classes="card")


def era_map_text(wave_number: int) -> str:
    """Write the era map card's line about how the war is going.

    Args:
        wave_number: The current wave (0 before the first).

    Returns:
        One line for the wave's era (the final wave counts as era 4).
    """
    era = era_for_wave(wave_number)
    if wave_number == 0:
        era = 1
    if wave_number >= FINAL_WAVE:
        era = 4
    if era == 1:
        return ("The " + HOME_COUNTRY + " now claim the " + ENEMY_COUNTRY
                + "'s border towns 'for their own protection'.")
    elif era == 2:
        return ("The " + HOME_COUNTRY + " now claim half of Tokorovka's "
                + "coast. The " + FRIENDLY_COUNTRY + " 'expresses concern' "
                + "and sells parts to both sides.")
    elif era == 3:
        return ("The " + HOME_COUNTRY + " now claim a fresh victory every "
                + "morning on state television.")
    return ("The " + HOME_COUNTRY + " now claim your warehouses.")


assert_equal(era_map_text(0)[:27], "The Libra Federated States ")
assert_equal(era_map_text(25), "The Libra Federated States now claim a "
             + "fresh victory every morning on state television.")
assert_equal(era_map_text(FINAL_WAVE),
             "The Libra Federated States now claim your warehouses.")


def build_era_map_card(state: State) -> Div:
    """Build the War page's small map card with the current era's line.

    Args:
        state: The current game state.

    Returns:
        A card holding the map and one line of text.
    """
    return Div(build_card_head("🗺️ The Front", []), build_world_map(),
               Div(era_map_text(state.wave_number), classes="muted"),
               classes="card map-card")


def build_war_content(state: State) -> list:
    """Build the War page's content.

    The shop sits outside the live area, so ticks never redraw its
    buttons. (The briefing is an email in the Inbox.)

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    live_area = Div(build_live_content(state), id="live_area")
    if not is_wartime(state.game_phase):
        return [live_area, Div(Div(build_card_head("War", []),
                                   Div("All quiet... for now.",
                                       classes="muted"), classes="card"),
                               classes="page")]
    if state.game_phase == PHASE_FINALE:
        return [live_area, Div(build_defense_shop(state),
                               build_era_map_card(state), classes="page")]
    return [live_area, Div(build_wave_controls(), build_defense_shop(state),
                           build_era_map_card(state), classes="page")]


def build_live_numbers(state: State) -> list:
    """Build the numbers that change every tick; they contain no buttons.

    Args:
        state: The current game state.

    Returns:
        A list of the components inside the #live_numbers element.
    """
    chips = ([build_chip("Money", format_money(state.money), "chip money")]
             + build_war_warning_chips(state) + build_event_chips(state)
             + build_research_chips(state)
             + build_speed_chips(state) + build_opinion_chips(state)
             + build_war_chips(state))
    if state.current_page == PAGE_WAR:
        return [Div(chips + build_wave_chips(state), classes="chips"),
                build_war_board(state)]
    if state.current_page == PAGE_ARTIFACTS:
        return [Div(chips, classes="chips"), build_afford_marker(state)]
    if state.current_page != PAGE_COMPANY:
        return [Div(chips, classes="chips")]
    chips = chips + build_stat_chips(state) + build_strike_chips(state)
    return [Div(chips, classes="chips"), build_bonus_summary(state),
            build_afford_marker(state)]


def affordable_keys(state: State) -> list[str]:
    """List the buy items and expedition batches the player can afford.

    Each key matches a button's need- class: "item-" plus the item's
    index in state.buy_items, or "exped-" plus the batch size button.

    Args:
        state: The current game state.

    Returns:
        One key per button whose purchase would go through right now.
    """
    keys = []
    for item_index, item in enumerate(state.buy_items):
        quantity = purchase_quantity(item, state.buy_amount)
        if can_afford(item, quantity, state.money, state.goods_in_stock):
            keys.append("item-" + str(item_index))
    for count in EXPEDITION_AMOUNTS:
        size = expedition_batch_size(state.owned_artifacts, count)
        if size > 0 and can_afford_expedition(state, size):
            keys.append("exped-" + str(count))
    return keys


# A new game (Ŧ500, empty warehouse) can afford cheap items, but not an
# expedition (it is Ŧ15 short).
assert_equal("item-0" in affordable_keys(make_new_state()), True)
assert_equal("exped-1" in affordable_keys(make_new_state()), False)
assert_equal("item-0" in affordable_keys(make_rich_state()), True)
assert_equal("exped-1" in affordable_keys(make_rich_state()), True)


def build_afford_marker(state: State) -> Span:
    """Build the hidden marker that turns affordable buttons amber.

    It sits in #live_numbers, so the tick refreshes it without redrawing
    any button; the CSS from build_afford_css reads it.

    Args:
        state: The current game state.

    Returns:
        An empty, hidden Span with one "afford-" class per affordable
        button.
    """
    classes = "afford-marker"
    for key in affordable_keys(state):
        classes = classes + " afford-" + key
    return Span("", classes=classes)


assert_equal(build_afford_marker(make_new_state()).extra_settings["classes"]
             [:25], "afford-marker afford-item")


def nav_section(current_page: str) -> str:
    """Find which nav button a page belongs to.

    Args:
        current_page: One of the PAGE_ constants.

    Returns:
        PAGE_BUSINESS for Acquisitions, PAGE_ARTIFACTS for Organize,
        PAGE_WAR for the war report, PAGE_INBOX for an opened email,
        otherwise the page itself.
    """
    if current_page == PAGE_ACQUISITIONS:
        return PAGE_BUSINESS
    if current_page == PAGE_ORGANIZE:
        return PAGE_ARTIFACTS
    if current_page == PAGE_WAR_REPORT:
        return PAGE_WAR
    if current_page == PAGE_EMAIL:
        return PAGE_INBOX
    return current_page


assert_equal(nav_section(PAGE_RESEARCH), PAGE_RESEARCH)
assert_equal(nav_section(PAGE_ACQUISITIONS), PAGE_BUSINESS)
assert_equal(nav_section(PAGE_ORGANIZE), PAGE_ARTIFACTS)
assert_equal(nav_section(PAGE_CASINO), PAGE_CASINO)
assert_equal(nav_section(PAGE_EMAIL), PAGE_INBOX)


def nav_label(row: list, war_alert: str, inbox_alert: str) -> str:
    """Build a nav button's text, adding the War or Inbox badge.

    The research count is a chip in #live_numbers instead of a badge
    here, so it can change without redrawing the nav buttons. The unread
    email count is a badge because it rarely changes.

    Args:
        row: One row of NAV_ROWS.
        war_alert: The War badge text from war_badge.
        inbox_alert: The Inbox badge text from inbox_badge.

    Returns:
        The button text, like "War ⚠️" or "Inbox (2)".
    """
    if row[2] == PAGE_WAR:
        return row[0] + war_alert
    if row[2] == PAGE_INBOX:
        return row[0] + inbox_alert
    return row[0]


assert_equal(nav_label(NAV_ROWS[2], "", ""), "Business")
assert_equal(nav_label(NAV_ROWS[0], " ⚠️", " (2)"), "Company")
assert_equal(nav_label(NAV_ROWS[5], " ⚠️", " (2)"), "War ⚠️")
assert_equal(nav_label(NAV_ROWS[6], " ⚠️", " (2)"), "Inbox (2)")


def is_nav_visible(row: list, state: State) -> bool:
    """Check whether a nav button is shown yet.

    Args:
        row: One row of NAV_ROWS.
        state: The current game state.

    Returns:
        True if the button needs no feature or its feature is revealed.
        The War button appears once the war has started.
    """
    if row[2] == PAGE_WAR:
        return is_wartime(state.game_phase)
    return row[3] == "" or is_unlocked(state, row[3])


assert_equal(is_nav_visible(NAV_ROWS[0], make_new_state()), True)
assert_equal(is_nav_visible(NAV_ROWS[1], make_new_state()), False)
assert_equal(is_nav_visible(NAV_ROWS[1], make_lab_state()), True)
assert_equal(is_nav_visible(NAV_ROWS[5], make_war_state()), True)


def nav_classes(row: list, state: State) -> str:
    """Choose a nav button's CSS classes.

    Args:
        row: One row of NAV_ROWS.
        state: The current game state.

    Returns:
        "current" for the page being shown, plus "nav-alert" when there is
        research to start (Research) or unread email (Inbox, which also
        pulses with "nav-pulse"); "" for a plain button.
    """
    classes = ""
    if row[2] == nav_section(state.current_page):
        classes = "current "
    if row[2] == PAGE_RESEARCH and has_research_alert(state):
        classes = classes + "nav-alert"
    if row[2] == PAGE_INBOX and count_unread(state.inbox) > 0:
        classes = classes + "nav-alert nav-pulse"
    return classes.strip()


assert_equal(nav_classes(NAV_ROWS[0], make_new_state()), "current")
assert_equal(nav_classes(NAV_ROWS[1], make_lab_state()), "current nav-alert")
assert_equal(nav_classes(NAV_ROWS[6], make_inbox_state()),
             "current nav-alert nav-pulse")
assert_equal(nav_classes(NAV_ROWS[6], make_new_state()), "")


def build_nav(state: State) -> Div:
    """Build the navigation buttons, marking the page being shown.

    Args:
        state: The current game state.

    Returns:
        A Div holding one Button per main page.
    """
    buttons = []
    for row in NAV_ROWS:
        label = nav_label(row, war_badge(state), inbox_badge(state.inbox))
        if is_nav_visible(row, state):
            classes = nav_classes(row, state)
            if classes == "":
                buttons.append(Button(label, row[1]))
            else:
                buttons.append(Button(label, row[1], classes=classes))
    if DEBUG_TOOLS:
        if state.current_page == PAGE_DEBUG:
            buttons.append(Button("🐞", "debug_page", classes="current"))
        else:
            buttons.append(Button("🐞", "debug_page"))
    return Div(buttons, classes="nav")


def build_top_bar(state: State) -> Div:
    """Build the navigation bar and live numbers used by every page.

    Args:
        state: The current game state.

    Returns:
        A Div holding the company name, navigation, and live numbers.
    """
    return Div(
        Div(Header(state.company_name, 1), build_nav(state),
            classes="topbar-row"),
        # ADVANCED: A Div groups components into a block (a Span groups them
        # inside one line). Its id is the name a Fragment uses to find and
        # replace just this part of the page.
        Div(build_live_numbers(state), id="live_numbers"),
        classes=top_bar_classes(state.current_page),
    )


def top_bar_classes(current_page: str) -> str:
    """Choose the top bar's CSS classes.

    On the War page the live numbers include the whole battle board, so
    the bar scrolls with the page instead of sticking to the top.

    Args:
        current_page: One of the PAGE_ constants.

    Returns:
        "topbar static" on the War page, otherwise "topbar".
    """
    if current_page == PAGE_WAR:
        return "topbar static"
    return "topbar"


assert_equal(top_bar_classes(PAGE_WAR), "topbar static")
assert_equal(top_bar_classes(PAGE_COMPANY), "topbar")


def build_card_head(title: str, controls: list) -> Div:
    """Build a card's title row, with any controls on the right.

    Args:
        title: The card's title.
        controls: Components to show beside the title (may be empty).

    Returns:
        A Div holding the title and controls.
    """
    return Div([Header(title, 2)] + controls, classes="card-head")


# Tested here because it needs build_card_head (defined above).
assert_equal(build_finale_checklist(make_finale_ready_state()),
             Div([build_card_head("Before the Government arrives", []),
                  Div(Span("📨 The Government's final notice has arrived"),
                      Span("✅"), classes="list-row"),
                  Div(Span("🎖️ War contribution of "
                           + str(contribution_gate(FINAL_WAVE))),
                      Span("✅"), classes="list-row"),
                  Div(Span("🛡️ Research the " + PRIVATE_SECURITY),
                      Span("✅"), classes="list-row"),
                  Div(Span("🏦 Own a bank"), Span("✅"),
                      classes="list-row"),
                  Div(Span("📰 Own a media company"), Span("✅"),
                      classes="list-row")],
                 classes="card"))


def build_markup_controls(state: State) -> Div:
    """Build the markup display and its raise and lower buttons.

    Args:
        state: The current game state.

    Returns:
        A card holding the current markup and its buttons.
    """
    return Div(
        build_card_head("Pricing", []),
        Div("Markup x" + str(state.markup), classes="big-number"),
        Div("Each unit sells for "
            + format_money(calculate_sale_price(state.markup)),
            classes="muted"),
        Div(Button("▼ Lower", "lower_markup"),
            Button("▲ Raise", "raise_markup"), classes="button-row"),
        classes="card",
    )


def build_stocking_controls(state: State) -> Div:
    """Build the card that switches between the two stocking modes.

    Args:
        state: The current game state.

    Returns:
        A card with "Restock normally" and "Stockpile" buttons (the chosen
        one marked) and a short explanation.
    """
    normal = Button("Restock normally", "set_stocking_mode",
                    [Argument("mode", STOCKING_NORMAL)])
    stockpile = Button("Stockpile", "set_stocking_mode",
                       [Argument("mode", STOCKING_STOCKPILE)])
    if state.stockpile_mode:
        stockpile = Button("Stockpile", "set_stocking_mode",
                           [Argument("mode", STOCKING_STOCKPILE)],
                           classes="current")
    else:
        normal = Button("Restock normally", "set_stocking_mode",
                        [Argument("mode", STOCKING_NORMAL)],
                        classes="current")
    return Div(
        build_card_head("Stocking", [Div(normal, stockpile,
                                          classes="segmented")]),
        Div("Restock normally buys only what sells each tick. Stockpile "
            + "fills the warehouse at the full rate, so you keep selling "
            + "when the news warns that supply is about to be cut.",
            classes="muted"),
        classes="card",
    )


def build_buy_amount_controls(state: State) -> Div:
    """Build the x1, x5, and x10 buttons, marking the chosen amount.

    Args:
        state: The current game state.

    Returns:
        A Div holding one button per choice.
    """
    buttons = []
    for amount in BUY_AMOUNTS:
        label = "x" + str(amount)
        # ADVANCED: An Argument makes a Button pass an extra value to its
        # route, so one route can serve many Buttons.
        arguments = [Argument("amount", amount)]
        if amount == state.buy_amount:
            buttons.append(Button(label, "set_buy_amount", arguments,
                                  classes="current"))
        else:
            buttons.append(Button(label, "set_buy_amount", arguments))
    return Div(buttons, classes="segmented")


def build_buy_action(item: BuyItem, item_index: int, state: State) -> Div:
    """Build the Buy button, or a note if a one-time item is bought.

    The button is shown even when the player can't afford the batch;
    buy_item then refuses the purchase. Keeping the button means a tick
    never has to redraw it just because money went up or down. It turns
    amber only when affordable, through its need- class and the marker
    in #live_numbers (build_afford_marker, build_afford_css).

    Args:
        item: The item this row is for.
        item_index: The item's position in state.buy_items.
        state: The current game state.

    Returns:
        A Div holding a Buy button or a short message.
    """
    quantity = purchase_quantity(item, state.buy_amount)
    if is_sold_out(item):
        return Div("Purchased", classes="muted")
    price_text = format_money(batch_cost(item, quantity))
    return Div(Button("Buy x" + str(quantity) + " for " + price_text,
                      "buy_item", [Argument("item_index", item_index)],
                      classes="need-item-" + str(item_index)))


def item_origin_text(item: BuyItem) -> str:
    """Mark a foreign-made buy item in its description.

    Args:
        item: The item to describe.

    Returns:
        " · " and FOREIGN_MADE_TEXT for a foreign item, or "".
    """
    if item.is_foreign:
        return " · " + FOREIGN_MADE_TEXT
    return ""


# The Upgraded Pickup Truck (item 9) is foreign-made.
assert_equal(item_origin_text(make_new_state().buy_items[9]),
             " · 🌍 Made in Khamere")
assert_equal(item_origin_text(make_new_state().buy_items[0]), "")


def item_track_class(item: BuyItem) -> str:
    """Pick the CSS class that colors a buy row by what the item does.

    Args:
        item: The item.

    Returns:
        "track-procurement", "track-delivery", "track-warehouse",
        "track-marketing", or "track-other".
    """
    if item.effect_kind == EFFECT_STOCKING:
        return "track-procurement"
    if (item.effect_kind == EFFECT_DELIVERY
            or item.effect_kind == EFFECT_DELIVERY_BOOST):
        return "track-delivery"
    if item.effect_kind == EFFECT_CAPACITY:
        return "track-warehouse"
    if item.effect_kind == EFFECT_MARKET:
        return "track-marketing"
    return "track-other"


# Items 0-3 are tier 1's Procurement, Delivery, Warehouse, and Marketing;
# item 40 unlocks a policy.
assert_equal(item_track_class(make_new_state().buy_items[0]),
             "track-procurement")
assert_equal(item_track_class(make_new_state().buy_items[1]),
             "track-delivery")
assert_equal(item_track_class(make_new_state().buy_items[2]),
             "track-warehouse")
assert_equal(item_track_class(make_new_state().buy_items[3]),
             "track-marketing")
assert_equal(item_track_class(make_new_state().buy_items[40]), "track-other")


def build_track_legend() -> Div:
    """Build the key that explains the buy list's colors.

    Returns:
        A row of four labelled color marks.
    """
    return Div(Span("Procurement", classes="track-procurement"),
               Span("Delivery", classes="track-delivery"),
               Span("Warehouse", classes="track-warehouse"),
               Span("Marketing", classes="track-marketing"),
               classes="track-legend")


def build_buy_list(state: State) -> Div:
    """Build a row for each item the player has unlocked.

    Each row's left edge is colored by what the item does
    (item_track_class), with a key under the title.

    Args:
        state: The current game state.

    Returns:
        A card holding the buy amount buttons and the visible item rows.
    """
    rows = [build_card_head("Buy List", [build_buy_amount_controls(state)]),
            build_track_legend()]
    for item_index, item in enumerate(state.buy_items):
        if is_item_visible(item, state.research):
            rows.append(Div(
                Span(item.emoji, classes="emoji"),
                Div(Div(item.name, classes="item-name"),
                    Div(describe_effect(item) + item_origin_text(item)
                        + " · owned: " + str(item.owned), classes="muted")),
                build_buy_action(item, item_index, state),
                classes="buy-row " + item_track_class(item),
            ))
    return Div(rows, classes="card")


def build_news_feed(state: State) -> Div:
    """Build the World News section.

    Args:
        state: The current game state.

    Returns:
        A card holding the list of headlines.
    """
    return Div(build_card_head("World News", []),
               Div(BulletedList(state.news_feed), classes="news-scroll"),
               classes="card")


def build_email_row(email: Email, email_index: int) -> Div:
    """Build one row of the Inbox list.

    Args:
        email: The email to show.
        email_index: Its position in state.inbox.

    Returns:
        A row with a read/unread icon, the subject, the sender, and an
        Open button.
    """
    icon = "📩"
    if email.is_read:
        icon = "✉️"
    return Div(
        Span(icon, classes="emoji"),
        Div(Div(email.subject, classes="item-name"),
            Div(email.sender + " · tick " + str(email.tick_received),
                classes="muted")),
        Button("Open", "open_email", [Argument("email_index", email_index)]),
        classes="buy-row",
    )


def build_inbox_list(state: State) -> Div:
    """Build the Inbox card: one row per email, newest first.

    Args:
        state: The current game state.

    Returns:
        A card listing every email in the inbox.
    """
    rows = [build_card_head("Inbox", []),
            Div(str(count_unread(state.inbox)) + " unread of "
                + str(len(state.inbox)) + " · 📩 means unread",
                classes="muted")]
    for email_index, email in enumerate(state.inbox):
        rows.append(build_email_row(email, email_index))
    return Div(rows, classes="card narrow")


def build_inbox_content(state: State) -> list:
    """Build the Inbox page's content.

    The list sits inside the live area, so an email that arrives while
    the page is open shows up at once (and every Open button keeps
    pointing at the right email).

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    return [Div(build_live_content(state), id="live_area")]


def build_email_content(state: State, email: Email) -> list:
    """Build the page that shows one opened email.

    Args:
        state: The current game state.
        email: The email to show.

    Returns:
        A list of the page's components.
    """
    return [
        Div(build_live_content(state), id="live_area"),
        Div(Div(build_card_head(email.subject, []),
                Div("From: " + email.sender + " · received on tick "
                    + str(email.tick_received), classes="muted"),
                Div(email.body, classes="email-body"),
                Button("Back to Inbox", "inbox_page"),
                classes="card narrow"),
            classes="page"),
    ]


def build_live_content(state: State) -> list:
    """Build everything a full tick refresh replaces on the current page.

    Args:
        state: The current game state.

    Returns:
        A list of the components inside the live area.
    """
    if state.current_page == PAGE_BUSINESS:
        return [build_top_bar(state)]
    if state.current_page == PAGE_ORGANIZE:
        return [build_top_bar(state)]
    if state.current_page == PAGE_CASINO:
        return [build_top_bar(state)]
    if state.current_page == PAGE_DEBUG:
        return [build_top_bar(state)]
    if state.current_page == PAGE_WAR:
        return [build_top_bar(state)]
    if state.current_page == PAGE_WAR_REPORT:
        if state.game_phase == PHASE_WAR_OVER:
            return [build_top_bar(state),
                    Div(build_finale_checklist(state), classes="page")]
        return [build_top_bar(state)]
    if state.current_page == PAGE_EMAIL:
        return [build_top_bar(state)]
    if state.current_page == PAGE_ACQUISITIONS:
        return [build_top_bar(state)]
    if state.current_page == PAGE_INBOX:
        return [build_top_bar(state),
                Div(build_inbox_list(state), classes="page")]
    if state.current_page == PAGE_ARTIFACTS:
        return [build_top_bar(state),
                Div(build_expedition_controls(state), classes="page")]
    if state.current_page == PAGE_RESEARCH:
        return [build_top_bar(state),
                Div(build_research_column(state, False),
                    build_research_column(state, True),
                    classes="page two-col"),
                Div(build_completed_research(state), classes="page")]
    return [build_top_bar(state),
            Div(build_news_feed(state), classes="page")]


def build_company_controls(state: State) -> Div:
    """Build the Company page's Buy list, Pricing, and Stocking cards.

    They sit outside #live_area, so no tick ever redraws these buttons.
    They change only when a click route draws the whole page.

    Args:
        state: The current game state.

    Returns:
        The two-column grid holding the Buy list and markup controls.
    """
    return Div(Div(build_buy_list(state)),
               Div(build_markup_controls(state),
                   build_stocking_controls(state)),
               classes="page dashboard")


assert_equal(build_company_controls(make_new_state()),
             Div(Div(build_buy_list(make_new_state())),
                 Div(build_markup_controls(make_new_state()),
                     build_stocking_controls(make_new_state())),
                 classes="page dashboard"))


def build_company_content(state: State) -> list:
    """Build the company page's content, without any Clock.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    return [Div(build_live_content(state), id="live_area"),
            build_company_controls(state)]


def build_goods_form(state: State) -> Div:
    """Build one CheckBox per goods type and the button that saves them.

    Args:
        state: The current game state.

    Returns:
        A card holding the goods choices.
    """
    rows = [build_card_head("Goods to Sell", [])]
    for goods in state.goods_types:
        if is_requirement_met(goods.required_research, state.research):
            rows.append(build_goods_row(goods, state))
    rows.append(Button("Save Goods", "save_goods"))
    return Div(rows, classes="card")


def goods_detail_text(goods: GoodsType, state: State) -> str:
    """Build the small text beside a goods type's name.

    Args:
        goods: The goods type.
        state: The current game state.

    Returns:
        Its income bonus (or a note that it has no supplier yet), and a
        note if it is a war good.
    """
    bonus = goods_income_bonus(goods, state.research, state.companies,
                               state.game_phase)
    text = percent_text(bonus) + " income"
    if not owns_supplier(state.companies, goods.name):
        text = text + " · no supplier owned"
    elif supplier_bonus(state.companies, goods.name,
                        state.game_phase) == 0:
        text = text + " · supplier pays in wartime"
    if goods.is_war_good:
        return text + " · ⚔️ war good"
    return text


assert_equal(goods_detail_text(make_new_state().goods_types[0],
                               make_new_state()),
             "+0% income · no supplier owned")
# Cleanex (index 0) is an essential: no bonus before the war.
assert_equal(goods_detail_text(make_owner_state(0).goods_types[0],
                               make_owner_state(0)),
             "+0% income · supplier pays in wartime")
assert_equal(goods_detail_text(make_owner_state(2).goods_types[2],
                               make_owner_state(2)), "+15% income")
assert_equal(goods_detail_text(make_owner_state(3).goods_types[3],
                               make_owner_state(3)),
             "+100% income · ⚔️ war good")


def build_goods_row(goods: GoodsType, state: State) -> Div:
    """Build one goods type's CheckBox row, or a note if it can't be sold.

    Args:
        goods: The goods type.
        state: The current game state.

    Returns:
        A check row for the goods type.
    """
    name_text = goods.emoji + " " + goods.name
    if is_sanctioned_now(goods, state.research, state.companies,
                         state.game_phase):
        return Div(Span("🚫"), Span(name_text),
                   Span("Sanctioned: can't be sold", classes="muted"),
                   classes="check-row")
    if is_war_goods_locked(goods, state.game_phase):
        return Div(Span("🔒"), Span(name_text),
                   Span("Only during a war", classes="muted"),
                   classes="check-row")
    return Div(CheckBox(goods.input_name, goods.is_selling), Span(name_text),
               Span(goods_detail_text(goods, state), classes="muted"),
               classes="check-row")


def policy_label(policy: Policy, items: list[BuyItem],
                 research: list[Research]) -> str:
    """Build the text shown beside a policy's CheckBox.

    Args:
        policy: The policy to label.
        items: The player's buy items.
        research: Every research project.

    Returns:
        The policy's effects, or a note saying what unlocks it.
    """
    text = policy.emoji + " " + policy.name + " - " + describe_policy(policy)
    if is_policy_unlocked(policy, items, research):
        return text
    if not is_unlock_item_owned(policy, items):
        return ("🔒 " + text
                + " (locked: buy Next Generation Corporate Organization)")
    return ("🔒 " + text + " (locked: research " + policy.required_research
            + ")")


assert_equal(policy_label(make_test_policy(False), [], [])[:6], "T Test")
assert_equal(policy_label(make_locked_policy(), [make_one_time_item(0)],
                          [])[:1], "🔒")
assert_equal("(locked: research Labor Relations Consultancy)"
             in policy_label(make_new_state().policies[3], [],
                             make_new_state().research), True)


def build_policy_form(state: State) -> Div:
    """Build one CheckBox per usable policy and the button that saves them.

    Locked policies are hidden until they are unlocked.

    Args:
        state: The current game state.

    Returns:
        A card holding the policy choices.
    """
    rows = [build_card_head("Corporate Policies", [])]
    hidden_count = 0
    for policy in state.policies:
        if is_policy_unlocked(policy, state.buy_items, state.research):
            rows.append(Div(
                CheckBox(policy.input_name, policy.is_active),
                Span(policy_label(policy, state.buy_items, state.research)),
                classes="check-row",
            ))
        else:
            hidden_count = hidden_count + 1
    if hidden_count > 0:
        rows.append(Div("More policies may turn up as the company grows.",
                        classes="muted"))
    rows.append(Button("Save Policies", "save_policies"))
    return Div(rows, classes="card")


def build_business_content(state: State) -> list:
    """Build the Business page's content.

    The forms sit outside the live area so ticks can't reset the
    CheckBoxes while the player is choosing. Cards for features that are
    not revealed yet (acquisitions, Government relations, policies) are
    left out.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    content = [Div(build_live_content(state), id="live_area")]
    if is_unlocked(state, FEATURE_ACQUISITIONS):
        content.append(Div(build_acquisitions_link(), classes="page"))
    if is_government_shown(state):
        content.append(Div(build_government_card(state), classes="page"))
    forms = [build_goods_form(state)]
    if is_unlocked(state, FEATURE_POLICIES):
        forms.append(build_policy_form(state))
    content.append(Div(forms, classes="page two-col"))
    return content


def build_government_card(state: State) -> Div:
    """Build the Business page card about the Government's opinion.

    Args:
        state: The current game state.

    Returns:
        A card explaining opinion, with the patriotic contribution button
        and (after the Pellucia Re-Export Corridor) the supply button.
    """
    cost = contribution_cost(state.contributions_made)
    buttons = [Button("Patriotic Contribution (" + format_money(cost) + ", +"
                      + str(round(OPINION_PER_CONTRIBUTION)) + " opinion)",
                      "make_contribution")]
    supply_note = ("Research the Pellucia Re-Export Corridor to start "
                   + "supplying the Government.")
    if is_research_done(state.research, PARALLEL_IMPORTS):
        supply_note = ("While supplying during the war, the Government "
                       + "takes " + str(GOVERNMENT_SUPPLY_UNITS_PER_TICK)
                       + " units of stock per tick for +"
                       + str(OPINION_PER_SUPPLIED_UNIT) + " opinion each.")
        if state.supplies_government:
            buttons.append(Button("Stop supplying the Government",
                                  "toggle_government_supply"))
        else:
            buttons.append(Button("Start supplying the Government",
                                  "toggle_government_supply"))
    return Div(
        build_card_head("🏛️ Government Relations", []),
        Div("The Government's opinion is a second currency: every "
            + "acquisition costs some. It never falls on its own, but some "
            + "policies drain it, and foreign equipment bought during the "
            + "war costs " + str(round(OPINION_LOSS_PER_FOREIGN_ITEM))
            + " per unit. The lower it is, the more the Government "
            + "confiscates every " + str(CONFISCATION_EVERY_WAVES)
            + " waves.", classes="muted"),
        Div(supply_note, classes="muted"),
        Div(buttons, classes="button-row"),
        classes="card",
    )


def build_acquisitions_link() -> Div:
    """Build the Business page card that opens the Acquisitions page.

    Returns:
        A card holding a short note and the Acquisitions button.
    """
    return Div(
        build_card_head("Acquisitions", [Button("🏢 Open Acquisitions",
                                                "acquisitions_page")]),
        Div("Buy suppliers to earn an income bonus on their goods, plus "
            + "logistics and media companies.", classes="muted"),
        classes="card",
    )


def opinion_cost_text(opinion_cost: float) -> str:
    """Describe a company's opinion cost for its Acquire button.

    Args:
        opinion_cost: The opinion it costs (negative: opinion it earns).

    Returns:
        Text like "+ 5 opinion", or "(Gov. +15 opinion)" for a rescue the
        Government is grateful for.
    """
    if opinion_cost < 0:
        return "(Gov. +" + str(round(-opinion_cost)) + " opinion)"
    return "+ " + str(round(opinion_cost)) + " opinion"


assert_equal(opinion_cost_text(5.0), "+ 5 opinion")
assert_equal(opinion_cost_text(-15.0), "(Gov. +15 opinion)")


def upkeep_text(company: Company) -> str:
    """Describe a company's upkeep, for the Acquisitions page.

    Args:
        company: The company to describe.

    Returns:
        Text like " · bailout upkeep Ŧ8.00/s", or "" with no upkeep.
    """
    if company.upkeep > 0:
        return " · bailout upkeep " + format_money(company.upkeep) + "/s"
    return ""


assert_equal(upkeep_text(make_new_state().companies[0]), "")
assert_equal(upkeep_text(make_new_state().companies[5]),
             " · bailout upkeep Ŧ8.00/s")


def company_kind_text(company: Company) -> str:
    """Explain what a company's kind means for the player.

    Args:
        company: The company to describe.

    Returns:
        A short note for high-tech and essential companies, else "".
    """
    if company.kind == COMPANY_HIGH_TECH:
        return ("💡 High-tech: if owned when a war starts, its goods are "
                + "exempt from sanctions.")
    if company.kind == COMPANY_ESSENTIAL:
        return "🥫 Essential: its bonus only pays in wartime."
    return ""


assert_equal(company_kind_text(make_new_state().companies[2])[:11],
             "💡 High-tech")
assert_equal(company_kind_text(make_new_state().companies[0]),
             "🥫 Essential: its bonus only pays in wartime.")
assert_equal(company_kind_text(make_new_state().companies[5]), "")


def build_company_row(company: Company, company_index: int) -> Div:
    """Build one company that is for sale and its Acquire button.

    The button stays even when the player can't afford it; buy_company
    refuses the purchase, so money changes never redraw the button.

    Args:
        company: The company to show.
        company_index: Its position in state.companies.

    Returns:
        A buy row for the company.
    """
    return Div(
        Span(company.emoji, classes="emoji"),
        Div(Div(company.name, classes="item-name"),
            Div(company.description, classes="muted"),
            Div(Span(company.sector.capitalize() + " · "),
                Span(describe_company_effect(company), classes="fx"),
                Span(upkeep_text(company)), classes="muted"),
            Div(company_kind_text(company), classes="muted")),
        Button("Acquire: " + format_money(company.cost) + " "
               + opinion_cost_text(company.opinion_cost),
               "buy_company", [Argument("company_index", company_index)]),
        classes="buy-row",
    )


def indexes_by_cost(costs: list[float]) -> list[int]:
    """List the indexes of costs from cheapest to most expensive.

    Uses insertion sort: each index is moved left past every index whose
    cost is higher. Equal costs keep their original order.

    Args:
        costs: One cost per catalog entry.

    Returns:
        The indexes 0 to len(costs) - 1, sorted by cost.
    """
    order = []
    for index in range(len(costs)):
        order.append(index)
        position = len(order) - 1
        while position > 0 and costs[order[position - 1]] > costs[index]:
            order[position] = order[position - 1]
            position = position - 1
        order[position] = index
    return order


assert_equal(indexes_by_cost([]), [])
assert_equal(indexes_by_cost([30.0, 10.0, 20.0]), [1, 2, 0])
# Equal costs keep their catalog order.
assert_equal(indexes_by_cost([5.0, 1.0, 5.0, 1.0]), [1, 3, 0, 2])


def company_costs(companies: list[Company]) -> list[float]:
    """List each company's money cost, in catalog order.

    Args:
        companies: The companies.

    Returns:
        One cost per company.
    """
    costs = []
    for company in companies:
        costs.append(company.cost)
    return costs


assert_equal(company_costs(make_new_state().companies)[0],
             make_new_state().companies[0].cost)


def research_costs(research: list[Research]) -> list[float]:
    """List each research project's cost, in catalog order.

    Args:
        research: The research projects.

    Returns:
        One cost per project.
    """
    costs = []
    for project in research:
        costs.append(project.cost)
    return costs


assert_equal(len(research_costs(make_new_state().research)),
             len(RESEARCH_ROWS))


def build_company_list(state: State) -> Div:
    """Build the card listing every company that is for sale.

    Cheapest first (indexes_by_cost).

    Args:
        state: The current game state.

    Returns:
        A card with one row per company for sale, or a short note.
    """
    rows = [build_card_head("For Sale", [Button("← Business",
                                                "business_page")]),
            Div("Every acquisition needs the Government's blessing, "
                + "paid in opinion (the 🏛️ chip).", classes="muted")]
    for company_index in indexes_by_cost(company_costs(state.companies)):
        company = state.companies[company_index]
        if is_company_for_sale(company, state.companies, state.research,
                               state.game_phase):
            rows.append(build_company_row(company, company_index))
    if len(rows) == 2:
        rows.append(Div("Nothing for sale. Research may shake a few "
                        + "owners loose.", classes="muted"))
    return Div(rows, classes="card")


def build_owned_companies(state: State) -> Div:
    """Build the card listing every company the player owns.

    Args:
        state: The current game state.

    Returns:
        A card with one line per owned company, or a short note.
    """
    lines = []
    for company in state.companies:
        if company.is_owned:
            lines.append(company.emoji + " " + company.name + ": "
                         + describe_company_effect(company)
                         + upkeep_text(company))
    if len(lines) == 0:
        return Div(build_card_head("Owned", []),
                   Div("No companies yet. Suppliers are a good start.",
                       classes="muted"),
                   classes="card")
    return Div(build_card_head("Owned", []), BulletedList(lines),
               classes="card")


def build_acquisitions_content(state: State) -> list:
    """Build the Acquisitions page's content.

    The lists sit outside the live area, so ticks never redraw the
    Acquire buttons. They change only when a click draws the whole page.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    return [Div(build_live_content(state), id="live_area"),
            Div(build_company_list(state), build_owned_companies(state),
                classes="page two-col")]


def build_research_row(project: Research, research_index: int,
                       state: State) -> Div:
    """Build one available research project and its Research button.

    The button stays even when the player can't afford it; buy_research
    refuses the purchase, so money changes never redraw the button.

    Args:
        project: The research to show.
        research_index: Its position in state.research.
        state: The current game state.

    Returns:
        A buy row for the project.
    """
    return Div(
        Span(project.emoji, classes="emoji"),
        Div(Div(project.name, classes="item-name"),
            Div(project.description, classes="muted"),
            Div(Span(project.category.capitalize() + " · "),
                Span(research_effect_text(project, state), classes="fx"),
                classes="muted")),
        Button("Research for " + format_money(project.cost), "buy_research",
               [Argument("research_index", research_index)]),
        classes="buy-row",
    )


def build_research_column(state: State, is_wartime_column: bool) -> Div:
    """Build the Peacetime or Wartime column of the Research Lab.

    Before the war, the Wartime column only says it is classified.
    Projects are listed cheapest first (indexes_by_cost).

    Args:
        state: The current game state.
        is_wartime_column: True for the Wartime column.

    Returns:
        A card with one row per available project of that kind, or a
        short note.
    """
    title = "🕊️ Peacetime Research"
    if is_wartime_column:
        title = "⚔️ Wartime Research"
    rows = [build_card_head(title, [])]
    if is_wartime_column and state.game_phase == PHASE_PEACE:
        rows.append(Div("Classified until war.", classes="muted"))
        return Div(rows, classes="card")
    for research_index in indexes_by_cost(research_costs(state.research)):
        project = state.research[research_index]
        if (project.requires_war == is_wartime_column
                and is_research_available(project, state.research,
                                          state.total_earned,
                                          state.game_phase)):
            rows.append(build_research_row(project, research_index, state))
    if len(rows) == 1:
        rows.append(Div("Nothing to research here right now. Earn more to "
                        + "attract consultants.", classes="muted"))
    return Div(rows, classes="card")


assert_equal(build_research_column(make_new_state(), True),
             Div([build_card_head("⚔️ Wartime Research", []),
                  Div("Classified until war.", classes="muted")],
                 classes="card"))
# A new game can research the Product Catalog (index 19) right away.
assert_equal(build_research_column(make_new_state(), False),
             Div([build_card_head("🕊️ Peacetime Research", []),
                  build_research_row(make_new_state().research[19], 19,
                                     make_new_state())],
                 classes="card"))


def build_completed_research(state: State) -> Div:
    """Build the card listing every completed research project.

    Args:
        state: The current game state.

    Returns:
        A card with one line per completed project, or a short note.
    """
    lines = []
    for project in state.research:
        if project.is_done:
            lines.append(project.emoji + " " + project.name)
    if len(lines) == 0:
        return Div(build_card_head("Completed", []),
                   Div("Nothing researched yet.", classes="muted"),
                   classes="card")
    return Div(build_card_head("Completed", []), BulletedList(lines),
               classes="card")


def build_research_content(state: State) -> list:
    """Build the Research page's content.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    return [Div(build_live_content(state), id="live_area")]


def build_expedition_action(state: State, count: int) -> Button:
    """Build one expedition button showing its price.

    Like the Buy buttons, it is shown even when the player can't afford
    the batch (run_expedition then refuses), so ticks never redraw it.

    Args:
        state: The current game state.
        count: How many expeditions this button buys.

    Returns:
        The button for this batch size.
    """
    size = expedition_batch_size(state.owned_artifacts, count)
    price = expedition_batch_cost(state.expeditions_bought, size)
    return Button("X" + str(size) + " for " + format_money(price),
                  "run_expedition", [Argument("count", count)],
                  classes="need-exped-" + str(count))


def build_expedition_controls(state: State) -> Div:
    """Build the expedition buttons, one for each batch size.

    A batch never holds more expeditions than there are artifacts left,
    so batch sizes that would repeat a smaller button are left out. Once
    every artifact is found, the buttons are replaced by a note.

    Args:
        state: The current game state.

    Returns:
        A card holding the expedition buttons.
    """
    left = count_unowned_artifacts(state.owned_artifacts)
    head = build_card_head("Expeditions", [str(len(state.owned_artifacts))
                                           + " of " + str(len(ARTIFACT_ROWS))
                                           + " found"])
    if left == 0:
        return Div(head, Div(NOTHING_LEFT_TEXT, classes="muted"),
                   classes="card")
    buttons = []
    previous_size = 0
    for count in EXPEDITION_AMOUNTS:
        size = expedition_batch_size(state.owned_artifacts, count)
        if size > previous_size:
            buttons.append(build_expedition_action(state, count))
        previous_size = size
    return Div(head, Div(buttons, classes="button-row expedition"),
               classes="card")


def build_grid_rows(owned_artifacts: list[Artifact]) -> list[list[str]]:
    """Lay out the artifact grid as a 2D list of cell text.

    Args:
        owned_artifacts: Every artifact the player owns.

    Returns:
        GRID_ROWS rows, each holding GRID_COLUMNS labels.
    """
    rows = []
    for row_number in range(GRID_ROWS):
        cells = []
        for column in range(GRID_COLUMNS):
            slot = row_number * GRID_COLUMNS + column
            cells.append(slot_choice(owned_artifacts, slot))
        rows.append(cells)
    return rows


assert_equal(len(build_grid_rows([])), GRID_ROWS)
assert_equal(len(build_grid_rows([])[0]), GRID_COLUMNS)
# Slot 7 is the second row, second column.
assert_equal(build_grid_rows([make_test_artifact("Alpha", 0.1, 7)])[1][1],
             "A Alpha")


def describe_artifact(artifact: Artifact) -> str:
    """Describe an owned artifact in one line.

    Args:
        artifact: The artifact to describe.

    Returns:
        Its label, rarity, bonuses, any ability, and flavor text.
    """
    text = (artifact_label(artifact) + " (" + artifact.rarity + "): "
            + join_effects(artifact_effects(artifact)) + " when placed. ")
    if artifact.ability == ABILITY_CASINO_WIN:
        text = text + CASINO_WIN_TEXT + " "
    return text + artifact.description


assert_equal(describe_artifact(make_test_artifact("Alpha", 0.1, 0)),
             "A Alpha (common): +10% income when placed. Test")
assert_equal(describe_artifact(make_war_artifact(0)),
             "G Guard (legendary): +50% defense when placed. "
             + CASINO_WIN_TEXT + " Test")


def build_owned_artifact_list(state: State) -> Div:
    """Build the list of every artifact the player owns.

    Args:
        state: The current game state.

    Returns:
        A card holding the artifact descriptions.
    """
    head = build_card_head("Owned Artifacts", [])
    if len(state.owned_artifacts) == 0:
        return Div(head, Div("Nothing yet. Fund an expedition!",
                             classes="muted"), classes="card")
    lines = []
    for artifact in state.owned_artifacts:
        lines.append(describe_artifact(artifact))
    return Div(head, BulletedList(lines), classes="card")


def build_expedition_finds(state: State) -> Div:
    """Build the list of what the latest expedition batch found.

    Args:
        state: The current game state.

    Returns:
        A card holding the finds, or an empty Div if there are none.
    """
    if len(state.last_expedition_finds) == 0:
        return Div()
    return Div(build_card_head("Latest Finds", []),
               BulletedList(state.last_expedition_finds), classes="card")


def build_artifacts_content(state: State) -> list:
    """Build the Artifacts page's content.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    grid_card = Div(
        build_card_head("Artifact Grid",
                        [Button("Organize", "organize_page")]),
        Table(build_grid_rows(state.owned_artifacts)),
        classes="card artifact-grid",
    )
    return [
        Div(build_live_content(state), id="live_area"),
        Div(build_expedition_finds(state), grid_card,
            build_owned_artifact_list(state), classes="page"),
    ]


def build_organize_form(state: State) -> Div:
    """Build one SelectBox for each slot in the grid.

    Each SelectBox name must match a save_artifact_grid parameter. The
    slots are laid out like the grid itself (6 across, 2 down).

    Args:
        state: The current game state.

    Returns:
        A card holding the SelectBoxes and the save button.
    """
    options = slot_options(state.owned_artifacts)
    slots = []
    for slot in range(GRID_SLOT_COUNT):
        slot_number = str(slot + 1)
        slots.append(Div(
            Div("Slot " + slot_number, classes="muted"),
            SelectBox("slot_" + slot_number, options,
                      slot_choice(state.owned_artifacts, slot)),
        ))
    return Div(
        build_card_head("Organize Artifacts",
                        [Button("Save Layout", "save_artifact_grid")]),
        Div(slots, classes="slot-grid"),
        classes="card",
    )


def build_organize_content(state: State) -> list:
    """Build the Organize page's content.

    The form sits outside the live area so ticks can't reset a SelectBox
    while the player is choosing.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    return [
        Div(build_live_content(state), id="live_area"),
        Div(build_organize_form(state), classes="page"),
    ]


def describe_typing_result(accuracy: float, speed_wpm: float, bet: int,
                           payout: float) -> str:
    """Write the message shown after a typing test.

    Args:
        accuracy: The fraction of characters correct.
        speed_wpm: The typing speed in words per minute.
        bet: The money that was bet.
        payout: The money won.

    Returns:
        One line summarizing the round, with a warning if the speed was
        above MAX_HUMAN_WPM.
    """
    text = ("Accuracy " + str(round(accuracy * 100)) + "%, "
            + str(round(speed_wpm)) + " WPM. Bet " + format_money(bet)
            + ", paid " + format_money(payout) + ".")
    if speed_wpm > MAX_HUMAN_WPM:
        text = text + FOUL_PLAY_TEXT
    return text


assert_equal(describe_typing_result(0.5, 30.0, 100, 150.0),
             "Accuracy 50%, 30 WPM. Bet Ŧ100.00, paid Ŧ150.00.")
assert_equal(describe_typing_result(1.0, 300.0, 100, 0.0),
             "Accuracy 100%, 300 WPM. Bet Ŧ100.00, paid Ŧ0.00."
             + FOUL_PLAY_TEXT)


def settle_typing_round(state: State, typed_text: str, now: float) -> None:
    """Score the running round, pay the player, and end the round.

    Taking the time as an argument keeps this function testable.

    Args:
        state: The current game state; its money and round are updated.
        typed_text: What the player typed.
        now: The clock reading (in seconds) when the player submitted.
    """
    typing_round = state.typing_round
    seconds = elapsed_seconds(typing_round.start_time, now)
    accuracy = score_accuracy(typing_round.prompt, typed_text)
    speed = words_per_minute(len(typed_text.strip()), seconds)
    payout = calculate_payout(typing_round.bet, accuracy, speed)
    state.money = state.money + payout
    state.last_casino_result = describe_typing_result(
        accuracy, speed, typing_round.bet, payout)
    state.typing_round = make_no_typing_round()


def state_after_settling(typed_text: str, seconds: float) -> State:
    """Settle the test typing round a given number of seconds after it began.

    Args:
        typed_text: What the player typed.
        seconds: How long after TEST_START_TIME the player submitted.

    Returns:
        The typing State after settle_typing_round.
    """
    state = make_typing_state()
    settle_typing_round(state, typed_text, TEST_START_TIME + seconds)
    return state


# 5 characters in 2 seconds is 30 WPM, the x1 speed tier.
assert_equal(state_after_settling("hello", 2.0),
             expected_after_typing(
                 150.0, "Accuracy 100%, 30 WPM. Bet Ŧ100.00, paid Ŧ150.00."))
assert_equal(state_after_settling("nope", 2.0),
             expected_after_typing(
                 0.0, "Accuracy 0%, 24 WPM. Bet Ŧ100.00, paid Ŧ0.00."))


def is_casino_busy(state: State) -> bool:
    """Check whether a casino game is already on the table.

    Args:
        state: The current game state.

    Returns:
        True if a typing test or another game is running.
    """
    return (state.typing_round.prompt != ""
            or state.casino_round.game != GAME_NONE)


assert_equal(is_casino_busy(make_new_state()), False)
assert_equal(is_casino_busy(make_typing_state()), True)
assert_equal(is_casino_busy(make_round_state(GAME_WORDLE, 2, 0)), True)


def bet_refusal(state: State, bet: int) -> str:
    """Find why a new casino game can't start, if it can't.

    Args:
        state: The current game state.
        bet: The bet the player chose.

    Returns:
        BUSY_MESSAGE, INVALID_BET_MESSAGE, or "" if the game may start.
    """
    if is_casino_busy(state):
        return BUSY_MESSAGE
    if not can_place_bet(bet, state.money, state.goods_in_stock):
        return INVALID_BET_MESSAGE
    return ""


assert_equal(bet_refusal(make_new_state(), MIN_BET), "")
assert_equal(bet_refusal(make_new_state(), 401), INVALID_BET_MESSAGE)
assert_equal(bet_refusal(make_typing_state(), MIN_BET), BUSY_MESSAGE)


def pay_guardian_win(state: State, bet: int) -> None:
    """Win a game at once thanks to the Divine Guardians of the Eastern Wind.

    Args:
        state: The current game state; its money and message are updated.
        bet: The bet the player chose.
    """
    payout = bet * GUARDIAN_MULTIPLIER
    state.money = state.money - bet + payout
    state.last_casino_result = ("🐉 You found the tile. The Divine "
                                + "Guardians win the game for you. Bet "
                                + format_money(bet)
                                + ", paid " + format_money(payout) + ".")


def state_after_guardian_win() -> State:
    """Win a Ŧ10 game with the Divine Guardians placed.

    Returns:
        The Guardian casino State after pay_guardian_win.
    """
    state = make_guardian_casino_state()
    pay_guardian_win(state, 10)
    return state


assert_equal(state_after_guardian_win().money, STARTING_MONEY + 10)
assert_equal(state_after_guardian_win().last_casino_result,
             "🐉 You found the tile. The Divine Guardians win the game for "
             + "you. Bet Ŧ10.00, paid Ŧ20.00.")


def roll_guardian_tile() -> int:
    """Pick which Divine Sight tile is the off-color one.

    Uses randomness, so it has no unit test.

    Returns:
        A tile number from 0 to GUARDIAN_GRID_SIZE x GUARDIAN_GRID_SIZE - 1.
    """
    return random.randint(0, GUARDIAN_GRID_SIZE * GUARDIAN_GRID_SIZE - 1)


def begin_divine_sight(state: State, game: str, bet: int,
                       odd_tile: int) -> None:
    """Open the Divine Sight screen instead of dealing the game.

    No money is taken yet: pay_guardian_win or begin_casino_game takes
    the bet once a tile is picked.

    Args:
        state: The current game state; its round and message are updated.
        game: The GAME_ constant the player chose.
        bet: The bet, already checked by bet_refusal.
        odd_tile: The off-color tile (from roll_guardian_tile).
    """
    state.casino_round = CasinoRound(GAME_GUARDIAN, bet, odd_tile, 0)
    state.guardian_game = game
    state.last_casino_result = SIGHT_START_TEXT


def state_after_sight_opens() -> State:
    """Open Divine Sight for a Ŧ10 trivia game with tile 7 off-color.

    Returns:
        The Guardian casino State with the sight screen open.
    """
    state = make_guardian_casino_state()
    begin_divine_sight(state, GAME_TRIVIA, 10, 7)
    return state


assert_equal(state_after_sight_opens().casino_round,
             CasinoRound(GAME_GUARDIAN, 10, 7, 0))
assert_equal(state_after_sight_opens().guardian_game, GAME_TRIVIA)
assert_equal(state_after_sight_opens().money, STARTING_MONEY)


def begin_casino_game(state: State, game: str, bet: int) -> None:
    """Take the bet and deal a new game.

    Uses randomness (the prompt, card, letter, or question), so it has no
    unit test.

    Args:
        state: The current game state; its money and rounds are updated.
        game: One of the GAME_ constants.
        bet: The bet, already checked by bet_refusal.
    """
    state.money = state.money - bet
    state.last_casino_result = ""
    if game == GAME_TYPING:
        state.typing_round = TypingRound(roll_prompt(), bet, current_time())
    elif game == GAME_HIGHER_LOWER:
        state.casino_round = CasinoRound(game, bet, roll_card(), 0)
    elif game == GAME_WORDLE:
        state.casino_round = CasinoRound(game, bet, roll_letter(), 0)
    elif game == GAME_TRIVIA:
        state.casino_round = CasinoRound(
            game, bet, roll_question(len(TRIVIA_QUESTIONS)), 0)
    else:
        state.casino_round = CasinoRound(
            GAME_TRICK, bet, roll_question(len(TRICK_QUESTIONS)), 0)


def end_casino_round(state: State, payout: float, message: str) -> None:
    """Pay out a game and clear the table.

    Args:
        state: The current game state; its money and round are updated.
        payout: The money won (0 for a loss).
        message: The result message to show.
    """
    state.money = state.money + payout
    state.last_casino_result = message
    state.casino_round = make_no_casino_round()


def settle_higher_lower(state: State, guess: str, next_card: int) -> None:
    """Apply one Higher or Lower guess, given the card that was drawn.

    Taking the drawn card as an argument keeps this function testable.

    Args:
        state: The current game state; its round and money are updated.
        guess: GUESS_HIGHER or GUESS_LOWER.
        next_card: The card that was drawn.
    """
    casino_round = state.casino_round
    drawn = "Next card: " + card_name(next_card) + ". "
    if is_guess_right(casino_round.number, next_card, guess):
        casino_round.number = next_card
        casino_round.guesses = casino_round.guesses + 1
        payout = higher_lower_payout(casino_round.bet, casino_round.guesses)
        state.last_casino_result = (drawn + "Right! Cash out for "
                                    + format_money(payout)
                                    + " or keep guessing.")
    else:
        end_casino_round(state, 0.0, drawn + "Wrong. The house keeps "
                         + format_money(casino_round.bet) + ".")


def state_after_card(guess: str, next_card: int) -> State:
    """Guess on a Higher or Lower table showing a 7, after 1 right guess.

    Args:
        guess: GUESS_HIGHER or GUESS_LOWER.
        next_card: The card that is drawn.

    Returns:
        The State after settle_higher_lower.
    """
    state = make_round_state(GAME_HIGHER_LOWER, 7, 1)
    settle_higher_lower(state, guess, next_card)
    return state


def expected_higher_lower(card: int, guesses: int, message: str) -> State:
    """Build a Higher or Lower State that is still running.

    Args:
        card: The card on the table.
        guesses: The right guesses so far.
        message: The result message that should be shown.

    Returns:
        The expected State.
    """
    state = make_round_state(GAME_HIGHER_LOWER, card, guesses)
    state.last_casino_result = message
    return state


assert_equal(state_after_card(GUESS_HIGHER, 12),
             expected_higher_lower(12, 2, "Next card: Q. Right! Cash out for "
                                   + "Ŧ200.00 or keep guessing."))
# A tie loses the bet.
assert_equal(state_after_card(GUESS_LOWER, 7),
             expected_after_round(0.0, "Next card: 7. Wrong. The house keeps "
                                  + "Ŧ100.00."))


def settle_letter_guess(state: State, letter_text: str) -> None:
    """Apply one One-Letter Wordle guess.

    Args:
        state: The current game state; its round and money are updated.
        letter_text: What the player typed in the TextBox.
    """
    casino_round = state.casino_round
    letter = clean_letter_guess(letter_text)
    if letter == "":
        state.last_casino_result = "Type one letter from a to z."
        return
    guess_number = casino_round.guesses + 1
    hint = wordle_hint(casino_round.number, letter)
    if hint == "correct":
        payout = wordle_payout(casino_round.bet, guess_number)
        end_casino_round(state, payout, "'" + letter + "' is right on guess "
                         + str(guess_number) + "! Paid "
                         + format_money(payout) + ".")
    elif guess_number == len(WORDLE_MULTIPLIERS):
        end_casino_round(state, 0.0, "Not '" + letter
                         + "'. Out of guesses: the letter was '"
                         + ALPHABET[casino_round.number] + "'.")
    else:
        casino_round.guesses = guess_number
        left = len(WORDLE_MULTIPLIERS) - guess_number
        left_text = str(left) + " guesses left."
        if left == 1:
            left_text = "1 guess left."
        state.last_casino_result = ("Not '" + letter + "': the letter is "
                                    + hint + ". " + left_text)


def state_after_letter(guesses: int, letter_text: str) -> State:
    """Guess a letter when the secret letter is 'c' (position 2).

    Args:
        guesses: Wrong guesses already used.
        letter_text: What the player typed.

    Returns:
        The State after settle_letter_guess.
    """
    state = make_round_state(GAME_WORDLE, 2, guesses)
    settle_letter_guess(state, letter_text)
    return state


def expected_wordle(guesses: int, message: str) -> State:
    """Build a Wordle State (secret letter 'c') that is still running.

    Args:
        guesses: Wrong guesses used.
        message: The result message that should be shown.

    Returns:
        The expected State.
    """
    state = make_round_state(GAME_WORDLE, 2, guesses)
    state.last_casino_result = message
    return state


assert_equal(state_after_letter(0, "M"),
             expected_wordle(1, "Not 'm': the letter is earlier. 4 guesses "
                             + "left."))
assert_equal(state_after_letter(3, "a"),
             expected_wordle(4, "Not 'a': the letter is later. 1 guess left."))
assert_equal(state_after_letter(1, "??"),
             expected_wordle(1, "Type one letter from a to z."))
assert_equal(state_after_letter(1, "c"),
             expected_after_round(400.0, "'c' is right on guess 2! Paid "
                                  + "Ŧ400.00."))
assert_equal(state_after_letter(4, "a"),
             expected_after_round(0.0, "Not 'a'. Out of guesses: the letter "
                                  + "was 'c'."))


def settle_trivia_answer(state: State, choice: int, is_correct: bool) -> None:
    """Grade a Trivia answer, given what the examiners decided.

    Args:
        state: The current game state; its round and money are updated.
        choice: The index of the answer picked.
        is_correct: Whether the examiners accept it (rolled elsewhere).
    """
    answer = TRIVIA_QUESTIONS[state.casino_round.number][1][choice]
    payout = trivia_payout(state.casino_round.bet, is_correct)
    if is_correct:
        verdict = "The examiners accept '"
    else:
        verdict = "The examiners reject '"
    end_casino_round(state, payout, verdict + answer + "'. Paid "
                     + format_money(payout) + ".")


def state_after_trivia(is_correct: bool) -> State:
    """Answer "Yes" to the drone question (row 4) of Trivia.

    Args:
        is_correct: Whether the examiners accept it.

    Returns:
        The State after settle_trivia_answer.
    """
    state = make_round_state(GAME_TRIVIA, 4, 0)
    settle_trivia_answer(state, 3, is_correct)
    return state


assert_equal(state_after_trivia(True),
             expected_after_round(190.0, "The examiners accept 'Yes'. Paid "
                                  + "Ŧ190.00."))
assert_equal(state_after_trivia(False),
             expected_after_round(0.0, "The examiners reject 'Yes'. Paid "
                                  + "Ŧ0.00."))


def settle_trick_answer(state: State, choice: int) -> None:
    """Grade a Trick Quiz answer.

    Args:
        state: The current game state; its round and money are updated.
        choice: The index of the answer picked.
    """
    row = TRICK_QUESTIONS[state.casino_round.number]
    payout = trick_payout(state.casino_round.bet, choice, row[2])
    if payout > 0:
        message = ("Correct! You are in the 97.5%. Paid "
                   + format_money(payout) + ".")
    else:
        message = ("Wrong: it was '" + row[1][row[2]]
                   + "'. You are in the 2.5%.")
    end_casino_round(state, payout, message)


def state_after_trick(choice: int) -> State:
    """Answer the "2 + 2 x 2" question (row 8) of the Trick Quiz.

    Args:
        choice: The index of the answer picked.

    Returns:
        The State after settle_trick_answer.
    """
    state = make_round_state(GAME_TRICK, 8, 0)
    settle_trick_answer(state, choice)
    return state


assert_equal(state_after_trick(1),
             expected_after_round(130.0, "Correct! You are in the 97.5%. "
                                  + "Paid Ŧ130.00."))
assert_equal(state_after_trick(0),
             expected_after_round(0.0, "Wrong: it was '6'. You are in the "
                                  + "2.5%."))


def next_bet_minutes(minutes: int, direction: int) -> int:
    """Move a bet one step along BET_MINUTE_STEPS.

    Args:
        minutes: The current bet in minutes of income.
        direction: 1 for a bigger bet, -1 for a smaller one.

    Returns:
        The next step, or the same one at either end of the list.
    """
    index = 0
    while (index < len(BET_MINUTE_STEPS)
           and BET_MINUTE_STEPS[index] != minutes):
        index = index + 1
    if index == len(BET_MINUTE_STEPS):
        return BET_MINUTE_STEPS[0]
    index = index + direction
    if index < 0:
        index = 0
    if index >= len(BET_MINUTE_STEPS):
        index = len(BET_MINUTE_STEPS) - 1
    return BET_MINUTE_STEPS[index]


assert_equal(next_bet_minutes(1, 1), 2)
assert_equal(next_bet_minutes(5, -1), 3)
# The ends of the list stay put.
assert_equal(next_bet_minutes(1, -1), 1)
assert_equal(next_bet_minutes(60, 1), 60)
# A value that is not a step starts over at the smallest bet.
assert_equal(next_bet_minutes(7, 1), 1)


def build_bet_controls(state: State) -> Div:
    """Build the card that sets how many minutes of income each game bets.

    Args:
        state: The current game state.

    Returns:
        A card with the bet and its ▼ and ▲ buttons.
    """
    bet_text = (str(state.bet_minutes) + " min of income = "
                + format_money(current_bet(state, state.bet_minutes)))
    return Div(build_card_head("🎲 Your Bet", []),
               Div(Button("▼ Less", "change_bet_minutes",
                          [Argument("direction", -1)]),
                   Span(bet_text, classes="item-name"),
                   Button("▲ More", "change_bet_minutes",
                          [Argument("direction", 1)]),
                   classes="button-row"),
               Div("Every game below bets this much. The amount follows "
                   + "your income when the game starts.", classes="muted"),
               classes="card")


assert_equal(build_bet_controls(make_new_state()).content[1].content[1],
             Span("1 min of income = Ŧ10.00", classes="item-name"))


def build_game_menu(state: State) -> list:
    """Build the bet card, then one card per game with its Play button.

    The bets are shown as they were when the page was drawn; a game
    always takes the bet for the income at the moment it starts.

    Args:
        state: The current game state.

    Returns:
        A list of cards.
    """
    cards = [build_bet_controls(state)]
    bet_text = format_money(current_bet(state, state.bet_minutes))
    for row in GAME_ROWS:
        cards.append(Div(build_card_head(row[1], []),
                         Div(row[2], classes="muted"),
                         Div(Button("Play for " + bet_text,
                                    "start_casino_game",
                                    [Argument("game", row[0])]),
                             classes="button-row"),
                         classes="card"))
    return cards


assert_equal(len(build_game_menu(make_new_state())), len(GAME_ROWS) + 1)


def build_typing_form(typing_round: TypingRound) -> Div:
    """Build the prompt and the box the player types into.

    Args:
        typing_round: The round in progress.

    Returns:
        A Div holding the prompt, the TextArea, and the submit button.
    """
    # ADVANCED: the "prompt" CSS class sets user-select: none, which stops
    # the browser from selecting (and so copying) the prompt's text.
    return Div(
        build_card_head("Type this exactly", []),
        Div(add_zero_width(typing_round.prompt), classes="prompt"),
        TextArea("typed_text", ""),
        Button("Submit", "submit_typing_round"),
    )


def build_answer_buttons(answers: list[str], route: str) -> Div:
    """Build one button per answer of a quiz question.

    Args:
        answers: The answers, in order.
        route: The route each button calls with its answer's index.

    Returns:
        A row of answer buttons.
    """
    buttons = []
    for index in range(len(answers)):
        buttons.append(Button(answers[index], route,
                              [Argument("choice", index)]))
    return Div(buttons, classes="button-row")


def sight_tile_classes(tile: int, odd_tile: int) -> str:
    """Pick the CSS classes for one Divine Sight tile.

    Every tile shares one color set (chosen by the odd tile's number), and
    the odd tile gets the slightly different shade.

    Args:
        tile: This tile's number.
        odd_tile: The off-color tile's number.

    Returns:
        Classes such as "sight-tile sight-3" or "sight-tile sight-3
        sight-odd".
    """
    classes = "sight-tile sight-" + str(odd_tile % GUARDIAN_PALETTES)
    if tile == odd_tile:
        classes = classes + " sight-odd"
    return classes


assert_equal(sight_tile_classes(0, 7), "sight-tile sight-3")
assert_equal(sight_tile_classes(7, 7), "sight-tile sight-3 sight-odd")


def build_sight_grid(odd_tile: int) -> Div:
    """Build the Divine Sight grid: one button per tile.

    Args:
        odd_tile: The off-color tile's number.

    Returns:
        A grid of GUARDIAN_GRID_SIZE x GUARDIAN_GRID_SIZE buttons.
    """
    tiles = []
    for tile in range(GUARDIAN_GRID_SIZE * GUARDIAN_GRID_SIZE):
        tiles.append(Button(" ", "pick_guardian_tile",
                            [Argument("tile", tile)],
                            classes=sight_tile_classes(tile, odd_tile)))
    return Div(tiles, classes="sight-grid")


assert_equal(len(build_sight_grid(7).content[0]),
             GUARDIAN_GRID_SIZE * GUARDIAN_GRID_SIZE)


def build_round_card(casino_round: CasinoRound) -> Div:
    """Build the table for the game in progress.

    Args:
        casino_round: The game in progress.

    Returns:
        A card with that game's question or controls.
    """
    if casino_round.game == GAME_GUARDIAN:
        return Div(build_card_head("🐉 Divine Sight", []),
                   Div("Pick the tile that is slightly off-color to win "
                       + "the game outright. A wrong tile deals the game "
                       + "normally.", classes="muted"),
                   build_sight_grid(casino_round.number))
    if casino_round.game == GAME_HIGHER_LOWER:
        payout = higher_lower_payout(casino_round.bet, casino_round.guesses)
        return Div(build_card_head("🃏 Higher or Lower", []),
                   Div("Card on the table: " + card_name(casino_round.number),
                       classes="prompt"),
                   Div("Right guesses: " + str(casino_round.guesses)
                       + ". Cashing out now pays " + format_money(payout)
                       + ".", classes="muted"),
                   Div(Button("Higher", "guess_higher_lower",
                              [Argument("guess", GUESS_HIGHER)]),
                       Button("Lower", "guess_higher_lower",
                              [Argument("guess", GUESS_LOWER)]),
                       Button("Cash out", "cash_out_higher_lower"),
                       classes="button-row"))
    if casino_round.game == GAME_WORDLE:
        left = len(WORDLE_MULTIPLIERS) - casino_round.guesses
        return Div(build_card_head("🔤 One-Letter Wordle", []),
                   Div("Guess the secret letter. Guesses left: " + str(left)
                       + ".", classes="muted"),
                   Div(TextBox("letter", ""),
                       Button("Guess", "guess_letter"), classes="form-row"))
    if casino_round.game == GAME_TRIVIA:
        row = TRIVIA_QUESTIONS[casino_round.number]
        return Div(build_card_head("🎓 Corporate Trivia", []),
                   Div(row[0], classes="prompt"),
                   build_answer_buttons(row[1], "answer_trivia"))
    row = TRICK_QUESTIONS[casino_round.number]
    return Div(build_card_head("🧠 97.5% Get This Right", []),
               Div(row[0], classes="prompt"),
               build_answer_buttons(row[1], "answer_trick"))


def build_casino_content(state: State) -> list:
    """Build the Casino page's content.

    The forms sit outside the live area so ticks can't erase typing.
    Shows the game in progress, or a menu of every game.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    result = Div(Div(state.last_casino_result, classes="result"),
                 classes="card narrow")
    if state.typing_round.prompt != "":
        table = [Div(build_typing_form(state.typing_round),
                     classes="card narrow")]
    elif state.casino_round.game != GAME_NONE:
        table = [Div(build_round_card(state.casino_round),
                     classes="card narrow")]
    else:
        table = [Div(build_game_menu(state), classes="dashboard")]
    return [
        Div(build_live_content(state), id="live_area"),
        Div([result] + table, classes="page"),
    ]


def world_map_data_url() -> str:
    """Read the polished map and turn it into a data URL for Image.

    A plain file path would become a link from the site's root, which
    breaks on GitHub Pages (the site lives in a subfolder). On the
    deployed site, Drafter's open fetches the file from next to the page.

    Returns:
        "data:image/svg+xml;base64," followed by the encoded file.
    """
    # ADVANCED: "rb" opens the file as raw bytes instead of text. base64
    # turns any bytes into plain letters and digits (.decode("ascii") makes
    # those bytes a str), so a whole file can be written inside a "data:"
    # URL that a browser shows like an image file.
    with open(WORLD_MAP_PATH, "rb") as map_file:
        data = map_file.read()
    return ("data:image/svg+xml;base64,"
            + base64.b64encode(data).decode("ascii"))


assert_equal(world_map_data_url()[:26], "data:image/svg+xml;base64,")


def build_world_map() -> Image:
    """Build the map picture, scaled to the width of its card.

    Returns:
        An Image of the polished world map.
    """
    return Image(world_map_data_url(), classes="world-map",
                 alt="Map of Libra, Tokorovka, and Khamere")


def build_location_list() -> Div:
    """Describe every starting location's upside and consequence.

    Returns:
        One line per location.
    """
    lines = []
    for row in LOCATION_ROWS:
        lines.append(Div(Span(row[1] + " " + row[0], classes="fx"),
                         Span(" " + row[2] + " Later: " + row[3]),
                         classes="location-row"))
    return Div(lines)


assert_equal(len(build_location_list().content[0]), len(LOCATION_ROWS))


def build_start_content(state: State) -> list:
    """Build the start page, removing any clock from an earlier game.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    return [
        # ADVANCED: RemovePersistent stops the persistent Clock with this id,
        # so a new game never has two clocks ticking at once.
        RemovePersistent(GAME_CLOCK_ID),
        Div(Div(
            Header("Untitled Warehouse Inc.", 1),
            build_world_map(),
            Div("Every empire starts with a warehouse. Where is yours, and "
                + "what is it called?", classes="muted"),
            build_location_list(),
            Div("Starting location",
                SelectBox("start_location", location_names(),
                          LOCATION_CAPITAL), classes="form-row"),
            Div("Company name", TextBox("company_name", state.company_name),
                classes="form-row"),
            Button("Open for Business", "start_game"),
            classes="card start",
        ), classes="page"),
    ]


def build_game_clock(state: State) -> Clock:
    """Build the game's one persistent Clock.

    Args:
        state: The current game state.

    Returns:
        A hidden Clock that calls the tick route.
    """
    # ADVANCED: A Clock calls a route repeatedly. persistent=True keeps it
    # running across page changes, so only start_game should ever add it.
    return Clock(tick_interval(state), "tick", show=False, persistent=True,
                 id=GAME_CLOCK_ID)


def build_clock_swap(state: State) -> list:
    """Replace the running Clock with one that uses the current tick length.

    Used when the tick length changes (speed research, debug tools). The
    old Clock is removed before the new one starts, so exactly one Clock
    is ever ticking.

    Args:
        state: The current game state.

    Returns:
        The RemovePersistent marker followed by a new Clock.
    """
    return [RemovePersistent(GAME_CLOCK_ID), build_game_clock(state)]


assert_equal(build_clock_swap(make_new_state()),
             [RemovePersistent(GAME_CLOCK_ID),
              build_game_clock(make_new_state())])


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@route
def index(state: State) -> Page:
    """Show the start page where the player names their company.

    Args:
        state: The current game state.

    Returns:
        The start page.
    """
    return Page(state, build_start_content(state))


assert_equal(index(make_new_state()),
             Page(make_new_state(), build_start_content(make_new_state())))


@route
def start_game(state: State, company_name: str,
               start_location: str) -> Page:
    """Save the company name and location, start the Clock, and show the
    company page.

    Args:
        state: The current game state.
        company_name: The name typed into the TextBox.
        start_location: The location chosen in the SelectBox.

    Returns:
        The company page, including the game's Clock.
    """
    state.company_name = clean_company_name(company_name)
    apply_start_location(state, start_location)
    send_email(state, EMAIL_WELCOME)
    return Page(state, [build_game_clock(state)]
                + build_company_content(state))


assert_equal(start_game(make_new_state(), "  Boxes ", LOCATION_PORT),
             Page(expected_after_named_start(),
                  [build_game_clock(expected_after_named_start())]
                  + build_company_content(expected_after_named_start())))


@route
def company_page(state: State) -> Page:
    """Show the main company dashboard.

    Args:
        state: The current game state.

    Returns:
        The company page, without a Clock.
    """
    state.current_page = PAGE_COMPANY
    return Page(state, build_company_content(state))


assert_equal(company_page(make_new_state()).state.current_page,
             make_new_state().current_page)


@route
def business_page(state: State) -> Page:
    """Show the goods and policy choices.

    Args:
        state: The current game state.

    Returns:
        The Business page.
    """
    state.current_page = PAGE_BUSINESS
    return Page(state, build_business_content(state))


assert_equal(business_page(make_new_state()).state.current_page,
             make_business_state().current_page)


# ADVANCED: "= False" gives a parameter a default value. A goods type that
# is locked or sanctioned has no CheckBox on the page, so the browser sends
# no value for it, and Drafter uses the default instead.
@route
def save_goods(state: State, sell_household: bool = False,
               sell_canned_food: bool = False,
               sell_electronics: bool = False,
               sell_war_supplies: bool = False,
               sell_imported_luxuries: bool = False,
               sell_body_armor: bool = False,
               sell_drone_parts: bool = False) -> Page:
    """Save which goods types the company sells.

    Args:
        state: The current game state.
        sell_household: Whether Household Goods is checked.
        sell_canned_food: Whether Canned Food is checked.
        sell_electronics: Whether Electronics is checked.
        sell_war_supplies: Whether War Supplies is checked.
        sell_imported_luxuries: Whether Imported Luxuries is checked.
        sell_body_armor: Whether Body Armor is checked.
        sell_drone_parts: Whether Drone Components is checked.

    Returns:
        The refreshed Business page.
    """
    set_goods_choices(state,
                      [sell_household, sell_canned_food, sell_electronics,
                       sell_war_supplies, sell_imported_luxuries,
                       sell_body_armor, sell_drone_parts])
    state.sells_war_supplies = state.goods_types[3].is_selling
    return business_page(state)


assert_equal(save_goods(
    make_war_state(), False, False, False, True).state.goods_types,
             expected_after_selling_war_supplies().goods_types)
assert_equal(save_goods(
    make_war_state(), False, False, False, True).state.sells_war_supplies,
             True)
# In peacetime, War Supplies stays locked.
assert_equal(save_goods(
    make_new_state(), False, False, False, True).state.sells_war_supplies,
             False)
# Imported Luxuries stays unsold until Import Licenses is researched.
assert_equal(save_goods(make_new_state(), False, False, False, False,
                        True).state.current_page,
             make_business_state().current_page)
assert_equal(save_goods(make_finished_research_state(4), False, False, False,
                        False, True).state.goods_types,
             expected_after_luxuries().goods_types)
# During the war, sanctioned Electronics can't be sold.
assert_equal(save_goods(make_war_state(), False, False, True,
                        False).state.goods_types[2].is_selling, False)


@route
def save_policies(state: State, unpaid_overtime: bool = False,
                  aggressive_upselling: bool = False,
                  route_quotas: bool = False,
                  gig_reclassification: bool = False,
                  price_gouging: bool = False,
                  draft_dodgers: bool = False) -> Page:
    """Save which corporate policies are active.

    Hidden (locked) policies send no CheckBox, so every one defaults to
    False.

    Args:
        state: The current game state.
        unpaid_overtime: Whether Unpaid Overtime is checked.
        aggressive_upselling: Whether Aggressive Upselling is checked.
        route_quotas: Whether Algorithmic Route Quotas is checked.
        gig_reclassification: Whether Gig Worker Reclassification is
            checked.
        price_gouging: Whether Wartime Price Gouging is checked.
        draft_dodgers: Whether Hire Draft Dodgers is checked.

    Returns:
        The refreshed Business page.
    """
    set_policy_choices(state.policies,
                       [unpaid_overtime, aggressive_upselling, route_quotas,
                        gig_reclassification, price_gouging, draft_dodgers],
                       state.buy_items, state.research)
    return business_page(state)


assert_equal(save_policies(
    make_new_state(), True, False, False).state.policies,
             expected_after_overtime().policies)
# The locked policy stays off until the unlock item is bought.
assert_equal(save_policies(
    make_new_state(), False, False, True).state.current_page,
             make_business_state().current_page)
assert_equal(save_policies(
    make_unlocked_state(), False, False, True).state.policies,
             expected_after_quotas().policies)
# Gig Worker Reclassification needs Labor Relations Consultancy first.
assert_equal(save_policies(
    make_new_state(), False, False, False, True).state.current_page,
             make_business_state().current_page)
assert_equal(save_policies(make_finished_research_state(5), False, False,
                           False, True).state.policies,
             expected_after_gig_policy().policies)
# Wartime Price Gouging needs Dynamic Goods Pricing first.
assert_equal(save_policies(make_new_state(), False, False, False, False,
                           True).state.current_page,
             make_business_state().current_page)


@route
def war_victory_page(state: State) -> Page:
    """Show the victory page with a summary of the war.

    Args:
        state: The current game state.

    Returns:
        The victory page.
    """
    state.current_page = PAGE_WAR_REPORT
    return Page(state, build_war_report_content(state, True))


assert_equal(war_victory_page(make_finished_war_state(True)),
             Page(make_report_view_state(True),
                  build_war_report_content(
                      make_report_view_state(True), True)))


@route
def war_defeat_page(state: State) -> Page:
    """Show the defeat page with a summary of the war.

    Args:
        state: The current game state.

    Returns:
        The defeat page.
    """
    state.current_page = PAGE_WAR_REPORT
    return Page(state, build_war_report_content(state, False))


assert_equal(war_defeat_page(make_finished_war_state(False)),
             Page(make_report_view_state(False),
                  build_war_report_content(make_report_view_state(False),
                                           False)))


@route
def war_page(state: State) -> Page:
    """Show the War page: the battle board, briefing, and defense shop.

    After the war, it shows the victory or defeat page instead (with
    the Wave 31 checklist), and after Wave 31 the ending screen.

    Args:
        state: The current game state.

    Returns:
        The War page.
    """
    if state.game_phase == PHASE_ENDED:
        return ending_page(state)
    if state.game_phase == PHASE_WAR_OVER:
        if state.war_won:
            return war_victory_page(state)
        return war_defeat_page(state)
    state.current_page = PAGE_WAR
    return Page(state, build_war_content(state))


assert_equal(war_page(make_war_state()).state.current_page,
             make_war_view_state().current_page)
# After the war, the War page shows the right report.
assert_equal(war_page(make_finished_war_state(True)),
             war_victory_page(make_finished_war_state(True)))
assert_equal(war_page(make_finished_war_state(False)),
             war_defeat_page(make_finished_war_state(False)))


@route
def ending_page(state: State) -> Page:
    """Show the ending screen with the game's stats.

    Args:
        state: The current game state.

    Returns:
        The ending page.
    """
    state.current_page = PAGE_WAR_REPORT
    return Page(state, build_ending_content(state))


assert_equal(ending_page(make_ended_state(ENDING_LOST)),
             Page(make_ended_view_state(ENDING_LOST),
                  build_ending_content(make_ended_view_state(ENDING_LOST))))
# After Wave 31, the War page shows the ending.
assert_equal(war_page(make_ended_state(ENDING_WON)),
             ending_page(make_ended_state(ENDING_WON)))


@route
def start_final_wave(state: State) -> Page:
    """Start Wave 31 if every requirement is met.

    Uses randomness (begin_final_wave rolls the attackers), so only the
    refusal is tested.

    Args:
        state: The current game state.

    Returns:
        The refreshed War page.
    """
    if is_final_wave_ready(state):
        begin_final_wave(state)
    return war_page(state)


# Requirements not met: the report page is shown again, unchanged.
assert_equal(start_final_wave(make_finished_war_state(True)),
             war_victory_page(make_finished_war_state(True)))


@route
def inbox_page(state: State) -> Page:
    """Show the Inbox: the list of emails the company has received.

    Args:
        state: The current game state.

    Returns:
        The Inbox page.
    """
    state.current_page = PAGE_INBOX
    return Page(state, build_inbox_content(state))


assert_equal(inbox_page(state_after_emails([EMAIL_WELCOME, EMAIL_RESEARCH])),
             Page(make_inbox_state(),
                  build_inbox_content(make_inbox_state())))


@route
def open_email(state: State, email_index: int) -> Page:
    """Open one email and mark it as read.

    Args:
        state: The current game state.
        email_index: The email's position in state.inbox.

    Returns:
        The page showing that email, or the Inbox if there is no such
        email.
    """
    if not can_open_email(state.inbox, email_index):
        return inbox_page(state)
    email = state.inbox[email_index]
    email.is_read = True
    state.current_page = PAGE_EMAIL
    return Page(state, build_email_content(state, email))


assert_equal(open_email(make_inbox_state(), 1),
             Page(expected_after_opening_welcome(),
                  build_email_content(
                      expected_after_opening_welcome(),
                      expected_after_opening_welcome().inbox[1])))
# No email at that position: the Inbox is shown and nothing is marked read.
assert_equal(open_email(make_inbox_state(), 5),
             Page(make_inbox_state(),
                  build_inbox_content(make_inbox_state())))
# Opening the briefing lets the first wave start.
assert_equal(is_email_unread(open_email(make_unbriefed_war_state(),
                                        0).state.inbox, EMAIL_FIRST_WAVE),
             False)


@route
def buy_defense(state: State, defense_index: int) -> Page:
    """Buy one unit of air defense if the player can afford it.

    Args:
        state: The current game state.
        defense_index: The equipment's position in state.defenses.

    Returns:
        The refreshed War page.
    """
    if can_buy_defense(state, defense_index):
        defense = state.defenses[defense_index]
        state.money = state.money - defense.cost
        defense.owned = defense.owned + 1
        if defense.is_foreign:
            change_opinion(state, -OPINION_LOSS_PER_FOREIGN_DEFENSE)
    return war_page(state)


assert_equal(buy_defense(make_rich_war_state(), 0).state.money,
             expected_after_buying_manpads().money)
assert_equal(buy_defense(make_rich_war_state(), 0).state.defenses,
             expected_after_buying_manpads().defenses)
# Too poor: nothing changes.
assert_equal(buy_defense(make_war_state(), 0).state.current_page,
             make_war_view_state().current_page)
# A foreign MANPADS costs Government opinion.
assert_equal(buy_defense(make_rich_war_state(), 1).state.government_opinion,
             STARTING_OPINION - OPINION_LOSS_PER_FOREIGN_DEFENSE)


@route
def start_next_wave(state: State) -> Page:
    """Start the stored next wave, if nothing stops it (see wave_blocker).

    Args:
        state: The current game state.

    Returns:
        The refreshed War page.
    """
    if wave_blocker(state) == "":
        start_wave(state)
    return war_page(state)


assert_equal(start_next_wave(
    make_boss_ready_state(CONTRIBUTION_GATES[0])).state,
             expected_after_starting_boss())
# Not enough war goods for the boss wave: nothing changes.
assert_equal(start_next_wave(make_boss_ready_state(0)).state.current_page,
             make_boss_view_state().current_page)


@route
def research_page(state: State) -> Page:
    """Show the Research page, a sub-page of Business.

    Args:
        state: The current game state.

    Returns:
        The Research page.
    """
    state.current_page = PAGE_RESEARCH
    return Page(state, build_research_content(state))


assert_equal(research_page(make_research_state()).state.current_page,
             make_research_state().current_page)


@route
def buy_research(state: State, research_index: int) -> Page:
    """Complete a research project if it is available and affordable.

    Args:
        state: The current game state.
        research_index: The project's position in state.research.

    Returns:
        The refreshed Research page. If the research made the tick faster,
        the page also replaces the Clock (build_clock_swap).
    """
    speed_before = state.speed_level
    policies_before = policy_unlock_flags(state)
    if can_buy_research(state, research_index):
        complete_research(state, research_index)
        announce_new_policies(state, policies_before)
    state.current_page = PAGE_RESEARCH
    if state.speed_level != speed_before:
        return Page(state, build_clock_swap(state)
                    + build_research_content(state))
    return Page(state, build_research_content(state))


assert_equal(buy_research(make_research_state(), 0).state.money,
             expected_after_lean_procurement().money)
assert_equal(buy_research(make_research_state(), 0).state.research,
             expected_after_lean_procurement().research)
# Too poor: nothing changes.
assert_equal(buy_research(make_poor_research_state(), 0).state.money,
             make_poor_research_state().money)
# Not unlocked yet (the Unboxing Program needs 15000 earned): no change.
assert_equal(buy_research(make_research_state(), 7).state.money,
             make_research_state().money)
# Speed research also swaps the Clock for a faster one.
assert_equal(buy_research(make_planning_state(), 22),
             Page(expected_after_planning(),
                  build_clock_swap(expected_after_planning())
                  + build_research_content(expected_after_planning())))


def can_make_contribution(state: State) -> bool:
    """Check whether a patriotic contribution can be made right now.

    Args:
        state: The current game state.

    Returns:
        True if the opinion can still rise and the player can afford it
        (keeping enough money to restock an empty warehouse).
    """
    cost = contribution_cost(state.contributions_made)
    return (state.government_opinion < MAX_OPINION
            and safe_money_required(cost, state.goods_in_stock)
            <= state.money)


assert_equal(can_make_contribution(make_contribution_state()), True)
assert_equal(can_make_contribution(make_beloved_state()), False)
assert_equal(can_make_contribution(make_new_state()), False)


@route
def make_contribution(state: State) -> Page:
    """Pay a patriotic contribution to raise the Government's opinion.

    Args:
        state: The current game state.

    Returns:
        The refreshed Business page.
    """
    if can_make_contribution(state):
        state.money = state.money - contribution_cost(
            state.contributions_made)
        state.contributions_made = state.contributions_made + 1
        change_opinion(state, OPINION_PER_CONTRIBUTION)
        state.news_feed = add_news(state.news_feed, CONTRIBUTION_NEWS)
    return business_page(state)


assert_equal(make_contribution(make_contribution_state()).state.money,
             expected_after_contribution().money)
assert_equal(make_contribution(
    make_contribution_state()).state.government_opinion,
             expected_after_contribution().government_opinion)
# Opinion is already at its best: nothing is paid.
assert_equal(make_contribution(make_beloved_state()).state.money,
             make_beloved_state().money)


@route
def toggle_government_supply(state: State) -> Page:
    """Start or stop supplying the Government from stock.

    It can only be switched on after the Pellucia Re-Export Corridor.

    Args:
        state: The current game state.

    Returns:
        The refreshed Business page.
    """
    if is_research_done(state.research, PARALLEL_IMPORTS):
        state.supplies_government = not state.supplies_government
    return business_page(state)


assert_equal(toggle_government_supply(
    make_workaround_state()).state.supplies_government, True)
assert_equal(toggle_government_supply(
    make_supplier_state(10)).state.supplies_government, False)
# Without the Pellucia Re-Export Corridor, nothing changes.
assert_equal(toggle_government_supply(
    make_war_state()).state.supplies_government, False)


@route
def acquisitions_page(state: State) -> Page:
    """Show the Acquisitions page, a sub-page of Business.

    Args:
        state: The current game state.

    Returns:
        The Acquisitions page.
    """
    state.current_page = PAGE_ACQUISITIONS
    return Page(state, build_acquisitions_content(state))


assert_equal(acquisitions_page(make_acquisitions_state()).state.current_page,
             make_acquisitions_state().current_page)


@route
def buy_company(state: State, company_index: int) -> Page:
    """Acquire a company if it is for sale and affordable.

    Args:
        state: The current game state.
        company_index: The company's position in state.companies.

    Returns:
        The refreshed Acquisitions page.
    """
    if can_buy_company(state, company_index):
        acquire_company(state, company_index)
    return acquisitions_page(state)


assert_equal(buy_company(make_acquisitions_state(), 0).state.money,
             expected_after_buying_cleanex().money)
assert_equal(buy_company(make_acquisitions_state(), 0).state.companies,
             expected_after_buying_cleanex().companies)
# Too expensive (Granit Arms Works costs 15000): nothing changes.
assert_equal(buy_company(make_acquisitions_state(), 3).state.money,
             make_acquisitions_state().money)
# Rescuing Bronik raises opinion and sends the Government's warning.
assert_equal(buy_company(make_bailout_state(), 5).state.money,
             expected_after_buying_bronik().money)
assert_equal(buy_company(make_bailout_state(), 5).state.companies,
             expected_after_buying_bronik().companies)
# Already owned: it can't be bought (or paid for) twice.
assert_equal(buy_company(expected_after_buying_cleanex(), 0).state.money,
             expected_after_buying_cleanex().money)


@route
def artifacts_page(state: State) -> Page:
    """Show the expeditions, the artifact grid, and owned artifacts.

    Args:
        state: The current game state.

    Returns:
        The Artifacts page.
    """
    state.current_page = PAGE_ARTIFACTS
    return Page(state, build_artifacts_content(state))


assert_equal(artifacts_page(make_artifact_state()).state.current_page,
             make_artifacts_view_state().current_page)


@route
def organize_page(state: State) -> Page:
    """Show one SelectBox per grid slot.

    Args:
        state: The current game state.

    Returns:
        The Organize page.
    """
    state.current_page = PAGE_ORGANIZE
    return Page(state, build_organize_content(state))


assert_equal(organize_page(make_artifact_state()),
             Page(make_organize_view_state(),
                  build_organize_content(make_organize_view_state())))


@route
def run_expedition(state: State, count: int) -> Page:
    """Pay for a batch of expeditions and collect what they find.

    The batch shrinks to the artifacts still left to find, and nothing
    is bought once every artifact is owned.

    Uses randomness when the batch is bought, so only the paths that roll
    nothing (can't afford it, nothing left) have unit tests.

    Args:
        state: The current game state.
        count: How many expeditions to buy.

    Returns:
        The refreshed Artifacts page.
    """
    count = expedition_batch_size(state.owned_artifacts, count)
    if count > 0 and can_afford_expedition(state, count):
        state.money = state.money - expedition_batch_cost(
            state.expeditions_bought, count)
        state.expeditions_bought = state.expeditions_bought + count
        collect_expedition_finds(state, count)
    return artifacts_page(state)


# The artifact test State has no money for 100 expeditions: nothing changes.
assert_equal(run_expedition(make_artifact_state(), 100).state.current_page,
             make_artifacts_view_state().current_page)


def make_complete_collection_state() -> State:
    """Build a rich Artifacts page State that owns every artifact.

    Returns:
        A State with plenty of money and the whole catalog owned.
    """
    state = make_artifacts_view_state()
    state.money = 1000000.0
    state.owned_artifacts = own_every_artifact()
    return state


# Every artifact is owned, so nothing is bought even with money to spare.
assert_equal(run_expedition(make_complete_collection_state(), 1).state.money,
             make_complete_collection_state().money)


@route
def save_artifact_grid(state: State, slot_1: str, slot_2: str, slot_3: str,
                       slot_4: str, slot_5: str, slot_6: str, slot_7: str,
                       slot_8: str, slot_9: str, slot_10: str, slot_11: str,
                       slot_12: str) -> Page:
    """Save which owned artifact sits in each grid slot.

    Args:
        state: The current game state.
        slot_1: The label chosen for slot 1.
        slot_2: The label chosen for slot 2.
        slot_3: The label chosen for slot 3.
        slot_4: The label chosen for slot 4.
        slot_5: The label chosen for slot 5.
        slot_6: The label chosen for slot 6.
        slot_7: The label chosen for slot 7.
        slot_8: The label chosen for slot 8.
        slot_9: The label chosen for slot 9.
        slot_10: The label chosen for slot 10.
        slot_11: The label chosen for slot 11.
        slot_12: The label chosen for slot 12.

    Returns:
        The refreshed Artifacts page.
    """
    place_artifacts(state.owned_artifacts,
                    [slot_1, slot_2, slot_3, slot_4, slot_5, slot_6, slot_7,
                     slot_8, slot_9, slot_10, slot_11, slot_12])
    return artifacts_page(state)


assert_equal(save_artifact_grid(make_artifact_state(), EMPTY_SLOT, EMPTY_SLOT,
                                EMPTY_SLOT, EMPTY_SLOT, EMPTY_SLOT, EMPTY_SLOT,
                                EMPTY_SLOT, EMPTY_SLOT, EMPTY_SLOT, EMPTY_SLOT,
                                EMPTY_SLOT, "A Beta").state.owned_artifacts,
             expected_after_moving_beta().owned_artifacts)


@route
def casino_page(state: State) -> Page:
    """Show the casino's game menu or the game in progress.

    Args:
        state: The current game state.

    Returns:
        The Casino page.
    """
    state.current_page = PAGE_CASINO
    return Page(state, build_casino_content(state))


assert_equal(casino_page(make_new_state()).state.current_page,
             make_casino_view_state("").current_page)
# Coming back during a round must show that same round.
assert_equal(casino_page(make_typing_state()).state.current_page,
             make_typing_state().current_page)


@route
def start_casino_game(state: State, game: str) -> Page:
    """Bet State.bet_minutes of income and start a casino game.

    With the Divine Guardians of the Eastern Wind placed, the Divine
    Sight screen opens first. Both that and dealing a game use
    randomness, so only the refused bets, which roll nothing, are tested.

    Args:
        state: The current game state.
        game: One of the GAME_ constants.

    Returns:
        The refreshed Casino page.
    """
    bet = current_bet(state, state.bet_minutes)
    refusal = bet_refusal(state, bet)
    if refusal != "":
        state.last_casino_result = refusal
    elif has_placed_ability(state.owned_artifacts, ABILITY_CASINO_WIN):
        begin_divine_sight(state, game, bet, roll_guardian_tile())
    else:
        begin_casino_game(state, game, bet)
    return casino_page(state)


def make_broke_casino_state() -> State:
    """Build a Casino page State with too little money for any bet.

    Returns:
        A new-game State on the Casino page with Ŧ5.
    """
    state = make_casino_view_state("")
    state.money = 5.0
    return state


def expected_broke_refusal() -> State:
    """Build the broke Casino State after its bet was refused.

    Returns:
        The broke State showing INVALID_BET_MESSAGE.
    """
    state = make_broke_casino_state()
    state.last_casino_result = INVALID_BET_MESSAGE
    return state


# The Ŧ10 bet is over 80% of Ŧ5.
assert_equal(start_casino_game(make_broke_casino_state(),
                               GAME_TRIVIA).state.last_casino_result,
             expected_broke_refusal().last_casino_result)
# A second start during a round changes nothing but the message.
assert_equal(start_casino_game(make_round_state(GAME_WORDLE, 2, 0),
                               GAME_TRICK).state.last_casino_result,
             expected_wordle(0, BUSY_MESSAGE).last_casino_result)


@route
def change_bet_minutes(state: State, direction: int) -> Page:
    """Make every casino game's bet one step bigger or smaller.

    Args:
        state: The current game state.
        direction: 1 for a bigger bet, -1 for a smaller one.

    Returns:
        The refreshed Casino page.
    """
    state.bet_minutes = next_bet_minutes(state.bet_minutes, direction)
    return casino_page(state)


assert_equal(change_bet_minutes(make_casino_view_state(""),
                                1).state.bet_minutes, 2)
assert_equal(change_bet_minutes(make_casino_view_state(""),
                                -1).state.bet_minutes, 1)


@route
def pick_guardian_tile(state: State, tile: int) -> Page:
    """Pick a tile on the Divine Sight screen.

    The off-color tile wins the game (pay_guardian_win). A wrong tile
    deals the chosen game normally, which uses randomness, so only the
    right tile and the "no sight open" paths are tested.

    Args:
        state: The current game state.
        tile: The tile number that was clicked.

    Returns:
        The refreshed Casino page.
    """
    if state.casino_round.game == GAME_GUARDIAN:
        bet = state.casino_round.bet
        game = state.guardian_game
        is_right = tile == state.casino_round.number
        state.casino_round = make_no_casino_round()
        state.guardian_game = GAME_NONE
        if is_right:
            pay_guardian_win(state, bet)
        elif bet_refusal(state, bet) != "":
            state.last_casino_result = INVALID_BET_MESSAGE
        else:
            begin_casino_game(state, game, bet)
            state.last_casino_result = GUARDIAN_MISS_TEXT
    return casino_page(state)


# Tile 7 is the odd one: the game is won and the table is cleared.
assert_equal(pick_guardian_tile(state_after_sight_opens(), 7).state.money,
             state_after_guardian_win().money)
assert_equal(pick_guardian_tile(state_after_sight_opens(),
                                7).state.casino_round,
             make_no_casino_round())
# With no Divine Sight open, a stray pick changes nothing.
assert_equal(pick_guardian_tile(make_casino_view_state(""), 7).state.money,
             STARTING_MONEY)


@route
def submit_typing_round(state: State, typed_text: str) -> Page:
    """Score the typing test and pay out the winnings.

    Reads the real clock (current_time), so only the "no round running"
    path is tested here; the scoring is tested below settle_typing_round.

    Args:
        state: The current game state.
        typed_text: What the player typed.

    Returns:
        The refreshed Casino page.
    """
    if state.typing_round.prompt != "":
        settle_typing_round(state, typed_text, current_time())
    return casino_page(state)


# With no round running, a stray submit changes nothing.
assert_equal(submit_typing_round(
    make_casino_view_state(""), "hello").state.money,
             make_casino_view_state("").money)


@route
def guess_higher_lower(state: State, guess: str) -> Page:
    """Guess whether the next card is higher or lower.

    Draws a random card, so only the "no game running" path is tested
    here; the guess itself is tested below settle_higher_lower.

    Args:
        state: The current game state.
        guess: GUESS_HIGHER or GUESS_LOWER.

    Returns:
        The refreshed Casino page.
    """
    if state.casino_round.game == GAME_HIGHER_LOWER:
        settle_higher_lower(state, guess, roll_card())
    return casino_page(state)


assert_equal(guess_higher_lower(make_casino_view_state(""),
                                GUESS_HIGHER).state.money,
             make_casino_view_state("").money)


@route
def cash_out_higher_lower(state: State) -> Page:
    """Leave Higher or Lower and collect the winnings so far.

    Args:
        state: The current game state.

    Returns:
        The refreshed Casino page.
    """
    casino_round = state.casino_round
    if casino_round.game == GAME_HIGHER_LOWER:
        payout = higher_lower_payout(casino_round.bet, casino_round.guesses)
        end_casino_round(state, payout, "Cashed out after "
                         + str(casino_round.guesses) + " right guesses. Paid "
                         + format_money(payout) + ".")
    return casino_page(state)


assert_equal(cash_out_higher_lower(
    make_round_state(GAME_HIGHER_LOWER, 7, 2)).state,
             expected_after_round(
                 200.0, "Cashed out after 2 right guesses. Paid Ŧ200.00."))


@route
def guess_letter(state: State, letter: str) -> Page:
    """Guess the secret letter of One-Letter Wordle.

    Args:
        state: The current game state.
        letter: The text typed in the letter TextBox.

    Returns:
        The refreshed Casino page.
    """
    if state.casino_round.game == GAME_WORDLE:
        settle_letter_guess(state, letter)
    return casino_page(state)


assert_equal(guess_letter(
    make_round_state(GAME_WORDLE, 2, 0), "m").state.casino_round,
             expected_wordle(
                 1, "Not 'm': the letter is earlier. 4 guesses left."
             ).casino_round)
assert_equal(guess_letter(
    make_round_state(GAME_WORDLE, 2, 0), "m").state.last_casino_result,
             expected_wordle(
                 1, "Not 'm': the letter is earlier. 4 guesses left."
             ).last_casino_result)


@route
def answer_trivia(state: State, choice: int) -> Page:
    """Answer the Trivia question; the examiners grade it at random.

    Uses randomness, so only the "no game running" path is tested here;
    the grading is tested below settle_trivia_answer.

    Args:
        state: The current game state.
        choice: The index of the answer picked.

    Returns:
        The refreshed Casino page.
    """
    if state.casino_round.game == GAME_TRIVIA:
        settle_trivia_answer(state, choice, roll_trivia_correct())
    return casino_page(state)


assert_equal(answer_trivia(make_casino_view_state(""), 0).state.money,
             make_casino_view_state("").money)


@route
def answer_trick(state: State, choice: int) -> Page:
    """Answer the Trick Quiz question.

    Args:
        state: The current game state.
        choice: The index of the answer picked.

    Returns:
        The refreshed Casino page.
    """
    if state.casino_round.game == GAME_TRICK:
        settle_trick_answer(state, choice)
    return casino_page(state)


assert_equal(answer_trick(make_round_state(GAME_TRICK, 8, 0), 1).state.money,
             expected_after_round(
                 130.0, "Correct! You are in the 97.5%. Paid Ŧ130.00."
             ).money)
assert_equal(answer_trick(
    make_round_state(GAME_TRICK, 8, 0), 1).state.casino_round,
             expected_after_round(
                 130.0, "Correct! You are in the 97.5%. Paid Ŧ130.00."
             ).casino_round)


@route
def set_stocking_mode(state: State, mode: str) -> Page:
    """Choose whether stocking only restocks or fills the warehouse.

    Args:
        state: The current game state.
        mode: STOCKING_STOCKPILE to stockpile, anything else to restock
            normally.

    Returns:
        The refreshed company page.
    """
    state.stockpile_mode = mode == STOCKING_STOCKPILE
    return company_page(state)


assert_equal(set_stocking_mode(
    make_new_state(), STOCKING_STOCKPILE).state.stockpile_mode,
             make_stockpile_state().stockpile_mode)
assert_equal(set_stocking_mode(
    make_stockpile_state(), STOCKING_NORMAL).state.stockpile_mode,
             make_new_state().stockpile_mode)


@route
def set_buy_amount(state: State, amount: int) -> Page:
    """Choose how many units one Buy click purchases.

    Args:
        state: The current game state.
        amount: The new buy amount.

    Returns:
        The refreshed company page.
    """
    state.buy_amount = amount
    return company_page(state)


assert_equal(set_buy_amount(make_new_state(), 10).state.buy_amount,
             expected_with_buy_amount(10).buy_amount)


@route
def buy_item(state: State, item_index: int) -> Page:
    """Buy the current amount of an item if the whole batch is affordable.

    Buying foreign-made items during the war lowers the Government's
    opinion.

    Args:
        state: The current game state.
        item_index: The item's position in state.buy_items.

    Returns:
        The refreshed company page.
    """
    if not is_valid_index(item_index, len(state.buy_items)):
        return company_page(state)
    item = state.buy_items[item_index]
    quantity = purchase_quantity(item, state.buy_amount)
    policies_before = policy_unlock_flags(state)
    if can_afford(item, quantity, state.money, state.goods_in_stock):
        state.money = state.money - batch_cost(item, quantity)
        item.owned = item.owned + quantity
        change_opinion(state, -foreign_purchase_opinion_loss(
            item, quantity, state.game_phase))
        announce_new_policies(state, policies_before)
    return company_page(state)


assert_equal(buy_item(make_new_state(), 1).state.money,
             expected_after_buying_courier().money)
assert_equal(buy_item(make_new_state(), 1).state.buy_items,
             expected_after_buying_courier().buy_items)
assert_equal(buy_item(make_broke_state(), 1).state.money,
             make_broke_state().money)
# No item at that position: nothing changes.
assert_equal(buy_item(make_new_state(), 99).state.money,
             make_new_state().money)
assert_equal(buy_item(make_nearly_stranded_state(), 1).state.money,
             make_nearly_stranded_state().money)


@route
def raise_markup(state: State) -> Page:
    """Raise the markup by one step.

    Args:
        state: The current game state.

    Returns:
        The refreshed company page.
    """
    state.markup = change_markup(state.markup, MARKUP_STEP)
    return company_page(state)


assert_equal(raise_markup(make_new_state()).state.markup,
             expected_with_markup(1.6).markup)


@route
def lower_markup(state: State) -> Page:
    """Lower the markup by one step.

    Args:
        state: The current game state.

    Returns:
        The refreshed company page.
    """
    state.markup = change_markup(state.markup, -MARKUP_STEP)
    return company_page(state)


assert_equal(lower_markup(make_new_state()).state.markup,
             expected_with_markup(1.4).markup)


# ---------------------------------------------------------------------------
# Debug: shortcuts for demos (hidden when DEBUG_TOOLS is False)
# ---------------------------------------------------------------------------

def debug_ensure_war(state: State) -> None:
    """Start the war if it hasn't started, and skip the briefing.

    Args:
        state: The game state to update.
    """
    if state.game_phase == PHASE_PEACE:
        start_war(state)
    skip_briefing(state)


def debug_start_wave(state: State, waves_before: int) -> None:
    """Start the war if needed and start a wave right now.

    Args:
        state: The game state to update.
        waves_before: Skip ahead so this many waves count as started
            (0 = just start the next wave). Never goes backwards.
    """
    debug_ensure_war(state)
    if state.game_phase == PHASE_WAR and not is_wave_active(state):
        if waves_before > state.wave_number:
            state.wave_number = waves_before
            generate_next_wave(state)
        start_wave(state)


def debug_end_war(state: State, is_victory: bool) -> None:
    """End the war right now with the chosen outcome.

    Args:
        state: The game state to update.
        is_victory: Whether the war should be won.
    """
    debug_ensure_war(state)
    if state.game_phase == PHASE_WAR:
        state.war_won = is_victory
        if is_victory:
            state.waves_defended = WAVE_COUNT
        state.wave_number = WAVE_COUNT
        finish_war(state)


def debug_ready_finale(state: State) -> None:
    """End the war (won) if needed and meet every Wave 31 requirement.

    Args:
        state: The game state to update.
    """
    if state.game_phase == PHASE_PEACE or state.game_phase == PHASE_WAR:
        debug_end_war(state, True)
    if state.game_phase != PHASE_WAR_OVER:
        return
    state.finale_ms = max(state.finale_ms, FINALE_EMAIL_TIMES[-1][0])
    run_finale_lead_up(state, 0)
    state.war_contribution = max(state.war_contribution,
                                 contribution_gate(FINAL_WAVE))
    for project in state.research:
        if project.name == PRIVATE_SECURITY:
            project.is_done = True
    for sector in [SECTOR_BANK, SECTOR_MEDIA]:
        if not owns_sector(state.companies, sector):
            for company in state.companies:
                if company.sector == sector and not owns_sector(
                        state.companies, sector):
                    company.is_owned = True


def debug_unlock_everything(state: State) -> None:
    """Reveal every peacetime feature at once, without their emails.

    Args:
        state: The game state to update.
    """
    for row in FEATURE_ROWS:
        if row[0] != FEATURE_WAR and not is_unlocked(state, row[0]):
            state.unlocked_features.append(row[0])


def debug_start_event(state: State) -> None:
    """Start a random event right now, skipping its warning.

    Uses randomness (roll_list_item) to choose the event.

    Args:
        state: The game state to update.
    """
    schedule_event(state, roll_list_item(event_pool(state.game_phase)))
    begin_event(state)


def apply_debug_jump(state: State, target: str) -> State:
    """Move the game forward to a point that is useful for a demo.

    Args:
        state: The game state to update.
        target: One of the DEBUG_JUMP_ constants.

    Returns:
        The updated State (a brand new one for DEBUG_JUMP_PEACE).
    """
    if target == DEBUG_JUMP_PEACE:
        new_state = make_new_state()
        new_state.company_name = state.company_name
        return new_state
    if target == DEBUG_JUMP_RESEARCH:
        state.total_earned = max(state.total_earned, DEBUG_RESEARCH_EARNED)
    elif target == DEBUG_JUMP_WAR:
        if state.game_phase == PHASE_PEACE:
            start_war(state)
    elif target == DEBUG_JUMP_THREAT and state.game_phase == PHASE_WAR:
        state.threat = MAX_THREAT - 1
    elif target == DEBUG_JUMP_WAVE:
        debug_start_wave(state, 0)
    elif target == DEBUG_JUMP_BOSS:
        debug_start_wave(state, BOSS_WAVE_EVERY - 1)
    elif target == DEBUG_JUMP_LAST:
        debug_start_wave(state, WAVE_COUNT - 1)
    elif target == DEBUG_JUMP_WIN or target == DEBUG_JUMP_LOSE:
        debug_end_war(state, target == DEBUG_JUMP_WIN)
    elif target == DEBUG_JUMP_CONFISCATION:
        confiscate(state)
    elif target == DEBUG_JUMP_OPINION:
        change_opinion(state, DEBUG_OPINION_AMOUNT)
    elif target == DEBUG_JUMP_UNLOCK:
        debug_unlock_everything(state)
    elif target == DEBUG_JUMP_EVENT:
        debug_start_event(state)
    elif target == DEBUG_JUMP_FINALE:
        debug_ready_finale(state)
    elif target == DEBUG_JUMP_CONTRIBUTION:
        state.war_contribution = max(state.war_contribution,
                                     next_contribution_gate(
                                         state.wave_number))
    return state


assert_equal(apply_debug_jump(make_war_state(), DEBUG_JUMP_PEACE),
             make_new_state())
assert_equal(apply_debug_jump(make_new_state(),
                              DEBUG_JUMP_RESEARCH).total_earned,
             DEBUG_RESEARCH_EARNED)
assert_equal(apply_debug_jump(make_new_state(), DEBUG_JUMP_WAR).game_phase,
             PHASE_WAR)
assert_equal(apply_debug_jump(make_war_state(), DEBUG_JUMP_THREAT).threat,
             MAX_THREAT - 1)
assert_equal(apply_debug_jump(make_war_state(),
                              DEBUG_JUMP_CONTRIBUTION).war_contribution,
             CONTRIBUTION_GATES[0])
assert_equal(is_final_wave_ready(apply_debug_jump(make_war_state(),
                                                  DEBUG_JUMP_FINALE)), True)
assert_equal(apply_debug_jump(make_new_state(), DEBUG_JUMP_WAVE).wave_number,
             1)
assert_equal(apply_debug_jump(make_war_state(), DEBUG_JUMP_BOSS).wave_number,
             BOSS_WAVE_EVERY)
assert_equal(apply_debug_jump(make_war_state(), DEBUG_JUMP_LAST).wave_number,
             WAVE_COUNT)
assert_equal(apply_debug_jump(make_new_state(), DEBUG_JUMP_WIN).news_feed[0],
             WAR_WON_NEWS)
assert_equal(apply_debug_jump(make_war_state(), DEBUG_JUMP_LOSE).game_phase,
             PHASE_WAR_OVER)
assert_equal(apply_debug_jump(make_new_state(),
                              DEBUG_JUMP_OPINION).government_opinion,
             min(MAX_OPINION, STARTING_OPINION + DEBUG_OPINION_AMOUNT))
assert_equal(apply_debug_jump(make_new_state(),
                              DEBUG_JUMP_CONFISCATION).inbox[0].key,
             EMAIL_CONFISCATION)
assert_equal(len(apply_debug_jump(make_new_state(),
                                  DEBUG_JUMP_UNLOCK).unlocked_features),
             len(FEATURE_ROWS) - 1)
assert_equal(apply_debug_jump(make_new_state(),
                              DEBUG_JUMP_EVENT).event.warning_ms_left, 0)
assert_equal(apply_debug_jump(make_new_state(), DEBUG_JUMP_EVENT).event.key
             in event_pool(PHASE_PEACE), True)


def build_debug_card() -> Div:
    """Build the card of debug buttons.

    Returns:
        A card with money buttons and phase jump buttons.
    """
    money_buttons = []
    for amount in DEBUG_MONEY_AMOUNTS:
        money_buttons.append(Button("+" + format_money(amount),
                                    "debug_add_money",
                                    [Argument("amount", amount)]))
    speed_buttons = []
    for level, interval_ms in enumerate(TICK_SPEED_LEVELS_MS):
        speed_buttons.append(Button(str(interval_ms / 1000) + " s",
                                    "debug_set_speed",
                                    [Argument("level", level)]))
    return Div(
        build_card_head("🐞 Debug Tools", []),
        Div("Shortcuts for demos. Set DEBUG_TOOLS = False to hide this page.",
            classes="muted"),
        Header("Add money", 3),
        Div(money_buttons, classes="button-row"),
        Header("Jump ahead", 3),
        Div(Button("Restart in peace", "debug_jump",
                   [Argument("target", DEBUG_JUMP_PEACE)]),
            Button("Unlock peacetime research", "debug_jump",
                   [Argument("target", DEBUG_JUMP_RESEARCH)]),
            Button("Start the war", "debug_jump",
                   [Argument("target", DEBUG_JUMP_WAR)]),
            Button("Fill threat meter", "debug_jump",
                   [Argument("target", DEBUG_JUMP_THREAT)]),
            Button("Start next wave now", "debug_jump",
                   [Argument("target", DEBUG_JUMP_WAVE)]),
            Button("Skip to boss wave " + str(BOSS_WAVE_EVERY), "debug_jump",
                   [Argument("target", DEBUG_JUMP_BOSS)]),
            Button("Skip to the last wave", "debug_jump",
                   [Argument("target", DEBUG_JUMP_LAST)]),
            Button("End the war (win)", "debug_jump",
                   [Argument("target", DEBUG_JUMP_WIN)]),
            Button("End the war (lose)", "debug_jump",
                   [Argument("target", DEBUG_JUMP_LOSE)]),
            Button("Run a confiscation now", "debug_jump",
                   [Argument("target", DEBUG_JUMP_CONFISCATION)]),
            Button("+" + str(round(DEBUG_OPINION_AMOUNT)) + " Gov. opinion",
                   "debug_jump", [Argument("target", DEBUG_JUMP_OPINION)]),
            Button("Unlock everything", "debug_jump",
                   [Argument("target", DEBUG_JUMP_UNLOCK)]),
            Button("Trigger an event now", "debug_jump",
                   [Argument("target", DEBUG_JUMP_EVENT)]),
            Button("Reach the next contribution gate", "debug_jump",
                   [Argument("target", DEBUG_JUMP_CONTRIBUTION)]),
            Button("Jump to Wave 31 (requirements met)", "debug_jump",
                   [Argument("target", DEBUG_JUMP_FINALE)]),
            classes="button-row"),
        Header("Tick speed", 3),
        Div(speed_buttons, classes="button-row"),
        classes="card narrow",
    )


def build_debug_content(state: State) -> list:
    """Build the Debug page's content.

    The buttons sit outside the live area so ticks can't swallow a click.

    Args:
        state: The current game state.

    Returns:
        A list of the page's components.
    """
    return [Div(build_live_content(state), id="live_area"),
            Div(build_debug_card(), classes="page")]


@route
def debug_page(state: State) -> Page:
    """Show the Debug page.

    Args:
        state: The current game state.

    Returns:
        The Debug page.
    """
    state.current_page = PAGE_DEBUG
    return Page(state, build_debug_content(state))


assert_equal(debug_page(make_new_state()).state.current_page,
             make_debug_state().current_page)


@route
def debug_add_money(state: State, amount: int) -> Page:
    """Add money for demos (it does not count toward lifetime earnings).

    Args:
        state: The current game state.
        amount: The money to add.

    Returns:
        The refreshed Debug page.
    """
    state.money = state.money + amount
    return debug_page(state)


assert_equal(debug_add_money(make_new_state(), 10000).state.money,
             STARTING_MONEY + 10000)


@route
def debug_jump(state: State, target: str) -> Page:
    """Jump the game ahead for demos.

    Args:
        state: The current game state.
        target: One of the DEBUG_JUMP_ constants.

    Returns:
        The Debug page for the updated game. It replaces the Clock, since
        a restart can change the tick length.
    """
    state = apply_debug_jump(state, target)
    state.current_page = PAGE_DEBUG
    return Page(state, build_clock_swap(state) + build_debug_content(state))


assert_equal(debug_jump(make_war_state(), DEBUG_JUMP_PEACE),
             Page(make_debug_state(), build_clock_swap(make_debug_state())
                  + build_debug_content(make_debug_state())))
assert_equal(debug_jump(make_new_state(), DEBUG_JUMP_WAR).state.game_phase,
             PHASE_WAR)


@route
def debug_set_speed(state: State, level: int) -> Page:
    """Set the tick speed level for testing, and swap the Clock to match.

    Args:
        state: The current game state.
        level: A position in TICK_SPEED_LEVELS_MS.

    Returns:
        The Debug page, with a Clock that uses the new tick length.
    """
    if is_valid_index(level, len(TICK_SPEED_LEVELS_MS)):
        state.speed_level = level
    state.current_page = PAGE_DEBUG
    return Page(state, build_clock_swap(state) + build_debug_content(state))


assert_equal(debug_set_speed(make_new_state(), 3).state.speed_level, 3)
assert_equal(debug_set_speed(make_new_state(), 3).content[0],
             RemovePersistent(GAME_CLOCK_ID))
# A level that doesn't exist is ignored.
assert_equal(debug_set_speed(make_new_state(), 99).state.speed_level, 0)


@route
def tick(state: State) -> Fragment:
    """Run one game tick and refresh only the live part of the page.

    Uses randomness through run_strikes, run_events, and run_flavor_news,
    but with no strike risk and their timers far from running out (as in
    a new game) the result is predictable, so the tests use such States.

    Args:
        state: The current game state.

    Returns:
        A Fragment that replaces #live_numbers or, if the buttons or news
        changed, all of #live_area.
    """
    interval_ms = tick_interval(state)
    state.play_ms = state.play_ms + interval_ms
    run_strikes(state)
    run_stocking(state)
    run_government_supply(state)
    run_selling(state)
    state.peak_income = max(state.peak_income, state.income_last_tick)
    run_war_economy(state, interval_ms)
    run_policy_opinion_drain(state, interval_ms)
    run_company_upkeep(state, interval_ms)
    run_loyalty_drift(state)
    run_reveals(state)
    run_events(state, interval_ms)
    run_flavor_news(state, interval_ms)
    run_email_triggers(state)
    state.tick_count = state.tick_count + 1
    new_signature = controls_signature(state)
    # ADVANCED: A Fragment replaces one element instead of rebuilding the
    # whole page, which keeps the Clock from being restarted. Replacing a
    # button mid-click loses the click, so most ticks target only the
    # button-free #live_numbers. #live_area is redrawn when buttons change.
    if new_signature == state.controls_signature:
        return Fragment(state, build_live_numbers(state),
                        target="#live_numbers")
    state.controls_signature = new_signature
    return Fragment(state, build_live_content(state), target="#live_area")


assert_equal(tick(make_new_state()),
             Fragment(expected_after_first_tick(),
                      build_live_content(expected_after_first_tick()),
                      target="#live_area"))


# When no button changes, the tick must leave the buttons alone.
assert_equal(tick(make_settled_state()),
             Fragment(expected_after_first_tick(),
                      build_live_numbers(expected_after_first_tick()),
                      target="#live_numbers"))


# On the Business page, the tick must refresh only the top bar.
assert_equal(tick(make_business_state()),
             Fragment(expected_business_tick(),
                      [build_top_bar(expected_business_tick())],
                      target="#live_area"))

start_server(make_new_state())
