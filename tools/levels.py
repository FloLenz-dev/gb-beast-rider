"""BEAST RIDER levels. Legend in make_assets.py (TCH / OBJ).
Objects: P start, 1 HOPPEL, 2 PYRO, 3 TANKO, 4 FANG, s slime, e beetle, v bat,
f flame, k knight, d thistle, Z boss.  Place objects on the row ABOVE the ground.

Fairness rules (checked by make_assets.py lints):
  * mandatory gaps <= 5 tiles (running jump on foot reaches ~8 tiles)
  * no walking enemy within 6 tiles before a pit edge
  * long landing zones after gaps (FANG jumps far and overshoots small islands)"""
from leveldsl import Lv

LEVELS = []


def add(name, world, lv, **kw):
    LEVELS.append(dict(name=name, world=world, map=lv, **kw))


def clouds(a, xs, y=2):
    for i, x in enumerate(xs):
        a.text(x, y + (i % 3), '~~~' if i % 2 else '~~~~')


# ======================= WORLD 1: GRUENWALD =======================
# 1-1 SONNENPFAD (400): farmland path in bright sunshine. Tutorial - run, jump, HOPPEL, shells.
# Identity: sandy path (ground surface), hay bales instead of stone, sunflowers, windmills,
# signposts, fences. Set pieces: "Kaeferallee" (3 beetles -> kick a shell into the hay wall),
# "Hoppel-Huegel" (rising hills with HOPPEL-only ledges).
a = Lv(400)
clouds(a, range(4, 400, 17))
a.ground(0, 40, 14, surf='A')
a.put(3, 13, 'P').put(1, 13, 'b').put(10, 13, 't').put(10, 12, 't')
a.gems(7, 11, 4)
a.put(20, 13, 's')
a.plat(24, 10, 5).gems(25, 8, 3).put(26, 11, 'v')   # bat hangs under platform
a.put(36, 13, 'b').put(29, 13, 's')
a.ground(44, 70, 14, surf='A')           # small pit
a.gems(41, 11, 3)
a.put(48, 13, '1')                       # HOPPEL
a.ground(56, 70, 12)                     # raised meadow
a.rect(56, 12, 56, 13, 'O')
a.plat(58, 5, 7).gems(59, 4, 5).put(64, 4, 'h')   # Hoppel-only ledge
a.put(66, 11, 'e')
a.ground(71, 100, 14, surf='A').put(73, 13, 'F')
a.rect(80, 12, 81, 13, 'O').rect(82, 10, 83, 13, 'O').rect(84, 8, 85, 13, 'O')   # hay stack stairs
a.arc(86, 6, 5)
a.put(76, 13, 'e').put(97, 13, 'b').put(94, 13, 'd')   # thistle
a.rect(88, 13, 89, 13, '^')
a.plat(103, 12, 4).gems(103, 11, 4)      # pit with floating platforms
a.plat(109, 11, 4).gems(109, 10, 4)
a.plat(115, 12, 4)
a.ground(120, 178, 14, surf='A')
a.put(124, 13, 'e').put(133, 13, 'e')  # KAEFERALLEE: kick a shell into the next one (2 beetles: lag)
a.arc(127, 10, 7)
a.rect(142, 11, 143, 13, 'O').plat(146, 9, 4).gems(146, 8, 4)   # hay wall: shells burst here
a.put(150, 13, 'b').put(158, 13, 'b')
a.put(165, 13, 'F')                      # checkpoint 2
a.rect(170, 12, 171, 13, 'O').rect(172, 10, 173, 13, 'O').rect(174, 8, 175, 13, 'O')
a.plat(176, 8, 7).gems(177, 7, 5)        # ledge over a small pit
a.ground(184, 215, 14, surf='A')
a.plat(196, 10, 5).put(198, 11, 'v').gems(196, 9, 5)
a.rect(205, 12, 207, 13, 'O').put(206, 11, 'd')    # thistle on a hay bale
a.gems(216, 10, 4)                       # 4-wide pit 216-219
a.ground(220, 250, 12)                   # plateau
a.put(228, 11, 'e').put(240, 11, 'e')
a.plat(232, 4, 6).gems(232, 3, 6)        # Hoppel-only gem ledge
a.plat(255, 11, 4).gems(255, 10, 4)      # pits 251-254 / 259-261 with stepping platform
# --- HOPPEL-HUEGEL: rising hills, sunflower field, HOPPEL-only ledges ---
a.ground(262, 280, 14, surf='A')
a.ground(281, 292, 12)
a.ground(293, 304, 10)
a.plat(286, 5, 5).gems(286, 4, 5)        # Hoppel-only ledge
a.plat(297, 3, 4).gems(297, 2, 3).put(300, 2, 'h')
a.put(299, 9, 'e')
a.arc(305, 7, 5)                         # pit 305-308 from the hilltop
a.ground(309, 322, 11)
a.put(316, 10, 's')
a.ground(323, 341, 14, surf='A').put(326, 13, 'F')   # checkpoint 3
a.plat(331, 10, 5).put(333, 11, 'v').gems(331, 9, 4).put(335, 9, 'h')
# --- finale (old second half) ---
a.ground(342, 399, 14, surf='A')
a.plat(348, 8, 5).gems(348, 7, 5)               # (no bat: hot spot after the hills)
a.rect(359, 12, 361, 13, 'O').put(360, 11, 'd')
a.rect(365, 13, 366, 13, '^')
a.rect(372, 12, 373, 13, 'O').rect(374, 10, 375, 13, 'O')
a.arc(376, 7, 6)
a.put(380, 13, 's').put(386, 13, 'h')
a.put(394, 13, 'E').put(396, 13, 'b').put(389, 13, 'b')
a.sun(13, 1).sun(150, 1).sun(280, 1)
a.sign(6).sign(121).sign(263).sign(391)
a.windmill(32).windmill(154).windmill(244).windmill(383)
a.backdrop(11, 3)                        # hills after the big pieces, before small decorations
a.sunflowers([18, 22, 158, 161, 188, 192, 264, 266, 268, 271, 273, 276, 278, 289, 292, 312, 320, 343, 345])
a.fence(42, 52).fence(122, 140).fence(184, 204).fence(325, 340).fence(352, 358)
a.sprinkle('wwbw', every=3, seed=11)
add('SONNENPFAD', 0, a)

# 1-2 BAUMKRONEN (300x25): treetops. HOPPEL vertical jumps, bats, thorn floor.
# Identity: leafy tree crowns, rope bridges, bird nests, tree houses, leaf ceiling with vines.
# Set piece: "Haengebrueckenweg" high above a thorn floor.
b = Lv(300, 28)                          # designed in a 28-row frame, top 3 rows cropped
b.ground(0, 299, 24)
b.put(2, 23, 'P').put(6, 23, '1')


def tree(lv, x, top, w=5):
    lv.col(x + w // 2, top + 1, 23, 't')
    lv.plat(x, top, w, 'V')


tree(b, 10, 19); tree(b, 17, 14); tree(b, 24, 9); b.gems(25, 7, 3)
b.put(14, 23, 's').put(18, 15, 'v')
b.plat(30, 6, 6).put(35, 4, 'h').put(33, 7, 'v')
tree(b, 38, 16, 6); b.gems(39, 14, 2).put(28, 23, 'd')   # thistle on the floor, not on the take-off edge
b.rect(31, 23, 34, 23, '^')
b.rect(44, 22, 45, 23, 'S')
tree(b, 50, 12); tree(b, 58, 8, 6); b.put(54, 13, 'v').put(59, 9, 'v'); b.arc(57, 5, 7)
b.put(52, 23, 'F')
b.rect(62, 24, 66, 27, ' ')
b.ground(62, 66, 26).rect(62, 26, 66, 26, '^')
tree(b, 68, 18); b.put(70, 17, 's')
tree(b, 75, 13); tree(b, 82, 8); b.gems(82, 6, 5).put(86, 23, 'd')   # thistle on the floor (was on the landing spot)
b.put(80, 11, 'v').put(90, 9, 'v')
b.plat(88, 12, 4).plat(94, 15, 4).plat(100, 18, 4)
b.rect(104, 20, 106, 23, 'S').put(108, 23, 'b')
b.put(118, 23, 'F')                      # checkpoint 2
# canopy route over the thorn floor: every step <= 3 rows, reachable on foot
b.rect(120, 21, 121, 23, 'S')
tree(b, 124, 18); tree(b, 131, 15); tree(b, 138, 12)
b.plat(144, 12, 6, 'V').gems(144, 10, 6)
tree(b, 150, 13, 6); tree(b, 157, 11, 5)
for sx in (146, 153, 160):               # thorn strips (4 wide), 3 safe tiles between
    b.rect(sx, 23, sx + 3, 23, '^')

tree(b, 164, 13, 6); b.put(182, 23, 'd')     # thistle after the spikes, not on the landing tree
b.put(172, 23, '1')                      # spare HOPPEL
b.put(178, 23, 's')                       # (beetle at 186 removed: lag)
b.plat(190, 20, 2).plat(194, 16, 2).plat(198, 12, 2).plat(202, 8, 2)   # sky stairs (narrow planks)
b.arc(195, 6, 9)
# --- HAENGEBRUECKENWEG: rope bridges between tree crowns, thorns below ---
tree(b, 210, 20); tree(b, 216, 17)
b.plat(221, 17, 8)                       # bridge
b.gems(222, 16, 6).put(224, 18, 'v')
tree(b, 229, 17); tree(b, 235, 14)
b.plat(240, 14, 4).plat(246, 14, 3)      # high bridge, broken in the middle (244-245)
b.gems(241, 13, 3).arc(243, 12, 4).gems(246, 13, 3).put(244, 15, 'v')
tree(b, 249, 14, 6)
b.put(226, 23, 'F')                      # checkpoint 3 (on the forest floor)
b.plat(256, 17, 3).plat(261, 20, 3)      # planks down
for sx in (231, 237, 243):               # thorn strips under the bridges (4 wide)
    b.rect(sx, 23, sx + 3, 23, '^')
# --- finale ---
b.rect(268, 24, 271, 27, ' ')            # small spike pit 268-271
b.ground(268, 271, 26).rect(268, 26, 271, 26, '^')
b.plat(278, 17, 5).put(280, 18, 'v').gems(278, 16, 5)
b.rect(286, 22, 287, 23, 'S').rect(288, 20, 289, 23, 'S')
b.put(294, 23, 'E').put(297, 23, 'b').put(282, 23, 'b')
for row in b.g:                          # every plank in the treetops is a rope bridge
    for x, ch in enumerate(row):
        if ch == '=': row[x] = 'N'
b.backdrop(9, 5)
b.house(59, 8).house(139, 12).house(251, 14)
b.stamp(28, 8, ['U']).stamp(155, 12, ['U']).stamp(219, 16, ['U']).stamp(233, 16, ['U'])
b.crop_top(3)
b.canopy(1).far_trunks(3, 9)
add('BAUMKRONEN', 0, b, music=8)       # SONG_W1_TREES

# 1-3 WOLFSWIESE (420): moonlit meadow. FANG speed, fair gaps (<= 5 tiles), long landing zones.
# Identity: night sky (moon + stars instead of clouds), howling-wolf rocks, bones, tall grass,
# slime puddles and drips. Set piece: "Wolfsrennen" - a rhythm of short gaps at full speed.
c = Lv(420)
c.ground(0, 40, 14).put(3, 13, 'P').put(9, 13, '4').gems(14, 11, 6)
c.put(22, 13, 's').put(30, 13, 'b')
c.arc(40, 9, 6)                          # gap 41-44
c.ground(45, 75, 14)
c.put(52, 13, 's').put(60, 13, 's').rect(64, 13, 65, 13, '^')
c.gems(76, 10, 4)                        # gap 76-79
c.ground(80, 110, 13).put(84, 12, 'F')
c.plat(92, 9, 5).gems(92, 8, 4).put(94, 8, 'd')
c.put(98, 12, 'e')
c.arc(110, 8, 6)                         # gap 111-115 (5)
c.ground(116, 150, 14)
c.put(124, 13, 's').put(133, 13, 's')   # slime pack
c.rect(127, 13, 128, 13, '^')
c.plat(121, 9, 4).put(123, 8, 'h')
c.gems(151, 11, 3)                       # gap 151-153
c.ground(154, 185, 14)
c.put(160, 13, '4').put(165, 13, 'F')    # spare wolf + checkpoint 2
c.plat(170, 9, 5).put(172, 10, 'v').gems(170, 8, 5)
c.gems(186, 9, 4)                        # gap 186-189
c.ground(190, 225, 12)                   # plateau
c.put(200, 11, 's').put(210, 11, 's')
c.rect(215, 10, 217, 11, 'S').put(216, 9, 'd')
c.gems(226, 9, 4)                        # gap 226-229, step down
c.ground(230, 270, 14)
c.plat(238, 9, 5).put(240, 10, 'v').gems(238, 8, 5)
c.put(248, 13, 's')
c.plat(253, 8, 5).put(255, 9, 'v').gems(253, 7, 5)
# --- WOLFSRENNEN: short gaps in a steady rhythm, gem arcs show the beat ---
c.arc(270, 9, 6)                         # gap 271-274
c.ground(275, 290, 14)
c.put(281, 13, 's')
c.arc(290, 10, 5)                        # gap 291-293
c.ground(294, 306, 13)
c.arc(306, 9, 6)                         # gap 307-310
c.ground(311, 325, 14).put(313, 13, 'F')   # checkpoint 3
c.plat(317, 9, 5).put(319, 10, 'v').gems(317, 8, 5)
c.arc(325, 10, 5)                        # gap 326-328
c.ground(329, 349, 14)
c.put(338, 13, 's')
# --- finale ---
c.arc(350, 9, 6)                         # gap 351-354
c.ground(355, 383, 14)
c.put(363, 13, 's').put(372, 13, 'e')
c.put(379, 13, 'F')                      # checkpoint 4, right before the tricky spot
# WOLFSSPRUNG: single-tile rock pillars over a bottomless gap, a bat patrolling above.
# FANG is fast - the trick is to tap, not hold, the run button.
c.col(386, 12, 17, 'S')                  # gap 384-385, up 2
c.col(390, 10, 17, 'S')                  # gap 387-389, up 2
c.rect(393, 12, 394, 17, 'S')           # gap 391-392, down 2 (2 wide: FANG slides)
c.col(397, 9, 17, 'S')                   # gap 395-396, up 3 (single tile)
c.arc(384, 10, 3).arc(387, 8, 3).arc(391, 8, 2).arc(395, 7, 2).arc(398, 7, 3)
c.put(392, 6, 'v')                       # patrols over the pillars
c.ground(401, 419, 12)                   # gap 398-400, down 3
c.put(413, 11, 'E').put(416, 11, 'b').put(406, 11, 'b')
c.moon(16, 1).moon(232, 1).moon(372, 2)
c.wolfrock(33).wolfrock(68).wolfrock(140).wolfrock(203).wolfrock(296).wolfrock(342).wolfrock(375)
c.backdrop(23, 7)                        # hills after moon + wolf rocks, before small decorations
c.stars(7, 4)
c.drips(2).sprinkle('pp,rp%w', every=2, seed=5)
add('WOLFSWIESE', 0, c, music=9)       # SONG_W1_NIGHT

# 1-B KOENIGSSCHLEIM: mini-boss arena (one screen, walls left/right, two escape ledges)
# continues the moonlit meadow of 1-3
k = Lv(20)
k.ground(0, 19, 14)
k.rect(0, 3, 0, 13, 'S').rect(19, 3, 19, 13, 'S')
k.plat(2, 9, 3).plat(15, 9, 3)
k.put(2, 13, 'P').put(4, 13, '1')       # HOPPEL helps stomping
k.put(14, 13, 'Q')                       # the King
k.put(9, 6, 'h')
k.moon(5, 2).stars(5, 2, (1, 7))
k.drips(2).sprinkle(',p%,', every=2, seed=3)
add('KOENIGSSCHLEIM', 0, k, music=4)


# ======================= WORLD 2: KRISTALLHOEHLEN =======================
# 2-1 KRISTALLGROTTE (380): into the crystal cave. TANKO (dash = B breaks cracked walls 'X',
# stomp = down in the air breaks cracked floors). Leitgegner: Hoehlenspinne (psi) - hangs under
# the ceiling and drops when you pass below. Identity: rock ceiling with stalactites, crystal
# clusters and big crystals, stalagmites, low tunnels, a high dripstone hall.
g = Lv(380)
clouds(g, (3, 9), 2)
g.ground(0, 13, 14)                                  # outside: grass
g.ground(14, 70, 14, surf='ö', body='ä')
g.put(3, 13, 'P').put(8, 13, '3')                    # TANKO
g.gems(5, 11, 3)
g.ceiling(12, 13, 1).ceiling(14, 379, 2)             # cave mouth, then the cave
g.rect(12, 2, 13, 3, ' ')
# --- section A: first spider, first cracked wall (passable on foot too: 3 high) ---
g.put(28, 3, 'ψ')
g.gems(26, 9, 5)
g.rect(36, 11, 36, 13, 'X')                          # cracked wall: dash through or jump over
g.put(46, 13, 'e')
g.put(52, 3, 'ψ')
g.rect(58, 11, 59, 13, 'K').gems(58, 10, 2)          # crystal block
# --- section B: low tunnel sealed by a cracked wall (TANKO or a jump through the gap above) ---
g.ceiling(62, 84, 8)                                 # low ceiling: no high jumps
g.put(64, 13, '3')                                   # spare TANKO before the seal
g.rect(72, 11, 73, 13, 'X')                          # seal (2 thick); on foot: jump into the
g.gems(66, 12, 4)                                    #   3-row gap? no - row 9/10 is free: hop over
g.ground(71, 95, 14, surf='ö', body='ä')
g.put(80, 13, 'e')
g.put(88, 13, 'F')                                   # checkpoint 1
# --- section C: crystal pits, spiders above the landing spots ---
g.arc(95, 10, 3)                                     # pit 96-97 (first pit of the world: gentle)
g.ground(98, 103, 14, surf='ö', body='ä').put(101, 3, 'ψ')
g.arc(103, 9, 4)                                     # pit 104-106
g.ground(107, 150, 14, surf='ö', body='ä')
g.put(110, 3, 'ψ')
g.plat(116, 10, 4, 'K').gems(116, 9, 4)
g.put(124, 13, 'e')
# --- section D: high dripstone hall (ceiling lifted), climb crystal ledges for gems ---
g.rect(130, 0, 175, 2, ' ').ceiling(130, 175, 0)
g.col(134, 11, 13, 'ä').col(135, 11, 13, 'ä')        # stalagmite pillars (3 high: TANKO jumps low)
g.plat(138, 8, 4, 'K').plat(144, 5, 4, 'K').gems(144, 4, 4).put(147, 3, 'h')
g.plat(150, 8, 3, 'K')
g.put(141, 4, 'v')
g.ground(151, 175, 14, surf='ö', body='ä')
g.col(160, 11, 13, 'ä').col(161, 11, 13, 'ä')
g.put(156, 13, 'e').put(168, 13, 'e')
# --- section E: cracked floor over a hidden gem pocket (stomp through), checkpoint 2 ---
g.ground(176, 230, 14, surf='ö', body='ä')
g.put(180, 13, 'F')                                  # checkpoint 2
g.rect(188, 14, 195, 14, 'X')                        # cracked floor
g.rect(188, 15, 195, 16, ' ').gems(189, 16, 6)       # pocket with gems; jump out through the hole
g.put(204, 3, 'ψ').put(214, 13, 'e')
g.arc(222, 10, 5)
g.rect(226, 11, 227, 13, 'K')
# --- section F: spider alley under a low ceiling ---
g.ceiling(232, 290, 4)
g.ground(231, 290, 14, surf='ö', body='ä')
g.put(238, 5, 'ψ').put(252, 5, 'ψ').put(266, 5, 'ψ')
g.gems(244, 11, 4).gems(258, 11, 4)
g.put(276, 13, 'e')
g.arc(290, 9, 5)                                     # pit 291-294
g.ground(295, 379, 14, surf='ö', body='ä')
g.put(300, 13, 'F')                                  # checkpoint 3
g.plat(306, 10, 4, 'K').put(308, 11, 'v').gems(306, 9, 4)
g.put(318, 3, 'ψ')
g.rect(328, 10, 329, 13, 'X')                        # big cracked wall: dash, or climb the
g.rect(320, 12, 321, 13, 'K').plat(323, 10, 3, 'K')  #   crystal steps and jump over
g.put(338, 13, 'e').put(350, 3, 'ψ')
g.rect(356, 12, 357, 13, 'K').rect(358, 10, 359, 13, 'K')
g.arc(360, 7, 5)
g.put(372, 13, 'E').put(376, 13, 'b')
g.bigcrystal(20).bigcrystal(84).bigcrystal(164).bigcrystal(244).bigcrystal(312).bigcrystal(366)
g.stalactites(4, 13)
g.sprinkle('κμκ', every=3, seed=21, x0=14)
g.sprinkle('|', every=4, seed=8, x0=14)
add('KRISTALLGROTTE', 1, g)

# 2-2 TIEFSCHLUCHT (200x40): a deep gorge. PYRO (hold A in the air = glide, B = fire).
# Identity: open sky above, far gorge wall behind, waterfalls, rock ledges with dripstones.
# Route: descend the shaft (or glide over to the mesa with a heart) -> gorge floor ->
# set piece "DRACHENFLUG": glide from rock pillar to rock pillar over the abyss (PYRO only,
# a spare PYRO waits before each glide) -> zigzag climb up the far wall to the exit.
g = Lv(200, 40)
clouds(g, (4, 30, 60, 95, 130, 165), 1)
g.ground(0, 13, 8, surf='G', body='ä')               # left rim
g.put(2, 7, 'P').put(7, 7, '2')                      # PYRO right at the start
g.gems(4, 5, 3)
# --- part 1: the shaft (ledges down) and the mesa (glide over for a heart) ---
g.ledge(14, 19, 13).ledge(24, 31, 17).ledge(14, 20, 22).ledge(24, 31, 27)
g.gems(15, 12, 4).gems(26, 16, 4).gems(15, 21, 4)
g.put(26, 11, 'v')                                   # bat in the shaft
g.rect(32, 10, 40, 26, 'ä').rect(32, 10, 40, 10, 'ö').rect(32, 27, 40, 27, 'ü')   # mesa
g.arc(20, 7, 9).put(38, 9, 'h').gems(34, 9, 3)       # glide path to the mesa
g.put(29, 26, 's')                                   # slime on the lowest ledge
# --- part 2: gorge floor ---
g.ground(14, 73, 33, surf='ö', body='ä')
g.put(36, 28, 'ψ')                                   # spider under the mesa overhang
g.put(44, 32, 'F')                                   # checkpoint 1
g.rect(48, 32, 51, 32, '^')
g.put(54, 32, 'e').gems(48, 29, 4)
g.put(63, 32, 's')
g.ledge(62, 65, 29).ledge(67, 70, 25)                # steps up to the first pillar
g.put(59, 32, '2')                                   # spare PYRO before the glides (open above: not under a ledge)
# --- part 3: DRACHENFLUG - pillars over the abyss (gaps 12, 14, 16, 8) ---
g.ground(74, 78, 22, surf='ö', body='ä')
g.arc(80, 18, 9)
g.put(85, 16, 'v')
g.ground(91, 93, 24, surf='ö', body='ä')
g.arc(96, 20, 9).put(101, 22, 'v')
g.ground(108, 113, 26, surf='ö', body='ä')
g.put(109, 25, 'F').put(112, 25, '2')                # checkpoint 2 + spare PYRO on the pillar
g.arc(116, 22, 11).put(124, 24, 'v')
g.ground(130, 133, 29, surf='ö', body='ä').put(131, 28, 'h')
g.gems(135, 27, 5)
# --- part 4: climb the far wall ---
g.ground(142, 164, 31, surf='ö', body='ä')
g.put(144, 30, 'F')                                  # checkpoint 3
g.ledge(147, 151, 27).gems(148, 26, 3)
g.ledge(155, 160, 23).put(157, 25, 'ψ')              # spider under the ledge (3-wide chimneys: 24px mounts)
g.put(161, 30, 's')
g.ledge(145, 150, 19).put(148, 15, 'v')            # (not above 151: PYRO bumps its head)
g.ledge(156, 162, 15).gems(157, 14, 4)
g.ground(165, 199, 12, surf='ö', body='ä')           # top of the far wall
g.put(170, 11, 'e').put(178, 11, 's')
g.rect(182, 9, 199, 11, 'ä').rect(182, 8, 199, 8, 'G')
g.rect(180, 10, 181, 11, 'ä').rect(180, 10, 181, 10, 'ö')   # step
g.put(195, 7, 'E').put(198, 7, 'b').put(186, 7, 'b')
# --- decoration ---
for x, y0, y1 in ((58, 12, 32), (120, 11, 39), (138, 12, 39)):
    for y in range(y0, y1 + 1): g.deco(x, y, 'ω')
g.stalactites(3, 17)
g.sprinkle('κμ', every=4, seed=5, x0=14, x1=180)
g.bigcrystal(46).bigcrystal(150)
g.farwall(14, 181, 11)
add('TIEFSCHLUCHT', 1, g, max_gap=16, music=10, air_ok=True)   # bats over the glide: a hit = fall, not stranded   # SONG_W2_GORGE

# 2-3 ALTE MINE (360): an abandoned mine. TANKO (dash breaks crates and cracked walls).
# Leitgegner: Minenwaechter (knights, 2 hits) in the galleries. Identity: wooden supports with
# hanging lanterns, rails, crate stacks, scaffolds. Set pieces: KISTENLAGER (crate walls -
# dash through with TANKO or climb the crate steps), GERUESTSCHACHT (scaffolds over a deep pit),
# WAECHTERGALERIE (knights under a low ceiling), EINSTURZSTOLLEN (cracked walls and floor).
m = Lv(360)
clouds(m, (2, 8), 2)
m.ground(0, 11, 14)
m.ground(12, 66, 14, surf='ö', body='ä')
m.put(3, 13, 'P').put(8, 13, '3')                    # TANKO
m.ceiling(12, 359, 3)
m.rect(12, 0, 12, 3, 'ι').rect(12, 3, 15, 3, 'π')    # mine portal (timber frame)
m.gems(16, 11, 4)
m.rect(28, 12, 29, 13, 'C').gems(28, 11, 2)          # first crates (2 high)
m.put(40, 13, 'k')                                   # first mine guard
# --- KISTENLAGER ---
m.rect(50, 12, 51, 13, 'C').rect(52, 10, 53, 13, 'C')            # crate steps ...
m.rect(56, 8, 57, 13, 'C')                                       # ... and a crate wall (6 high)
m.rect(54, 12, 55, 13, 'C').gems(54, 11, 2)
m.rect(58, 12, 61, 13, 'C').gems(58, 9, 4)                       # crate pile behind the wall
m.arc(66, 10, 3)                                     # pit 67-68 (TANKO jumps short, little run-up)
m.ground(69, 125, 14, surf='ö', body='ä')            # 126-155: the shaft (deep pit)
m.put(74, 13, 'F')                                   # checkpoint 1
m.rect(80, 11, 81, 13, 'C').rect(82, 8, 83, 13, 'C').rect(84, 11, 85, 13, 'C')
m.put(82, 7, 'h')                                    # heart on top of the stack (climb the side crates)
m.put(90, 5, 'v').put(98, 13, 'k').put(88, 13, 'e')
m.rect(104, 9, 105, 13, 'X')                         # cracked wall; on foot: the scaffold over it
m.scaffold(100, 10, 3)
# --- GERUESTSCHACHT: scaffolds over a deep pit, ceiling lifted ---
m.rect(112, 0, 160, 3, ' ').ceiling(112, 160, 0)
m.put(118, 13, '3')                                  # spare TANKO before the shaft
m.scaffold(126, 12, 3).scaffold(131, 11, 3).scaffold(136, 12, 3).scaffold(141, 10, 3).scaffold(146, 12, 3).scaffold(151, 11, 3)
m.arc(128, 9, 4).arc(133, 8, 4).arc(138, 8, 4).arc(143, 7, 4).arc(148, 8, 4)   # gaps of 2 (TANKO jumps short)
m.put(143, 5, 'v')
m.ground(156, 201, 14, surf='ö', body='ä')
# --- WAECHTERGALERIE: low ceiling, knights ---
m.put(160, 13, 'F')                                  # checkpoint 2
m.ceiling(166, 230, 8)
m.put(172, 13, 'k').put(184, 9, 'ψ').put(190, 13, 'k')
m.gems(176, 13, 3).gems(194, 13, 3)
m.arc(201, 11, 3)                                    # pit 202-203 (low ceiling: flat jump)
m.ground(204, 300, 14, surf='ö', body='ä')
m.put(212, 9, 'ψ').put(220, 13, 'k')
# --- KRIECHSTOLLEN: only 2 rows high - on foot only, a mount stays behind ---
m.rect(224, 3, 233, 10, 'ä').rect(224, 11, 233, 11, 'ü')
m.gems(226, 13, 6)
# --- EINSTURZSTOLLEN ---
m.put(236, 13, 'F')                                  # checkpoint 3
# SCHATZKAMMER (user idea): visible, but closed by a cracked wall on its RIGHT side. Climb over it
# on foot; the TANKO waits further right -> ride BACK and dash into the wall from the right.
m.rect(238, 12, 239, 13, 'C')                        # crate step up onto the chamber roof
m.rect(240, 9, 248, 9, 'ö').rect(240, 10, 240, 13, 'ä')
m.rect(248, 10, 248, 13, 'X')                        # the cracked wall (TANKO dash from the right)
m.gems(241, 13, 3).gems(243, 11, 3).put(246, 13, 'Λ').put(247, 13, 'o')
m.put(266, 13, '3')                                  # TANKO (behind the cracked floor)m.rect(252, 14, 259, 14, 'X')                        # cracked floor over a gem pocket
m.rect(252, 15, 259, 16, ' ').gems(253, 16, 6)
m.put(264, 4, 'v').put(272, 13, 'e')
m.rect(278, 9, 279, 13, 'X').rect(275, 11, 276, 13, 'C').scaffold(272, 8, 3)   # big cracked wall
m.put(286, 13, 'k')
m.arc(300, 10, 4)                                    # pit 301-303
m.ground(304, 359, 14, surf='ö', body='ä')
m.put(312, 4, 'ψ')
m.rect(320, 12, 321, 13, 'C').rect(322, 10, 323, 13, 'C')
# --- exit: up into daylight ---
m.rect(330, 0, 359, 2, ' ')
m.rect(330, 3, 359, 3, ' ')
m.ground(330, 359, 14)
m.put(352, 13, 'E').put(356, 13, 'b').put(346, 13, 'b')
clouds(m, (336, 348), 1)
# --- decoration ---
m.supports(16, 325, 11)
m.rails(18, 48).rails(156, 199).rails(306, 328)
m.stalactites(7, 31)
m.sprinkle('κμ', every=6, seed=9, x0=14, x1=328)
m.bigcrystal(96).bigcrystal(228)
add('ALTE MINE', 1, m, music=11)   # SONG_W2_MINE

# 2-B KRISTALLGOLEM: mini-boss arena in a crystal cave (one screen, two ledges to stomp from)
q = Lv(20)
q.ground(0, 19, 14, surf='ö', body='ä')
q.ceiling(0, 19, 1)
q.rect(0, 2, 0, 13, 'ä').rect(19, 2, 19, 13, 'ä')
q.rect(1, 12, 2, 13, 'K').rect(17, 12, 18, 13, 'K')   # crystal steps at the walls
q.plat(1, 9, 5, 'π').plat(14, 9, 5, 'π')            # beams (one-way): drop onto its head from here
q.put(4, 13, 'P')
q.put(14, 13, 'Z')                                   # the golem
q.put(9, 5, 'h')
q.stalactites(3, 5)
q.stamp(7, 12, ['αβ', 'γδ'])
q.sprinkle('κμ', every=2, seed=7)
add('KRISTALLGOLEM', 1, q, music=4)


# ======================= WORLD 3: TIEFE HOEHLEN =======================
# Few enemies, tricky jumps. Darker palette (set in level_start for world index 2).
# New: crumbling platforms (chi) fall away 24 frames after you step on them and grow back;
# falling stalactites (nu) tremble and crash down when you come close, then grow back.
# Checkpoints get rarer: 3-1 two, 3-2 two, 3-3 one.

def dground(lv, x0, x1, top):
    return lv.ground(x0, x1, top, surf='τ', body='σ')

def dceil(lv, x0, x1, bottom):
    return lv.ceiling(x0, x1, bottom, body='σ', under='υ')

def pillar(lv, x, top, w=2):
    return lv.ground(x, x + w - 1, top, surf='τ', body='σ')

# 3-1 TROPFSTEINKLUFT (340): first contact with the new hazards, HOPPEL for one high wall.
t = Lv(340)
dceil(t, 0, 339, 2)
dground(t, 0, 40, 14)
t.put(2, 13, 'P')
t.put(16, 3, 'ν').put(24, 3, 'ν').gems(15, 11, 3).gems(23, 11, 3)    # learn: they fall as you come
t.rect(32, 14, 33, 14, 'χ').rect(32, 15, 33, 17, ' ')                 # learn: crumble over a tiny hole
t.put(10, 13, 's')
# --- pillar field over the abyss (gaps 3) ---
pillar(t, 44, 12); pillar(t, 49, 10); pillar(t, 54, 11, 1); pillar(t, 58, 9); pillar(t, 63, 12); pillar(t, 68, 10)
t.put(54, 3, 'ν')                                    # drip right above the 1-wide pillar: wait for it
t.arc(46, 8, 3).arc(51, 7, 3).arc(60, 6, 3).arc(65, 8, 3)
dground(t, 73, 95, 13)
t.put(80, 3, 'v')
# --- crumble bridge over a long pit: do not stop ---
t.rect(96, 12, 110, 12, 'χ').gems(98, 10, 11)
dground(t, 111, 150, 13)
t.put(115, 12, 'F')                                  # checkpoint 1
t.put(121, 12, '1')                                  # HOPPEL
# --- high wall: HOPPEL only (7 rows) ---
dceil(t, 128, 175, 0)
t.rect(128, 1, 175, 2, ' ')
t.put(134, 1, 'ν').put(140, 1, 'ν')
pillar(t, 146, 6, 4)
t.gems(146, 5, 4).put(149, 5, 'h')
t.rect(150, 13, 175, 17, ' ')                        # behind the wall: crumbles over the abyss
t.rect(152, 8, 154, 8, 'χ').rect(158, 9, 160, 9, 'χ').rect(164, 8, 166, 8, 'χ').rect(170, 10, 172, 10, 'χ')
t.arc(155, 6, 3).arc(161, 7, 3).arc(167, 6, 3)
dground(t, 176, 230, 13)
# --- drip alley: low ceiling, pits ---
dceil(t, 186, 260, 6)
t.put(186, 12, 'F')                                  # checkpoint 2 (under the low ceiling)
t.put(194, 7, 'ν').put(202, 7, 'ν').put(209, 7, 'ν')
t.rect(204, 13, 206, 17, ' ')                        # pit 204-206 right below a drip
t.put(216, 7, 'ν').put(222, 7, 'ν').put(226, 7, 'ν')
t.rect(219, 13, 221, 17, ' ')
dground(t, 231, 260, 13).rect(233, 13, 235, 17, ' ').put(240, 7, 'ν').put(238, 12, 's')
t.rect(249, 13, 251, 17, ' ').put(250, 7, 'ν')
# --- finale: narrow crumble pillars ---
dground(t, 261, 270, 13)
t.put(268, 4, 'v')
for x, top in ((274, 11), (278, 10), (282, 11), (286, 9), (290, 11)):
    t.rect(x, top, x + 1, top, 'χ')                  # floating crumbles over the abyss: keep moving!
t.arc(276, 8, 3).arc(284, 7, 3)
dground(t, 294, 339, 12)
t.put(300, 3, 'ν').put(312, 11, 's')
t.put(330, 11, 'E').put(334, 11, 'b').put(322, 11, 'b')
# --- decoration ---
t.stalactites(4, 41)
t.sprinkle('φφμ', every=4, seed=11)
add('TROPFSTEINKLUFT', 2, t, music=12)   # SONG_W3_DEEP

# 3-2 SCHWARZER SEE (340): an underground lake - the water is deadly (fall in = lost life).
# Stepping stones, FANG for the long leaps over open water (sprint B + jump), crumbling stones,
# stalactites over the landing spots, bats over the water. 2 checkpoints.
def lake(lv, x0, x1):
    """dark water in the two bottom rows wherever nothing stands"""
    for x in range(x0, x1 + 1):
        if lv.g[lv.h - 2][x] == ' ': lv.g[lv.h - 2][x] = 'ε'
        if lv.g[lv.h - 1][x] == ' ': lv.g[lv.h - 1][x] = 'ζ'
    return lv

s = Lv(340)
dceil(s, 0, 339, 2)
dground(s, 0, 30, 12)
s.put(2, 11, 'P')
s.put(14, 3, 'ν').gems(12, 9, 4)
# --- first stepping stones (on foot) ---
pillar(s, 34, 13); pillar(s, 39, 12); pillar(s, 44, 13, 1); pillar(s, 48, 12)
s.arc(31, 9, 3).arc(36, 9, 3).arc(41, 8, 3).arc(45, 9, 3)
s.put(42, 5, 'v')
dground(s, 53, 80, 12)
s.put(56, 11, 'F')                                   # checkpoint 1
s.put(62, 11, '4')                                   # FANG
s.put(72, 3, 'ν').gems(70, 9, 4)
# --- FANG leaps over open water (gaps of 8: FANG only, sprint with B) ---
pillar(s, 89, 12, 3).gems(89, 11, 3)
pillar(s, 100, 11, 3)
s.rect(106, 11, 108, 11, 'χ')                        # crumbling stepping stone
pillar(s, 112, 12, 2)
s.arc(83, 8, 5).arc(94, 7, 5).arc(115, 8, 5)
# no enemies over the FANG leaps: a hit costs the wolf mid-air -> stuck between 8-wide gaps
dground(s, 122, 150, 12)
s.put(126, 11, 'F')                                  # checkpoint 2 (the last one)
# KRIECHGANG: only 2 rows high - the wolf stays behind (dismount with SELECT); the stepping
# stones after it are on foot only (1-wide stones under a low ceiling; user: impossible on the wolf)
dceil(s, 139, 150, 9)
s.put(132, 3, 'ν').gems(141, 11, 8)
# --- TRITTSTEINPFAD: single stones and crumbles, low ceiling with stalactites ---
dceil(s, 168, 200, 7)
for x, top, w in ((154, 12, 1), (158, 11, 1), (162, 12, 1), (171, 12, 1), (175, 12, 2), (184, 12, 2),
                  (188, 11, 3), (194, 12, 1), (198, 12, 2)):
    pillar(s, x, top, w)
s.rect(166, 11, 167, 11, 'χ').rect(180, 11, 181, 11, 'χ')
s.put(176, 8, 'ν').put(194, 8, 'ν').put(186, 8, 'ν')
s.gems(158, 10, 1).gems(189, 10, 2)
dground(s, 203, 230, 12)
s.put(215, 11, 's').put(222, 3, 'ν').gems(206, 9, 5)
# --- finale: crumble bridges up to the exit ---
pillar(s, 235, 11)
s.rect(239, 10, 244, 10, 'χ')                        # long crumble bridge: keep running
pillar(s, 248, 9)
s.rect(253, 8, 254, 8, 'χ')
pillar(s, 258, 10, 1)
pillar(s, 262, 8)
s.rect(267, 9, 269, 9, 'χ')
s.put(266, 4, 'v')
pillar(s, 273, 10)
s.rect(277, 9, 278, 9, 'χ')
pillar(s, 282, 8, 3)
dground(s, 288, 339, 9)
s.put(296, 3, 'ν')
s.put(330, 8, 'E').put(334, 8, 'b').put(322, 8, 'b')
s.arc(240, 7, 5).arc(263, 5, 4).arc(277, 6, 3)
# --- decoration ---
s.stalactites(4, 43)
s.sprinkle('φφμ', every=4, seed=12)
lake(s, 0, 339)
add('SCHWARZER SEE', 2, s, music=13, max_gap=8)    # SONG_W3_LAKE

# 3-3 ABGRUND (130x60): a vertical descent. Only ONE checkpoint.
# Shaft 1: zigzag ledges down the walls, the open middle column falls into the void.
# Tunnel with the checkpoint. Shaft 2: floating stones and crumbles down to the bottom,
# a stalactite hangs over a crumble. Finale at the very bottom: crumbles and single stones
# over the void under a low ceiling with stalactites.
def skin(lv):
    """dark rock: top surfaces -> DROCK_TOP, undersides -> DROCK_BOT"""
    solid = 'στυχ'
    for y in range(lv.h):
        for x in range(lv.w):
            if lv.g[y][x] != 'σ': continue
            if y > 0 and lv.g[y - 1][x] not in solid: lv.g[y][x] = 'τ'
            elif y + 1 < lv.h and lv.g[y + 1][x] not in solid: lv.g[y][x] = 'υ'
    return lv

def dledge(lv, x0, x1, y):
    return lv.rect(x0, y, x1, y + 1, 'σ')

a3 = Lv(130, 60, fill='σ')
a3.rect(2, 2, 29, 59, ' ')                           # shaft 1
a3.rect(30, 23, 55, 26, ' ')                         # tunnel
a3.rect(56, 23, 127, 59, ' ')                        # shaft 2 + finale hall
a3.rect(78, 23, 127, 43, 'σ')                        # low ceiling over the finale
# --- shaft 1: zigzag down the walls (middle column 14-17 = the void) ---
dledge(a3, 2, 13, 6); dledge(a3, 18, 29, 10); dledge(a3, 2, 13, 14)
dledge(a3, 18, 29, 18); dledge(a3, 2, 13, 22); dledge(a3, 18, 29, 27)
a3.rect(10, 14, 13, 15, ' ').rect(10, 14, 13, 14, 'χ')   # crumbling edge
a3.rect(2, 22, 5, 23, ' ').rect(2, 22, 5, 22, 'χ')
a3.put(4, 5, 'P').gems(8, 4, 4)
a3.put(22, 12, 'ν')                                  # hangs under the 10-ledge, falls onto the 18-ledge
a3.put(8, 16, 'ν')
a3.put(16, 20, 'v')                                  # bat in the void column
a3.gems(20, 16, 3).gems(6, 20, 3).arc(14, 25, 5)
# --- tunnel: the one checkpoint ---
a3.put(36, 26, 'F').put(44, 26, 'h').gems(40, 24, 3).gems(48, 24, 3)
# --- shaft 2: floating stones, crumbles ---
dledge(a3, 58, 61, 31)
a3.rect(65, 35, 66, 35, 'χ')
dledge(a3, 70, 72, 38)
dledge(a3, 75, 76, 42)
a3.rect(71, 46, 72, 46, 'χ')
a3.put(71, 40, 'ν')                                  # hangs under the 38-stone, over the crumble
dledge(a3, 64, 66, 49)
dledge(a3, 69, 71, 53)
a3.put(64, 28, 'v')
a3.gems(59, 29, 3).gems(70, 36, 3).gems(64, 47, 3)
# --- finale over the void ---
a3.rect(75, 52, 76, 52, 'χ').rect(80, 51, 81, 51, 'χ')
dledge(a3, 85, 85, 52)
a3.rect(89, 50, 90, 50, 'χ').rect(94, 51, 95, 51, 'χ')
dledge(a3, 99, 99, 49)
a3.rect(103, 50, 104, 50, 'χ')
a3.rect(108, 51, 127, 59, 'σ')
a3.put(86, 44, 'ν').put(99, 44, 'ν').put(92, 46, 'v')
a3.arc(78, 49, 5).arc(92, 48, 5).gems(102, 48, 3)
a3.put(124, 50, 'E').put(116, 50, 'b')
# --- secret: HOPPEL LEFT of the start, hidden in a tunnel behind a boulder (off-screen at the start).
# The map grows 16 columns to the left; 4 unused void rows at the bottom go (8192-byte limit).
OX = 16
a3.g = [['σ'] * OX + row for row in a3.g[:56]]
a3.w += OX; a3.h = 56
a3.rect(2, 1, 17, 5, ' ')                            # tunnel through the old left wall
a3.rect(11, 5, 13, 5, 'σ')                           # boulder: jump over it
a3.put(5, 5, '1').gems(7, 4, 3)
skin(a3)
a3.stalactites(5, 33)
add('ABGRUND', 2, a3, music=14, max_gap=16)         # SONG_W3_ABYSS

# 3-B HOEHLENWURM: one-screen arena, flat dark floor with three burrows (x 4-5, 9-10, 14-15),
# two rock ledges at the walls to drop onto its head from.
w = Lv(20)
dground(w, 0, 19, 14)
dceil(w, 0, 19, 1)
w.rect(0, 2, 0, 13, 'σ').rect(19, 2, 19, 13, 'σ')
for x in (4, 9, 14):
    w.put(x, 14, 'η').put(x + 1, 14, 'ς')
w.rect(1, 9, 3, 10, 'σ').rect(16, 9, 18, 10, 'σ')     # ledges
skin(w)
w.put(2, 13, 'P')
w.put(9, 13, 'Ψ')                                    # the worm (middle burrow)
w.put(9, 5, 'h')
w.stalactites(3, 9)
add('HOEHLENWURM', 2, w, music=4)                    # SONG_BOSS


# ======================= WORLD 4: FEUERBERGE =======================
# 4-1 GLUTSCHLOT (330x17): SHOOT'EM-UP inside the volcano (user wish: a non-jump'n'run level).
# The rider starts on the LIBELLE (giant dragonfly); the screen scrolls by itself, d-pad = free
# flight, B/A = rapid fire. Lava below, rock ceiling above. Squeezed against a wall by the left
# screen edge = lost life. Set pieces: EINFLUG (fire spirits in waves), SAEULENHALLE (pillars from
# ceiling and lava, lava flames), RISSWAENDE (shoot the cracked plug free in time!), FLEDERMAUS-
# STOLLEN (narrow tunnel), SCHLANGENGANG (zigzag tunnel), exit door on a ledge. 1 checkpoint.
v = Lv(330, 17)
def col(x0, x1, top, bot):        # solid rock column rows top..bot (dark rock, jagged edges)
    v.rect(x0, top, x1, bot, 'σ')
    if top > 0: v.rect(x0, top, x1, top, 'τ')
    if bot < 14: v.rect(x0, bot, x1, bot, 'υ')
    return v
v.rect(0, 0, 329, 1, 'σ').rect(0, 1, 329, 1, 'υ')            # ceiling
v.rect(0, 15, 329, 15, 'L').rect(0, 16, 329, 16, 'l')        # lava sea
v.put(3, 8, 'P').put(4, 8, 'Ξ')                               # starts flying on the LIBELLE
# --- EINFLUG: open hall, gems, fire spirits in waves ---
v.arc(14, 9, 5).arc(24, 5, 5)
v.put(34, 5, 'Θ').put(36, 11, 'Θ')
v.gems(40, 8, 4)
v.put(50, 5, 'Θ').put(54, 11, 'Θ')
v.arc(56, 10, 4)
# --- SAEULENHALLE: pillars from the ceiling and out of the lava, flames leap between them ---
col(64, 66, 2, 8)                                             # from above: fly low
v.put(70, 14, 'f')
col(74, 76, 8, 14)                                            # from the lava: fly high
v.gems(75, 4, 2)
col(84, 86, 2, 9)
v.put(89, 14, 'f')
col(94, 96, 7, 14)
col(104, 106, 2, 6).put(105, 12, 'h')                          # heart under the last pillar
col(104, 106, 13, 14)
# --- RISSWAENDE: full walls with a cracked plug - shoot it open before the screen pushes you ---
col(118, 118, 2, 14).rect(118, 7, 118, 10, 'X')              # plug in the middle
v.arc(112, 8, 4)
v.put(130, 11, 'Θ')
col(138, 138, 2, 14).rect(138, 3, 138, 6, 'X')               # plug high up
v.gems(132, 4, 4)
col(152, 152, 2, 14).rect(152, 10, 152, 13, 'X')             # plug down low
v.gems(146, 12, 4)
# --- checkpoint ---
v.put(162, 8, 'F')
# --- FLEDERMAUS-STOLLEN: the cave narrows, bats hang under the ceiling ---
col(170, 214, 2, 4)                                           # low ceiling (open rows 5-11)
col(170, 214, 12, 14)
v.put(200, 5, 'v')                                            # one bat (swoops down)
v.put(180, 7, 'Θ').put(192, 9, 'Θ').put(210, 8, 'Θ')
v.gems(172, 8, 4).gems(192, 7, 3).gems(208, 9, 3)
col(186, 187, 5, 6); col(196, 197, 10, 11)                      # rock knots in the tunnel
# --- SCHLANGENGANG: zigzag tunnel (always 5 rows open) ---
col(222, 290, 12, 14)                                         # floor rock
for i in range(5):                                            # 10 wide segments, 4 open columns between
    x = 222 + i * 14
    if i % 2 == 0:
        col(x, x + 9, 7, 11); v.gems(x + 3, 4, 4)                 # floor up: fly high (rows 2-6)
    else:
        col(x, x + 9, 2, 6); v.gems(x + 3, 9, 4)                  # roof down: fly low (rows 7-11)
v.put(236, 9, 'Θ').put(264, 4, 'Θ').put(278, 9, 'Θ')
# --- exit: ledge with the door ---
col(296, 329, 14, 14)
v.rect(296, 14, 329, 14, 'τ')
v.gems(300, 9, 5)
v.put(318, 13, 'E')
# --- LAVAFISCHE: leap out of the lava sea wherever it is open below (characteristic enemy of 4-1) ---
for x in (100, 113, 127, 145, 166, 217, 293):          # not next to the fire spirit waves (lag)
    v.put(x, 14, 'ο')
# --- look: glowing veins in the rock, far basalt columns rising out of the lava, drifting embers ---
v.glowveins(3)
k = 7; x = 6
while x < 326:                                       # clusters of 2-3 columns ("organ pipes")
    k = (k * 1103515245 + 12345) & 0x7fffffff
    top = 8 + (k >> 12) % 4
    for i in range(2 + (k >> 9) % 2):
        v.basalt(x + i, top + ((k >> (14 + i)) & 1) * 2 - (i == 1), 14)
    x += 9 + (k >> 16) % 8
v.embers(14, rows=(3, 12))
v.stalactites(4, 21)
add('GLUTSCHLOT', 3, v, music=15, max_gap=400)       # SONG_W4_VENT

# 4-2 ADLERHORST (340x24): outside on the volcano's flank. ADLER (A in the air: up to 3 wing beats,
# ~13 rows high / ~18 tiles far; design: gaps <= 12, climbs <= 8 rows). Lava in the pits.
# Set pieces: ADLERFELS (first high cliff, eagle next to the start), LAVASCHLUCHT (wide gap),
# GLUTFELDER (on foot too: flames leap out of narrow lava pits, fire spirits), FELSNADELN (needles
# out of the lava at different heights), STEILWAND (climb ledge by ledge, bats), GIPFEL + descent.
# A spare eagle waits after every eagle-only part (no soft lock). 1 checkpoint (world 4).
e = Lv(340, 24)
def rock(x0, x1, top):            # volcanic rock from row top down to the bottom
    return e.ground(x0, x1, top, surf='τ', body='σ')
def lava(x0, x1):
    return e.rect(x0, 22, x1, 22, 'L').rect(x0, 23, x1, 23, 'l')
def needle(x0, x1, top):           # rock needle standing in the lava
    return e.rect(x0, top, x1, top, 'τ').rect(x0, top + 1, x1, 21, 'σ')
lava(0, 339)
clouds(e, (6, 40, 90, 150, 205, 260, 310), 2)
# --- start + ADLERFELS ---
rock(0, 25, 18)
e.put(3, 17, 'P').put(12, 17, 'Γ')                    # the eagle right at the start
e.gems(16, 13, 3)
rock(26, 44, 11)                                     # 7 rows up: eagle (jump + beats)
e.arc(20, 8, 4)
e.put(36, 10, 'h')
# --- LAVASCHLUCHT: 12 tiles of lava ---
# (45-56 open)
rock(57, 84, 13)
e.arc(48, 7, 6)
e.put(62, 12, 'Γ')                                   # spare eagle on the far side
e.put(72, 12, 'e')                                   # a fire beetle
# --- GLUTFELDER: narrow lava pits with leaping flames (on foot too) ---
rock(85, 89, 15)                                     # step down
for x in (90, 98, 106, 114):
    rock(x + 2, x + 7, 15)                           # 2-wide pits at x, x+1 (lava below)
    if x in (98, 114): e.put(x, 21, 'f')             # flames leap out of every second pit
e.put(103, 14, 'F')                                  # checkpoint
e.gems(92, 12, 4).gems(108, 12, 4)
e.put(112, 9, 'Θ').put(120, 6, 'Θ')
rock(122, 140, 15)
e.put(126, 14, 'Γ')                                   # spare eagle after the checkpoint (respawn)
# --- FELSNADELN: needles at different heights over lava ---
for (x0, x1, top) in ((145, 148, 13), (154, 157, 10), (163, 166, 12), (172, 175, 9), (181, 184, 11), (190, 193, 8), (199, 201, 11)):
    needle(x0, x1, top)
    e.gems(x0, top - 3, 3)
rock(205, 236, 17)
e.put(210, 16, 'Γ')                                  # spare eagle after the needles
e.put(222, 13, 'h')
# --- STEILWAND: ledges up the cliff (6-7 rows each), drop down to the base is always safe ---
rock(237, 260, 17)
rock(244, 251, 11)                                   # step 1 (6 rows up)
rock(252, 268, 5)                                    # step 2 = the top of the wall (6 rows up)
e.put(241, 5, 'v')                                   # bat in front of the wall
e.gems(245, 10, 4).gems(253, 4, 4)
# --- GIPFEL + descent to the exit ---
rock(269, 290, 4)
e.put(276, 3, 'Γ')                                   # spare eagle on the summit
e.arc(280, 1, 5)
# 291-302 open: glide down
rock(303, 339, 16)
e.arc(294, 8, 6)
e.put(334, 15, 'E')
e.put(316, 15, 'e')
# --- GEIER: circle high over solid ground, screech, dive at the player (characteristic enemy of 4-2) ---
for (x, y) in ((72, 4), (132, 6), (222, 8), (318, 7)):
    e.put(x, y, 'Υ')
# --- look: distant smoking volcanoes on an ash-grey mountain range, charred trees, eagle nests ---
for x in (4, 149, 158, 214, 296):
    e.volcano(x, 10)
e.deadtrees((8, 22, 30, 40, 66, 79, 125, 136, 208, 231, 240, 258, 284, 310, 327))
e.deco(27, 10, 'U').deco(289, 3, 'U').deco(266, 4, 'U')
e.ash_range(12)
add('ADLERHORST', 3, e, music=16, max_gap=12)        # SONG_W4_EYRIE

# 4-3 LAVASEE (310x22): night over a lava lake. Mostly ON FOOT (user: the frog is a gimmick for one or
# two spots). Characteristic enemy: LAVAKRABBE (scuttles; claws up = no stomping -> timing).
# Set pieces: UFER (crab intro), TRITTSTEINE (stepping stones, leaping flames), KRABBENSTRAND,
# SCHLACKEPLATTEN (crumbling slag over the lava), checkpoint, FROSCHSPRUNG (only the frog crosses the
# 14-tile lake), GEYSIRSTUFE (7 rows up: frog), KRIECHGANG (too low for the frog: dismount with SELECT),
# SCHLACKEFELD, exit. A spare frog waits before the step. 1 checkpoint (world 4).
f = Lv(310, 22)
def rock(x0, x1, top):
    return f.ground(x0, x1, top, surf='τ', body='σ')
def isle(x0, x1, top):              # rock standing in the lava
    return f.rect(x0, top, x1, top, 'τ').rect(x0, top + 1, x1, 19, 'σ')
f.rect(0, 20, 309, 20, 'L').rect(0, 21, 309, 21, 'l')
# --- UFER: start on the shore, the first crab ---
rock(0, 22, 16)
f.put(3, 15, 'P')
f.gems(7, 12, 3)
# --- TRITTSTEINE: gaps of 3, flames leap out of the lava ---
for (x0, x1, top) in ((26, 28, 16), (32, 33, 15), (37, 39, 16), (43, 44, 14), (48, 50, 15)):
    isle(x0, x1, top)
f.put(30, 19, 'f').put(46, 19, 'f')
f.arc(23, 12, 4).gems(32, 12, 2).gems(43, 11, 2)
# --- KRABBENSTRAND ---
rock(55, 80, 15)
f.put(62, 14, 'Χ').put(74, 14, 'Χ')
f.plat(64, 11, 5).gems(65, 10, 3)
rock(81, 100, 12)                                     # 3 rows up
f.put(92, 11, 'Χ')
f.gems(84, 9, 4)
# --- SCHLACKEPLATTEN: crumbling slag over the lava (gaps of 3) ---
for (x0, y) in ((103, 13), (110, 12), (117, 13)):
    f.rect(x0, y, x0 + 3, y, 'χ')
f.put(115, 19, 'f')
f.gems(103, 11, 4).gems(110, 10, 4).gems(117, 11, 4)
rock(125, 150, 13)
f.put(130, 12, 'F')                                   # checkpoint
f.put(140, 12, 'Φ')                                   # the frog
f.put(135, 8, 'h')
# --- FROSCHSPRUNG: 14 tiles of open lava, only a charged frog leap crosses ---
f.arc(152, 6, 10)
rock(165, 190, 13)
f.put(182, 12, 'Φ')                                   # spare frog before the step
f.gems(170, 11, 4)
# --- GEYSIRSTUFE: 7 rows up (frog) ---
rock(191, 226, 6)
f.gems(194, 4, 4)
f.sign(207)
f.rect(211, 0, 221, 2, 'σ').rect(211, 3, 221, 3, 'υ')  # KRIECHGANG: 2 rows high - too low for the frog
f.gems(212, 5, 9)
# --- drop down, SCHLACKEFELD ---
rock(227, 242, 12)
f.put(234, 11, 'Χ')
for (x0, x1, top) in ((246, 248, 14), (258, 260, 13), (270, 272, 14)):
    isle(x0, x1, top)
f.rect(251, 12, 254, 12, 'χ').rect(263, 11, 266, 11, 'χ')
f.put(250, 19, 'f').put(268, 19, 'f').put(262, 6, 'v')
f.arc(244, 10, 4).gems(258, 10, 3).arc(270, 10, 4)
# --- exit ---
rock(276, 309, 14)
f.put(290, 13, 'Χ')
f.gems(282, 11, 4)
f.put(304, 13, 'E')
# --- look: night over the lake - moon, stars, basalt columns in the lava, heat shimmer, embers ---
f.moon(40, 2).moon(200, 1)
f.stars(6, rows=(1, 8))
f.glowveins(4, seed=33)
k = 11; x = 4
while x < 306:
    k = (k * 1103515245 + 12345) & 0x7fffffff
    for i in range(1 + (k >> 9) % 2):
        f.basalt(x + i, 14 + (k >> 12) % 4 - i, 19)
    x += 6 + (k >> 16) % 7
f.heat()
f.embers(11, rows=(8, 17))
add('LAVASEE', 3, f, music=17, max_gap=14)           # SONG_W4_LAKE

# 4-B FEUERDRACHE (end boss of world 4): one screen inside the volcano. The dragon hovers between
# the two rock ledges (never above them), spits fireballs, every second time it dives and rests on
# the floor (stomp it!). From the ledges you can also jump onto it while it hovers.
d4 = Lv(20)
d4.rect(0, 0, 19, 0, 'σ')                            # crater roof
d4.rect(0, 1, 0, 13, 'σ').rect(19, 1, 19, 13, 'σ')
d4.rect(0, 14, 19, 17, 'σ')                          # floor
d4.rect(1, 9, 4, 9, 'π').rect(15, 9, 18, 9, 'π')     # one-way beams at the walls
d4.rect(1, 12, 2, 13, 'σ').rect(17, 12, 18, 13, 'σ')  # steps up to the ledges
skin(d4)
d4.farwall(1, 18, 1)                                 # dark crater wall behind everything
for (x, y) in ((1, 5), (18, 5), (7, 11), (12, 11)):
    d4.put(x, y, 'T')                                # torches
d4.put(3, 13, 'P')
d4.put(11, 3, 'Ω')                                   # the dragon
d4.put(9, 6, 'h')
add('FEUERDRACHE', 3, d4, music=4)                   # SONG_BOSS
