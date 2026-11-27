#ifndef MUSIC_DATA_H
#define MUSIC_DATA_H
#include <stdint.h>
typedef struct { const uint8_t *ch[4]; uint8_t tempo, lead_duty, lead_env, harm_duty, harm_env,
  bass_vol, lead_cut, bass_cut; } Song;
extern const Song songs[];
extern const uint16_t note_freq[];
#endif
