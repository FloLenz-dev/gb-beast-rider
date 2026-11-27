"""Headless smoke test: boots ROM, navigates menus, plays, saves screenshots."""
import sys, os
from pyboy import PyBoy
ROM = os.path.join(os.path.dirname(__file__), '..', 'build', 'game.gb')
OUT = os.path.join(os.path.dirname(__file__), '..', 'build', 'shots')
os.makedirs(OUT, exist_ok=True)
pb = PyBoy(ROM, window='null', sound_emulated=False)
def run(n): 
    for _ in range(n): pb.tick()
def press(b, hold=4):
    pb.button_press(b); run(hold); pb.button_release(b); run(2)
def shot(name): pb.screen.image.save(os.path.join(OUT, name + '.png'))
run(120); shot('01_title')
press('start'); run(30); shot('02_intro')
run(130); shot('03_level_start')
pb.button_press('right'); run(60); shot('04_walk')
press('a', 12); run(10); shot('05_jump')
run(80); pb.button_release('right'); run(20); shot('06_later')
print('ok')
pb.stop(save=False)
