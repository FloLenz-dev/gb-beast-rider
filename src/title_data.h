#ifndef TITLE_DATA_H
#define TITLE_DATA_H
#include <stdint.h>
#define TITLE_BANK 7
#define TITLE_TILES 192       /* first 128 -> BG 0.., rest -> BG 192.. */
#define TITLE_PRESS_ROW 15
#define TITLE_BLANK 0       /* black tile (blinking PRESS START) */
extern const uint8_t title_tiles[];
extern const uint8_t title_map[];
#endif
