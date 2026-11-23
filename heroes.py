# -*- coding: utf-8 -*-
# Stats fra Star Wars Sourcebook (kap. 5 Droids, kap. 12 Stormtroopers, kap. 15 Heroes and Villains).
# Skannet bok: tallene er lest fra sidebildene, sjekk mot boka ved tvil.
import html
E = html.escape

class Sheet(str):
    args = None


def sheet(name, sub, attrs, tail=None, notes=None, cls=""):
    """attrs: [(KORT, 'ATTR-kode', 'skills')]  tail: [(label, tekst)]  notes: [str]"""
    rows = ''.join('<tr><th>%s<b>%s</b></th><td>%s</td></tr>' % (E(a), E(c), E(s)) for a, c, s in attrs)
    if tail:
        rows += ''.join('<tr class="t"><th>%s</th><td>%s</td></tr>' % (E(a), E(b)) for a, b in tail)
    s = '<div class="card hero %s"><h3>%s <span>%s</span></h3><table class="stat"><tbody>%s</tbody></table>' % (cls, E(name), E(sub), rows)
    for n in (notes or []):
        s += '<p class="note">%s</p>' % n
    r = Sheet(s + '</div>')
    r.args = (name, sub, attrs, tail, notes, cls)
    return r

A = lambda k, c, s: (k, c, s)

FORCE_POW = ("<b>Control:</b> absorb/dissipate energy, accelerate healing, concentrate, control pain, detoxify poison, emptiness, "
             "enhance attribute, hibernation trance, reduce injury, remain conscious, resist stun, short-term memory enhancement. "
             "<b>Sense:</b> combat sense, danger sense, instinctive astrogation, life detection, life sense, magnify senses, receptive telepathy, sense Force, sense path. "
             "<b>Alter:</b> injure/kill, telekinesis. <b>C+S:</b> farseeing, lightsaber combat, projective telepathy. "
             "<b>C+A:</b> accelerate another's healing, control another's pain, return another to consciousness, transfer Force. "
             "<b>C+S+A:</b> affect mind, enhanced coordination. <b>S+A:</b> dim other's senses.")

luke = sheet("Luke Skywalker", "Brash Pilot · Yavin", [
    A("DEX", " 3D", "Blaster 6D, brawling parry 4D, dodge 6D, lightsaber 4D+1, melee combat 4D, melee parry 5D"),
    A("KNO", " 2D", "Alien species 3D, bureaucracy 2D+2, streetwise 2D+1, survival 6D, value 4D"),
    A("MEC", " 4D", "Astrogation 5D, beast riding 4D+2, repulsorlift op. 8D (airspeeder 8D), starfighter piloting 7D, starship gunnery 6D, starship shields 5D"),
    A("PER", " 2D+1", "Bargain 3D, command 5D, hide 3D, search 3D, sneak 3D"),
    A("STR", " 3D", "Brawling 5D+1, climbing/jumping 6D, lifting 4D, stamina 6D"),
    A("TEC", " 3D", "Computer prog./repair 5D, droid prog. 4D, droid repair 6D, first aid 3D+2, repulsorlift repair 7D, starfighter repair 5D"),
], [("Force", "Force-sensitive · Control 3D, Sense 2D · accelerate healing, concentration"),
    ("Points", "Force 6 · Character 15 · Move 10"),
    ("Gear", "Lightsaber 5D, blaster pistol 4D, macrobinoculars (+3D search 100 m+), comlink")])

leia = sheet("Leia Organa", "Young Senatorial · Yavin", [
    A("DEX", " 3D", "Blaster 5D, brawling parry 4D, dodge 6D, grenade 4D, melee combat 5D, melee parry 4D, vehicle blasters 4D"),
    A("KNO", " 4D", "Alien species 7D, bureaucracy 8D, cultures 8D, languages 5D, planetary systems 5D, survival 5D, value 5D, willpower 6D+1"),
    A("MEC", " 2D+2", "Astrogation 3D+2, beast riding 3D+2, repulsorlift op. 4D+2, starfighter piloting 5D, starship gunnery 4D, starship shields 5D"),
    A("PER", " 3D+1", "Bargain 8D, command 8D, con 5D+1, gambling 4D, hide 4D, persuasion 5D (debate 7D+2), search 4D, sneak 5D+1"),
    A("STR", " 3D", "Brawling 4D, climbing/jumping 4D, stamina 6D, swimming 5D"),
    A("TEC", " 2D", "Computer prog./repair 3D, droid prog. 4D, droid repair 4D, first aid 4D, security 3D"),
], [("Force", "Force-sensitive"),
    ("Points", "Force 4 · Character 13 · Move 10"),
    ("Gear", "Hold-out blaster 3D, comlink, Death Star technical readouts")])

han = sheet("Han Solo", "Smuggler · Yavin", [
    A("DEX", " 3D+1", "Blaster 6D+2 (heavy blaster pistol 9D+1, blaster rifle 5D+1, blaster artillery 6D+1), brawling parry 6D, dodge 8D, grenade 5D+1, melee combat 6D+1, melee parry 5D, missile weapons 4D, pick pocket 4D+1, running 3D+2, vehicle blasters 6D+1"),
    A("KNO", " 2D", "Alien species 6D, bureaucracy 5D, business 4D (smugglers 5D), cultures 4D, intimidation 5D+1, languages 5D, law enforcement 5D, planetary systems 7D, streetwise 7D (Jabba's org. 8D+2), survival 6D, value 5D, willpower 3D"),
    A("MEC", " 3D+2", "Astrogation 8D, beast riding 5D+2, capital ship gunnery 5D+1, capital ship piloting 7D, capital ship shields 4D+1, communications 4D, ground vehicle op. 4D+2, repulsorlift op. 7D, sensors 4D+2, space transports 6D+2 (YT-1300 10D), starfighter piloting 5D+1, starship gunnery 9D, starship shields 6D+2, swoop op. 6D+2"),
    A("PER", " 3D", "Bargain 8D, command 6D, con 8D, forgery 5D (ship IDs 7D), gambling 6D, hide 7D+1, persuasion 5D, search 5D+2, sneak 4D+1"),
    A("STR", " 3D", "Brawling 7D, climbing/jumping 6D, lifting 5D+1, stamina 7D, swimming 4D+2"),
    A("TEC", " 2D+2", "Blaster repair 4D, computer prog./repair 7D, demolition 4D+2, droid prog. 5D, droid repair 5D, ground vehicle repair 3D, repulsorlift repair 7D, security 7D, space transports repair 5D (YT-1300 9D), starship weapons repair 4D"),
], [("Points", "Force 2 · Character 22 · Move 10"),
    ("Gear", "Heavy blaster pistol 5D, comlink")])

chewie = sheet("Chewbacca", "Wookiee · Yavin", [
    A("DEX", " 2D+2", "Blaster 5D+2, bowcaster 9D, brawling parry 7D, dodge 6D, grenade 5D, melee combat 8D, melee parry 8D, vehicle blasters 6D+1"),
    A("KNO", " 2D", "Alien species 6D+2, bureaucracy 4D, business 4D, cultures 3D+1, intimidation 8D+2, languages 5D+2, planetary systems 7D, streetwise 6D+1, survival 7D, value 7D+1"),
    A("MEC", " 3D", "Astrogation 8D, beast riding 4D, communications 3D+1, repulsorlift op. 7D, sensors 5D, space transports 6D+1 (YT-1300 8D), starship gunnery 7D, starship shields 6D"),
    A("PER", " 2D", "Bargain 5D, command 4D+2, gambling 4D+1, hide 3D, search 3D, sneak 3D"),
    A("STR", " 5D", "Brawling 10D, climbing/jumping 7D, lifting 9D, stamina 10D, swimming 7D"),
    A("TEC", " 3D+1", "Blaster repair 5D+1, bowcaster repair 5D+2, computer prog./repair 8D, demolition 5D+2, droid prog. 7D, droid repair 6D, first aid 5D, repulsorlift repair 6D, security 6D+1, space transports repair 6D+2 (YT-1300 10D+2)"),
], [("Special", "Berserker rage (+2D STR when brawling) · climbing claws +2D climbing"),
    ("Points", "Force 1 · Character 16 · Move 13"),
    ("Gear", "Bowcaster 4D, ammo bandolier, droid and starship tool kits")])

lando = sheet("Lando Calrissian", "Gambler", [
    A("DEX", " 3D+2", "Blaster 6D+2 (hold-out blaster 7D), brawling parry 5D+1, dodge 6D, grenade 4D+2, melee combat 4D+2, melee parry 5D+1"),
    A("KNO", " 3D", "Alien species 5D, bureaucracy 7D, business 7D (mining 8D, administration 5D+1), cultures 6D+2, languages 4D+2, planetary systems 5D, streetwise 7D+1, survival 5D, value 5D+1"),
    A("MEC", " 2D+1", "Archaic starship piloting 3D+1, astrogation 6D+2, communications 4D, ground vehicle op. 3D+1, repulsorlift op. 4D (cloud car 5D+1), sensors 4D+2, space transports 8D, starfighter piloting 8D, starship gunnery 7D, starship shields 7D"),
    A("PER", " 4D", "Bargain 8D (tibanna gas 10D+1), forgery 6D+1, gambling 9D+2, hide 6D, persuasion 6D+1, sneak 6D"),
    A("STR", " 2D+2", "Brawling 5D+1, climbing/jumping 5D, lifting 4D+2, stamina 5D, swimming 4D"),
    A("TEC", " 2D+2", "Computer prog./repair 4D, droid prog. 3D, repulsorlift repair 4D, security 6D+1, space transports repair 6D+2"),
], [("Points", "Force 1 · Character 8 · Move 10"),
    ("Gear", "Hold-out blaster 4D, comlink, sabacc deck")])

mon = sheet("Mon Mothma", "Senator · Rebel leader", [
    A("DEX", " 3D", "Blaster 3D+2, dodge 5D, melee parry 3D+1"),
    A("KNO", " 4D", "Alien species 8D+2, bureaucracy 10D+1, cultures 10D+1, intimidation 4D+2, languages 8D, planetary systems 8D, survival 7D, value 5D+2, willpower 5D+2"),
    A("MEC", " 3D", "Astrogation 5D, beast riding 3D+2, repulsorlift op. 4D+1, space transports 4D, starfighter piloting 4D"),
    A("PER", " 4D", "Bargain 10D, command 10D, con 8D+1, gambling 6D, hide 6D+2, persuasion 6D+1 (debate 8D+2, oration 9D), search 7D, sneak 4D+2"),
    A("STR", " 2D", "Stamina 6D, swimming 4D+1"),
    A("TEC", " 2D", "Computer prog./repair 5D, droid prog. 4D, droid repair 4D, first aid 6D, security 5D, starfighter repair 2D+1"),
], [("Points", "Force 1 · Character 15 · Move 10"),
    ("Gear", "Scrambled comlink, hold-out blaster 3D, portable computer")])

obi = sheet("Obi-Wan Kenobi", "Jedi Knight", [
    A("DEX", " 3D", "Blaster 5D, brawling parry 6D, dodge 6D, lightsaber 11D, melee combat 6D, melee parry 9D"),
    A("KNO", " 3D+2", "Alien species 8D, bureaucracy 6D, cultures 6D, intimidation 5D+2, languages 6D, planetary systems 6D, scholar: Jedi lore 9D+1, streetwise 5D+2, survival 8D, value 6D+1"),
    A("MEC", " 2D", "Astrogation 5D+2, beast riding 4D, capital ship gunnery 4D+1, capital ship piloting 5D, capital ship shields 3D, repulsorlift op. 4D, space transports 6D, starfighter piloting 3D+1, starship gunnery 6D, starship shields 6D"),
    A("PER", " 3D+1", "Bargain 7D, command 9D+1, con 6D, gambling 5D+2, hide 5D+2, search 6D+2, sneak 7D"),
    A("STR", " 3D", "Brawling 5D, climbing/jumping 6D, stamina 6D"),
    A("TEC", " 3D", "Droid prog. 4D, droid repair 5D, first aid 5D, security 6D"),
], [("Force", "Control 12D · Sense 12D · Alter 8D"),
    ("Points", "Force 9 · Character 20 · Move 10"),
    ("Gear", "Lightsaber 5D, robes")], notes=["<b>Known Force powers</b> (and probably many more). " + FORCE_POW], cls="fp")

yoda = sheet("Yoda", "Jedi Master", [
    A("DEX", " 2D+1", "Dodge 7D, melee combat 5D, melee parry 7D, vehicle blasters 3D"),
    A("KNO", " 4D+1", "Alien species 10D, bureaucracy 5D+1, cultures 7D, languages 8D, planetary systems 6D, survival 8D, willpower 12D+2"),
    A("MEC", " 2D", "Astrogation 3D, beast riding 4D"),
    A("PER", " 4D+1", "Bargain 7D, command 9D+1, con 7D, gambling 5D+1, hide 8D, persuasion 9D, search 6D+1, sneak 8D"),
    A("STR", " 3D", "Stamina 6D"),
    A("TEC", " 2D", "First aid 6D"),
], [("Force", "Control 14D · Sense 13D · Alter 10D"),
    ("Points", "Force 35 · Character 50 · Move 5"),
    ("Gear", "Walking stick")], notes=["<b>Force powers:</b> same list as Obi-Wan, plus <i>control mind</i> and <i>Force harmony</i> (C+S+A)."], cls="fp")

vader = sheet("Darth Vader", "Dark Lord of the Sith", [
    A("DEX", " 3D", "Blaster 5D, blaster artillery 4D+1, brawling parry 6D+1, dodge 6D, lightsaber 11D+2, melee combat 7D, melee parry 9D, vehicle blasters 6D"),
    A("KNO", " 3D+2", "Alien species 7D+1, bureaucracy 9D+1, cultures 7D, intimidation 10D+1, languages 6D+1, planetary systems 7D, streetwise 7D, survival 5D, value 6D, willpower 8D+1"),
    A("MEC", " 4D", "Astrogation 6D+1, capital ship piloting 8D, capital ship shields 5D, repulsorlift op. 5D+2, starfighter piloting 10D, starship gunnery 8D, starship shields 5D"),
    A("PER", " 3D+1", "Bargain 4D, command 10D, con 4D, gambling 4D+1, hide 4D+1, persuasion 8D+1, search 8D, sneak 4D+1"),
    A("STR", " 3D", "Brawling 8D+2, climbing/jumping 7D, lifting 8D, stamina 8D"),
    A("TEC", " 3D", "Armor repair 6D+1, capital ship repair 5D, lightsaber repair 7D+1, security 6D, starfighter repair 5D"),
], [("Force", "Control 11D · Sense 12D · Alter 10D+1"),
    ("Points", "Force 13 · Dark Side 14 · Character 27 · Move 10"),
    ("Gear", "Lightsaber 5D, body armor (+1D physical, +2 energy), respirator")],
    notes=["<b>Powers:</b> as Obi-Wan's list (control, sense, alter, farseeing, lightsaber combat, projective telepathy, affect mind), plus <i>feed on dark side</i>, <i>inflict pain</i>, <i>telekinetic kill</i>."], cls="fp")

boba = sheet("Boba Fett", "Bounty Hunter", [
    A("DEX", " 4D", "Armor weapons 6D, blaster 9D, brawling parry 5D+1, dodge 6D+1, grenade 7D, melee combat 6D, melee parry 6D, missile weapons 6D+2, thrown weapons 5D+2, vehicle blasters 7D"),
    A("KNO", " 2D+2", "Alien species 5D, bureaucracy 5D+2, cultures 5D, intimidation 7D+1, languages 6D, planetary systems 6D, streetwise 8D, survival 6D, value 6D+1, willpower 6D"),
    A("MEC", " 2D+2", "Astrogation 6D+1, jet pack op. 5D+2, repulsorlift op. 5D (speeder bike 6D), space transports 7D, starship gunnery 8D, starship shields 6D"),
    A("PER", " 3D", "Bargain 7D, command 4D+2, con 6D, gambling 6D, hide 4D+2, investigation 9D, persuasion 7D, search 8D+2, sneak 6D+2"),
    A("STR", " 3D+2", "Brawling 6D, climbing/jumping 4D, lifting 5D, stamina 7D, swimming 5D"),
    A("TEC", " 2D", "Armor repair 6D, computer prog./repair 4D, demolition 6D, droid prog. 4D, security 8D, space transports repair 6D"),
], [("Points", "Force 5 · Dark Side 6 · Character 22 · Move 10"),
    ("Gear", "Blaster rifle 6D, Mandalorian battle armor, comlink, Wookiee scalps, starship Slave I")])

boba_armor = ('<div class="card"><h3>Boba Fett\'s battle armor <span>Modified Mandalorian</span></h3><table class="stat"><tbody>'
    '<tr><th>Basic suit</th><td>+4D STR vs physical, +3D vs energy. Covers head, torso, arms. No DEX penalty.</td></tr>'
    '<tr><th>Wrist lasers</th><td>5D · armor weapons · 3-5 / 25 / 50</td></tr>'
    '<tr><th>Rocket darts</th><td>6D (poison-tipped: 5D, or stun serums) · missile weapons · 3-5 / 10 / 25 · 5 rounds</td></tr>'
    '<tr><th>Grappling hook</th><td>20 m lanyard · missile weapons · 0-3 / 10 / 20</td></tr>'
    '<tr><th>Flame projector</th><td>5D · armor weapons · cone 1 m wide, 1-5 m long</td></tr>'
    '<tr><th>Grenade launcher</th><td>6D concussion, 5 m blast · missile weapons · 1-250 / 350 / 500 · 20 grenades</td></tr>'
    '<tr><th>Jet pack</th><td>Move 100 m horizontal, 70 m vertical · jet pack op. · Easy · 20 charges, up to 2 per round</td></tr>'
    '<tr><th>Sensors</th><td>Sensor pod +2D search · infrared/motion +1D Perception in dark · macrobinoculars +3D Perception/search at 100-500 m · sound sensors +1D (quiet only)</td></tr>'
    '<tr><th>Other</th><td>Comlink + broadband antenna · winch lifts 100 kg · sealed enviro filter (2 h oxygen)</td></tr>'
    '</tbody></table></div>')

# ----------------------------------------------------------------- NPC-typer
trooper = sheet("Stormtrooper", "Standard", [
    A("DEX", " 2D", "Blaster 4D, brawling parry 4D, dodge 4D"),
    A("KNO", " 2D", ""), A("MEC", " 2D", ""), A("PER", " 2D", ""),
    A("STR", " 2D", "Brawling 3D"), A("TEC", " 2D", ""),
], [("Points", "Character 0-5 · Move 10"),
    ("Gear", "Armor (+2D physical, +1D energy, −1D DEX and related skills), blaster rifle 5D, blaster pistol 4D")],
    notes=["Fully loyal to the Empire: cannot be bribed, seduced or blackmailed, but can be tricked and commanded."])

snow = sheet("Snowtrooper", "Cold assault", [
    A("DEX", " 2D", "Blaster 5D, blaster artillery 4D, brawling parry 4D, dodge 3D"),
    A("KNO", " 2D", "Survival: arctic 4D"), A("MEC", " 2D", ""), A("PER", " 2D", "Search 3D+1"),
    A("STR", " 3D", "Brawling 4D"), A("TEC", " 2D", ""),
], [("Points", "Character 0-3 · Move 10"),
    ("Gear", "Blaster pistol 4D, blaster rifle 5D, concussion grenades 5D/4D/3D/2D, armor (+1D STR, −1D DEX and related), terrain-grip boots (+1D climbing), ion flares, survival kit")])

space = sheet("Spacetrooper", "Zero-G", [
    A("DEX", " 3D", "Blaster 4D, brawling parry 5D, dodge 4D, grenade 5D, missile weapons 5D"),
    A("KNO", " 2D+1", "Survival 5D+1"),
    A("MEC", " 3D+2", "Astrogation 4D+2, powersuit op.: spacetrooper armor 6D, repulsorlift op. 5D+2, space transports 5D+2, starship gunnery 4D (proton torpedo launcher 5D+2)"),
    A("PER", " 2D+2", "Search 5D+2"), A("STR", " 2D", "Brawling 3D, stamina 4D"),
    A("TEC", " 2D", "Demolitions 3D+1, security 4D+1, powersuit repair 4D+1"),
], [("Points", "Character 0-3 · Move 11"),
    ("Gear", "Spacetrooper armor (own oxygen, magnetic couplers, micro-sublight propulsion, grenade launchers, laser cutters). Only effective in zero-g.")])

scout = sheet("Stormtrooper Scout", "Speeder bike", [
    A("DEX", " 2D", "Blaster 4D, brawling parry 4D, dodge 4D"),
    A("KNO", " 2D", ""), A("MEC", " 3D", "Repulsorlift op.: speeder bike 3D+2"),
    A("PER", " 2D", ""), A("STR", " 2D", "Brawling 3D"), A("TEC", " 2D", ""),
], [("Points", "Character 0-3 · Move 10"),
    ("Gear", "Hold-out blaster 3D+2, scout armor (+2 physical and energy), blaster pistol 4D, blaster rifle 5D, concussion grenades 5D/4D/3D/2D, survival gear, macrobinocular helmet")])

astro = sheet("R2 Astromech Droid", "R2-D2 · Industrial Automaton", [
    A("DEX", " 2D", "Dodge 3D, electroshock prod 4D"),
    A("KNO", " 2D", "Planetary systems 8D, survival 6D, value 6D"),
    A("MEC", " 4D", "Astrogation 10D, communications 5D+1, sensors 7D, starfighter piloting 6D, starship gunnery 4D, starship shields 4D"),
    A("PER", " 3D", "Gambling 6D, sneak 4D"), A("STR", " 3D", "Lifting 4D"),
    A("TEC", " 4D", "Computer prog./repair 8D, droid prog. 5D, droid repair 5D, machinery repair 5D+2, repulsorlift repair 5D, security 6D, starfighter repair 6D, space transports repair 5D"),
], [("Points", "Force 1 · Character 13 · Move 5 · 0.96 m · 1,250 cr"),
    ("Gear", "3 legs, heavy grasper arm (+1D lifting), fine work arm, extendable video sensor, arc welder 3D, circular saw 4D, holoprojector, fire extinguisher, acoustic signaller, long-range sensor array (+3D search to 100 m), broadband antenna, computer link-up jack, compressed air launcher")])

proto = sheet("3PO Protocol Droid", "C-3PO · Cybot Galactica", [
    A("DEX", " 2D", "Dodge 4D"),
    A("KNO", " 5D+2", "Alien species 7D, bureaucracy 8D, cultures 8D, languages 12D, planetary systems 6D, survival 5D+2, value 5D+2"),
    A("MEC", " 3D", "Repulsorlift op. 4D"), A("PER", " 3D+1", "Bargain 6D, con 5D"),
    A("STR", " 2D", ""), A("TEC", " 3D", ""),
], [("Points", "Force 1 · Character 8 · Move 8 · 1.67 m · 1,700 cr"),
    ("Gear", "Humanoid body, human-range sensors, broadband antenna, AA-1 Verbo-brain, TranLang III module (6+ million forms of communication), vocabulator")])

medic = sheet("2-1B Medical Droid", "Industrial Automaton", [
    A("DEX", " 1D", ""), A("KNO", " 2D", "Alien species 5D"),
    A("MEC", " 2D", "(A) Bacta tank operation 5D"),
    A("PER", " 3D", "(A) Injury/ailment diagnostics 6D"),
    A("STR", " 1D", ""), A("TEC", " 3D", "First aid 6D, (A) medicine 9D"),
], [("Points", "Move 4 · 1.5 m · 4,300 cr"),
    ("Gear", "Computer interface tether, 5 m (+2D medical skills), diagnostic computer, surgical attachments, hypodermic injectors (4D stun), medicine dispensers")])

probe = sheet("Probe Droid", "Arakyd Viper", [
    A("DEX", " 3D", "Blaster 4D"), A("KNO", " 2D+2", "Planetary systems 4D"),
    A("MEC", " 3D", "Sensors 6D"), A("PER", " 3D", "Search 4D (tracking 7D+1)"),
    A("STR", " 4D", ""), A("TEC", " 2D+1", ""),
], [("Points", "Move 14 · 1.6 m · 14,500 cr"),
    ("Gear", "Long-range sensor (+1D search 200 m-5 km), movement sensor (+2D to 100 m), atmosphere sensor, blaster cannon 4D+2, self-destruct, repulsor generator, retractable manipulator arms")])

assassin = sheet("Assassin Droid", "Eliminator 434", [
    A("DEX", " 2D", "Blaster 5D, missile weapons 5D"), A("KNO", " 1D", ""), A("MEC", " 1D", ""),
    A("PER", " 2D", "Search 5D"), A("STR", " 5D", ""), A("TEC", " 1D", ""),
], [("Points", "Move 11 · 1.8 m · not for sale"),
    ("Gear", "Blaster cannon 6D (0-50 / 150 / 300), concussion missile launcher 7D (0-50 / 100 / 200, 20 missiles), broadband antenna")])

human = sheet("Standard Human", "Bystander (Core Rulebook p. 85)", [
    A("ALL", " 2D", "All attributes and skills at 2D"),
], [("Points", "Character 0-2 · Move 10")])

specialist = sheet("Standard Specialist", "Professional (Core Rulebook p. 85)", [
    A("ALL", " 2D", "All attributes 2D"),
    A("SKL", " 4D", "Three skills at 4D (the specialty plus e.g. Bargain)"),
], [("Idea", "Bounty hunter: template + 7D. Try Blaster, Dodge, Hide/Sneak, Search, Streetwise.")])

officer = sheet("Imperial Officer", "Suggestion, not from the books", [
    A("ALL", " 2D", "All attributes 2D"),
    A("SKL", " 4D", "Command 4D, blaster 4D, bureaucracy 4D"),
], [("Gear", "Blaster pistol 4D, comlink")],
    notes=["<span style='color:#ffcf99'>Built on the Standard Specialist rule. Adjust freely.</span>"])


# ------------------------------------------------------------ skjema-visning
import re as _re
FULL = {"DEX": "Dexterity", "KNO": "Knowledge", "MEC": "Mechanical", "PER": "Perception",
        "STR": "Strength", "TEC": "Technical", "ALL": "Attributes", "SKL": "Skills"}
DICE = _re.compile(r'^(.*?)\s+(\d+D(?:\+\d)?)\s*(?:\((.*)\))?$')


def _split(t):
    out, d, cur = [], 0, ''
    for ch in t:
        if ch == '(':
            d += 1
        elif ch == ')':
            d -= 1
        if ch == ',' and d == 0:
            out.append(cur.strip()); cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def _cap(x):
    return x[:1].upper() + x[1:]


def _line(n, v, cls=''):
    return '<div class="sk %s"><span>%s</span><i></i><b>%s</b></div>' % (cls, E(_cap(n)), E(v))


def _block(abbr, code, skills):
    code = code.strip()
    h = '<div class="ab"><div class="ah"><span>%s</span><i></i><b>%s</b></div>' % (FULL.get(abbr, abbr), E(code))
    n = 1
    for it in _split(skills):
        m = DICE.match(it)
        if not m:
            h += '<div class="tx">%s</div>' % E(it); n += 1
            continue
        h += _line(m.group(1), m.group(2)); n += 1
        if m.group(3):
            for sub in _split(m.group(3)):
                m2 = DICE.match(sub)
                if m2:
                    h += _line(m2.group(1), m2.group(2), 'sub'); n += 1
                else:
                    h += '<div class="tx sub">%s</div>' % E(sub); n += 1
    return h + '</div>', n


def _sec(title, body, w):
    return '<div class="ab"><div class="ah"><span>%s</span><i></i></div><div class="tx">%s</div></div>' % (title, body), w


def form(sh):
    name, sub, attrs, tail, notes, cls = sh.args
    ncols = getattr(sh, 'ncols', 3)
    blocks = [_block(a, c, s) for a, c, s in attrs]
    tail = tail or []
    circ = ''
    extra = []   # (html, weight)
    force = None
    for lab, txt in tail:
        if lab == 'Points':
            rest = []
            for tok in txt.split(' \u00b7 '):
                m = _re.match(r'^(Force|Dark Side|Character|Move)\s+(\S+)$', tok)
                if m:
                    L = {'Force': 'Force Points', 'Dark Side': 'Dark Side Points', 'Character': 'Character Points', 'Move': 'Move'}[m.group(1)]
                    circ += '<div class="ci"><div>%s</div><span>%s</span></div>' % (E(m.group(2)), L)
                else:
                    rest.append(tok)
            if rest:
                extra.append(_sec('Details', E(' \u00b7 '.join(rest)), 2))
        elif lab == 'Gear':
            extra.append(_sec('Equipment', E(txt), 2 + len(txt) // 30))
        elif lab == 'Force':
            m = _re.match(r'^Control (\S+) \u00b7 Sense (\S+) \u00b7 Alter (\S+)$', txt)
            if m:
                h = '<div class="ab"><div class="ah"><span>Force</span><i></i></div>'
                h += _line('Control', m.group(1)) + _line('Sense', m.group(2)) + _line('Alter', m.group(3)) + '</div>'
                extra.insert(0, (h, 4))
            else:
                extra.append(_sec('Force', E(txt), 2 + len(txt) // 30))
        else:
            extra.append(_sec(E(lab), E(txt), 2 + len(txt) // 30))
    for n in (notes or []):
        extra.append(('<div class="ab"><div class="tx nt">%s</div></div>' % n, 2 + len(_re.sub('<[^>]+>', '', n)) // 30))
    big = sum(b[1] for b in blocks) > 40 or ncols == 2
    items = blocks if big else blocks
    # contiguous balanced split
    def split(items, k):
        best = None
        import itertools
        n = len(items)
        for cuts in itertools.combinations(range(1, n), k - 1):
            idx = (0,) + cuts + (n,)
            w = [sum(i[1] for i in items[idx[j]:idx[j + 1]]) for j in range(k)]
            if best is None or max(w) < best[0]:
                best = (max(w), idx)
        return best[1] if best else (0,) + (n,) * k
    cols = []
    if big:
        k = 2 if ncols == 2 else 3
        idx = split(blocks, k)
        for j in range(k):
            cols.append(''.join(b[0] for b in blocks[idx[j]:idx[j + 1]]))
        foot = ''.join(e[0] for e in extra)
        foot_cls = 'ft'
    else:
        idx = split(blocks, 2)
        cols.append(''.join(b[0] for b in blocks[idx[0]:idx[1]]))
        cols.append(''.join(b[0] for b in blocks[idx[1]:]))
        cols.append(''.join(e[0] for e in extra))
        foot = ''
    out = '<div class="card sw %s"><div class="sh"><div class="sl">Character Type <b>%s</b></div><div class="sl">Character Name <b>%s</b></div></div>' % (cls, E(sub), E(name))
    out += '<div class="sb">' + ''.join('<div class="sc">%s</div>' % c for c in cols) + '</div>'
    if foot:
        out += '<div class="sx">%s</div>' % foot
    if circ:
        out += '<div class="cr">%s</div>' % circ
    return out + '</div>'


def wide(sh, ncols=2):
    sh.ncols = ncols
    return sh
