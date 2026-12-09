# -*- coding: utf-8 -*-
# Genererer index.html for Star Wars D6 GM-screen.
import html, os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heroes as H

E = html.escape

def table(rows, head=None, cls="", firstcol=True):
    """rows: list av lister. En rad som er en streng = gruppe-overskrift."""
    out = ['<table class="%s">' % cls]
    if head:
        out.append('<thead><tr>' + ''.join('<th>%s</th>' % E(h) for h in head) + '</tr></thead>')
    out.append('<tbody>')
    n = len(head) if head else max(len(r) for r in rows if not isinstance(r, str))
    for r in rows:
        if isinstance(r, str):
            out.append('<tr class="grp"><td colspan="%d">%s</td></tr>' % (n, E(r)))
        else:
            cells = []
            for i, c in enumerate(r):
                cells.append('<td%s>%s</td>' % (' class="num"' if i > 0 else '', E(str(c))))
            out.append('<tr>' + ''.join(cells) + '</tr>')
    out.append('</tbody></table>')
    return '\n'.join(out)

def card(title, body, note=None, cls=""):
    s = '<div class="card %s"><h3>%s</h3>%s' % (cls, E(title), body)
    if note:
        s += '<p class="note">%s</p>' % note
    return s + '</div>'

def section(id_, cards):
    return '<section id="p-%s" class="page"><div class="cards">%s</div></section>' % (id_, '\n'.join(cards))

# ------------------------------------------------------------------ VANSKELIGHET
diff = card("Difficulty Number", table([
    ["Very Easy", 5], ["Easy", 10], ["Moderate", 15], ["Difficult", 20], ["Very Difficult", 30],
    "Combat (range)",
    ["Point-Blank", 5], ["Short", 10], ["Medium", 15], ["Long", 20],
]))

know = card("Knowledge", table([
    "Specific knowledge",
    ["Everyone Knows", 5], ["Common Knowledge", 10], ["No Secret, Not Widely Known", 15],
    ["Specialized Knowledge", 20], ["Expert Knowledge", 30],
    "General knowledge",
    ["Pretty Ignorant", 5], ["Knows a Little", 10], ["Broad General Knowledge", 15],
    ["Specific, Detailed Knowledge", 20], ["Truly Comprehensive", 30],
]))

mods = card("Skill & Attribute modifiers", table([
    ["Running", "-1D"], ["Crawling", "-1D"], ["Wounded", "-1D"],
    ["Multiple declared actions", "-1D *"], ["Using a Reaction skill", "-1D **"],
    ["Setting blaster on Stun", "-1D"], ["Drawing a weapon", "-1D"],
]), note="* per action after the first &nbsp; ** extra each time. Does not affect Strength rolls for damage.")

firemod = card("Fire modifiers (optional)", table([
    ["Target Prone", "+5"], ["Target Protected", "+5"],
    "Terrain",
    ["Light Cover", "+1"], ["Medium Cover", "+2"], ["Heavy Cover", "+5"],
    ["Aperture adjacent to firer", "+1"], ["Door (otherwise)", "+2"],
    ["Window (otherwise)", "+4"], ["Slit (otherwise)", "+6"],
    "Target size",
    ["< 1 cm", "+20"], ["1 - 10 cm", "+10"], ["11 - 100 cm", "+5"], ["101 cm - 1 m", "+2"],
    ["1 - 3 m", "–"], ["3 - 10 m", "-5"], ["10 - 100 m", "-10"], ["100 m +", "-20"],
]), cls="tall")

move = card("Movement (optional)", table([
    ["Turning 45°", "1"], ["Falling down", "0"], ["Standing up", "4"],
    "Terrain (move multiplier)",
    ["Light Cover", "x1½"], ["Medium Cover", "x2"], ["Heavy Cover", "x3"],
    ["Door", "+1"], ["Window", "+4"], ["Slit", "impassable"],
    "Gravity",
    ["Heavy", "x2"], ["Very Light", "x½"], ["Variable field", "x1½"],
]))

# ------------------------------------------------------------------ KAMP
weap = card("Weapon chart", table([
    ["hold-out blaster", "3D+1", "3-4", "5-8", "9-12", "300"],
    ["sporting blaster", "3D+1", "3-10", "11-30", "31-120", "300"],
    ["blaster pistol", "4D", "3-10", "11-30", "31-120", "500"],
    ["heavy blaster pistol", "5D", "3-7", "8-25", "26-50", "750"],
    ["hunting blaster", "4D", "3-30", "31-100", "101-300", "500"],
    ["blaster rifle", "5D", "3-30", "31-100", "101-300", "1000"],
    ["blaster carbine", "5D", "3-25", "26-60", "61-250", "900"],
    ["repeating blaster", "6D", "3-50", "51-120", "121-300", "2000"],
    ["medium repeat blaster", "7D", "3-60", "61-150", "151-400", "3000"],
    ["heavy repeat blaster", "8D", "3-75", "76-200", "201-500", "5000"],
    ["stun pistol", "3D stun", "\u2013", "\u2013", "\u2013", "200"],
    ["riot gun", "8D stun", "\u2013", "\u2013", "\u2013", "750"],
    "Archaic",
    ["crossbow", "2D+2", "3-10", "11-30", "31-50", "200"],
    ["longbow", "2D+2", "3-10", "11-30", "31-100", "200"],
    ["black-powder pistol", "2D+2", "3-4", "5-8", "9-12", "200"],
    ["musket", "3D", "3-10", "11-30", "31-100", "250"],
    ["rifle", "3D+1", "3-30", "31-100", "101-300", "300"],
    ["slugthrower", "3D", "\u2013", "\u2013", "\u2013", "275"],
    ["submachinegun", "4D", "3-10", "11-50", "51-100", "600"],
    ["Wookiee bowcaster", "4D", "3-10", "11-30", "31-50", "900"],
], head=["Weapon", "Damage", "Short", "Medium", "Long", "Cost"]),
    note="Range in metres. Under 3 m = point-blank. Cost in credits.", cls="wide")

gren = card("Grenades", table([
    ["grenade", "", "3-7", "8-20", "21-40"],
    ["  hitting (diff.)", "", "3-4", "5-6", "7-10"],
    ["  damage", "5D *", "4D", "3D", "2D"],
    ["thermal detonator", "", "3-4", "5-7", "8-12"],
    ["  hitting (diff.)", "", "3-8", "9-12", "13-20"],
    ["  damage", "10D *", "8D", "5D", "2D"],
], head=["", "Damage", "Short", "Medium", "Long"]), note="* Damage at point-blank range.")

melee = card("Melee weapons", table([
    ["hands", "STR", 5, "\u2013"], ["staff / club", "STR+1D", 5, "15"], ["gaderffii", "STR+1D", 5, "50"],
    ["knife \u2020", "STR+1", 5, "25"], ["hatchet \u2020", "STR+2", 10, "35"], ["bayonet \u2020", "STR+1D", 10, "75"],
    ["spear", "STR+1D+1", 10, "60"], ["vibroaxe", "STR+2D", 15, "500"], ["vibroblade", "STR+1D+2", 15, "250"],
    ["vibrobayonet", "STR+1D+2", 10, "300"], ["force pike", "STR+2D", 15, "500"], ["lightsaber", "5D *", 20, "\u2013"],
], head=["Weapon", "Damage", "Difficulty", "Cost"]), note="* Characters with the control skill add their skill code to the damage. \u2020 With self-sharpening sheath.")

dmg = card("Damage summary", table([
    ["DR < SR", "stun", "lightly damaged (-1D shields / ionized)"],
    ["DR ≥ SR", "wound", "heavily damaged"],
    ["DR ≥ 2×SR", "incapacitate", "severely damaged"],
    ["DR ≥ 3×SR", "mortal wound", "destroyed"],
], head=["", "Personal", "Ship"]), note="DR = damage roll, SR = target's strength (ship: hull) roll.", cls="left")

armor = card("Armor", table([
    ["Stormtrooper armor / armored spacesuit", "1D", "2500"], ["Bounty hunter armor", "1D", "2500"],
    ["Protective helmet", "+1", "300"], ["Protective vest", "+1", "300"],
], head=["Type", "Code", "Cost"]), note="Added to STR against damage, subtracted from DEX and all DEX skills.")

scatter = card("Grenade scatter", """
<table class="scatter"><tbody>
<tr><td>6 ↖</td><td>1 ↑</td><td>2 ↗</td></tr>
<tr><td>5 ←</td><td class="tgt">TARGET</td><td>3 →</td></tr>
<tr><td></td><td>4 ↓</td><td></td></tr>
</tbody></table>
<p class="note">Die roll = direction (1 = in the throwing direction, past the target). Roll the distance in metres by range: Short 1D, Medium 2D, Long 3D.</p>""")

gmod = card("Grenade modifiers (optional)", table([
    "Apertures",
    ["Through door, not adjacent", "+2"], ["Through window/slit, not adjacent", "+5"],
    "Terrain",
    ["Target adjacent to wall", "-2"], ["Target in heavy cover", "+2"], ["No line of sight", "+5"],
    "Gravity",
    ["Unfamiliar with local", "+2"], ["Variable gravity field", "+5"], ["From rotating object", "+10"],
    "Damage",
    ["Other side of door/window", "-1D"], ["Other side of slit", "-2D"],
    ["Area enclosed", "+1D"], ["Area in vacuum", "-1D"],
], head=["", "Mod"]), cls="tall")

stun = card("Stun damage", table([
    ["DR < STR", "no effect"],
    ["DR > STR", "-1D"],
    ["DR > 2×STR", "-2D"],
    ["DR > 3×STR", "unconscious"],
], head=["Damage roll", "Effect"]), note="DR = stun damage roll, STR = target's Strength roll.", cls="left")

fall = card("Falling & collisions", table([
    ["Fall (m)", "3-6", "7-12", "13-18", "19-30", "31-50", "51+"],
    ["Collision (km/h)", "5-10", "11-20", "21-50", "51-100", "101-200", "201+"],
    ["Damage", "3D", "4D", "5D", "6D", "8D", "10D"],
]), note="Also roll the victim's Strength.", cls="wide small")

# ------------------------------------------------------------------ HELSE & FORCE
heal = card("Healing", table([
    "Medpac (difficulty)",
    ["Wounded", 10], ["Incapacitated", 15], ["Mortally Wounded", 20],
    "Rejuve tank",
    ["Wounded", "2D hours"], ["Incapacitated", "2D days"], ["Mortally Wounded", "2D weeks"],
]), cls="")

nat = card("Natural healing (Strength roll)", table([
    "Wounded",
    ["2-6", "incapacitated"], ["7-11", "no change"], ["12+", "healed"],
    "Incapacitated",
    ["2-8", "dead"], ["9-13", "no change"], ["14+", "wounded"],
]))

fprox = card("Force: Proximity", table([
    ["Physical contact", "–"], ["Line of sight, not touching", "+2"],
    ["Not in sight, 1-100 m", "+5"], ["101 m - 10 km", "+7"], ["11 - 1000 km", "+10"],
    ["Same planet, > 1000 km", "+15"], ["Same system, other planet", "+20 *"],
    ["Other star system", "+30 *"],
]), note="* Farseeing only.")

frel = card("Force: Relationship", table([
    ["Close relatives", "–"], ["Close friends", "+2"], ["Friends", "+5"],
    ["Acquaintances", "+7"], ["Slight acquaintances", "+10"], ["Met once", "+12"],
    ["Know by reputation", "+15"], ["Complete strangers", "+20"],
    ["Strangers, different species", "+30"],
]))

# ------------------------------------------------------------------ ROMFART
astro = card("Astrogation chart", table([
    "Duration (days)",
    ["Major trade route", 3], ["Commonly travelled", 7], ["Lightly travelled", 14],
    ["Infrequently travelled", 21], ["Last travelled > 3 yrs ago", 30], ["Never travelled", "30+"],
    "Modifiers",
    ["Gas cloud", "+1-14 days"], ["Star cluster / asteroid field", "+1-14 days"],
    ["Hyperdrive ×½ / ×2", "time ×½ / ×2"],
    "Difficulty",
    ["Standard journey", 15], ["No nav computer", 30], ["Hasty entry", "× 2"],
    ["Light damage", "+5"], ["Heavy damage", "+10"],
    ["Each extra hour taken", "-1"], ["Each hour saved", "+1"],
]), cls="tall")

mish = card("Astrogation mishap (2D)", table([
    ["2-3", "Hyperdrive cut-out – damage sustained"], ["4", "Radiation fluctuations"],
    ["5-6", "Hyperdrive cut-out – no damage"], ["7", "Off course"], ["8", "Mynocks"],
    ["9-10", "Close call"], ["11-12", "Collision – heavy damage"],
]), cls="left")

sysdmg = card("Starship system damage (1D)", table([
    ["1", "Ion Drives – cannot move"],
    ["2", "Nav Computer – astrogation 30 (not 15)"],
    ["3", "Hyperdrives – no hyperspace"],
    ["4", "Weapon system – one weapon (GM's choice) out"],
    ["5", "Shields – no shield rolls"],
    ["6", "Lateral Thrusters – maneuverability = 0"],
]), cls="left", note="A severely damaged ship that takes heavy damage again: a random system is out until repaired.")

fuel = card("Fuel consumption (1 Mark IV cell)", table([
    ["Entering hyperspace", "1 cell"], ["Every 4 hours in hyperspace", "1 cell"],
    ["Month of realspace ops", "1 cell"], ["Hour of combat maneuvers", "1 cell"],
    ["Hour of atmospheric flight", "1 cell"],
]), note="Leaving hyperspace is free. A stock light freighter carries 50 cells.")

gaz_h = ["", "Yavin", "Tatooine", "Endor", "Dantooine", "Dagobah", "Corellia", "Bespin"]
gaz_rows = [
    ["Alderaan", 12, 7, 18, 13, 30, 6, 8],
    ["Bespin", 22, 16, 32, 22, 27, 6, ""],
    ["Corellian*", 14, 4, 17, 12, 31, "", ""],
    ["Dagobah", 30, 28, 25, 32, "", "", ""],
    ["Dantooine", 10, 20, 21, "", "", "", ""],
    ["Endor", 31, 24, "", "", "", "", ""],
    ["Tatooine", 22, "", "", "", "", "", ""],
]
gaz = card("Astrogation gazetteer (days, standard journey)", table(gaz_rows, head=gaz_h), note="*Corellian system.", cls="wide small")

minos_names = ["Adarlon", "Karideph", "Mestra", "Yelsain", "Pergitor", "Gesaril", "Travnin", "Quockra", "Eliad", "Shesharile"]
minos_d = [
    ["X", 65, 40, 20, 55, 45, 15, 30, 75, 55],
    [65, "X", 80, 105, 20, 10, 60, 40, 70, 35],
    [40, 80, "X", 40, 25, 60, 40, 55, 15, 10],
    [20, 105, 40, "X", 75, 90, 15, 55, 35, 65],
    [55, 20, 25, 75, "X", 40, 60, 85, 30, 40],
    [45, 10, 60, 90, 40, "X", 70, 40, 80, 25],
    [15, 60, 40, 15, 60, 70, "X", 15, 60, 10],
    [30, 40, 55, 55, 85, 40, 15, "X", 70, 35],
    [75, 70, 15, 35, 30, 80, 60, 70, "X", 45],
    [55, 35, 10, 65, 40, 25, 10, 35, 45, "X"],
]
minos = card("Minos Cluster – distance (hours at ×1)", table(
    [[minos_names[i]] + minos_d[i] for i in range(10)],
    head=[""] + [n[:5] + "." if len(n) > 6 else n for n in minos_names]),
    note="Hours at hyperdrive ×1. Multiply the time by the multiplier: ×½ (Falcon) halves it, ×2 doubles it.", cls="wide small")

# ------------------------------------------------------------------ HANDEL
barg_cols = ["1-4", "5-8", "9-12", "13-16", "17-20", "21-24", "25-28", "29-32", "33-36", "37-40", "41-44", "45-49", "50+"]
barg_rows = [
    ["1-4", "Even", "+2%", "+4%", "+6%", "+8%", "+10%"],
    ["5-8", "-2%", "Even", "+2%", "+4%", "+6%", "+8%", "+10%"],
    ["9-12", "-4%", "-2%", "Even", "+2%", "+4%", "+6%", "+8%", "+10%"],
    ["13-16", "-6%", "-4%", "-2%", "Even", "+2%", "+4%", "+6%", "+8%", "+10%"],
    ["17-20", "-8%", "-6%", "-4%", "-2%", "Even", "+2%", "+4%", "+6%", "+8%", "+10%"],
    ["21-24", "-10%", "-8%", "-6%", "-4%", "-2%", "Even", "+2%", "+4%", "+6%", "+8%", "+10%"],
    ["25-28", "", "-10%", "-8%", "-6%", "-4%", "-2%", "Even", "+2%", "+4%", "+6%", "+8%", "+10%"],
    ["29-32", "", "", "-10%", "-8%", "-6%", "-4%", "-2%", "Even", "+2%", "+4%", "+6%", "+8%", "+10%"],
    ["33-36", "", "", "", "-10%", "-8%", "-6%", "-4%", "-2%", "Even", "+2%", "+4%", "+6%", "+8%"],
    ["37-40", "", "", "", "", "-10%", "-8%", "-6%", "-4%", "-2%", "Even", "+2%", "+4%", "+6%"],
    ["41-44", "", "", "", "", "", "-10%", "-8%", "-6%", "-4%", "-2%", "Even", "+2%", "+4%"],
    ["45-49", "", "", "", "", "", "", "-10%", "-8%", "-6%", "-4%", "-2%", "Even", "+2%"],
    ["50+", "", "", "", "", "", "", "", "-10%", "-8%", "-6%", "-4%", "-2%", "Even"],
]
# Rader i boka er avkortet venstre-/høyrejustert; vi pakker dem ut etter posisjon.
def barg_expand():
    # buyer-rad i: første kolonne med verdi starter ved max(0, i-6)
    out = []
    for i, r in enumerate(barg_rows):
        vals = [v for v in r[1:] if v != ""]
        start = max(0, i - 5)
        cells = [""] * 13
        for k, v in enumerate(vals):
            cells[start + k] = v
        out.append([r[0]] + cells)
    return out
bargain = card("Bargain table (buyer's roll ↓ / seller's roll →)", table(
    barg_expand(), head=["Buyer"] + barg_cols), note="Percentage adjustment of the base price.", cls="wide small bargain")

sd_rows = [
    "Low Tech",
    ["Supply", "M/3300", "H/3135", "H/3135", "M/3300", "L/3465", "L/3465"],
    ["Demand", "H/3465", "VH/3630", "M/3300", "M/3300", "L/3135", "L/3135"],
    "Mid Tech",
    ["Supply", "–", "–", "M/5400", "H/5130", "H/5130", "M/5400"],
    ["Demand", "VL/4860", "L/5130", "H/5670", "M/5400", "M/5400", "L/5130"],
    "High Tech",
    ["Supply", "–", "–", "–", "–", "M/6000", "H/5700"],
    ["Demand", "VL/5400", "VL/5400", "M/6000", "H/6300", "M/6000", "L/5700"],
    "Metals",
    ["Supply", "–", "–", "L/2520", "M/2400", "H/2280", "VH/2160"],
    ["Demand", "L/2280", "M/2400", "VH/2640", "H/2520", "H/2520", "M/2400"],
    "Minerals",
    ["Supply", "VL/1650", "L/1575", "L/1575", "M/1500", "M/1500", "M/1500"],
    ["Demand", "VL/1350", "L/1425", "VH/1650", "H/1575", "M/1500", "L/1425"],
    "Luxuries",
    ["Supply", "VL/110%", "L/105%", "L/105%", "M/100%", "H/95%", "VH/90%"],
    ["Demand", "M/100%", "M/100%", "M/100%", "M/100%", "M/100%", "M/100%"],
    "Foodstuffs",
    ["Supply", "L/1890", "M/1800", "H/1710", "M/1800", "L/1890", "M/1800"],
    ["Demand", "H/1890", "M/1800", "M/1800", "M/1800", "M/1800", "L/1710"],
    "Medicine",
    ["Supply", "VL/4620", "VL/4620", "L/4410", "M/4200", "H/3990", "H/3990"],
    ["Demand", "M/4200", "H/4410", "H/4410", "M/4200", "M/4200", "L/3990"],
]
supdem = card("Supply & demand (level / price per ton)", table(
    sd_rows, head=["", "Stone", "Feudal", "Industr.", "Atomic", "Info.", "Space"]),
    note="VL/L/M/H/VH = very low … very high. Number = base credits per ton for that tech level.", cls="wide small")

bs = card("Buying/selling difficulty & price", table([
    "Supply (finding cargo)",
    ["Very High", "Very Easy", "90%"], ["High", "Easy", "95%"], ["Moderate", "Moderate", "100%"],
    ["Low", "Difficult", "105%"], ["Very Low", "Very Difficult", "110%"],
    "Demand (finding a buyer)",
    ["Very High", "Very Easy", "110%"], ["High", "Easy", "105%"], ["Moderate", "Moderate", "100%"],
    ["Low", "Difficult", "95%"], ["Very Low", "Very Difficult", "90%"],
], head=["", "Difficulty", "Base price"]), cls="left")

base = card("Base cost & weight", table([
    ["Low Tech", "2", "3300"], ["Mid Tech", "1", "5400"], ["High Tech", ".5", "6000"],
    ["Metals", "10", "2400"], ["Minerals", "5", "1500"], ["Foodstuffs", ".5", "1800"],
    ["Medicine", ".5", "4200"],
], head=["Item", "Tons / m³", "Credits / ton"]))

lux = card("Luxury goods", table([
    ["Gold", "20", "140,000"], ["Silver", "10", "20,000"], ["Spice", ".5", "2,700"], ["Ryll", "1", "35,000"],
], head=["Good", "Tons / m³", "Credits / ton"]))

bm = card("Black market contact", table([
    "Base difficulty",
    ["Large population", "Very Easy"], ["Considerable", "Easy"], ["Normal", "Moderate"],
    ["Small", "Difficult"], ["Tiny", "Very Difficult"],
    "Modifiers",
    ["Light / no Imperial presence", "-2"], ["Heavy Imperial presence", "+2"],
    ["Loose/corrupt government", "-2"], ["Repressive government", "+2"],
]))

bmp = card("Black market prices", table([
    ["Legal", "x2", "x.5"], ["Fee", "x3", "x1.5"], ["Restricted", "x4", "x2"], ["Illegal", "x5", "x2.5"],
], head=["Status", "Marketeer sells at", "Marketeer buys at"]))

# ------------------------------------------------------------------ PRISER



# Equipment Cost Chart ("Player Information", Campaign Pack charts 40004-60). Costs in credits.
eq_heavy = card("Heavy weapons & explosives", table([
    "Heavy weapons (vehicle damage)",
    ["Light laser cannon", "5000", "4D"], ["Medium laser cannon", "7500", "5D"], ["Heavy laser cannon", "10000", "6D"],
    ["Light ion cannon", "14000", "7D"], ["Proton torpedo system", "2000", "–"], ["Proton torpedoes", "500", "9D"],
    ["Concussion missile system", "1500", "–"], ["Concussion missiles", "750", "8D"],
    "Explosives",
    ["Grenades", "200", "5D"], ["Grenade launcher", "500", "–"], ["Personnel mine", "500", "5D"],
    ["Vehicle mine", "750", "8D (vehicle)"], ["Explosive charge", "100", "1D"], ["Standard detonator", "50", "–"],
    ["Timer fuse", "50", "–"], ["Remote fuse", "100", "–"], ["Thermal detonator", "2000", "10D"],
], head=["Item", "Cost", "Damage"]))
eq_cloth = card("Clothing & suits", table([
    ["Work clothes", "100"], ["Casual clothes", "75"], ["Business clothes", "75"], ["Formal clothes", "100"],
    ["Local uniform", "150"], ["Flame-proof suit", "200"], ["Exposure suit (general)", "300"], ["Exposure suit (arid)", "400"],
    ["Thermal suit (cold weather)", "400"], ["Sub-zero parka", "250"], ["High-G suit", "400"], ["Wet suit", "400"],
    ["Air tanks", "100"], ["Oxygen reprocessor (or other gas)", "300"], ["Miniature life-support system", "1000"],
    ["Space suit (emergency)", "1000"], ["Space suit (utility)", "1500"], ["Space suit (high quality)", "2000"],
], head=["Item", "Cost"]))
eq_tools = card("Tools & survival", table([
    "Tools",
    ["Power scanner", "150"], ["Hydrospanner", "50"], ["Beam drill", "50"], ["Fusion cutter", "75"], ["Worklight", "25"],
    ["Plasma welder", "50"], ["Vibropick", "50"], ["Vibrosaw", "75"], ["Power prybar", "30"], ["Tool harness", "10"],
    ["Computer / droid / vehicle / security tool kit", "200"],
    "Survival tents",
    ["Single-person", "200"], ["Two-person", "400"], ["Four-person", "600"], ["Six-person", "800"],
], head=["Item", "Cost"]))
eq_droid = card("Medical, droids & comms", table([
    "Medical",
    ["Medpac", "100"], ["Bacta tank", "3000"], ["Medicines", "100"],
    "Droids",
    ["First-degree droid", "5000"], ["Second-degree droid", "4000"], ["Third-degree droid", "3000"],
    ["Fourth-degree droid", "2000"], ["Fifth-degree droid", "1000"], ["R2 unit (astromech)", "1000"], ["3PO unit (protocol)", "2000"],
    "Droid equipment",
    ["Restraining bolt", "25"], ["Control device", "100"], ["Repair / overhaul / memory wipe", "50-500"],
    "Communication",
    ["Standard comlink", "200"], ["Subspace radio (small)", "500"], ["Subspace radio (large)", "1000"],
], head=["Item", "Cost"]))
eq_misc = card("Miscellaneous", table([
    ["Syntherope", "2"], ["Sleeping bag", "15"], ["Glow rod (flashlight)", "10"], ["Rations", "200"],
    ["Ammo bandolier", "100"], ["Chronometer", "25"], ["Flares", "5"], ["Macrobinoculars", "100"],
    ["Pocket computer", "100"], ["Breath mask", "50"], ["Recording rod", "30"],
    ["Portable fusion generator", "500"], ["Autochef", "500"],
], head=["Item", "Cost"]))
eq_veh = card("Vehicles", table([
    ["Ground car", "50", "6000", "1500"], ["Landspeeder", "75", "10000", "2000"], ["Swoop", "30", "5000", "1000"],
    ["Speeder bike", "30", "5000", "1000"], ["Skyhopper", "400", "30000", "7000"], ["Planetary shuttle", "1000", "\u2013", "\u2013"],
    ["Hyperdrive shuttle", "1200+", "\u2013", "\u2013"], ["Stock light freighter", "1200+", "100000", "25000"],
], head=["Vehicle", "Rent/day", "New", "Used"]))

pas = card("Passage", table([
    "Base price",
    ["Luxury Liner", "1000"], ["“No Frills” Liner", "500"], ["Steerage", "100"],
    ["Chartered Ship", "10,000"],
    "Route multipliers",
    ["Heavily-travelled", "x1"], ["Common", "x2"], ["Rarely-travelled", "x3"],
    ["Uncommon", "x5"], ["“You want to go where?”", "chartered only"],
], head=["", "Credits"]))

# ------------------------------------------------------------------ NPC
def npc(name, sub, attrs, extra=None, flag=None):
    rows = ''.join('<tr><th>%s</th><td>%s</td></tr>' % (E(a), E(b)) for a, b in attrs)
    s = '<div class="card npc"><h3>%s</h3><p class="sub">%s</p><table class="stat"><tbody>%s</tbody></table>' % (E(name), E(sub), rows)
    if extra:
        s += '<p class="note">%s</p>' % extra
    if flag:
        s += '<p class="flag">%s</p>' % E(flag)
    return s + '</div>'

npcs = [
    npc("Standard Human", "Bystander (p. 85)", [
        ("All attributes", "2D"), ("All skills", "2D"),
    ]),
    npc("Standard Specialist", "Specialist (p. 85)", [
        ("All attributes", "2D"), ("Three skills", "4D (field + Bargain)"),
    ], extra="Bounty hunter: template + 7D. Suggested: Blaster, Dodge, Hide/Sneak, Search, Streetwise."),
    npc("Imperial Officer", "Suggestion, not from the books", [
        ("All attributes", "2D"),
        ("Command", "4D"), ("Blaster", "4D"), ("Bureaucracy", "4D"),
        ("Weapon", "Blaster pistol 4D"),
    ], flag="Built on the Standard Specialist rule. Adjust freely."),
]

def ship(name, sub, spd, man, hull, shd, rows, wpn):
    r = ''.join('<tr><th>%s</th><td colspan="3">%s</td></tr>' % (E(a), E(b)) for a, b in rows)
    w = ''.join('<tr><th>%s</th><td colspan="3">%s</td></tr>' % (E(a), E(b)) for a, b in wpn)
    return ('<div class="card ship"><h3>%s <span>%s</span></h3>'
            '<table class="stat sh"><tbody>'
            '<tr class="lbl"><td>Speed</td><td>Maneuver</td><td>Hull</td><td>Shields</td></tr>'
            '<tr class="val"><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>%s%s'
            '</tbody></table></div>') % (E(name), E(sub), E(spd), E(man), E(hull), E(shd), r, w.replace('<th>', '<th class="w">'))

ships = [
    ship("TIE Fighter", "TIE/In · Empire", "5D", "2D", "2D", "–",
         [("Crew", "1 · cons. 1 day · no hyperdrive")],
         [("2 laser cannons (fire as one)", "FC 2D · Dmg 5D")]),
    ship("X-Wing", "T-65 · Rebels", "4D", "3D", "4D", "1D",
         [("Crew", "1 (+R2) · cons. 1 week · hyperdrive ×1, no nav computer")],
         [("4 laser cannons (as one)", "FC 3D · Dmg 6D"), ("Proton torpedoes", "FC 2D · Dmg 9D")]),
    ship("Y-Wing", "Rebels", "3D+2", "2D", "4D+1", "1D",
         [("Crew", "2 (+R2) · cons. 1 week · hyperdrive ×1, no nav computer")],
         [("Double laser cannon", "FC 2D · Dmg 5D"), ("Double ion cannon (pivot)", "FC 1D · Dmg 3D"),
          ("Proton torpedoes", "FC 2D · Dmg 9D")]),
    ship("Millennium Falcon", "Modified light freighter", "4D", "1D", "6D", "3D",
         [("Crew", "2 · pass. 6 · cargo 100 t · cons. 2 months"), ("Hyperdrive", "×½ · nav computer · backup")],
         [("2 quad laser cannons", "FC 3D · Dmg 6D"), ("Concussion missiles", "FC 3D · Dmg 10D")]),
    ship("Stock Light Freighter", "Standard trader", "2D", "0", "4D", "–",
         [("Crew", "2 · pass. 6 · cargo 100 t · cons. 2 months"), ("Hyperdrive", "×2 · nav computer · backup")],
         [("Laser cannon", "FC 2D · Dmg 4D")]),
    ship("Imperial Customs Frigate", "Customs / patrol", "4D", "1D", "5D", "3D",
         [("Crew", "16 · brig 6 · cargo 200 t · cons. 6 months"), ("Hyperdrive", "×1 · nav computer · backup")],
         [("4 laser cannons", "FC 2D · Dmg 5D"), ("Proton torpedoes", "FC 2D · Dmg 9D")]),
]

# ------------------------------------------------------------------ SLIDES
def slide(group, label, cols):
    """cols: liste av (flex, [kort])"""
    c = ''.join('<div class="col" style="-webkit-flex:%s 1 0px;flex:%s 1 0px">%s</div>' % (f, f, ''.join(cs)) for f, cs in cols)
    return '<section class="slide" data-g="%s" data-l="%s"><div class="cols">%s</div></section>' % (group, E(label), c)

groups = [("vanskelighet", "Vanskelighet"), ("kamp", "Kamp"), ("helse", "Helse & Force"),
          ("romfart", "Romfart"), ("handel", "Handel"), ("priser", "Priser"),
          ("npc", "NPC"), ("skip", "Skip")]

labels = []
slides = []
def add(group, label, cols):
    labels.append((group, label))
    slides.append(slide(group, label, cols))

add("vanskelighet", "Difficulty", [(1, [diff, mods]), (1, [know]), (1, [firemod]), (1, [move])])
add("kamp", "Weapons", [(2, [weap]), (1, [melee, armor])])
add("kamp", "Grenades & Explosives", [(1, [gren, scatter]), (1, [gmod]), (1, [eq_heavy])])
add("kamp", "Damage & Falls", [(1, [dmg]), (1, [stun]), (1, [fall])])
add("helse", "Health & Force", [(1, [heal, nat]), (1, [fprox]), (1, [frel])])
add("romfart", "Astrogation", [(1, [astro]), (1, [mish, sysdmg, fuel])])
add("romfart", "Distances", [(1, [gaz, minos])])
add("handel", "Bargain", [(3, [bargain]), (2, [bs, lux])])
add("handel", "Supply & Demand", [(3, [supdem]), (2, [base])])
add("handel", "Black Market", [(1, [bm]), (1, [bmp])])
add("priser", "Gear prices", [(1, [eq_cloth]), (1, [eq_tools]), (1, [eq_droid]), (1, [eq_misc])])
add("priser", "Travel prices", [(1, [eq_veh]), (1, [pas])])
add("npc", "Troopers", [(1, [H.trooper]), (1, [H.snow]), (1, [H.space]), (1, [H.scout])])
add("npc", "Droids", [(1, [H.astro]), (1, [H.proto, H.medic]), (1, [H.probe, H.assassin])])
add("npc", "Other NPCs", [(1, [H.human]), (1, [H.specialist]), (1, [H.officer])])
add("skip", "Ships", [(1, [ships[0], ships[1]]), (1, [ships[2], ships[3]]), (1, [ships[4], ships[5]])])
chars = [
    ("Luke Skywalker", [(1, [H.form(H.luke)])]), ("Leia Organa", [(1, [H.form(H.leia)])]), ("Han Solo", [(1, [H.form(H.han)])]),
    ("Chewbacca", [(1, [H.form(H.chewie)])]), ("Lando Calrissian", [(1, [H.form(H.lando)])]), ("Mon Mothma", [(1, [H.form(H.mon)])]),
    ("Obi-Wan Kenobi", [(1, [H.form(H.obi)])]), ("Yoda", [(1, [H.form(H.yoda)])]), ("Darth Vader", [(1, [H.form(H.vader)])]),
    ("Boba Fett", [(1.5, [H.form(H.wide(H.boba))]), (1, [H.boba_armor])]),
    ("Standard Human", [(1, [H.form(H.human)])]), ("Standard Specialist", [(1, [H.form(H.specialist)])]), ("Imperial Officer", [(1, [H.form(H.officer)])]),
]
clist = ''.join('<a href="#" data-c="%d">%s</a>' % (i, E(n)) for i, (n, _) in enumerate(chars))
cview = ''.join('<div class="cd" data-c="%d">%s</div>' % (i, '<div class="cols">' + ''.join('<div class="col" style="-webkit-flex:%s 1 0px;flex:%s 1 0px">%s</div>' % (f, f, ''.join(cs)) for f, cs in cols) + '</div>') for i, (n, cols) in enumerate(chars))
nav = ''
prev = None
for n, (g, l) in enumerate(labels):
    nav += '<a href="#%s" data-i="%d" class="%s">%s</a>' % (g, n, 'gs' if g != prev else '', E(l))
    prev = g
body = '\n'.join(slides)
per_row = (len(labels) + 1) // 2
nav_css = '#nav a{-webkit-flex:1 0 %.2f%%;flex:1 0 %.2f%%}' % (100.0 / per_row - 0.05, 100.0 / per_row - 0.05)
css = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'style.css'), encoding='utf-8').read()
js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.js'), encoding='utf-8').read()

doc = u'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Star Wars D6 – GM Screen</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="apple-mobile-web-app-title" content="SW Screen">
<style>
%s
%s
</style>
</head>
<body>
<div id="root">
<div class="screen" id="s1">
<nav id="nav">%s</nav>
<div id="deck">
%s
</div>
<a id="godown" href="#chars">&#9662; Characters</a>
</div>
<div class="screen" id="s2">
<a id="goup" href="#tables">&#9652; Tables</a>
<div id="clist">%s</div>
<div id="cview">%s</div>
</div>
</div>
<script>
%s
</script>
</body>
</html>
''' % (css, nav_css, nav, body, clist, cview, js)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
open(out, 'w', encoding='utf-8').write(doc)
print("wrote", out, len(doc))



# ------------------------------------------------------------------ XENEON EDGE (2560x720, edge/EdgeTouch)
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, 'edge'))
import themes as TH

def edge_screen(menu, track):
    return '<section class="scr"><div class="side">%s</div><div class="main"><div class="track">%s</div></div><div class="dots"></div></section>' % (menu, track)

emenu_t = '<a href="#" class="go" data-go="2">&#9652; Skills</a>'
prev = None
for n, (g, l) in enumerate(labels):
    emenu_t += '<a href="#" data-i="%d" class="%s">%s</a>' % (n, 'gs' if (g != prev and n) else '', E(l))
    prev = g
emenu_t += '<a href="#" class="go" data-go="4">&#9662; NPC damage</a>'
emenu_c = '<a href="#" class="go" data-go="4">&#9652; NPC damage</a>' + ''.join('<a href="#" data-i="%d">%s</a>' % (i, E(n)) for i, (n, _) in enumerate(chars))
# Force powers screen (texts from Force_Powers.pdf, extracted to edge/force_powers.json)
emenu_f = ('<a href="#" class="go" data-go="0">&#9652; Profiles</a><a href="#" class="on">Force powers</a>'
           '<a href="#" class="go" data-go="2">&#9662; Skills</a>')
fp_main = '<div class="fpw"><div class="fpk"></div><div class="fpl"></div></div>'
import json
lux_json = json.dumps([["Gold", 140000], ["Silver", 20000], ["Spice", 2700], ["Ryll", 35000]])  # same as the Luxury goods card
fp_json = open(os.path.join(here, 'edge', 'force_powers.json'), encoding='utf-8').read()

# Skills screen: every skill in Star Wars D6 2nd edition (R&E), by attribute.
# (A) = advanced skill. Disguise is included because the campaign's sheets use it.
SKILLS = [
    ("Dexterity", ["Archaic guns", "Blaster", "Blaster artillery", "Bowcaster", "Brawling parry", "Dodge", "Firearms",
                   "Grenade", "Lightsaber", "Melee combat", "Melee parry", "Missile weapons", "Pick pocket", "Running",
                   "Thrown weapons", "Vehicle blasters"]),
    ("Knowledge", ["Alien species", "Bureaucracy", "Business", "Cultures", "Intimidation", "Languages", "Law enforcement",
                   "Planetary systems", "Scholar", "Streetwise", "Survival", "Tactics", "Value", "Willpower"]),
    ("Mechanical", ["Archaic starship piloting", "Astrogation", "Beast riding", "Capital ship gunnery", "Capital ship piloting",
                    "Capital ship shields", "Communications", "Ground vehicle operation", "Hover vehicle operation",
                    "Jet pack operation", "Powersuit operation", "Repulsorlift operation", "Sensors", "Space transports",
                    "Starfighter piloting", "Starship gunnery", "Starship shields", "Swoop operation", "Walker operation"]),
    ("Perception", ["Bargain", "Command", "Con", "Disguise", "Forgery", "Gambling", "Hide", "Investigation", "Persuasion",
                    "Search", "Sneak"]),
    ("Strength", ["Brawling", "Climbing/jumping", "Lifting", "Stamina", "Swimming"]),
    ("Technical", ["Armor repair", "Blaster repair", "Capital starship repair", "Capital starship weapon repair",
                   "Computer programming/repair", "Demolitions", "Droid programming", "Droid repair", "First aid",
                   "Ground vehicle repair", "Hover vehicle repair", "Medicine (A)", "Repulsorlift repair", "Security",
                   "Space transports repair", "Starfighter repair", "Starship weapon repair", "Walker repair"]),
    ("Force", ["Control", "Sense", "Alter"]),
]
skills_main = '<div class="skl">' + ''.join(
    '<div class="skc"><h3>%s <span>%d</span></h3><ul>%s</ul></div>' % (E(a), len(l), ''.join('<li>%s</li>' % E(x) for x in l))
    for a, l in SKILLS) + '</div>'
emenu_s = ('<a href="#" class="go" data-go="1">&#9652; Force powers</a><a href="#" class="on">Skills</a>'
           '<a href="#" class="go" data-go="3">&#9662; Tables</a>')

# Damage tracker screen. Heroes come from the adventure's portrait folder
# (one per picture; "Name_variant" files are skipped when "Name" exists).
import base64, json, re, subprocess, tempfile
HERO_DIR = os.path.expanduser('~/Documents/StarWars/chars')
def hero_list():
    if not os.path.isdir(HERO_DIR):
        return []
    files = {}
    for f in sorted(os.listdir(HERO_DIR)):
        stem, ext = os.path.splitext(f)
        if ext.lower() in ('.png', '.jpg', '.jpeg') and stem.lower() != 'solid_white':
            files.setdefault(stem, f)
    out = []
    for stem, f in files.items():
        if any(stem.startswith(o + '_') for o in files if o != stem):
            continue
        name = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', stem.replace('_', ' '))
        img = ''
        with tempfile.TemporaryDirectory() as td:
            t = os.path.join(td, 't.jpg')
            r = subprocess.run(['sips', '-Z', '420', '-s', 'format', 'jpeg', '-s', 'formatOptions', '70',
                                os.path.join(HERO_DIR, f), '--out', t], capture_output=True)
            if r.returncode == 0 and os.path.exists(t):
                img = 'data:image/jpeg;base64,' + base64.b64encode(open(t, 'rb').read()).decode()
        out.append((name, img))
    return out
dmg_heroes = hero_list()
dmg_pages = [('heroes', 'Heroes'), ('sq1', 'Squad 1'), ('sq2', 'Squad 2'), ('boss', 'Boss + 10'), ('m1', 'Misc 1'), ('m2', 'Misc 2')]
emenu_n = ('<a href="#" class="go" data-go="3">&#9652; Tables</a>' +
           ''.join('<a href="#" class="sq" data-sq="%d"><span>%s</span><small></small></a>' % (i, E(l)) for i, (k, l) in enumerate(dmg_pages)) +
           '<a href="#" class="go" data-go="5">&#9662; Characters</a>')
hero_css = ''.join('.pf%d{background-image:url(%s)}' % (i, img) for i, (n, img) in enumerate(dmg_heroes) if img)
dmg_json = json.dumps({"pages": [k for k, l in dmg_pages], "heroes": [n for n, img in dmg_heroes]}, ensure_ascii=False)
npc_main = ('<div class="dmg"><div class="dtop"><div class="tally"></div>'
            '<a href="#" class="rst" data-rs="1">Reset page</a></div><div class="grid"></div></div>')
ecards = ''.join('<div class="cd">%s</div>' % ('<div class="cols">' + ''.join('<div class="col" style="flex:%s 1 0px">%s</div>' % (f, ''.join(cs)) for f, cs in cols) + '</div>') for n, cols in chars)
# distance tables for the travel calculator (same order as the cards on the Distances slide)
import json
dist_json = json.dumps([
    {"unit": "d", "rows": [r[0] for r in gaz_rows], "cols": gaz_h, "cells": [[""] + r[1:] for r in gaz_rows]},
    {"unit": "h", "rows": minos_names, "cols": [""] + minos_names, "cells": [[""] + r for r in minos_d]},
], ensure_ascii=False)
edoc = u'''<!DOCTYPE html>
<html lang="en" data-theme="%s" data-bright="%d">
<head>
<meta charset="utf-8">
<title>Star Wars D6 – GM Screen (Xeneon Edge)</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
%s
%s
%s
%s
</style>
</head>
<body>
<div id="screens">
<section class="scr">%s</section>
<section class="scr fpscr"><div class="side">%s</div><div class="main">%s</div></section>
<section class="scr sklscr"><div class="side">%s</div><div class="main">%s</div></section>
%s
<section class="scr npcscr"><div class="side">%s</div><div class="main">%s</div></section>
%s
</div>
<div id="zoom"><div class="zbox"></div></div>
<div id="dim"></div>
<script>
%s
</script>
</body>
</html>
''' % (TH.DEFAULT_THEME, TH.DEFAULT_BRIGHTNESS, TH.theme_css(), TH.css_vars(css),
       TH.css_vars(open(os.path.join(here, 'edge', 'edge.css'), encoding='utf-8').read()), hero_css,
       TH.settings_html(E), emenu_f, fp_main, emenu_s, skills_main, edge_screen(emenu_t, body), emenu_n, npc_main, edge_screen(emenu_c, ecards),
       open(os.path.join(here, 'edge', 'edge.js'), encoding='utf-8').read().replace('/*DIST*/null', dist_json).replace('/*DMG*/null', dmg_json).replace('/*FP*/null', fp_json).replace('/*LUX*/null', lux_json))
open(os.path.join(here, 'edge.html'), 'w', encoding='utf-8').write(edoc)
print("wrote", os.path.join(here, 'edge.html'))
