#ifndef ASSETS_H
#define ASSETS_H
#include <stdint.h>

#define T_SKY 0
#define T_GRASS 1
#define T_DIRT 2
#define T_STONE 3
#define T_PLATFORM 4
#define T_SPIKES 5
#define T_CRATE 6
#define T_GEM 7
#define T_LAVATOP 8
#define T_LAVA 9
#define T_CRYSTAL 10
#define T_BRICK 11
#define T_CLOUD 12
#define T_BUSH 13
#define T_TRUNK 14
#define T_HEART 15
#define T_FLAGDOWN 16
#define T_FLAGUP 17
#define T_DOORTOP 18
#define T_DOORBOT 19
#define T_CRYBG 20
#define T_TORCH 21
#define T_ROCK 22
#define T_CRACKED 23
#define T_WINDOW 24
#define T_DARK 25
#define T_CHAIN 26
#define T_HUDHEART 27
#define T_HUDEMPTY 28
#define T_MOUNTAIN 29
#define T_GRASS_B 30
#define T_HILL_L 31
#define T_HILL_R 32
#define T_HILL 33
#define T_HILL_TOP 34
#define T_FENCE 35
#define T_FLOWER 36
#define T_SUN_TL 37
#define T_SUN_TR 38
#define T_SUN_BL 39
#define T_SUN_BR 40
#define T_LEAF 41
#define T_LEAF_BOT 42
#define T_VINE 43
#define T_VINE_END 44
#define T_TRUNK_BG 45
#define T_TALLGRASS 46
#define T_MUSHROOM 47
#define T_DRIP 48
#define T_PUDDLE 49
#define T_PATH 50
#define T_HAY 51
#define T_SUNFL_TOP 52
#define T_SUNFL_STEM 53
#define T_SIGN 54
#define T_MILL_0 55
#define T_MILL_1 56
#define T_MILL_2 57
#define T_MILL_3 58
#define T_MILL_4 59
#define T_MILL_5 60
#define T_CROWN 61
#define T_BRIDGE 62
#define T_NEST 63
#define T_HOUSE_TL 64
#define T_HOUSE_TR 65
#define T_HOUSE_BL 66
#define T_HOUSE_BR 67
#define T_MOON_TL 68
#define T_MOON_BL 69
#define T_MOON_BR 70
#define T_STAR 71
#define T_BONE 72
#define T_WOLFROCK_1 73
#define T_WOLFROCK_2 74
#define T_WOLFROCK_3 75
#define T_WOLFROCK_4 76
#define T_WOLFROCK_5 77
#define T_WOLFROCK_6 78
#define T_WOLFROCK_7 79
#define T_WOLFROCK_8 80
#define T_CAVE 81
#define T_CAVE_TOP 82
#define T_CAVE_BOT 83
#define T_STALACTITE 84
#define T_STALAGMITE 85
#define T_CRYS_SMALL 86
#define T_BIGCRYS_TL 87
#define T_BIGCRYS_TR 88
#define T_BIGCRYS_BL 89
#define T_BIGCRYS_BR 90
#define T_FARWALL 91
#define T_WATERFALL 92
#define T_POST 93
#define T_WOODBEAM 94
#define T_LANTERN 95
#define T_RAIL 96
#define T_DROCK 97
#define T_DROCK_TOP 98
#define T_DROCK_BOT 99
#define T_CRUMBLE 100
#define T_CRUMBLE2 101
#define T_WATER_TOP 102
#define T_WATER 103
#define T_BURROW_L 104
#define T_BURROW_R 105
#define T_LIFE 106
#define T_GLOWROCK 107
#define T_BASALT 108
#define T_BASALT_TOP 109
#define T_EMBER 110
#define T_ASH 111
#define T_VOLC_1 112
#define T_VOLC_2 113
#define T_VOLC_4 114
#define T_VOLC_5 115
#define T_VOLC_6 116
#define T_VOLC_7 117
#define T_SMOKE_A 118
#define T_SMOKE_B 119
#define T_DTREE_TOP 120
#define T_DTREE 121
#define T_HEAT 122
#define T_HUDGEM 7
#define T_MOON_TR 0
#define T_WOLFROCK_0 0
#define T_RANGE_A 31
#define T_RANGE_B 32
#define T_VOLC_0 0
#define T_VOLC_3 0
#define BG_TILE_COUNT 123
extern const uint8_t bg_tiles[];
extern const uint8_t tile_flags[];
#define TF_SOLID 1
#define TF_ONEWAY 2
#define TF_HAZARD 4
#define TF_BREAK 8
#define TF_GEM 16
#define TF_HEART 32
#define TF_CHECK 64
#define TF_EXIT 128
#define FONT_BASE 128
extern const uint8_t font_tiles[];
#define S_HERO_IDLE 0
#define S_HERO_RUN1 4
#define S_HERO_RUN2 8
#define S_HERO_JUMP 12
#define S_HERO_RIDE 16
#define S_HOPPEL1 20
#define S_HOPPEL2 24
#define S_PYRO1 28
#define S_PYRO2 32
#define S_TANKO1 36
#define S_TANKO2 40
#define S_FANG1 44
#define S_FANG2 48
#define S_SLIME1 52
#define S_SLIME2 56
#define S_BEETLE1 60
#define S_BEETLE2 64
#define S_BAT1 68
#define S_BAT2 72
#define S_FLAME1 76
#define S_FLAME2 80
#define S_KNIGHT1 84
#define S_KNIGHT2 88
#define S_FIREBALL 92
#define S_SPARKLE 96
#define S_BOSSBALL 100
#define S_DISTEL 104
#define S_SEED 108
#define S_BOSS 112
#define SPR_TILE_COUNT 128
extern const uint8_t king_tiles[];
extern const uint8_t golem_tiles[];
extern const uint8_t worm_tiles[];
extern const uint8_t mount24_tiles[];   /* bank 7! [mount-1][5 frames][6 tiles] */
#define MOUNT_TILES 30
#define S_MOUNT S_HOPPEL1                /* 32-tile slot (old 16px mount tiles) */
#define MF(n) (S_MOUNT + (n) * 6)        /* frame n of the loaded mount */
extern const uint8_t spr_tiles[];
#define S_HERO_RUN3 192
#define S_HERO_FALL 196
#define S_HERO_BLINK 200
#define S_HERO_HURT 204
#define S_HERO_RIDE2 208
#define S_DUST 212
#define S_SPIDER1 216
#define S_SPIDER2 220
#define S_SHARD 224
#define S_DRIP 228
#define S_FISH1 232
#define S_FISH2 236
#define S_GEIER1 240
#define S_GEIER2 244
#define S_GEIER3 248
#define SPR2_BASE 192
#define SPR2_TILE_COUNT 60
extern const uint8_t spr2_tiles[];

typedef struct { const char *name; uint16_t w, sx;
  uint8_t h, sy, nobj, world, fill, music, sub; } LevelDef;
#define NUM_LEVELS 16
extern const LevelDef levels[];

#endif
#define LSPR_CRAB 0   /* tile offset in level_spr_tiles */
extern const uint8_t level_spr_tiles[];   /* bank 7 */
extern const uint8_t dragon_tiles[];   /* bank 7: 3 frames x 16 tiles */
