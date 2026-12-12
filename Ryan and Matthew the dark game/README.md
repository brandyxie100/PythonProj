# Dungeon 67: The Crypt Below

An original first-person 3D-style dungeon crawler made with Pygame raycasting.
Use the **map menu** to pick a room, or run the full campaign:
Crypt of 67 → Warden's Depths → **Boss 3** (1000 HP) in the Abyssal Halls.

## Run

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

## Menu

| Key | Action |
|---|---|
| ↑↓ / W S | Move selection |
| Enter / 1–6 | Start selected option |
| Esc | Quit |

Options: Full Campaign, 15 room maps (Crypt, Depths, Abyss/Boss 3, Sunlit
Grove, Spiral, Level 6: Guardian Arena, and Bosses 7–15), Create LAN room, and
Join LAN room. Scroll the menu with ↑ / ↓, Page Up / Page Down, or the mouse wheel to reach Bosses 7–15.

## In-game controls

| Key | Action |
|---|---|
| W / S | Move forward / backward |
| A / D | Strafe |
| Mouse | Look up, down, left, and right |
| 1-7 | Select a hotbar slot |
| Left click | Use the selected item |
| Space | Jump |
| Left / Right arrows | Turn |
| Up / Down arrows | Look up / down |
| R | Restart the current room |
| Esc | Back to map menu |

When your health reaches zero, movement and combat stop. You automatically
respawn at the start of the current level after five seconds with full health.
Your equipment and remaining potions are kept, but enemies in that level
return.

Collect one Golden Key, then select **Boss 2 Golden Vault** from the map menu.
Opening it consumes the key and loads Warden's Depths as a vault arena with a
3000-HP Vault Guardian, 80 contact damage, and two sentinels.

The hotbar starts with an infinite-use blade, three healing potions, a Pistol,
and a Rifle. Select either gun and left-click to fire hitscan shots; both guns
have infinite ammunition. Press Space to jump. The Pistol deals 28 damage with a 7-cell
range, while the faster Rifle deals 18 damage with a 12-cell range. Slot 6 is the
Minecraft Mace, which deals 45 bonus damage in close range. Defeating Boss 15
drops this mace. Armor appears in slot 7
when equipped.

The crypt enemies have been made tougher: zombies have 45 HP and deal 12
damage, while boss 67 has 134 HP and deals 25 damage per hit.

Defeated zombies have a 50% chance to drop a Golden Key; keys are collected
by walking over them and tracked in the player's inventory. Defeated zombies
also drop a random Grave Axe or Bone Guard. Level 2 zombies drop stronger
Shadow Greatswords (+30 damage) or Dreadplate (blocks 12 damage).
Walk over equipment drops to equip it:
weapons increase attack damage, while armor reduces incoming damage. Boss 67
drops an Iron Sword. Equipped weapons change appearance and can be used from
their weapon hotbar slot.

Defeat every enemy in level 1 to enter level 2 automatically. Your health,
potions, and equipment carry over. The level 2 boss has 600 HP; defeating it
automatically replaces the Iron Sword with a stronger Gold Sword. Clear level
2 to finish the game.

The standalone Level 6: Guardian Arena features a 1500-HP boss, a healer, and
an arena protector. The protectors shield the boss from your attacks, and the
healer restores its health until both protectors are defeated. Boss 6
stays in the arena but can teleport you to another safe spot and deal 50
health points with its special attack.

Bosses 7–15 are individual selectable encounters. Each has its own name and
increasing health, attack damage, and movement speed, with two guards in its
arena. Boss 15 is the fastest encounter; it periodically turns invisible and
poisons the player for damage over time when it lands a hit.

The first-person view is drawn with a small raycasting renderer; no 3D engine
or external art is needed. The mouse is captured while the game runs.

## Same-WiFi co-op (~3 minutes, two windows)

Both PCs must be on the same WiFi. macOS may ask to allow local network for
Python — allow it. Up to 4 players. One person hosts; the others join. Everyone
shares one map, the same enemies, and the same loot.

1. Window A: menu → **Create LAN room**. Note the 6-digit code. Pick a map and press Enter.
2. Window B: menu → **Join LAN room**. Type that code.
3. Both windows show the same zombies. A kill on one PC disappears on the other.
4. Esc leaves the room and returns to the menu.

Solo menu rows still start a game with no room open.
