#ifndef LEVELS_DATA_H
#define LEVELS_DATA_H
#include <gb/gb.h>
#include <stdint.h>
#define MAX_MAP_BYTES 8192
void lvl_load_b2(uint8_t idx, uint8_t *dst, uint8_t *odst) BANKED;
void lvl_load_b4(uint8_t idx, uint8_t *dst, uint8_t *odst) BANKED;
#define LVL_LOAD(i, d, o) do { if ((i) <= 12) lvl_load_b2((i) - 0, d, o); else lvl_load_b4((i) - 13, d, o); } while (0)
#endif
