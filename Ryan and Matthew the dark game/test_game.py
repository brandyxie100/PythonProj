from __future__ import annotations

import math
import os
import time
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame as pg

from lan import (
    MAX_PLAYERS,
    LanSession,
    port_for_code,
    validate_room_code,
)
from main import (
    BOSS_LEVEL_NAMES,
    BOSS3_HP,
    DUNGEON,
    BOSS_DAMAGE,
    BOSS_HP,
    BOSS15_SPEED,
    BOSS_LOOT,
    CAMPAIGN_KEYS,
    VAULT_BOSS_HP,
    DUNGEON_FIVE,
    DUNGEON_FOUR,
    DUNGEON_SEVEN,
    DUNGEON_THREE,
    DUNGEON_TWO,
    LAVA_DAMAGE,
    SPIKE_DAMAGE,
    DEPTH_ZOMBIE_LOOT,
    DungeonGame,
    GOLD_SWORD_DAMAGE,
    GOLD_SWORD_LOOT,
    GOLDEN_KEY_LOOT,
    GOLDEN_KEY_IMAGE,
    HOTBAR_SIZE,
    LootDrop,
    MINIMAP_SIZE,
    PISTOL_DAMAGE,
    PISTOL_RANGE,
    MACE_DAMAGE,
    HAMMER_DAMAGE,
    POTION_HEAL,
    RESPAWN_DELAY,
    ROOM_MAPS,
    SCREEN_H,
    SCREEN_W,
    SHARK_67_CHANCE,
    SHARK_67_DAMAGE,
    VOID_BLADE_LOOT,
    ZOMBIE_DAMAGE,
    ZOMBIE_HP,
    WARDEN_HP,
    cast_ray,
    draw_boss_bear,
    draw_boss_deer,
    draw_boss_ghost,
    draw_hotbar,
    draw_hud,
    draw_menu,
    draw_minimap,
    draw_world,
    menu_entries,
    _first_visible_menu_index,
)


class DungeonGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pg.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pg.quit()

    def test_dungeon_is_enclosed_and_rectangular(self) -> None:
        for dungeon in (DUNGEON, DUNGEON_TWO, DUNGEON_THREE, DUNGEON_FOUR, DUNGEON_FIVE, DUNGEON_SEVEN):
            self.assertTrue(all(len(row) == len(dungeon[0]) for row in dungeon))
            self.assertTrue(all(cell == "#" for cell in dungeon[0]))
            self.assertTrue(all(cell == "#" for cell in dungeon[-1]))
            self.assertTrue(all(row[0] == row[-1] == "#" for row in dungeon))

    def test_boss7_arena_is_open_with_spike_and_lava(self) -> None:
        """Pit has no interior maze walls. Spikes and lava hurt but do not block."""
        interior = [row[1:-1] for row in DUNGEON_SEVEN[1:-1]]
        self.assertTrue(all("#" not in row for row in interior))
        tiles = "".join(DUNGEON_SEVEN)
        self.assertIn("^", tiles)
        self.assertIn("~", tiles)

        game = DungeonGame()
        game.start_room("level-7")
        boss = next(enemy for enemy in game.enemies if enemy.kind == "boss7")
        self.assertEqual(game.cell_at(boss.x, boss.y), ".")
        self.assertFalse(game.is_wall(3.5, 3.5))
        self.assertEqual(game.cell_at(3.5, 3.5), "^")
        self.assertEqual(game.cell_at(10.5, 9.5), "~")

        game.x, game.y = 3.5, 3.5
        game.update(0.05, pg.key.get_pressed())
        self.assertEqual(game.health, 100 - SPIKE_DAMAGE)
        self.assertIn("Spikes", game.message)

        game.health = 100
        game._trap_timer = 0.0
        game.x, game.y = 10.5, 9.5
        game.update(0.05, pg.key.get_pressed())
        self.assertEqual(game.health, 100 - LAVA_DAMAGE)
        self.assertGreater(LAVA_DAMAGE, SPIKE_DAMAGE)

    def test_boss7_is_nerfed_and_pit_runs_through_boss15(self) -> None:
        game = DungeonGame()
        game.start_room("level-7")
        boss = next(enemy for enemy in game.enemies if enemy.kind == "boss7")
        self.assertEqual(boss.tier, 7)
        self.assertEqual(boss.max_hp, 700)
        damage, cooldown = game._contact_hit(boss)
        self.assertEqual(damage, 18)
        self.assertGreaterEqual(cooldown, 0.85)
        self.assertLess(game._chase_speed(boss), 0.85)

        game.x, game.y = boss.x + 3.0, boss.y
        boss.special_timer = 0.01
        game.update(0.02, pg.key.get_pressed())
        self.assertEqual(game.health, 100 - 16)

        boss.hp = 1
        game.x, game.y, game.angle = 8.5, 6.2, math.pi / 2
        self.assertTrue(game.resolve_strike(game.x, game.y, game.angle, 0))
        living = [enemy for enemy in game.living_enemies if enemy.kind == "boss7"]
        self.assertEqual([enemy.name for enemy in living], ["Boss 8"])
        self.assertGreater(living[0].max_hp, 700)
        self.assertFalse(game.won)

        living[0].tier = 15
        living[0].name = "Boss 15"
        living[0].hp = 1
        self.assertTrue(game.resolve_strike(game.x, game.y, game.angle, 0))
        self.assertEqual(game.living_enemies, [])

    def test_pit_boss_feet_step(self) -> None:
        from main import draw_boss7

        def iron_pixels(phase: float) -> frozenset[tuple[int, int]]:
            screen = pg.Surface((420, 420))
            screen.fill((0, 0, 0))
            draw_boss7(screen, 210, 200, 180, phase=phase)
            return frozenset(
                (x, y)
                for y in range(420)
                for x in range(420)
                if screen.get_at((x, y))[:3] == (70, 74, 86)
            )

        planted = iron_pixels(0.0)
        stepped = iron_pixels(math.pi / 2)
        self.assertTrue(planted)
        self.assertNotEqual(planted, stepped)

    def test_room_catalog_and_campaign_include_boss3(self) -> None:
        self.assertGreaterEqual(len(ROOM_MAPS), 5)
        self.assertEqual(CAMPAIGN_KEYS[-1], "abyss")
        self.assertEqual(BOSS3_HP, 1000)
        blurbs = {room.key: room.blurb.lower() for room in ROOM_MAPS}
        self.assertIn("bear", blurbs["crypt"])
        self.assertIn("ghost", blurbs["depths"])
        self.assertIn("deer", blurbs["abyss"])

    def test_bloxd_boss_sprites_use_wiki_colors(self) -> None:
        """Bear light-brown + red eyes, ghost pale sheet, deer beige + spots."""
        screen = pg.Surface((SCREEN_W, SCREEN_H))
        bear = draw_boss_bear(screen, 200, 300, 180)
        ghost = draw_boss_ghost(screen, 480, 300, 160)
        deer = draw_boss_deer(screen, 760, 300, 160)

        def has_color(rect: pg.Rect, color: tuple[int, int, int]) -> bool:
            for y in range(rect.top, rect.bottom, 3):
                for x in range(rect.left, rect.right, 3):
                    if 0 <= x < SCREEN_W and 0 <= y < SCREEN_H and screen.get_at((x, y))[:3] == color:
                        return True
            return False

        self.assertTrue(has_color(bear, (176, 126, 78)))  # light fur
        self.assertTrue(has_color(bear, (220, 40, 40)))  # red eyes
        self.assertTrue(has_color(ghost, (220, 235, 255)))  # pale sheet
        self.assertTrue(has_color(deer, (214, 188, 140)))  # beige
        self.assertTrue(has_color(deer, (92, 62, 34)))  # dark spots

    def test_boss3_spawns_on_open_floor_in_abyss(self) -> None:
        game = DungeonGame()
        game.start_room("abyss")
        boss = next(enemy for enemy in game.enemies if enemy.kind == "boss3")
        self.assertFalse(game.is_wall(boss.x, boss.y))
        for enemy in game.enemies:
            self.assertFalse(game.is_wall(enemy.x, enemy.y), msg=f"{enemy.name} in wall")
        self.assertFalse(game.is_wall(game.x, game.y))
        self.assertTrue(self._floor_reaches(game, (game.x, game.y), (boss.x, boss.y)))

    def test_boss3_walks_out_of_corners_without_entering_walls(self) -> None:
        game = DungeonGame()
        game.start_room("abyss")
        boss = next(enemy for enemy in game.enemies if enemy.kind == "boss3")
        # Park the deer in the old sealed pocket and the player north of it.
        boss.x, boss.y = 8.5, 8.5
        game.x, game.y = 8.5, 3.5
        start = math.hypot(boss.x - game.x, boss.y - game.y)
        for _ in range(180):
            game.update(0.05, pg.key.get_pressed())
            self.assertFalse(game.is_wall(boss.x, boss.y))
        self.assertLess(math.hypot(boss.x - game.x, boss.y - game.y), start - 1.0)

    def _floor_reaches(
        self,
        game: DungeonGame,
        start: tuple[float, float],
        goal: tuple[float, float],
    ) -> bool:
        """True when two open cells connect through floor (no wall crossing)."""
        seen: set[tuple[int, int]] = set()
        stack = [(int(start[0]), int(start[1]))]
        target = (int(goal[0]), int(goal[1]))
        while stack:
            cell = stack.pop()
            if cell in seen:
                continue
            seen.add(cell)
            if cell == target:
                return True
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (cell[0] + ox, cell[1] + oy)
                if nxt not in seen and not game.is_wall(nxt[0] + 0.5, nxt[1] + 0.5):
                    stack.append(nxt)
        return False

    def test_level_six_boss_is_protected_by_two_arena_enemies(self) -> None:
        game = DungeonGame()
        game.start_room("level-6")
        boss = next(enemy for enemy in game.enemies if enemy.kind == "boss6")
        protectors = [
            enemy
            for enemy in game.enemies
            if enemy.kind in ("boss6_healer", "boss6_guardian")
        ]
        self.assertEqual(len(protectors), 2)
        self.assertEqual(boss.max_hp, 1500)
        for enemy in game.enemies:
            self.assertFalse(game.is_wall(enemy.x, enemy.y), msg=f"{enemy.name} in wall")

        boss.x, boss.y = game.x + 1, game.y
        boss_hp = boss.hp
        self.assertFalse(game.resolve_strike(game.x, game.y, 0, 0))
        self.assertEqual(boss.hp, boss_hp)
        self.assertIn("Defeat both protectors", game.message)

        for protector in protectors:
            protector.alive = False
        self.assertTrue(game.resolve_strike(game.x, game.y, 0, 0))
        self.assertLess(boss.hp, boss_hp)

    def test_level_six_healer_restores_boss_health(self) -> None:
        game = DungeonGame()
        game.start_room("level-6")
        boss = next(enemy for enemy in game.enemies if enemy.kind == "boss6")
        healer = next(enemy for enemy in game.enemies if enemy.kind == "boss6_healer")
        boss.hp -= 30
        healer.heal_timer = 0.01

        game.update(0.02, pg.key.get_pressed())

        self.assertEqual(boss.hp, boss.max_hp - 18)
        self.assertIn("restores Boss 6", game.message)

    def test_level_six_boss_teleports_player_and_special_attack_deals_50(self) -> None:
        game = DungeonGame()
        game.start_room("level-6")
        boss = next(enemy for enemy in game.enemies if enemy.kind == "boss6")
        game.x, game.y = 6.5, 3.5
        boss.x, boss.y = 7.5, 3.5
        for enemy in game.enemies:
            if enemy is not boss:
                enemy.alive = False
        boss.special_timer = 0
        game.health = 100
        starting_position = (game.x, game.y)
        game.rng.choice = lambda options: options[0]  # type: ignore[method-assign]

        game.update(0.01, pg.key.get_pressed())

        self.assertNotEqual((game.x, game.y), starting_position)
        self.assertFalse(game.is_wall(game.x, game.y))
        self.assertEqual(game.health, 100 - 50)
        self.assertIn("teleports you", game.message)
        self.assertIn("50 health", game.message)

    def test_level_six_arena_renders(self) -> None:
        game = DungeonGame()
        game.start_room("level-6")
        screen = pg.Surface((SCREEN_W, SCREEN_H))
        font = pg.font.SysFont("consolas", 17)
        big_font = pg.font.SysFont("consolas", 44, bold=True)

        draw_world(screen, game, font, big_font)

        self.assertEqual(screen.get_size(), (SCREEN_W, SCREEN_H))

    def test_boss_levels_seven_through_fifteen_have_progressively_stronger_bosses(self) -> None:
        game = DungeonGame()
        previous_hp = 0
        previous_damage = 0
        for level in range(7, 16):
            room_key = f"boss-{level}"
            game.start_room(room_key)
            boss = next(enemy for enemy in game.living_enemies if enemy.boss)

            self.assertEqual(boss.kind, f"boss{level}")
            self.assertEqual(boss.name, f"Boss {level}: {BOSS_LEVEL_NAMES[level - 7]}")
            self.assertGreater(boss.max_hp, previous_hp)
            damage, _cooldown = game._contact_hit(boss)
            self.assertGreater(damage, previous_damage)
            self.assertFalse(game.is_wall(game.x, game.y))
            for enemy in game.enemies:
                self.assertFalse(game.is_wall(enemy.x, enemy.y), msg=f"{enemy.name} in wall")

            previous_hp = boss.max_hp
            previous_damage = damage

    def test_boss_fifteen_is_super_fast_invisible_and_poisonous(self) -> None:
        game = DungeonGame()
        game.start_room("boss-15")
        boss = next(enemy for enemy in game.living_enemies if enemy.kind == "boss15")

        self.assertGreaterEqual(game._chase_speed(boss), BOSS15_SPEED)

        boss.special_timer = 0.01
        game.update(0.02, pg.key.get_pressed())
        self.assertTrue(boss.invisible)

        game.health = 100
        game._apply_boss15_poison()
        game.update(0.02, pg.key.get_pressed())
        self.assertGreater(game.poison_timer, 0)
        game.poison_tick_timer = 0.01
        game.update(1.0, pg.key.get_pressed())
        self.assertLess(game.health, 100)

    def test_menu_entries_include_bosses_seven_through_fifteen(self) -> None:
        keys = {key for key, _label in menu_entries()}
        for level in range(7, 16):
            self.assertIn(f"boss-{level}", keys)

    def test_menu_scrolls_to_boss_fifteen(self) -> None:
        screen = pg.Surface((SCREEN_W, SCREEN_H))
        font = pg.font.SysFont("consolas", 17)
        big_font = pg.font.SysFont("consolas", 44, bold=True)

        entries = menu_entries()
        selected = next(index for index, (key, _label) in enumerate(entries) if key == "boss-15")
        draw_menu(screen, font, big_font, selected)

        first_visible = _first_visible_menu_index(len(entries), selected)
        row_y = 112 + (selected - first_visible) * 48
        self.assertEqual(screen.get_at((130, row_y + 20))[:3], (50, 70, 50))

    def test_golden_key_opens_vault_and_spawns_hard_boss(self) -> None:
        vault = next(room for room in ROOM_MAPS if room.key == "vault")
        self.assertIn("1 Golden Key", vault.blurb)
        self.assertIn("Warden's Depths", vault.blurb)
        game = DungeonGame()
        self.assertFalse(game.open_vault())
        self.assertEqual(game.room_key, "crypt")

        game.golden_keys = 1
        self.assertTrue(game.open_vault())
        self.assertEqual(game.golden_keys, 0)
        self.assertEqual(game.room_key, "depths")
        self.assertTrue(game.vault_active)
        boss = next(enemy for enemy in game.living_enemies if enemy.kind == "vault_guardian")
        self.assertEqual(boss.max_hp, VAULT_BOSS_HP)
        self.assertGreaterEqual(boss.max_hp, 3000)
        self.assertFalse(game.is_wall(game.x, game.y))
        for enemy in game.enemies:
            self.assertFalse(game.is_wall(enemy.x, enemy.y))

    def test_sunlit_grove_is_bright_forest_theme(self) -> None:
        game = DungeonGame()
        game.start_room("crossroads")
        self.assertEqual(game.theme, "forest")
        grove = next(room for room in ROOM_MAPS if room.key == "crossroads")
        self.assertEqual(grove.name, "Sunlit Grove")
        self.assertIn("forest", grove.blurb.lower())

    def test_game_starts_with_zombies_and_67_boss(self) -> None:
        game = DungeonGame()
        zombies = [enemy for enemy in game.living_enemies if not enemy.boss]
        boss = next(enemy for enemy in game.living_enemies if enemy.boss)
        self.assertEqual(len(zombies), 3)
        self.assertEqual(boss.name, "67")
        self.assertEqual(boss.hp, BOSS_HP)
        self.assertEqual(boss.max_hp, BOSS_HP)
        self.assertGreater(BOSS_HP, 67)
        self.assertGreater(ZOMBIE_HP, 30)

    def test_zombie_and_boss_deal_increased_contact_damage(self) -> None:
        game = DungeonGame()
        zombie = next(enemy for enemy in game.enemies if not enemy.boss)
        zombie.x, zombie.y = game.x + 0.5, game.y
        game.update(0.01, pg.key.get_pressed())
        self.assertEqual(game.health, 100 - ZOMBIE_DAMAGE)

        game.health = 100
        game.enemies = [enemy for enemy in game.enemies if enemy.boss]
        boss = game.enemies[0]
        boss.x, boss.y = game.x + 0.5, game.y
        game.update(0.01, pg.key.get_pressed())
        self.assertEqual(game.health, 100 - BOSS_DAMAGE)

    def test_death_freezes_player_and_enemies_until_respawn(self) -> None:
        game = DungeonGame()
        game.select_slot(1)
        game.health = 40
        game._begin_death()
        player_position = (game.x, game.y)
        enemy_positions = [(enemy.x, enemy.y) for enemy in game.living_enemies]
        potions = game.health_potions

        self.assertEqual(game.respawn_timer, RESPAWN_DELAY)
        game.move(forward=1, sideways=0, dt=1)
        self.assertFalse(game.attack())
        self.assertFalse(game.use_selected_item())
        game.update(4.99, pg.key.get_pressed())
        self.assertEqual((game.x, game.y), player_position)
        self.assertEqual(
            [(enemy.x, enemy.y) for enemy in game.living_enemies],
            enemy_positions,
        )
        self.assertEqual(game.health_potions, potions)
        self.assertEqual(game.health, 0)

    def test_respawn_after_five_seconds_reloads_same_stage_and_keeps_gear(self) -> None:
        game = DungeonGame()
        game._load_stage(1)
        game.weapon_name = "Gold Sword"
        game.weapon_bonus = GOLD_SWORD_DAMAGE
        game.armor_name = "Bone Guard"
        game.armor_value = 4
        game.health_potions = 2
        game.health = 0
        game._begin_death()
        game.update(RESPAWN_DELAY - 0.01, pg.key.get_pressed())
        self.assertEqual(game.health, 0)
        self.assertEqual(game.stage_index, 1)

        game.update(0.01, pg.key.get_pressed())
        self.assertEqual(game.health, 100)
        self.assertEqual(game.stage_index, 1)
        self.assertEqual((game.x, game.y), (2.5, 1.5))
        self.assertEqual(game.weapon_name, "Gold Sword")
        self.assertEqual(game.weapon_bonus, GOLD_SWORD_DAMAGE)
        self.assertEqual(game.armor_name, "Bone Guard")
        self.assertEqual(game.armor_value, 4)
        self.assertEqual(game.health_potions, 2)
        self.assertEqual(len(game.living_enemies), 5)

    def test_defeated_zombie_drops_collectible_weapon_or_armor(self) -> None:
        game = DungeonGame()
        zombie = next(enemy for enemy in game.enemies if not enemy.boss)
        for enemy in game.enemies:
            if enemy is not zombie:
                enemy.alive = False
        zombie.x, zombie.y = game.x + 1, game.y

        for _ in range(3):
            game.attack_timer = 0
            self.assertTrue(game.attack())

        self.assertFalse(zombie.alive)
        self.assertEqual(len(game.loot_drops), 1)
        drop = game.loot_drops[0]
        self.assertIn(drop.loot.kind, ("weapon", "armor", "key"))
        drop.x, drop.y = game.x, game.y
        game._collect_loot()
        self.assertEqual(game.loot_drops, [])
        if drop.loot.kind == "weapon":
            self.assertEqual(game.weapon_name, drop.loot.name)
            self.assertEqual(game.weapon_bonus, drop.loot.value)
        elif drop.loot.kind == "armor":
            self.assertEqual(game.armor_name, drop.loot.name)
            self.assertEqual(game.armor_value, drop.loot.value)
        else:
            self.assertEqual(game.golden_keys, 1)

    def test_golden_key_has_loadable_png_asset(self) -> None:
        self.assertTrue(GOLDEN_KEY_IMAGE.is_file())
        image = pg.image.load(str(GOLDEN_KEY_IMAGE))
        self.assertGreater(image.get_width(), 0)
        self.assertGreater(image.get_height(), 0)

    def test_zombie_has_fifty_percent_golden_key_drop_chance(self) -> None:
        game = DungeonGame()
        zombie = next(enemy for enemy in game.enemies if not enemy.boss)

        game.rng.random = lambda: 0.49
        game._drop_loot(zombie)
        self.assertEqual(game.loot_drops[-1].loot, GOLDEN_KEY_LOOT)

        game.loot_drops.clear()
        game.rng.random = lambda: 0.50
        game.rng.choice = lambda options: options[0]
        game._drop_loot(zombie)
        self.assertNotEqual(game.loot_drops[-1].loot, GOLDEN_KEY_LOOT)

        game.loot_drops.clear()
        game.rng.random = lambda: 0.49
        game._drop_loot(zombie)
        game.loot_drops[-1].x = game.x
        game.loot_drops[-1].y = game.y
        game._collect_loot()
        self.assertEqual(game.golden_keys, 1)

    def test_armor_reduces_zombie_damage_and_boss_has_guaranteed_weapon_drop(self) -> None:
        game = DungeonGame()
        game.armor_value = 4
        zombie = next(enemy for enemy in game.enemies if not enemy.boss)
        zombie.x, zombie.y = game.x + 0.5, game.y
        game.update(0.01, pg.key.get_pressed())
        self.assertEqual(game.health, 100 - (ZOMBIE_DAMAGE - 4))

        boss = next(enemy for enemy in game.enemies if enemy.boss)
        game.rng.random = lambda: 0.99  # type: ignore[method-assign]
        game._drop_loot(boss)
        boss_drop = game.loot_drops[-1]
        self.assertEqual(boss_drop.loot.kind, "weapon")
        self.assertEqual(boss_drop.loot.name, BOSS_LOOT.name)
        self.assertGreater(boss_drop.loot.value, 6)

    def test_ray_finds_wall_ahead(self) -> None:
        game = DungeonGame()
        self.assertAlmostEqual(cast_ray(game, 0), 3.5)

    def test_clearing_first_dungeon_advances_to_level_two(self) -> None:
        game = DungeonGame()
        game.weapon_name = "Iron Sword"
        game.weapon_bonus = 12
        for enemy in game.enemies:
            enemy.alive = False
        game.update(0.01, pg.key.get_pressed())
        self.assertEqual(game.stage_index, 1)
        self.assertEqual(game.stage_name, "Warden's Depths")
        self.assertEqual(len(game.living_enemies), 5)
        self.assertEqual(game.weapon_name, "Iron Sword")
        self.assertFalse(game.won)

    def test_clearing_level_two_advances_to_boss3_abyss(self) -> None:
        game = DungeonGame()
        game.start_campaign()
        game._load_stage(1)
        for enemy in game.enemies:
            enemy.alive = False
        game.update(0.01, pg.key.get_pressed())
        self.assertFalse(game.won)
        self.assertEqual(game.stage_index, 2)
        self.assertEqual(game.room_key, "abyss")
        boss = next(enemy for enemy in game.living_enemies if enemy.boss)
        self.assertEqual(boss.name, "Boss 3")
        self.assertEqual(boss.hp, BOSS3_HP)
        self.assertEqual(boss.kind, "boss3")

    def test_clearing_boss3_wins_campaign(self) -> None:
        game = DungeonGame()
        game.start_campaign()
        game._load_stage(2)
        for enemy in game.enemies:
            enemy.alive = False
        game.update(0.01, pg.key.get_pressed())
        self.assertTrue(game.won)

    def test_single_room_mode_wins_without_campaign_advance(self) -> None:
        game = DungeonGame()
        game.start_room("crossroads")
        self.assertFalse(game.campaign_mode)
        for enemy in game.enemies:
            enemy.alive = False
        game.update(0.01, pg.key.get_pressed())
        self.assertTrue(game.won)
        self.assertEqual(game.room_key, "crossroads")

    def test_beating_a_dungeon_keeps_inventory_in_the_next_room(self) -> None:
        game = DungeonGame()
        game.start_room("crossroads")
        game.weapon_name = "Gold Sword"
        game.weapon_bonus = GOLD_SWORD_DAMAGE
        game.armor_name = "Bone Guard"
        game.armor_value = 4
        game.health_potions = 1
        game.shark_kept = True
        game.select_slot(4)
        for enemy in game.enemies:
            enemy.alive = False
        game.loot_drops.append(LootDrop(1.5, 1.5, VOID_BLADE_LOOT))
        game.update(0.01, pg.key.get_pressed())
        self.assertTrue(game.won)
        self.assertEqual(game.weapon_name, VOID_BLADE_LOOT.name)

        game.start_room("crypt")
        self.assertEqual(game.weapon_name, VOID_BLADE_LOOT.name)
        self.assertEqual(game.weapon_bonus, VOID_BLADE_LOOT.value)
        self.assertEqual(game.armor_name, "Bone Guard")
        self.assertEqual(game.armor_value, 4)
        self.assertEqual(game.health_potions, 1)
        self.assertTrue(game.shark_kept)
        self.assertEqual(game.selected_slot, 4)

    def test_boss3_grants_void_blade(self) -> None:
        game = DungeonGame()
        game.start_room("abyss")
        boss = next(enemy for enemy in game.enemies if enemy.kind == "boss3")
        for enemy in game.enemies:
            if enemy is not boss:
                enemy.alive = False
        boss.x, boss.y = game.x + 1, game.y
        game.weapon_bonus = 30
        hits = (BOSS3_HP + 39) // 40
        for _ in range(hits):
            game.attack_timer = 0
            game.attack()
        self.assertFalse(boss.alive)
        self.assertEqual(game.weapon_name, VOID_BLADE_LOOT.name)
        self.assertEqual(game.weapon_bonus, VOID_BLADE_LOOT.value)

    def test_boss3_drops_67_shark_on_near_certain_roll(self) -> None:
        """A roll under 99.99999999% stores a 67 Shark. An equal roll does not. It survives a new room."""

        class FixedRoll:
            def __init__(self, value: float) -> None:
                self.value = value

            def random(self) -> float:
                return self.value

        def kill_boss(roll: float) -> DungeonGame:
            game = DungeonGame()
            game.rng = FixedRoll(roll)  # type: ignore[assignment]
            game.start_room("abyss")
            boss = next(enemy for enemy in game.enemies if enemy.kind == "boss3")
            for enemy in game.enemies:
                if enemy is not boss:
                    enemy.alive = False
            boss.hp = 1
            boss.x, boss.y = game.x + 1, game.y
            game.attack()
            return game

        lucky = kill_boss(0.0)
        self.assertEqual(SHARK_67_CHANCE, 0.9999999999)
        shark = next(drop for drop in lucky.loot_drops if drop.loot.name == "67 Shark")
        self.assertEqual(shark.loot.value, 67)
        self.assertEqual(lucky.weapon_name, VOID_BLADE_LOOT.name)
        shark.x, shark.y = lucky.x, lucky.y
        lucky.update(0.01, pg.key.get_pressed())
        self.assertTrue(lucky.shark_kept)
        self.assertEqual(lucky.weapon_name, VOID_BLADE_LOOT.name)
        lucky.start_room("crypt")
        self.assertTrue(lucky.shark_kept)
        zombie = next(enemy for enemy in lucky.enemies if not enemy.boss)
        for enemy in lucky.enemies:
            if enemy is not zombie:
                enemy.alive = False
        zombie.hp = 200
        zombie.x, zombie.y = lucky.x + 1, lucky.y
        lucky.select_slot(4)
        lucky.attack()
        self.assertEqual(zombie.hp, 200 - 15 - SHARK_67_DAMAGE)

        unlucky = kill_boss(SHARK_67_CHANCE)
        self.assertFalse(any(drop.loot.name == "67 Shark" for drop in unlucky.loot_drops))
        self.assertFalse(unlucky.shark_kept)

    def test_shark_tail_changes_when_it_swings(self) -> None:
        from main import draw_shark

        def tail_pixels(phase: float) -> frozenset[tuple[int, int]]:
            screen = pg.Surface((220, 140))
            screen.fill((0, 0, 0))
            draw_shark(screen, (120, 70), 120, phase=phase)
            return frozenset(
                (x, y)
                for y in range(140)
                for x in range(220)
                if screen.get_at((x, y))[:3] == (48, 62, 84)
            )

        planted = tail_pixels(0.0)
        swung = tail_pixels(math.pi / 2)
        self.assertTrue(planted)
        self.assertNotEqual(planted, swung)

    def test_menu_draws(self) -> None:
        screen = pg.Surface((SCREEN_W, SCREEN_H))
        draw_menu(screen, pg.font.SysFont("consolas", 17), pg.font.SysFont("consolas", 44, bold=True), 0)
        self.assertEqual(screen.get_size(), (SCREEN_W, SCREEN_H))

    def test_level_two_boss_has_100_health_and_drops_gold_sword(self) -> None:
        game = DungeonGame()
        game._load_stage(1)
        boss = next(enemy for enemy in game.enemies if enemy.boss)
        for enemy in game.enemies:
            if enemy is not boss:
                enemy.alive = False
        self.assertEqual(boss.hp, WARDEN_HP)
        self.assertEqual(boss.max_hp, 600)

        game.weapon_name = "Iron Sword"
        game.weapon_bonus = 12
        boss.x, boss.y = game.x + 1, game.y
        hits_needed = (WARDEN_HP + 21) // 22
        for _ in range(hits_needed):
            game.attack_timer = 0
            self.assertTrue(game.attack())

        self.assertFalse(boss.alive)
        self.assertEqual(game.weapon_name, GOLD_SWORD_LOOT.name)
        self.assertEqual(game.weapon_bonus, GOLD_SWORD_DAMAGE)
        self.assertIn("replaces your Iron Sword", game.message)

    def test_level_two_zombies_drop_stronger_equipment(self) -> None:
        game = DungeonGame()
        game._load_stage(1)
        zombie = next(enemy for enemy in game.enemies if not enemy.boss)
        game.rng.random = lambda: 0.99

        for _ in range(20):
            game._drop_loot(zombie)

        dropped_names = {drop.loot.name for drop in game.loot_drops}
        self.assertEqual(dropped_names, {loot.name for loot in DEPTH_ZOMBIE_LOOT})
        self.assertEqual(
            next(loot.value for loot in DEPTH_ZOMBIE_LOOT if loot.kind == "weapon"),
            30,
        )
        self.assertGreater(
            next(loot.value for loot in DEPTH_ZOMBIE_LOOT if loot.kind == "armor"),
            4,
        )

    def test_selected_equipped_weapon_attacks_and_weapon_name_selects_appearance(self) -> None:
        game = DungeonGame()
        zombie = next(enemy for enemy in game.enemies if not enemy.boss)
        for enemy in game.enemies:
            if enemy is not zombie:
                enemy.alive = False
        zombie.x, zombie.y = game.x + 1, game.y
        game.weapon_name = "Gold Sword"
        game.weapon_bonus = GOLD_SWORD_DAMAGE
        game.select_slot(2)

        self.assertTrue(game.use_selected_item())
        self.assertEqual(zombie.hp, ZOMBIE_HP - 15 - GOLD_SWORD_DAMAGE)

        from main import draw_held_item

        screen = pg.Surface((SCREEN_W, SCREEN_H))
        draw_held_item(screen, game)
        self.assertEqual(screen.get_size(), (SCREEN_W, SCREEN_H))

    def test_minimap_marks_player_zombies_and_boss(self) -> None:
        screen = pg.Surface((SCREEN_W, SCREEN_H))
        game = DungeonGame()
        frame = draw_minimap(screen, game, pg.font.SysFont("consolas", 17))
        self.assertEqual(frame.width, MINIMAP_SIZE)
        self.assertEqual(frame.right, SCREEN_W - 12)
        self.assertNotEqual(screen.get_at((frame.centerx, frame.centery))[:3], (0, 0, 0))
        self.assertTrue(any(enemy.boss for enemy in game.living_enemies))
        self.assertTrue(any(not enemy.boss for enemy in game.living_enemies))
        draw_hud(screen, game, pg.font.SysFont("consolas", 17))

    def test_first_person_scene_renders(self) -> None:
        screen = pg.Surface((SCREEN_W, SCREEN_H))
        game = DungeonGame()
        font = pg.font.SysFont("consolas", 17)
        big_font = pg.font.SysFont("consolas", 44, bold=True)
        draw_world(screen, game, font, big_font)
        self.assertEqual(screen.get_size(), (SCREEN_W, SCREEN_H))

    def test_pistol_and_rifle_guns_can_hit_enemies(self) -> None:
        game = DungeonGame()
        zombie = next(enemy for enemy in game.living_enemies if enemy.kind == "zombie")
        zombie.x, zombie.y = game.x + 2.0, game.y

        game.select_slot(3)
        self.assertTrue(game.use_selected_item())
        self.assertLess(zombie.hp, ZOMBIE_HP)

        zombie.hp = ZOMBIE_HP
        zombie.alive = True
        game.attack_timer = 0
        game.select_slot(4)
        self.assertTrue(game.use_selected_item())
        self.assertLess(zombie.hp, ZOMBIE_HP)

    def test_jump_moves_view_and_lands_again(self) -> None:
        game = DungeonGame()
        self.assertEqual(game.jump_height, 0)
        self.assertTrue(game.jump())
        self.assertFalse(game.jump())
        game.update(0.1, pg.key.get_pressed())
        self.assertGreater(game.jump_height, 0)

        starting_pitch = game.pitch
        game.pitch = max(-1.1, min(1.1, starting_pitch - 0.5))
        self.assertLess(game.pitch, starting_pitch + 1.1)

        for _ in range(20):
            game.update(0.05, pg.key.get_pressed())
        self.assertEqual(game.jump_height, 0)
        self.assertEqual(game.jump_velocity, 0)

    def test_bloxd_zombies_have_blocky_names_and_mace_is_heavy(self) -> None:
        game = DungeonGame()
        game.start_room("crypt")
        zombies = [enemy for enemy in game.living_enemies if not enemy.boss]
        self.assertGreaterEqual(len(zombies), 1)
        self.assertTrue(all("Zombie" in enemy.name for enemy in zombies))

        self.assertGreaterEqual(HAMMER_DAMAGE, 45)

    def test_minecraft_mace_deals_heavy_melee_damage(self) -> None:
        game = DungeonGame()
        zombie = next(enemy for enemy in game.living_enemies if enemy.kind == "zombie")
        zombie.x, zombie.y = game.x + 1.0, game.y

        game.select_slot(5)
        self.assertTrue(game.use_selected_item())
        self.assertLessEqual(zombie.hp, ZOMBIE_HP - 60)
        self.assertGreaterEqual(MACE_DAMAGE, 45)

    def test_hotbar_slots_select_and_healing_potion_works(self) -> None:
        game = DungeonGame()
        game.select_slot(1)
        game.health = 55
        starting_potions = game.health_potions

        self.assertTrue(game.use_selected_item())
        self.assertEqual(game.health, min(100, 55 + POTION_HEAL))
        self.assertEqual(game.health_potions, starting_potions - 1)
        self.assertEqual(HOTBAR_SIZE, 7)

    def test_potion_is_not_consumed_at_full_health_or_when_empty(self) -> None:
        game = DungeonGame()
        game.select_slot(1)
        starting_potions = game.health_potions

        self.assertFalse(game.use_selected_item())
        self.assertEqual(game.health_potions, starting_potions)

        game.health = 50
        game.health_potions = 0
        self.assertFalse(game.use_selected_item())
        self.assertEqual(game.health, 50)

    def test_hotbar_draws_with_selected_slot_and_item_count(self) -> None:
        screen = pg.Surface((SCREEN_W, SCREEN_H))
        game = DungeonGame()
        game.select_slot(1)
        draw_hotbar(screen, game, pg.font.SysFont("consolas", 17))
        self.assertEqual(screen.get_size(), (SCREEN_W, SCREEN_H))

    def test_held_item_draws_for_blade_and_potion(self) -> None:
        from main import draw_held_item

        screen = pg.Surface((SCREEN_W, SCREEN_H))
        game = DungeonGame()
        game.select_slot(0)
        draw_held_item(screen, game)
        game.select_slot(1)
        draw_held_item(screen, game)
        game.select_slot(2)
        draw_held_item(screen, game)
        self.assertEqual(screen.get_size(), (SCREEN_W, SCREEN_H))

    def test_minecraft_style_sword_surface_builds(self) -> None:
        from main import build_minecraft_sword_surface

        for name in ("Crypt Blade", "Iron Sword", "Diamond Sword", "Gold Sword"):
            surf = build_minecraft_sword_surface(name, pixel=4)
            self.assertEqual(surf.get_size(), (64, 64))
            # Opaque pixels exist (sword is not blank)
            self.assertTrue(any(surf.get_at((x, y)).a > 0 for x in range(64) for y in range(64)))


class LanCoopTests(unittest.TestCase):
    """Same-WiFi room codes, host snapshots, and shared combat."""

    @classmethod
    def setUpClass(cls) -> None:
        pg.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pg.quit()

    def setUp(self) -> None:
        self.sessions: list[LanSession] = []

    def tearDown(self) -> None:
        for session in self.sessions:
            session.close()

    def _open(self, code: str, *, host: bool) -> LanSession:
        session = LanSession(code, host=host)
        self.sessions.append(session)
        return session

    def _pump(self, *sessions: LanSession, seconds: float = 0.25) -> None:
        """Poll until a localhost datagram has time to land."""
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            for session in sessions:
                session.poll()
            time.sleep(0.01)

    def test_room_code_rules_and_stable_port(self) -> None:
        with self.assertRaises(ValueError):
            validate_room_code("12345")
        with self.assertRaises(ValueError):
            validate_room_code("abcdef")
        self.assertEqual(validate_room_code("12-34-56"), "123456")
        self.assertEqual(port_for_code("123456"), port_for_code("123456"))
        self.assertNotEqual(port_for_code("000001"), port_for_code("000002"))

    def test_joiner_hello_and_snapshot_include_both_poses(self) -> None:
        host = self._open("246810", host=True)
        joiner = self._open("246810", host=False)
        joiner.send_hello()
        self._pump(host, joiner)
        self.assertIn(joiner.player_id, host.peers)
        self.assertGreaterEqual(joiner.lobby_count, 2)
        joiner.send_pose(
            x=4.25,
            y=6.5,
            angle=1.2,
            hp=88,
            attack=False,
            slot=1,
            weapon_bonus=6,
            force=True,
        )
        self._pump(host, joiner)
        peer = host.peers[joiner.player_id]
        self.assertAlmostEqual(peer.x, 4.25)
        self.assertAlmostEqual(peer.y, 6.5)
        self.assertEqual(peer.hp, 88)
        host.send_snapshot(
            {
                "room_key": "crypt",
                "campaign": False,
                "seq": 1,
                "players": [
                    {"id": host.player_id, "name": "P1", "x": 2.5, "y": 2.5, "angle": 0, "hp": 100},
                    {"id": joiner.player_id, "name": "P2", "x": peer.x, "y": peer.y, "angle": peer.angle, "hp": peer.hp},
                ],
                "enemies": [],
                "loot": [],
                "grants": [],
                "won": False,
            },
            force=True,
        )
        self._pump(host, joiner)
        self.assertIsNotNone(joiner.snapshot)
        assert joiner.snapshot is not None
        self.assertEqual(joiner.snapshot["room_key"], "crypt")
        self.assertEqual(len(joiner.snapshot["players"]), 2)

    def test_duplicate_attack_pose_counts_once(self) -> None:
        host = self._open("135791", host=True)
        joiner = self._open("135791", host=False)
        joiner.send_hello()
        host.poll()
        # One swing is delivered twice (localhost + broadcast) and must count once.
        joiner.send_pose(x=1, y=1, angle=0, hp=100, attack=True, slot=0, force=True)
        host.poll()
        swings = host.take_attacks()
        self.assertEqual(len(swings), 1)
        host.poll()
        self.assertEqual(host.take_attacks(), [])

    def test_fifth_player_is_rejected(self) -> None:
        host = self._open("112233", host=True)
        for _ in range(MAX_PLAYERS - 1):
            joiner = self._open("112233", host=False)
            joiner.send_hello()
            host.poll()
            joiner.poll()
            self.assertFalse(joiner.rejected)
        self.assertEqual(len(host.peers), MAX_PLAYERS - 1)
        extra = self._open("112233", host=False)
        extra.send_hello()
        self._pump(host, extra)
        self.assertTrue(extra.rejected)
        self.assertEqual(len(host.peers), MAX_PLAYERS - 1)

    def test_silent_peer_is_dropped(self) -> None:
        host = self._open("445566", host=True)
        joiner = self._open("445566", host=False)
        joiner.send_hello()
        host.poll()
        self.assertEqual(len(host.peers), 1)
        peer = next(iter(host.peers.values()))
        peer.seen_at = 0.0
        host.poll()
        self.assertEqual(host.peers, {})

    def test_solo_game_has_no_session_and_starts_on_crypt(self) -> None:
        game = DungeonGame()
        self.assertEqual(game.net_role, "solo")
        self.assertEqual(game.room_key, "crypt")
        boss = next(enemy for enemy in game.living_enemies if enemy.boss)
        self.assertEqual(boss.name, "67")

    def test_host_applies_remote_attack_and_client_snapshot_does_not_move_enemies(self) -> None:
        host_game = DungeonGame()
        host_game.net_role = "host"
        host_game.start_room("crypt")
        zombie = next(enemy for enemy in host_game.enemies if not enemy.boss)
        zombie.x, zombie.y = 4.0, 2.5
        before = zombie.hp
        hit = host_game.resolve_strike(2.7, 2.5, 0.0, 0)
        self.assertTrue(hit)
        self.assertLess(zombie.hp, before)

        client = DungeonGame()
        client.net_role = "client"
        client.net_id = "c" * 16
        client.start_room("crypt")
        before_pos = [(enemy.x, enemy.y) for enemy in client.enemies]
        client.apply_snapshot(
            {
                "room_key": "crypt",
                "campaign": False,
                "seq": 1,
                "players": [
                    {"id": "h" * 16, "name": "P1", "x": 8.0, "y": 8.0, "angle": 0.4, "hp": 100},
                    {"id": client.net_id, "name": "P2", "x": client.x, "y": client.y, "angle": 0, "hp": 100},
                ],
                "enemies": [
                    {
                        "name": enemy.name,
                        "x": enemy.x,
                        "y": enemy.y,
                        "hp": enemy.hp,
                        "max_hp": enemy.max_hp,
                        "alive": enemy.alive,
                        "boss": enemy.boss,
                        "kind": enemy.kind,
                    }
                    for enemy in client.enemies
                ],
                "loot": [],
                "grants": [],
                "won": False,
            }
        )
        client.update(1.0, pg.key.get_pressed())
        self.assertEqual([(enemy.x, enemy.y) for enemy in client.enemies], before_pos)
        self.assertEqual(len(client.remote_players), 1)
        self.assertEqual(client.remote_players[0].name, "P1")

    def test_client_swing_does_not_damage_enemies_locally(self) -> None:
        game = DungeonGame()
        game.net_role = "client"
        game.start_room("crypt")
        zombie = next(enemy for enemy in game.enemies if not enemy.boss)
        zombie.x, zombie.y = game.x + 1.0, game.y
        before = zombie.hp
        game.attack()
        self.assertEqual(zombie.hp, before)
        self.assertTrue(game.pending_attack)


if __name__ == "__main__":
    unittest.main()
