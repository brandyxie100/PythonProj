"""First-person ray-cast dungeon crawler with zombies and the boss 67."""

from __future__ import annotations

import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path

import pygame as pg

from lan import LanSession, create_room_code, validate_room_code

SCREEN_W = 960
SCREEN_H = 600
FPS = 60
FOV = math.pi / 3
MAX_DEPTH = 16
RAY_COUNT = 240
RAY_WIDTH = SCREEN_W // RAY_COUNT
PLAYER_SPEED = 3.2
MOUSE_SENSITIVITY = 0.003
ATTACK_COOLDOWN = 0.35
JUMP_VELOCITY = 5.8
GRAVITY = 16.0
HOTBAR_SIZE = 7
MACE_DAMAGE = 45
STICK_DAMAGE = MACE_DAMAGE
HAMMER_DAMAGE = MACE_DAMAGE
PISTOL_DAMAGE = 28
PISTOL_RANGE = 7.0
PISTOL_COOLDOWN = 0.42
RIFLE_DAMAGE = 18
RIFLE_RANGE = 12.0
RIFLE_COOLDOWN = 0.16
POTION_HEAL = 40
ZOMBIE_HP = 45
BOSS_HP = 134
WARDEN_HP = 600
BOSS3_HP = 1000
GOLD_SWORD_DAMAGE = 24
DIAMOND_SWORD_DAMAGE = 18
DIAMOND_SWORD_CHANCE = 0.10
<<<<<<< Updated upstream
SHARK_67_CHANCE = 0.9999999999
SHARK_67_DAMAGE = 67
=======
GOLDEN_KEY_CHANCE = 0.50
>>>>>>> Stashed changes
VOID_BLADE_DAMAGE = 40
ZOMBIE_DAMAGE = 12
BOSS_DAMAGE = 25
BOSS3_DAMAGE = 35
BOSS6_SPECIAL_DAMAGE = 50
ZOMBIE_ATTACK_INTERVAL = 0.85
BOSS_ATTACK_INTERVAL = 0.75
ZOMBIE_SPEED = 0.55
BOSS_SPEED = 0.75
BOSS3_SPEED = 0.85
<<<<<<< Updated upstream
BOSS7_HP = 700
BOSS7_DAMAGE = 18
BOSS7_SPEED = 0.62
BOSS7_SLAM_DAMAGE = 16
BOSS7_SLAM_INTERVAL = 8.0
BOSS7_SLAM_RANGE = 3.2
PIT_BOSS_LAST = 15


def pit_boss_stats(tier: int) -> tuple[int, int, float, int]:
    """HP, melee, speed, and slam for pit bosses 7 through 15."""
    step = max(0, min(PIT_BOSS_LAST - 7, tier - 7))
    return (
        BOSS7_HP + step * 80,
        BOSS7_DAMAGE + step * 2,
        BOSS7_SPEED + step * 0.04,
        BOSS7_SLAM_DAMAGE + step * 3,
    )


SPIKE_DAMAGE = 8
LAVA_DAMAGE = 18
SPIKE_INTERVAL = 0.55
LAVA_INTERVAL = 0.40
BOSS6_TELEPORT_INTERVAL = 4.0
=======
BOSS15_SPEED = 2.2
BOSS15_INVISIBILITY_INTERVAL = 4.0
BOSS15_POISON_DURATION = 6.0
BOSS15_POISON_TICK = 1.0
BOSS15_POISON_DAMAGE = 5
VAULT_BOSS_HP = 3000
VAULT_BOSS_DAMAGE = 80
VAULT_BOSS_SPEED = 1.35
>>>>>>> Stashed changes
BOSS6_SPECIAL_INTERVAL = 7.0
BOSS6_HEAL_INTERVAL = 1.0
BOSS6_PLAYER_TELEPORT_POSITIONS = (
    (7.5, 3.5),
    (10.5, 3.5),
    (5.5, 11.5),
    (7.5, 12.5),
    (10.5, 13.5),
)
LOOT_PICKUP_DISTANCE = 0.55
RESPAWN_DELAY = 5.0
MINIMAP_SIZE = 148
MINIMAP_MARGIN = 12

DUNGEON = (
    "###############",
    "#.....#.......#",
    "#.....#.......#",
    "#.....#.......#",
    "#.............#",
    "###.#######.###",
    "#...#.....#...#",
    "#...#.....#...#",
    "#...#.....#...#",
    "#...###.###...#",
    "#.....#.......#",
    "#.....#.......#",
    "#.....#.......#",
    "#.............#",
    "###############",
)

DUNGEON_TWO = (
    "###############",
    "#.......#.....#",
    "#.###...#.....#",
    "#...#...#..##.#",
    "#...#.........#",
    "#.#####.#####.#",
    "#.......#.....#",
    "###.##..#..##.#",
    "#...#...#.....#",
    "#...#..###.##.#",
    "#..##..###....#",
    "#.............#",
    "#.............#",
    "###############",
)

# Center used to be a sealed box, so Boss 3 sat behind walls.
# North and south of that box are open so the deer can walk out.
DUNGEON_THREE = (
    "#################",
    "#.......#.......#",
    "#.###...#...###.#",
    "#.#.............#",
    "#.#...#.....#...#",
    "#.....#.....#...#",
    "###...#.....#.###",
    "#.....#.....#...#",
    "#.....#.....#...#",
    "#.....#.....#...#",
    "#.....#.....#...#",
    "#...............#",
    "#.###.......###.#",
    "#...............#",
    "#################",
)

DUNGEON_SIX = DUNGEON_THREE

<<<<<<< Updated upstream
# Open pit, not a maze. ^ spikes, ~ lava. Both are floor, not walls.
DUNGEON_SEVEN = (
    "#################",
    "#...............#",
    "#...............#",
    "#..^^^^.........#",
    "#..^^^^.........#",
    "#...............#",
    "#...............#",
    "#...............#",
    "#...............#",
    "#.........~~~~..#",
    "#.........~~~~..#",
    "#...............#",
    "#...............#",
    "#...............#",
=======
DUNGEON_VAULT = (
    "#################",
    "#...............#",
    "#.###.#####.###.#",
    "#...#.......#...#",
    "###.#.###.#.###.#",
    "#...#.#...#.#...#",
    "#.###.#.#.#.###.#",
    "#.....#...#.....#",
    "#.###########.#.#",
    "#.............#.#",
    "#.#########.###.#",
    "#.#.......#.....#",
    "#.#.###.#.###.#.#",
    "#.....#.........#",
>>>>>>> Stashed changes
    "#################",
)

DUNGEON_FOUR = (
    "###############",
    "#.............#",
    "#.###...###...#",
    "#.#.......#...#",
    "#.#..###..#.###",
    "#....#.#......#",
    "###..#.#..#####",
    "#....#.#......#",
    "#.###...###...#",
    "#.#.......#...#",
    "#.#..###..#.###",
    "#....#........#",
    "#.............#",
    "###############",
)

DUNGEON_FIVE = (
    "#################",
    "#...............#",
    "#.#############.#",
    "#.#...........#.#",
    "#.#.#########.#.#",
    "#.#.#.......#.#.#",
    "#.#.#.#####.#.#.#",
    "#.#.#.#...#.#.#.#",
    "#.#.#.#.#.#.#.#.#",
    "#.#.#...#...#.#.#",
    "#.#.#########.#.#",
    "#.#...........#.#",
    "#.#############.#",
    "#...............#",
    "#################",
)


@dataclass
class RemotePlayer:
    """Another co-op player sharing this dungeon."""

    player_id: str
    name: str
    x: float
    y: float
    angle: float
    hp: int
    weapon_bonus: int = 0


REMOTE_COLORS = {
    "P2": (255, 196, 87),
    "P3": (120, 220, 255),
    "P4": (255, 140, 90),
}
SPAWN_NUDGES = ((0.0, 0.0), (0.7, 0.0), (0.0, 0.7), (0.7, 0.7))


@dataclass
class Enemy:
    x: float
    y: float
    name: str
    hp: int
    max_hp: int
    boss: bool = False
    kind: str = "zombie"  # zombie | boss67 | warden | boss3 | boss6 | boss7 | boss6_guardian | boss6_healer
    alive: bool = True
    attack_timer: float = 0.0
    wander_angle: float = 0.0
    special_timer: float = BOSS6_SPECIAL_INTERVAL
    heal_timer: float = BOSS6_HEAL_INTERVAL
<<<<<<< Updated upstream
    tier: int = 0
    walk_phase: float = 0.0
=======
    invisible: bool = False
>>>>>>> Stashed changes


@dataclass(frozen=True)
class Loot:
    name: str
    kind: str
    value: int
    color: tuple[int, int, int]


@dataclass
class LootDrop:
    x: float
    y: float
    loot: Loot


ZOMBIE_LOOT = (
    Loot("Grave Axe", "weapon", 6, (206, 119, 80)),
    Loot("Bone Guard", "armor", 4, (177, 219, 167)),
)
DEPTH_ZOMBIE_LOOT = (
    Loot("Shadow Greatsword", "weapon", 30, (156, 106, 231)),
    Loot("Dreadplate", "armor", 12, (109, 188, 195)),
)
BOSS_LOOT = Loot("Iron Sword", "weapon", 12, (210, 216, 225))
DIAMOND_SWORD_LOOT = Loot(
    "Diamond Sword", "weapon", DIAMOND_SWORD_DAMAGE, (120, 220, 255)
)
GOLD_SWORD_LOOT = Loot("Gold Sword", "weapon", GOLD_SWORD_DAMAGE, (255, 209, 79))
GOLDEN_KEY_LOOT = Loot("Golden Key", "key", 1, (255, 215, 79))
GOLDEN_KEY_IMAGE = Path(__file__).resolve().parent / "assets" / "golden_key.png"
_VOID_LOADED_IMAGES: dict[Path, pg.Surface] = {}

VOID_BLADE_LOOT = Loot("Void Blade", "weapon", VOID_BLADE_DAMAGE, (180, 120, 255))
<<<<<<< Updated upstream
SHARK_67_LOOT = Loot("67 Shark", "weapon", SHARK_67_DAMAGE, (64, 196, 188))
=======
MINECRAFT_MACE_LOOT = Loot("Minecraft Mace", "weapon", MACE_DAMAGE, (160, 150, 135))
BOSS_LEVEL_NAMES: tuple[str, ...] = (
    "Bone Colossus",
    "Ember Titan",
    "Frost Queen",
    "Storm Hydra",
    "Plague King",
    "Void Reaper",
    "Dread Dragon",
    "Soul Eater",
    "Nightmare Lord",
)
BOSS_LEVEL_KINDS = frozenset(f"boss{level}" for level in range(7, 16))


def _load_golden_key_image() -> pg.Surface | None:
    """Load the Golden Key PNG once, with a graceful fallback if it is absent."""
    if GOLDEN_KEY_IMAGE in _VOID_LOADED_IMAGES:
        return _VOID_LOADED_IMAGES[GOLDEN_KEY_IMAGE]
    if not GOLDEN_KEY_IMAGE.is_file():
        return None
    try:
        image = pg.image.load(str(GOLDEN_KEY_IMAGE)).convert_alpha()
    except pg.error:
        return None
    _VOID_LOADED_IMAGES[GOLDEN_KEY_IMAGE] = image
    return image
>>>>>>> Stashed changes


def _loot_by_name() -> dict[str, Loot]:
    """Lookup table so a snapshot can rebuild a drop from its name."""
    items = (
        BOSS_LOOT,
        DIAMOND_SWORD_LOOT,
        GOLD_SWORD_LOOT,
        GOLDEN_KEY_LOOT,
        VOID_BLADE_LOOT,
        SHARK_67_LOOT,
        *ZOMBIE_LOOT,
        *DEPTH_ZOMBIE_LOOT,
    )
    return {item.name: item for item in items}


@dataclass(frozen=True)
class RoomMap:
    """A selectable dungeon room / campaign stage."""

    key: str
    name: str
    blurb: str
    dungeon: tuple[str, ...]
    spawn: tuple[float, float]
    theme: str = "dungeon"  # dungeon | forest


ROOM_MAPS: tuple[RoomMap, ...] = (
    RoomMap("crypt", "Crypt of 67", "Boss 1: Big Bear (Bloxd)", DUNGEON, (2.5, 2.5)),
    RoomMap("depths", "Warden's Depths", "Boss 2: Ghost (Bloxd)", DUNGEON_TWO, (2.5, 1.5)),
    RoomMap(
        "abyss",
        "Abyssal Halls",
        "Boss 3: Deer (Bloxd, 1000 HP)",
        DUNGEON_THREE,
        (1.5, 1.5),
    ),
    RoomMap(
        "crossroads",
        "Sunlit Grove",
        "Bright forest — trees, not stone",
        DUNGEON_FOUR,
        (2.5, 2.5),
        theme="forest",
    ),
    RoomMap("spiral", "Spiral Pit", "Tight spiral corridors", DUNGEON_FIVE, (1.5, 1.5)),
    RoomMap(
        "level-6",
        "Level 6: Guardian Arena",
        "Defeat two protectors; Boss 6 teleports you and strikes for 50",
        DUNGEON_SIX,
        (1.5, 1.5),
    ),
    RoomMap(
<<<<<<< Updated upstream
        "level-7",
        "Level 7: Pit Arena",
        "Bosses 7–15 in one pit. Feet walk. Boss 7 is the weak opener.",
        DUNGEON_SEVEN,
        (2.5, 2.5),
    ),
=======
        "vault",
        "Boss 2 Golden Vault",
        "In Warden's Depths — requires 1 Golden Key and 3000-HP Vault Guardian",
        DUNGEON_TWO,
        (2.5, 1.5),
    ),
)
BOSS_ROOM_LAYOUTS: tuple[tuple[tuple[str, ...], tuple[float, float], str], ...] = (
    (DUNGEON, (2.5, 2.5), "dungeon"),
    (DUNGEON_TWO, (2.5, 1.5), "dungeon"),
    (DUNGEON_THREE, (1.5, 1.5), "dungeon"),
    (DUNGEON_FOUR, (1.5, 1.5), "forest"),
    (DUNGEON_FIVE, (1.5, 1.5), "dungeon"),
)
ROOM_MAPS = ROOM_MAPS + tuple(
    RoomMap(
        f"boss-{level}",
        f"Level {level}: {BOSS_LEVEL_NAMES[level - 7]}",
        f"Boss {level}: {BOSS_LEVEL_NAMES[level - 7]}",
        *BOSS_ROOM_LAYOUTS[(level - 7) % len(BOSS_ROOM_LAYOUTS)],
    )
    for level in range(7, 16)
>>>>>>> Stashed changes
)

# Full campaign order (Boss 3 is the finale).
CAMPAIGN_KEYS: tuple[str, ...] = ("crypt", "depths", "abyss")
ROOM_BY_KEY: dict[str, RoomMap] = {room.key: room for room in ROOM_MAPS}

# Decorative tree billboards for the bright forest map (open floor cells).
FOREST_TREES: tuple[tuple[float, float], ...] = (
    (5.5, 1.5),
    (12.5, 2.5),
    (4.5, 3.5),
    (8.5, 3.5),
    (2.5, 5.5),
    (11.5, 5.5),
    (2.5, 7.5),
    (4.5, 9.5),
    (2.5, 11.5),
    (7.5, 12.5),
    (9.5, 12.5),
)


class DungeonGame:
    def __init__(self) -> None:
        self.rng = random.Random()
        self.campaign_mode = True
        self.room_key = CAMPAIGN_KEYS[0]
        self.net_role = "solo"  # solo | host | client
        self.net_id = ""
        self.net_slot = 0
        self.remote_players: list[RemotePlayer] = []
        self.pending_attack = False
        self._grant_seq = 0
        self._grant_buffer: list[dict] = []
        self._seen_grants: set[int] = set()
        self.golden_keys = 0
        self.vault_active = False
        self._hurt_cooldown = 0.0
        self._trap_timer = 0.0
        self._applied_room: str | None = None
        self.shark_kept = False
        self.weapon_bonus = 0
        self.weapon_name = "Crypt Blade"
        self.armor_value = 0
        self.armor_name = "None"
        self.health_potions = 3
        self.selected_slot = 0
        self.reset()

    def reset(self) -> None:
        self.health = 100
        self.kills = 0
        self.loot_drops: list[LootDrop] = []
        self.attack_timer = 0.0
        self.attack_flash = 0.0
<<<<<<< Updated upstream
=======
        self.selected_slot = 0
        self.health_potions = 3
        self.pistol_ammo = 12
        self.rifle_ammo = 30
>>>>>>> Stashed changes
        self.stage_index = 0
        self.respawn_timer = 0.0
        self.won = False
        self.message = ""
        self.message_timer = 0.0
        self.remote_players = []
        self.pending_attack = False
        self._grant_buffer = []
        self._applied_room = None
        self._hurt_cooldown = 0.0
<<<<<<< Updated upstream
        self._trap_timer = 0.0
=======
        self.poison_timer = 0.0
        self.poison_tick_timer = 0.0
        self.pitch = 0.0
        self.jump_height = 0.0
        self.jump_velocity = 0.0
>>>>>>> Stashed changes
        if self.campaign_mode:
            self._load_room(CAMPAIGN_KEYS[0])
        else:
            self._load_room(self.room_key)

    def start_campaign(self) -> None:
        """Begin the 3-stage campaign ending with Boss 3."""
        self.campaign_mode = True
        self.room_key = CAMPAIGN_KEYS[0]
        self.vault_active = False
        self.reset()

    def start_room(self, room_key: str) -> bool:
        """Play a single selected map. Opening the vault consumes one Golden Key."""
        if room_key not in ROOM_BY_KEY:
            raise KeyError(room_key)
        if room_key == "vault":
            return self.open_vault()
        self.campaign_mode = False
        self.vault_active = False
        self.room_key = room_key
        self.reset()
        return True

    def open_vault(self) -> bool:
        """Unlock and enter the Golden Vault, consuming exactly one key."""
        if self.golden_keys < 1:
            self.message = "The Golden Vault is locked. Find a Golden Key."
            self.message_timer = 2.5
            return False
        self.golden_keys -= 1
        self.campaign_mode = False
        self.vault_active = True
        self.room_key = "depths"
        self.reset()
        self.golden_keys = max(0, self.golden_keys)
        self.message = "Golden Vault unlocked! Defeat the Vault Guardian."
        self.message_timer = 3.0
        return True

    @property
    def living_enemies(self) -> list[Enemy]:
        return [enemy for enemy in self.enemies if enemy.alive]

    @property
    def stage_name(self) -> str:
        return ROOM_BY_KEY[self.room_key].name

    def _load_stage(self, stage_index: int) -> None:
        """Campaign helper: load stage by index into CAMPAIGN_KEYS."""
        stage_index = max(0, min(stage_index, len(CAMPAIGN_KEYS) - 1))
        self.campaign_mode = True
        self._load_room(CAMPAIGN_KEYS[stage_index])

    def _load_room(self, room_key: str) -> None:
        room = ROOM_BY_KEY[room_key]
        self.room_key = room_key
        if self.campaign_mode and room_key in CAMPAIGN_KEYS:
            self.stage_index = CAMPAIGN_KEYS.index(room_key)
        self.dungeon_map = room.dungeon
        self.theme = room.theme
        self.x, self.y = room.spawn
        self.angle = 0.0
        self.attack_timer = 0.0
        self.attack_flash = 0.0
        self.pitch = 0.0
        self.jump_height = 0.0
        self.jump_velocity = 0.0
        self.loot_drops.clear()
        self.poison_timer = 0.0
        self.poison_tick_timer = 0.0
        self.enemies = self._enemies_for_room(room_key)
        self.message = f"{room.name} — {room.blurb}"
        self.message_timer = 4.0

    def _enemies_for_room(self, room_key: str) -> list[Enemy]:
        if room_key.startswith("boss-"):
            level = int(room_key.removeprefix("boss-"))
            room = ROOM_BY_KEY[room_key]
            start = (int(room.spawn[0]), int(room.spawn[1]))
            queue = [start]
            reachable = {start}
            for cell_x, cell_y in queue:
                for next_cell in (
                    (cell_x + 1, cell_y),
                    (cell_x - 1, cell_y),
                    (cell_x, cell_y + 1),
                    (cell_x, cell_y - 1),
                ):
                    next_x, next_y = next_cell
                    if (
                        next_cell not in reachable
                        and 0 <= next_y < len(room.dungeon)
                        and 0 <= next_x < len(room.dungeon[next_y])
                        and room.dungeon[next_y][next_x] == "."
                    ):
                        reachable.add(next_cell)
                        queue.append(next_cell)
            spawn_candidates = sorted(
                (
                    (cell_x + 0.5, cell_y + 0.5)
                    for cell_x, cell_y in reachable
                    if math.hypot(cell_x + 0.5 - room.spawn[0], cell_y + 0.5 - room.spawn[1]) >= 3.0
                ),
                key=lambda point: math.hypot(
                    point[0] - room.spawn[0], point[1] - room.spawn[1]
                ),
                reverse=True,
            )
            if len(spawn_candidates) < 3:
                raise ValueError(f"Not enough reachable enemy positions for {room.name}")
            boss_hp = 1500 + (level - 6) * 250
            boss_name = BOSS_LEVEL_NAMES[level - 7]
            return [
                Enemy(
                    *spawn_candidates[0],
                    f"Boss {level}: {boss_name}",
                    boss_hp,
                    boss_hp,
                    boss=True,
                    kind=f"boss{level}",
                    special_timer=(
                        BOSS15_INVISIBILITY_INTERVAL if level == 15
                        else BOSS6_SPECIAL_INTERVAL
                    ),
                ),
                *(
                    Enemy(
                        *position,
                        f"Level {level} Guard",
                        100 + (level - 7) * 15,
                        100 + (level - 7) * 15,
                        wander_angle=index * 2.1,
                    )
                    for index, position in enumerate(spawn_candidates[1:3])
                ),
            ]
        if room_key == "crypt":
            return [
                Enemy(9.5, 2.5, "Crypt Zombie", ZOMBIE_HP, ZOMBIE_HP, wander_angle=2.1),
                Enemy(11.5, 7.5, "Crypt Zombie", ZOMBIE_HP, ZOMBIE_HP, wander_angle=4.4),
                Enemy(3.5, 11.5, "Crypt Zombie", ZOMBIE_HP, ZOMBIE_HP, wander_angle=0.8),
                Enemy(10.5, 11.5, "67", BOSS_HP, BOSS_HP, boss=True, kind="boss67"),
            ]
        if room_key == "depths" and self.vault_active:
            return [
                Enemy(
                    13.5,
                    1.5,
                    "Vault Guardian",
                    VAULT_BOSS_HP,
                    VAULT_BOSS_HP,
                    boss=True,
                    kind="vault_guardian",
                ),
                Enemy(3.5, 3.5, "Vault Sentinel", 240, 240, wander_angle=1.1),
                Enemy(13.5, 11.5, "Vault Sentinel", 240, 240, wander_angle=3.8),
            ]
        if room_key == "depths":
            return [
                Enemy(11.5, 1.5, "Depth Zombie", 60, 60, wander_angle=1.4),
                Enemy(12.5, 4.5, "Depth Zombie", 60, 60, wander_angle=4.2),
                Enemy(2.5, 8.5, "Depth Zombie", 60, 60, wander_angle=3.0),
                Enemy(11.5, 12.5, "Depth Zombie", 60, 60, wander_angle=0.7),
                Enemy(7.5, 12.5, "The Warden", WARDEN_HP, WARDEN_HP, boss=True, kind="warden"),
            ]
        if room_key == "abyss":
            # Positions verified as open floor cells (Boss 3 in the center arena).
            return [
                Enemy(3.5, 3.5, "Abyss Wraith", 80, 80, wander_angle=1.1),
                Enemy(13.5, 3.5, "Abyss Wraith", 80, 80, wander_angle=2.7),
                Enemy(3.5, 11.5, "Abyss Wraith", 80, 80, wander_angle=4.0),
                Enemy(13.5, 11.5, "Abyss Wraith", 80, 80, wander_angle=0.5),
                Enemy(8.5, 8.5, "Boss 3", BOSS3_HP, BOSS3_HP, boss=True, kind="boss3"),
            ]
        if room_key == "level-6":
            return [
                Enemy(
                    8.5,
                    8.5,
                    "Boss 6",
                    1500,
                    1500,
                    boss=True,
                    kind="boss6",
                    special_timer=BOSS6_SPECIAL_INTERVAL,
                ),
                Enemy(
                    3.5,
                    3.5,
                    "Healing Protector",
                    150,
                    150,
                    kind="boss6_healer",
                ),
                Enemy(
                    13.5,
                    11.5,
                    "Arena Protector",
                    180,
                    180,
                    kind="boss6_guardian",
                ),
            ]
        if room_key == "level-7":
            return [
                Enemy(
                    8.5,
                    7.5,
                    "Boss 7",
                    BOSS7_HP,
                    BOSS7_HP,
                    boss=True,
                    kind="boss7",
                    special_timer=BOSS7_SLAM_INTERVAL,
                    tier=7,
                ),
            ]
        if room_key == "crossroads":
            return [
                Enemy(7.5, 2.5, "Grove Beast", ZOMBIE_HP, ZOMBIE_HP, wander_angle=0.9),
                Enemy(12.5, 7.5, "Grove Beast", ZOMBIE_HP + 10, ZOMBIE_HP + 10, wander_angle=2.2),
                Enemy(4.5, 11.5, "Grove Beast", 55, 55, wander_angle=3.5),
                Enemy(11.5, 11.5, "Grove Beast", 55, 55, wander_angle=5.0),
            ]
        # spiral
        return [
            Enemy(8.5, 2.5, "Crypt Zombie", ZOMBIE_HP, ZOMBIE_HP, wander_angle=1.2),
            Enemy(14.5, 8.5, "Depth Zombie", 60, 60, wander_angle=2.8),
            Enemy(8.5, 8.5, "Depth Zombie", 60, 60, wander_angle=4.1),
            Enemy(3.5, 12.5, "Abyss Wraith", 70, 70, wander_angle=0.4),
        ]

    def _advance_stage(self) -> None:
        for drop in self.loot_drops:
            if drop.loot.name == SHARK_67_LOOT.name:
                self._keep_shark()
            elif drop.loot.kind == "weapon" and drop.loot.value > self.weapon_bonus:
                self.weapon_bonus = drop.loot.value
                self.weapon_name = drop.loot.name
            elif drop.loot.kind == "armor" and drop.loot.value > self.armor_value:
                self.armor_value = drop.loot.value
                self.armor_name = drop.loot.name
        self.loot_drops.clear()
        if not self.campaign_mode:
            self.won = True
            self.message = f"{self.stage_name} cleared! Gear stays in your inventory. Esc menu · R replay."
            self.message_timer = 999
            return
        if self.stage_index < len(CAMPAIGN_KEYS) - 1:
            self._load_stage(self.stage_index + 1)
        else:
            self.won = True
            self.message = "Campaign cleared — Boss 3 falls! Your inventory is kept. Esc menu · R replay."
            self.message_timer = 999

    def cell_at(self, x: float, y: float) -> str:
        """Return the map character under a point. Out of bounds counts as a wall."""
        cell_x, cell_y = int(x), int(y)
        if not (0 <= cell_y < len(self.dungeon_map) and 0 <= cell_x < len(self.dungeon_map[cell_y])):
            return "#"
        return self.dungeon_map[cell_y][cell_x]

    def is_wall(self, x: float, y: float) -> bool:
        return self.cell_at(x, y) == "#"

    def _apply_floor_traps(self, dt: float) -> None:
        """Spikes and lava are walkable. Standing on them hurts on a timer."""
        self._trap_timer = max(0.0, self._trap_timer - dt)
        if self.health <= 0 or self._trap_timer > 0:
            return
        tile = self.cell_at(self.x, self.y)
        if tile == "^":
            self.health -= SPIKE_DAMAGE
            self._trap_timer = SPIKE_INTERVAL
            self.message = "Spikes pierce you!"
            self.message_timer = 0.6
        elif tile == "~":
            self.health -= LAVA_DAMAGE
            self._trap_timer = LAVA_INTERVAL
            self.message = "Lava burns you!"
            self.message_timer = 0.6
        else:
            return
        if self.health <= 0:
            self._begin_death()

    def move(self, forward: float, sideways: float, dt: float) -> None:
        if self.health <= 0 or self.won:
            return
        dx = (math.cos(self.angle) * forward - math.sin(self.angle) * sideways) * PLAYER_SPEED * dt
        dy = (math.sin(self.angle) * forward + math.cos(self.angle) * sideways) * PLAYER_SPEED * dt
        radius = 0.2
        if not self.is_wall(self.x + dx + math.copysign(radius, dx), self.y):
            self.x += dx
        if not self.is_wall(self.x, self.y + dy + math.copysign(radius, dy)):
            self.y += dy

    def attack(self) -> bool:
        """Swing the held weapon. Clients only record the swing; the host applies it."""
        if self.attack_timer > 0 or self.won or self.health <= 0:
            return False
        self.attack_timer = ATTACK_COOLDOWN
        self.attack_flash = 0.16
        if self.net_role == "client":
            # One pose flag. The host resolves range so both PCs cannot double-hit.
            self.pending_attack = True
            self.message = "You swing."
            self.message_timer = 0.35
            return True
        return self.resolve_strike(self.x, self.y, self.angle, self._strike_bonus())

    def _strike_bonus(self) -> int:
        """Damage bonus of the hotbar slot you are holding. The shark is its own slot."""
        if self.selected_slot == 4 and self.shark_kept:
            return SHARK_67_DAMAGE
        return self.weapon_bonus

    def shoot_gun(self, gun: str) -> bool:
        """Fire a hitscan pistol or rifle at the closest enemy in the aiming cone."""
        if self.attack_timer > 0 or self.won or self.health <= 0:
            return False
        if gun == "Pistol":
            damage = PISTOL_DAMAGE
            shot_range = PISTOL_RANGE
            cooldown = PISTOL_COOLDOWN
            cone = 0.16
        else:
            damage = RIFLE_DAMAGE
            shot_range = RIFLE_RANGE
            cooldown = RIFLE_COOLDOWN
            cone = 0.10
        self.attack_timer = cooldown
        self.attack_flash = 0.12

        if self.net_role == "client":
            self.pending_attack = True
            self.message = f"You fire the {gun.lower()}."
            self.message_timer = 0.35
            return True

        candidates: list[tuple[float, Enemy]] = []
        for enemy in self.living_enemies:
            if enemy.kind == "boss15" and enemy.invisible:
                continue
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            distance = math.hypot(dx, dy)
            if distance > shot_range:
                continue
            facing_error = abs((math.atan2(dy, dx) - self.angle + math.pi) % (2 * math.pi) - math.pi)
            if facing_error > cone:
                continue
            if not self._shot_has_line_of_sight(self.x, self.y, enemy.x, enemy.y):
                continue
            candidates.append((distance, enemy))

        if not candidates:
            self.message = f"{gun} shots the dark."
            self.message_timer = 0.45
            return False

        _distance, enemy = min(candidates, key=lambda item: item[0])
        if enemy.kind == "boss6" and any(
            protector.alive and protector.kind in ("boss6_healer", "boss6_guardian")
            for protector in self.enemies
        ):
            self.message = "Boss 6 is shielded! Defeat both protectors first."
            self.message_timer = 1.2
            return True

        enemy.hp -= damage
        if enemy.hp <= 0:
            enemy.alive = False
            self.kills += 1
            self._drop_loot(enemy)
            self.message = f"{enemy.name} defeated!"
        else:
            self.message = f"{enemy.name}: {enemy.hp} HP"
        self.message_timer = 1.0
        return True

    def _shot_has_line_of_sight(self, x1: float, y1: float, x2: float, y2: float) -> bool:
        distance = math.hypot(x2 - x1, y2 - y1)
        if distance == 0:
            return True
        steps = max(1, int(distance / 0.15))
        for step in range(1, steps):
            fraction = step / steps
            x = x1 + (x2 - x1) * fraction
            y = y1 + (y2 - y1) * fraction
            if self.is_wall(x, y):
                return False
        return True

    def attack_mace(self) -> bool:
        """Swing the Minecraft mace for heavy close-range damage."""
        if self.attack_timer > 0 or self.won or self.health <= 0:
            return False
        self.attack_timer = 0.48
        self.attack_flash = 0.18
        if self.net_role == "client":
            self.pending_attack = True
            self.message = "You swing the Minecraft Mace."
            self.message_timer = 0.35
            return True
        return self.resolve_strike(
            self.x,
            self.y,
            self.angle,
            0,
            extra_damage=MACE_DAMAGE,
        )

    def resolve_strike(
        self,
        origin_x: float,
        origin_y: float,
        facing: float,
        weapon_bonus: int,
        *,
        striker_id: str = "",
        extra_damage: int = 0,
    ) -> bool:
        """Apply one melee hit from a world position. Solo and host only."""
        hit_any = False
        blocked_boss = False
        for enemy in self.living_enemies:
            dx, dy = enemy.x - origin_x, enemy.y - origin_y
            distance = math.hypot(dx, dy)
            facing_error = abs((math.atan2(dy, dx) - facing + math.pi) % (2 * math.pi) - math.pi)
            if distance <= (1.75 if enemy.boss else 1.45) and facing_error < (0.8 if enemy.boss else 0.65):
                if enemy.kind == "boss6" and any(
                    protector.alive
                    and protector.kind in ("boss6_healer", "boss6_guardian")
                    for protector in self.enemies
                ):
                    blocked_boss = True
                    self.message = "Boss 6 is shielded! Defeat both protectors first."
                    self.message_timer = 1.2
                    continue
                base_damage = 10 if enemy.boss else 15
                enemy.hp -= base_damage + weapon_bonus + extra_damage
                hit_any = True
                if enemy.hp <= 0:
                    enemy.alive = False
                    self.kills += 1
                    if enemy.kind == "warden":
                        self._give_loot(GOLD_SWORD_LOOT, striker_id)
                        self.message = "The Warden falls! Gold Sword replaces your Iron Sword."
                    elif enemy.kind == "boss3":
                        self._give_loot(VOID_BLADE_LOOT, striker_id)
                        # 99.99999999% extra drop. The Void Blade is still guaranteed. The shark stays in inventory.
                        if self.rng.random() < SHARK_67_CHANCE:
                            self.loot_drops.append(LootDrop(enemy.x, enemy.y, SHARK_67_LOOT))
                            self.message = "Boss 3 falls! A 67 Shark drops!"
                        else:
                            self.message = "Boss 3 falls! Void Blade surges into your grip."
                    elif enemy.kind == "boss6":
                        self.message = "Boss 6 falls! The arena is yours."
                    elif enemy.kind == "boss7":
                        nxt = self._summon_next_pit_boss(enemy)
                        if nxt is None:
                            self._drop_loot(enemy)
                            self.message = "Boss 15 falls! The pit is clear."
                        else:
                            self.message = f"{nxt.name} stomps into the pit!"
                    elif enemy.kind in ("boss6_healer", "boss6_guardian") and not any(
                        protector.alive
                        and protector.kind in ("boss6_healer", "boss6_guardian")
                        for protector in self.enemies
                    ):
                        self.message = "Both protectors are down! Boss 6 is vulnerable!"
                    else:
                        self._drop_loot(enemy)
                        rare = (
                            enemy.kind == "boss67"
                            and self.loot_drops
                            and self.loot_drops[-1].loot.name == DIAMOND_SWORD_LOOT.name
                        )
                        if rare:
                            self.message = f"{enemy.name} defeated! Rare Diamond Sword dropped!"
                        else:
                            self.message = f"{enemy.name} defeated!"
                    self.message_timer = 1.8
                else:
                    self.message = f"{enemy.name}: {enemy.hp} HP"
                    self.message_timer = 0.8
                break
        if not hit_any and not striker_id and not blocked_boss:
            self.message = "Your blade cuts through the dark."
            self.message_timer = 0.45
        return hit_any

    def _give_loot(self, loot: Loot, striker_id: str) -> None:
        """Equip boss loot locally, or queue it for the joiner who landed the hit."""
        if not striker_id:
            if loot.kind == "weapon":
                self.weapon_name = loot.name
                self.weapon_bonus = loot.value
            elif loot.kind == "armor":
                self.armor_name = loot.name
                self.armor_value = loot.value
            return
        self._grant_seq += 1
        self._grant_buffer.append(
            {"id": striker_id, "name": loot.name, "nonce": self._grant_seq, "ttl": 8}
        )

    def _coop_spawn(self) -> tuple[float, float]:
        """Spawn point nudged so co-op players do not stack on one cell."""
        base_x, base_y = ROOM_BY_KEY[self.room_key].spawn
        dx, dy = SPAWN_NUDGES[self.net_slot % len(SPAWN_NUDGES)]
        x, y = base_x + dx, base_y + dy
        if self.is_wall(x, y):
            return base_x, base_y
        return x, y

    def _drop_loot(self, enemy: Enemy) -> None:
        """Drop loot at the enemy. Boss 67: 10% Diamond Sword, else Iron Sword."""
        if enemy.kind == "boss67":
            loot = (
                DIAMOND_SWORD_LOOT
                if self.rng.random() < DIAMOND_SWORD_CHANCE
                else BOSS_LOOT
            )
        elif enemy.kind == "boss15":
            loot = MINECRAFT_MACE_LOOT
        elif enemy.boss:
            loot = BOSS_LOOT
        else:
            if self.rng.random() < GOLDEN_KEY_CHANCE:
                loot = GOLDEN_KEY_LOOT
            else:
                if self.room_key in ("depths", "abyss", "spiral"):
                    loot_table = DEPTH_ZOMBIE_LOOT
                else:
                    loot_table = ZOMBIE_LOOT
                loot = self.rng.choice(loot_table)
        self.loot_drops.append(LootDrop(enemy.x, enemy.y, loot))

    def _keep_shark(self) -> None:
        """Store the 67 Shark. Reset and new rooms do not remove it."""
        self.shark_kept = True
        self.message = "67 Shark is stored in your inventory. It stays."
        self.message_timer = 1.8

    def _equip(self, loot: Loot) -> None:
        """Keep a drop when it is stronger than what is already held."""
        if loot.name == SHARK_67_LOOT.name:
            self._keep_shark()
            return
        if loot.kind == "weapon":
            if loot.value > self.weapon_bonus:
                self.weapon_bonus = loot.value
                self.weapon_name = loot.name
                self.message = f"Equipped {loot.name}: +{loot.value} damage."
            else:
                self.message = f"Found {loot.name}, but your weapon is stronger."
        elif loot.kind == "armor":
            if loot.value > self.armor_value:
                self.armor_value = loot.value
                self.armor_name = loot.name
                self.message = f"Equipped {loot.name}: blocks {loot.value} damage."
            else:
                self.message = f"Found {loot.name}, but your armor is stronger."
        elif loot.kind == "key":
            self.golden_keys += loot.value
            self.message = f"Picked up {loot.name}. Golden Keys: {self.golden_keys}."
        self.message_timer = 1.8

    def _collect_loot(self) -> None:
        """Pick up nearby drops. The host can also award a drop to a joiner."""
        seekers: list[tuple[float, float, str]] = []
        if self.health > 0:
            seekers.append((self.x, self.y, ""))
        if self.net_role == "host":
            for peer in self.remote_players:
                if peer.hp > 0:
                    seekers.append((peer.x, peer.y, peer.player_id))
        remaining: list[LootDrop] = []
        for drop in self.loot_drops:
            taken_by: str | None = None
            for seek_x, seek_y, who in seekers:
                if math.hypot(drop.x - seek_x, drop.y - seek_y) <= LOOT_PICKUP_DISTANCE:
                    taken_by = who
                    break
            if taken_by is None:
                remaining.append(drop)
                continue
            if taken_by == "":
                self._equip(drop.loot)
            else:
                self._give_loot(drop.loot, taken_by)
        self.loot_drops = remaining

    def select_slot(self, slot: int) -> None:
        if 0 <= slot < HOTBAR_SIZE:
            self.selected_slot = slot

    def use_selected_item(self) -> bool:
        if self.won or self.health <= 0:
            return False
        if self.selected_slot == 0:
            return self.attack()
        if self.selected_slot == 2 and self.weapon_bonus > 0:
            return self.attack()
<<<<<<< Updated upstream
        if self.selected_slot == 4 and self.shark_kept:
            return self.attack()
=======
        if self.selected_slot == 3:
            return self.shoot_gun("Pistol")
        if self.selected_slot == 4:
            return self.shoot_gun("Rifle")
        if self.selected_slot == 5:
            return self.attack_mace()
>>>>>>> Stashed changes
        if self.selected_slot == 1:
            if self.health_potions <= 0:
                self.message = "Your health-potion slot is empty."
                self.message_timer = 1.0
                return False
            if self.health >= 100:
                self.message = "You are already at full health."
                self.message_timer = 1.0
                return False
            self.health_potions -= 1
            self.health = min(100, self.health + POTION_HEAL)
            self.message = f"Health restored. {self.health_potions} potion(s) left."
            self.message_timer = 1.2
            return True
        self.message = "That hotbar slot is empty."
        self.message_timer = 0.8
        return False

    def jump(self) -> bool:
        if self.won or self.health <= 0 or self.jump_velocity > 0 or self.jump_height > 0:
            return False
        self.jump_velocity = JUMP_VELOCITY
        return True

    def update(self, dt: float, keys: pg.key.ScancodeWrapper) -> None:
        if self.won:
            return
        if self.health <= 0:
            self.respawn_timer = max(0.0, self.respawn_timer - dt)
            if self.respawn_timer == 0:
                self._respawn()
            # Solo and joiners freeze on death. The host still runs the shared fight.
            if self.net_role != "host":
                return
        if self.health > 0:
            self.attack_timer = max(0.0, self.attack_timer - dt)
            self.attack_flash = max(0.0, self.attack_flash - dt)
            self.message_timer = max(0.0, self.message_timer - dt)
            self._update_poison(dt)

            if self.jump_velocity != 0 or self.jump_height > 0:
                self.jump_height = max(0.0, self.jump_height + self.jump_velocity * dt)
                self.jump_velocity -= GRAVITY * dt
                if self.jump_height == 0:
                    self.jump_velocity = 0.0

            forward = float(keys[pg.K_w]) - float(keys[pg.K_s])
            sideways = float(keys[pg.K_d]) - float(keys[pg.K_a])
            if keys[pg.K_LEFT]:
                self.angle -= 1.8 * dt
            if keys[pg.K_RIGHT]:
                self.angle += 1.8 * dt
            if keys[pg.K_UP]:
                self.pitch = max(-1.1, min(1.1, self.pitch + 1.0 * dt))
            if keys[pg.K_DOWN]:
                self.pitch = max(-1.1, min(1.1, self.pitch - 1.0 * dt))
            if forward or sideways:
                length = math.hypot(forward, sideways)
                self.move(forward / length, sideways / length, dt)
            self._apply_floor_traps(dt)

        if self.net_role == "client":
            # Joiners mirror enemy positions from the host. They only feel hits.
            self._hurt_from_enemies(dt)
            return

        for enemy in self.living_enemies:
            enemy.attack_timer = max(0.0, enemy.attack_timer - dt)
            if enemy.kind == "boss6":
                self._update_boss6(enemy, dt)
                if self.health <= 0 and self.net_role != "host":
                    return
<<<<<<< Updated upstream
            elif enemy.kind == "boss7":
                self._update_boss7(enemy, dt)
                if self.health <= 0 and self.net_role != "host":
                    return
=======
            elif enemy.kind == "boss15":
                self._update_boss15(enemy, dt)
>>>>>>> Stashed changes
            elif enemy.kind == "boss6_healer":
                self._update_boss6_healer(enemy, dt)
            target_x, target_y = self._chase_target(enemy)
            distance = math.hypot(enemy.x - target_x, enemy.y - target_y)
            self_distance = math.hypot(enemy.x - self.x, enemy.y - self.y)
            # Contact damage hits the local body only. Joiners apply their own.
            if self.health > 0 and self_distance < 0.58:
                if enemy.attack_timer <= 0:
                    incoming_damage, cooldown = self._contact_hit(enemy)
                    enemy.attack_timer = cooldown
                    self.health -= max(1, incoming_damage - self.armor_value)
                    if enemy.kind == "boss15":
                        self._apply_boss15_poison()
                    self.message = f"{enemy.name} hit you!"
                    self.message_timer = 0.8
                    if self.health <= 0:
                        self._begin_death()
                        if self.net_role != "host":
                            return
            elif 0.05 < distance < (7.0 if enemy.kind == "boss3" else 6.0 if enemy.boss else 5.0):
                origin = (enemy.x, enemy.y)
                self._step_toward(enemy, target_x, target_y, self._chase_speed(enemy) * dt)
                if (enemy.x, enemy.y) != origin:
                    enemy.walk_phase += 10.0 * dt

        self._collect_loot()

        if not self.living_enemies and (self.health > 0 or self.net_role == "host"):
            self._advance_stage()

    def _update_boss6(self, boss: Enemy, dt: float) -> None:
        """Teleport the player and strike for 50 health on a cooldown."""
        boss.special_timer = max(0.0, boss.special_timer - dt)

        if boss.special_timer == 0 and math.hypot(boss.x - self.x, boss.y - self.y) <= 4.5:
            self.health -= BOSS6_SPECIAL_DAMAGE
            boss.special_timer = BOSS6_SPECIAL_INTERVAL
            self._teleport_player_from_boss6(boss)
            self.message = "Boss 6 teleports you! Its power takes 50 health!"
            self.message_timer = 1.5
            if self.health <= 0:
                self._begin_death()

<<<<<<< Updated upstream
    def _update_boss7(self, boss: Enemy, dt: float) -> None:
        """Slam the whole pit. Melee and chase are handled by the shared loop."""
        boss.special_timer = max(0.0, boss.special_timer - dt)
        if boss.special_timer > 0 or self.health <= 0:
            return
        boss.special_timer = BOSS7_SLAM_INTERVAL
        if math.hypot(boss.x - self.x, boss.y - self.y) > BOSS7_SLAM_RANGE:
            return
        _hp, _damage, _speed, slam = pit_boss_stats(boss.tier)
        self.health -= slam
        self.message = f"{boss.name} slams the pit! You lose {slam} health!"
        self.message_timer = 1.5
        if self.health <= 0:
            self._begin_death()

    def _summon_next_pit_boss(self, fallen: Enemy) -> Enemy | None:
        """Bosses 7–14 call the next pit boss. Boss 15 ends the room."""
        tier = fallen.tier if fallen.tier >= 7 else 7
        if tier >= PIT_BOSS_LAST:
            return None
        nxt_tier = tier + 1
        hp, _damage, _speed, _slam = pit_boss_stats(nxt_tier)
        nxt = Enemy(
            8.5,
            7.5,
            f"Boss {nxt_tier}",
            hp,
            hp,
            boss=True,
            kind="boss7",
            special_timer=BOSS7_SLAM_INTERVAL,
            tier=nxt_tier,
        )
        self.enemies.append(nxt)
        return nxt
=======
    def _teleport_player_from_boss6(self, boss: Enemy) -> None:
        destinations = [
            position
            for position in BOSS6_PLAYER_TELEPORT_POSITIONS
            if not self.is_wall(*position)
            and math.hypot(position[0] - self.x, position[1] - self.y) >= 2.0
            and math.hypot(position[0] - boss.x, position[1] - boss.y) >= 2.5
            and all(
                not enemy.alive
                or enemy is boss
                or math.hypot(position[0] - enemy.x, position[1] - enemy.y) >= 1.5
                for enemy in self.enemies
            )
        ]
        if not destinations:
            destinations = [
                position
                for position in BOSS6_PLAYER_TELEPORT_POSITIONS
                if not self.is_wall(*position)
                and math.hypot(position[0] - self.x, position[1] - self.y) >= 2.0
            ]
        if destinations:
            self.x, self.y = self.rng.choice(destinations)

    def _update_boss15(self, boss: Enemy, dt: float) -> None:
        boss.special_timer = max(0.0, boss.special_timer - dt)
        if boss.special_timer == 0:
            boss.invisible = not boss.invisible
            boss.special_timer = BOSS15_INVISIBILITY_INTERVAL
            if boss.invisible:
                self.message = "Boss 15 vanished! Watch for the poison!"
            else:
                self.message = "Boss 15 reappeared!"
            self.message_timer = 1.2

    def _apply_boss15_poison(self) -> None:
        self.poison_timer = BOSS15_POISON_DURATION
        self.poison_tick_timer = BOSS15_POISON_TICK
        self.message = "POISONED! Boss 15 is draining your health!"
        self.message_timer = 1.2

    def _update_poison(self, dt: float) -> None:
        if self.poison_timer <= 0:
            return
        self.poison_timer = max(0.0, self.poison_timer - dt)
        self.poison_tick_timer = max(0.0, self.poison_tick_timer - dt)
        if self.poison_tick_timer == 0:
            self.poison_tick_timer = BOSS15_POISON_TICK
            self.health = max(0, self.health - BOSS15_POISON_DAMAGE)
            self.message = "POISONED! -5 health"
            self.message_timer = 0.8
            if self.health <= 0:
                self._begin_death()
>>>>>>> Stashed changes

    def _update_boss6_healer(self, healer: Enemy, dt: float) -> None:
        boss = next(
            (enemy for enemy in self.living_enemies if enemy.kind == "boss6"),
            None,
        )
        if boss is None or boss.hp >= boss.max_hp:
            return
        healer.heal_timer = max(0.0, healer.heal_timer - dt)
        if healer.heal_timer == 0:
            boss.hp = min(boss.max_hp, boss.hp + 12)
            healer.heal_timer = BOSS6_HEAL_INTERVAL
            self.message = "The Healing Protector restores Boss 6!"
            self.message_timer = 1.0

    def _step_toward(self, enemy: Enemy, target_x: float, target_y: float, step: float) -> None:
        """Move toward a point, sliding along walls instead of sticking to them."""
        if self.is_wall(enemy.x, enemy.y):
            self._nudge_out_of_wall(enemy)
        dx = target_x - enemy.x
        dy = target_y - enemy.y
        distance = math.hypot(dx, dy)
        if distance < 0.05:
            return
        dx /= distance
        dy /= distance
        start = (enemy.x, enemy.y)
        self._slide(enemy, dx * step, dy * step)
        if (enemy.x, enemy.y) == start:
            # Corner: try the other axis first, then a small sidestep.
            self._slide(enemy, dy * step, -dx * step)
        if (enemy.x, enemy.y) == start:
            self._slide(enemy, -dy * step, dx * step)

    def _slide(self, enemy: Enemy, dx: float, dy: float) -> None:
        """Apply X and Y separately so a wall on one axis does not freeze the other."""
        if dx and not self.is_wall(enemy.x + dx, enemy.y):
            enemy.x += dx
        if dy and not self.is_wall(enemy.x, enemy.y + dy):
            enemy.y += dy

    def _nudge_out_of_wall(self, enemy: Enemy) -> None:
        """If an enemy is inside a wall, snap it to the nearest open floor."""
        for radius in (1, 2, 3):
            for oy in range(-radius, radius + 1):
                for ox in range(-radius, radius + 1):
                    x = int(enemy.x) + ox + 0.5
                    y = int(enemy.y) + oy + 0.5
                    if not self.is_wall(x, y):
                        enemy.x, enemy.y = x, y
                        return

    def _chase_target(self, enemy: Enemy) -> tuple[float, float]:
        """Solo chases the player. The host chases whoever is closest."""
        if self.net_role != "host" or not self.remote_players:
            return self.x, self.y
        options: list[tuple[float, float]] = []
        if self.health > 0:
            options.append((self.x, self.y))
        for peer in self.remote_players:
            if peer.hp > 0:
                options.append((peer.x, peer.y))
        if not options:
            return enemy.x, enemy.y
        return min(options, key=lambda point: math.hypot(enemy.x - point[0], enemy.y - point[1]))

    def _contact_hit(self, enemy: Enemy) -> tuple[int, float]:
        """Damage and cooldown for one enemy melee swing."""
<<<<<<< Updated upstream
        if enemy.kind == "boss7":
            _hp, damage, _speed, _slam = pit_boss_stats(enemy.tier)
            return damage, 0.9
=======
        if enemy.kind in BOSS_LEVEL_KINDS:
            level = int(enemy.kind.removeprefix("boss"))
            return 35 + (level - 7) * 3, max(0.35, 0.7 - (level - 7) * 0.025)
>>>>>>> Stashed changes
        if enemy.kind == "boss3":
            return BOSS3_DAMAGE, 0.55
        if enemy.kind == "warden":
            return BOSS_DAMAGE + 10, 0.6
        if enemy.kind == "vault_guardian":
            return VAULT_BOSS_DAMAGE, 0.38
        if enemy.boss:
            return BOSS_DAMAGE, BOSS_ATTACK_INTERVAL
        if self.room_key in ("depths", "abyss", "spiral"):
            return ZOMBIE_DAMAGE + 4, 0.7
        return ZOMBIE_DAMAGE, ZOMBIE_ATTACK_INTERVAL

    def _chase_speed(self, enemy: Enemy) -> float:
        """Move speed while an enemy is chasing a player."""
<<<<<<< Updated upstream
        if enemy.kind == "boss7":
            _hp, _damage, speed, _slam = pit_boss_stats(enemy.tier)
            return speed
=======
        if enemy.kind in BOSS_LEVEL_KINDS:
            level = int(enemy.kind.removeprefix("boss"))
            if level == 15:
                return BOSS15_SPEED
            return min(1.25, 0.9 + (level - 7) * 0.035)
>>>>>>> Stashed changes
        if enemy.kind == "boss3":
            return BOSS3_SPEED
        if enemy.kind == "vault_guardian":
            return VAULT_BOSS_SPEED
        if enemy.kind == "warden":
            return BOSS_SPEED + 0.2
        if enemy.boss:
            return BOSS_SPEED
        if self.room_key in ("depths", "abyss", "spiral"):
            return ZOMBIE_SPEED + 0.1
        return ZOMBIE_SPEED

    def _hurt_from_enemies(self, dt: float) -> None:
        """Client-side contact damage using the host's enemy positions."""
        self._hurt_cooldown = max(0.0, self._hurt_cooldown - dt)
        self.message_timer = max(0.0, self.message_timer - dt)
        if self._hurt_cooldown > 0 or self.health <= 0:
            return
        for enemy in self.living_enemies:
            if math.hypot(enemy.x - self.x, enemy.y - self.y) >= 0.58:
                continue
            incoming_damage, cooldown = self._contact_hit(enemy)
            self._hurt_cooldown = cooldown
            self.health -= max(1, incoming_damage - self.armor_value)
            if enemy.kind == "boss15":
                self._apply_boss15_poison()
            self.message = f"{enemy.name} hit you!"
            self.message_timer = 0.8
            if self.health <= 0:
                self._begin_death()
            return

    def _begin_death(self) -> None:
        if self.health <= 0 and self.respawn_timer > 0:
            return
        self.health = 0
        self.respawn_timer = RESPAWN_DELAY
        self.attack_timer = 0.0
        self.attack_flash = 0.0
        self.message = "You died. Respawning in 5 seconds..."
        self.message_timer = RESPAWN_DELAY

    def _respawn(self) -> None:
        self.health = 100
        self.respawn_timer = 0.0
        self.poison_timer = 0.0
        self.poison_tick_timer = 0.0
        if self.net_role == "solo":
            if self.vault_active:
                self._load_room("depths")
            else:
                self._load_stage(self.stage_index)
        else:
            # Co-op death reloads this player only. The host keeps the enemies.
            self.x, self.y = self._coop_spawn()
        self.message = "Respawned. Your equipment and potions are safe."
        self.message_timer = 2.5

    def build_snapshot(self) -> dict:
        """Pack the host world so joiners can mirror it."""
        players = [
            {
                "id": self.net_id,
                "name": "P1",
                "x": round(self.x, 3),
                "y": round(self.y, 3),
                "angle": round(self.angle, 4),
                "hp": int(self.health),
            }
        ]
        for peer in self.remote_players:
            players.append(
                {
                    "id": peer.player_id,
                    "name": peer.name,
                    "x": round(peer.x, 3),
                    "y": round(peer.y, 3),
                    "angle": round(peer.angle, 4),
                    "hp": int(peer.hp),
                }
            )
        enemies = [
            {
                "name": enemy.name,
                "x": round(enemy.x, 3),
                "y": round(enemy.y, 3),
                "hp": int(enemy.hp),
                "max_hp": int(enemy.max_hp),
                "alive": enemy.alive,
                "boss": enemy.boss,
                "kind": enemy.kind,
                "special_timer": round(enemy.special_timer, 3),
                "heal_timer": round(enemy.heal_timer, 3),
                "tier": enemy.tier,
                "walk_phase": round(enemy.walk_phase, 3),
            }
            for enemy in self.enemies
        ]
        loot = [{"x": drop.x, "y": drop.y, "name": drop.loot.name} for drop in self.loot_drops]
        grants = [{key: value for key, value in grant.items() if key != "ttl"} for grant in self._grant_buffer]
        for grant in self._grant_buffer:
            grant["ttl"] = int(grant.get("ttl", 1)) - 1
        self._grant_buffer = [grant for grant in self._grant_buffer if int(grant.get("ttl", 0)) > 0]
        return {
            "room_key": self.room_key,
            "campaign": self.campaign_mode,
            "seq": self._grant_seq,
            "players": players,
            "enemies": enemies,
            "loot": loot,
            "grants": grants,
            "golden_keys": self.golden_keys,
            "vault_active": self.vault_active,
            "won": self.won,
        }

    def apply_snapshot(self, snap: dict) -> None:
        """Copy the host's map, enemies, loot, and other players. Do not run AI."""
        room_key = str(snap.get("room_key") or self.room_key)
        if room_key not in ROOM_BY_KEY:
            return
        campaign = bool(snap.get("campaign"))
        players = snap.get("players") if isinstance(snap.get("players"), list) else []
        slot = 1
        for index, player in enumerate(players):
            if isinstance(player, dict) and player.get("id") == self.net_id:
                slot = index
                break
        self.net_slot = slot
        vault_active = bool(snap.get("vault_active", False))
        if self._applied_room != room_key or self.campaign_mode != campaign or self.vault_active != vault_active:
            health = self.health
            potions = self.health_potions
            golden_keys = int(snap.get("golden_keys", self.golden_keys))
            weapon_name, weapon_bonus = self.weapon_name, self.weapon_bonus
            armor_name, armor_value = self.armor_name, self.armor_value
            self.campaign_mode = campaign
            self.vault_active = vault_active
            self._load_room(room_key)
            self.health = health
            self.health_potions = potions
            self.weapon_name = weapon_name
            self.weapon_bonus = weapon_bonus
            self.armor_name = armor_name
            self.armor_value = armor_value
            self.golden_keys = golden_keys
            self.x, self.y = self._coop_spawn()
            self._applied_room = room_key
        catalog = _loot_by_name()
        self.enemies = []
        for raw in snap.get("enemies") or []:
            if not isinstance(raw, dict):
                continue
            self.enemies.append(
                Enemy(
                    x=float(raw.get("x", 0)),
                    y=float(raw.get("y", 0)),
                    name=str(raw.get("name", "Enemy")),
                    hp=int(raw.get("hp", 1)),
                    max_hp=int(raw.get("max_hp", 1)),
                    boss=bool(raw.get("boss")),
                    kind=str(raw.get("kind", "zombie")),
                    alive=bool(raw.get("alive", True)),
                    special_timer=float(
                        raw.get("special_timer", BOSS6_SPECIAL_INTERVAL)
                    ),
                    heal_timer=float(raw.get("heal_timer", BOSS6_HEAL_INTERVAL)),
                    tier=int(raw.get("tier", 0)),
                    walk_phase=float(raw.get("walk_phase", 0.0)),
                )
            )
        self.loot_drops = []
        for raw in snap.get("loot") or []:
            if not isinstance(raw, dict):
                continue
            loot = catalog.get(str(raw.get("name", "")))
            if loot is None:
                continue
            self.loot_drops.append(LootDrop(float(raw.get("x", 0)), float(raw.get("y", 0)), loot))
        self.remote_players = []
        for raw in players:
            if not isinstance(raw, dict) or raw.get("id") == self.net_id:
                continue
            self.remote_players.append(
                RemotePlayer(
                    player_id=str(raw.get("id", "")),
                    name=str(raw.get("name", "P?")),
                    x=float(raw.get("x", 0)),
                    y=float(raw.get("y", 0)),
                    angle=float(raw.get("angle", 0)),
                    hp=int(raw.get("hp", 100)),
                )
            )
        for grant in snap.get("grants") or []:
            if not isinstance(grant, dict) or grant.get("id") != self.net_id:
                continue
            nonce = grant.get("nonce")
            if type(nonce) is not int or nonce in self._seen_grants:
                continue
            loot = catalog.get(str(grant.get("name", "")))
            if loot is None:
                continue
            self._seen_grants.add(nonce)
            if loot.name == SHARK_67_LOOT.name:
                self._keep_shark()
            elif loot.name in (GOLD_SWORD_LOOT.name, VOID_BLADE_LOOT.name):
                self.weapon_name = loot.name
                self.weapon_bonus = loot.value
                self.message = f"Equipped {loot.name}."
                self.message_timer = 1.8
            else:
                self._equip(loot)
        self.won = bool(snap.get("won"))


def _shade(color: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    """Lighten or darken one cube face."""
    return tuple(max(0, min(255, int(channel * factor))) for channel in color)


def _project_boss(cx: int, cy: int, unit: float, x: float, y: float, z: float) -> tuple[int, int]:
    """Project a model point. +y is up, +z is toward the camera."""
    return (
        int(cx + (x - z * 0.55) * unit),
        int(cy - (y + z * 0.42) * unit),
    )


def _draw_cube(
    screen: pg.Surface,
    cx: int,
    cy: int,
    unit: float,
    box: tuple[float, float, float, float, float, float, tuple[int, int, int]],
) -> list[tuple[int, int]]:
    """Draw one cube with a dark side, a light top, and a true-color front."""
    x, y, z, width, height, depth, color = box

    def corner(dx: float, dy: float, dz: float) -> tuple[int, int]:
        return _project_boss(cx, cy, unit, x + dx, y + dy, z + dz)

    side = [corner(width, 0, 0), corner(width, 0, depth), corner(width, height, depth), corner(width, height, 0)]
    top = [corner(0, height, 0), corner(width, height, 0), corner(width, height, depth), corner(0, height, depth)]
    front = [corner(0, 0, depth), corner(width, 0, depth), corner(width, height, depth), corner(0, height, depth)]
    pg.draw.polygon(screen, _shade(color, 0.58), side)
    pg.draw.polygon(screen, _shade(color, 1.22), top)
    pg.draw.polygon(screen, color, front)
    pg.draw.polygon(screen, _shade(color, 0.4), front, 1)
    return side + top + front


def _draw_boss_model(
    screen: pg.Surface,
    cx: int,
    cy: int,
    size: int,
    parts: list[tuple[float, float, float, float, float, float, tuple[int, int, int]]],
    phase: float = 0.0,
) -> pg.Rect:
    """Render a Bloxd-style boss as stacked 3D cubes. Parts are back-to-front by z."""
    unit = max(6.0, size / 8.0)
    # Feet sit below the billboard center so the model fills the sprite.
    anchor_y = cy + int(size * 0.38)
    points: list[tuple[int, int]] = []
    shadow = pg.Rect(cx - size // 3, anchor_y - size // 16, size * 2 // 3, size // 8)
    pg.draw.ellipse(screen, (20, 16, 12), shadow)
    swing = math.sin(phase)
    stepped: list[tuple[float, float, float, float, float, float, tuple[int, int, int]]] = []
    for box in parts:
        x, y, z, width, height, depth, color = box
        # Cubes that sit on the ground are feet. Opposite feet step forward and lift.
        if y <= 0.05:
            side = -1.0 if x < 0 else 1.0
            stride = swing * side * 0.75
            lift = max(0.0, swing * side) * 0.55
            stepped.append((x, y + lift, z + stride, width, height, depth, color))
        else:
            stepped.append(box)
    for box in sorted(stepped, key=lambda item: item[2]):
        points.extend(_draw_cube(screen, cx, anchor_y, unit, box))
    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    return pg.Rect(min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)


def draw_boss_bear(screen: pg.Surface, cx: int, cy: int, size: int, phase: float = 0.0) -> pg.Rect:
    """3D Bloxd bear: light-brown cubes, dark legs, red-eye cubes."""
    light = (176, 126, 78)
    mid = (140, 92, 52)
    dark = (96, 60, 32)
    eye = (220, 40, 40)
    return _draw_boss_model(
        screen,
        cx,
        cy,
        size,
        [
            (-1.7, 0.0, -1.3, 0.7, 1.3, 0.7, dark),
            (1.0, 0.0, -1.3, 0.7, 1.3, 0.7, dark),
            (-1.7, 0.0, 0.5, 0.7, 1.3, 0.7, dark),
            (1.0, 0.0, 0.5, 0.7, 1.3, 0.7, dark),
            (-1.8, 1.1, -1.2, 3.6, 2.2, 2.6, mid),
            (-1.3, 2.8, -0.4, 2.6, 1.8, 2.0, light),
            (-1.6, 4.2, -0.2, 0.7, 0.7, 0.6, mid),
            (0.9, 4.2, -0.2, 0.7, 0.7, 0.6, mid),
            (-0.55, 3.0, 1.5, 1.1, 0.7, 0.7, (198, 150, 100)),
            (-0.85, 3.6, 1.7, 0.45, 0.45, 0.35, eye),
            (0.4, 3.6, 1.7, 0.45, 0.45, 0.35, eye),
        ],
        phase,
    )


def draw_boss_ghost(screen: pg.Surface, cx: int, cy: int, size: int, phase: float = 0.0) -> pg.Rect:
    """3D ghost: a pale cube sheet with a glowing front and hollow eyes."""
    sheet = (220, 235, 255)
    hem = (170, 195, 230)
    return _draw_boss_model(
        screen,
        cx,
        cy,
        size,
        [
            (-1.1, 0.0, -0.6, 0.7, 0.8, 0.8, hem),
            (0.4, 0.0, -0.6, 0.7, 0.8, 0.8, hem),
            (-0.35, 0.2, -0.4, 0.7, 0.55, 0.7, hem),
            (-1.15, 0.6, -0.7, 2.3, 3.6, 1.6, sheet),
            (-0.7, 2.4, 0.9, 0.45, 0.55, 0.25, (25, 35, 55)),
            (0.25, 2.4, 0.9, 0.45, 0.55, 0.25, (25, 35, 55)),
        ],
        phase,
    )


def draw_boss_deer(screen: pg.Surface, cx: int, cy: int, size: int, phase: float = 0.0) -> pg.Rect:
    """3D Bloxd deer: beige body cubes, dark spots, antler cubes."""
    beige = (214, 188, 140)
    dark = (118, 82, 48)
    spot = (92, 62, 34)
    antler = (205, 185, 145)
    return _draw_boss_model(
        screen,
        cx,
        cy,
        size,
        [
            (-1.15, 0.0, -0.8, 0.4, 1.6, 0.4, dark),
            (0.7, 0.0, -0.8, 0.4, 1.6, 0.4, dark),
            (-1.15, 0.0, 0.5, 0.4, 1.6, 0.4, dark),
            (0.7, 0.0, 0.5, 0.4, 1.6, 0.4, dark),
            (-1.3, 1.4, -1.0, 2.6, 1.5, 2.0, beige),
            (-0.7, 1.8, 0.95, 0.4, 0.4, 0.2, spot),
            (0.35, 2.2, 0.95, 0.4, 0.4, 0.2, spot),
            (-0.35, 2.7, -0.2, 0.7, 1.1, 0.7, beige),
            (-0.7, 3.5, -0.15, 1.4, 0.9, 1.3, (200, 168, 118)),
            (0.15, 3.7, 1.05, 0.9, 0.4, 0.8, (236, 220, 185)),
            (-0.85, 4.3, 0.1, 0.25, 0.9, 0.25, antler),
            (0.6, 4.3, 0.1, 0.25, 0.9, 0.25, antler),
            (-1.15, 4.9, 0.1, 0.4, 0.22, 0.22, antler),
            (0.75, 4.9, 0.1, 0.4, 0.22, 0.22, antler),
        ],
        phase,
    )


PIT_PLATES = (
    (120, 48, 42),
    (150, 70, 40),
    (170, 90, 30),
    (140, 50, 80),
    (90, 70, 150),
    (50, 110, 140),
    (40, 130, 80),
    (160, 50, 50),
    (200, 80, 20),
)


def draw_boss7(screen: pg.Surface, cx: int, cy: int, size: int, phase: float = 0.0, tier: int = 7) -> pg.Rect:
    """3D pit boss. Ground cubes are feet and step with `phase`."""
    iron = (70, 74, 86)
    plate = PIT_PLATES[max(0, min(len(PIT_PLATES) - 1, tier - 7))]
    lava = (255, 110, 30)
    return _draw_boss_model(
        screen,
        cx,
        cy,
        size,
        [
            (-1.2, 0.0, -0.7, 0.7, 1.8, 0.7, iron),
            (0.5, 0.0, -0.7, 0.7, 1.8, 0.7, iron),
            (-1.5, 1.6, -0.9, 3.0, 2.4, 1.8, plate),
            (-0.45, 2.2, 0.85, 0.9, 1.1, 0.35, lava),
            (-0.7, 3.8, -0.2, 1.4, 1.3, 1.4, iron),
            (-0.35, 4.4, 1.05, 0.28, 0.28, 0.2, lava),
            (0.1, 4.4, 1.05, 0.28, 0.28, 0.2, lava),
        ],
        phase,
    )


def draw_floor_hazards(screen: pg.Surface, game: DungeonGame, depths: list[float], horizon: int) -> None:
    """Billboard spikes and lava so the open pit reads in the raycast view."""
    for row_i, row in enumerate(game.dungeon_map):
        for col_i, tile in enumerate(row):
            if tile not in ("^", "~"):
                continue
            wx, wy = col_i + 0.5, row_i + 0.5
            dx, dy = wx - game.x, wy - game.y
            distance = math.hypot(dx, dy)
            relative_angle = (math.atan2(dy, dx) - game.angle + math.pi) % (2 * math.pi) - math.pi
            if distance < 0.25 or abs(relative_angle) > FOV / 2 + 0.2:
                continue
            screen_x = int((0.5 + relative_angle / FOV) * SCREEN_W)
            ray_index = min(RAY_COUNT - 1, max(0, screen_x // RAY_WIDTH))
            if distance >= depths[ray_index]:
                continue
            size = min(90, max(8, int(SCREEN_H * 0.16 / distance)))
            base_y = horizon + int(SCREEN_H * 0.18 / distance)
            if tile == "^":
                points = [
                    (screen_x, base_y - size),
                    (screen_x - size // 2, base_y),
                    (screen_x + size // 2, base_y),
                ]
                pg.draw.polygon(screen, (190, 196, 210), points)
                pg.draw.polygon(screen, (90, 96, 110), points, 1)
            else:
                pool = pg.Rect(screen_x - size, base_y - size // 3, size * 2, size // 2)
                pg.draw.ellipse(screen, (220, 70, 18), pool)
                pg.draw.ellipse(screen, (255, 160, 40), pool.inflate(-size // 2, -size // 6))


def _draw_boss_chrome(
    screen: pg.Surface,
    big_font: pg.font.Font,
    bounds: pg.Rect,
    title: str,
    hp: int,
    max_hp: int,
    *,
    label_color: tuple[int, int, int],
    bar_color: tuple[int, int, int],
) -> None:
    """Boss nameplate and HP bar above a Bloxd-style sprite."""
    label = big_font.render(title, True, label_color)
    screen.blit(label, label.get_rect(center=(bounds.centerx, bounds.y - 22)))
    bar_width = max(40, bounds.width)
    bar = pg.Rect(bounds.centerx - bar_width // 2, bounds.y - 14, bar_width, 8)
    pg.draw.rect(screen, (20, 18, 24), bar)
    fill = max(0, int(bar_width * hp / max(1, max_hp)))
    pg.draw.rect(screen, bar_color, (bar.x, bar.y, fill, bar.height))


def cast_ray(game: DungeonGame, ray_angle: float) -> float:
    """Grid-step a ray through the dungeon and return wall distance."""
    ray_x, ray_y = math.cos(ray_angle), math.sin(ray_angle)
    map_x, map_y = int(game.x), int(game.y)
    delta_x = abs(1 / ray_x) if abs(ray_x) > 1e-8 else 1e8
    delta_y = abs(1 / ray_y) if abs(ray_y) > 1e-8 else 1e8
    step_x = 1 if ray_x >= 0 else -1
    step_y = 1 if ray_y >= 0 else -1
    side_x = (map_x + 1 - game.x) * delta_x if step_x > 0 else (game.x - map_x) * delta_x
    side_y = (map_y + 1 - game.y) * delta_y if step_y > 0 else (game.y - map_y) * delta_y
    side = 0
    distance = 0.0
    for _ in range(64):
        if side_x < side_y:
            side_x += delta_x
            map_x += step_x
            side = 0
            distance = side_x - delta_x
        else:
            side_y += delta_y
            map_y += step_y
            side = 1
            distance = side_y - delta_y
        if game.is_wall(map_x + 0.001, map_y + 0.001):
            if side:
                distance = side_y - delta_y
            else:
                distance = side_x - delta_x
            break
    return max(0.05, min(distance, MAX_DEPTH))


def draw_world(screen: pg.Surface, game: DungeonGame, font: pg.font.Font, big_font: pg.font.Font) -> None:
    horizon = SCREEN_H // 2 - int(game.pitch * 180) + int(game.jump_height * 55)
    forest = getattr(game, "theme", "dungeon") == "forest"
    if forest:
        # Bright daylight grove: sky + grass instead of crypt gloom.
        screen.fill((150, 205, 245))
        pg.draw.rect(screen, (95, 170, 75), (0, horizon, SCREEN_W, horizon))
        pg.draw.rect(screen, (120, 195, 95), (0, horizon, SCREEN_W, horizon // 3))
    else:
        screen.fill((10, 12, 21))
        pg.draw.rect(screen, (24, 23, 35), (0, horizon, SCREEN_W, horizon))
    depths: list[float] = []
    for ray in range(RAY_COUNT):
        ray_angle = game.angle - FOV / 2 + FOV * ray / RAY_COUNT
        raw_distance = cast_ray(game, ray_angle)
        distance = raw_distance * math.cos(ray_angle - game.angle)
        depths.append(distance)
        wall_height = min(SCREEN_H, int(SCREEN_H / max(distance, 0.1)))
        top = horizon - wall_height // 2
        if forest:
            # Tree-trunk / canopy walls — brighter greens and bark browns.
            shade = max(40, 210 - int(distance * 9))
            if math.sin(ray_angle) < 0:
                shade = int(shade * 0.88)
            bark = int(shade * 0.55)
            wall_color = (bark + 20, shade, int(shade * 0.45))
            seam_color = (max(20, bark - 10), max(30, shade - 35), max(15, int(shade * 0.3)))
        else:
            shade = max(15, 150 - int(distance * 11))
            if math.sin(ray_angle) < 0:
                shade = int(shade * 0.78)
            wall_color = (shade, int(shade * 0.86), int(shade * 0.72))
            seam_color = (max(8, shade - 22), max(8, int(shade * 0.72)), max(8, int(shade * 0.6)))
        rect = pg.Rect(ray * RAY_WIDTH, top, RAY_WIDTH + 1, wall_height)
        pg.draw.rect(screen, wall_color, rect)
        if wall_height > 32:
            pg.draw.line(screen, seam_color, (rect.left, top + wall_height // 2), (rect.right, top + wall_height // 2), 1)
            if forest and wall_height > 48:
                # Canopy fringe on tall tree walls.
                leaf = (max(30, int(shade * 0.55)), min(255, shade + 40), max(25, int(shade * 0.4)))
                pg.draw.line(screen, leaf, (rect.left, top + 4), (rect.right, top + 4), 3)

    if forest:
        for tx, ty in FOREST_TREES:
            dx, dy = tx - game.x, ty - game.y
            distance = math.hypot(dx, dy)
            relative_angle = (math.atan2(dy, dx) - game.angle + math.pi) % (2 * math.pi) - math.pi
            if distance < 0.35 or abs(relative_angle) > FOV / 2 + 0.25:
                continue
            screen_x = int((0.5 + relative_angle / FOV) * SCREEN_W)
            ray_index = min(RAY_COUNT - 1, max(0, screen_x // RAY_WIDTH))
            if distance >= depths[ray_index]:
                continue
            size = min(SCREEN_H, int(SCREEN_H * 0.55 / distance))
            center_y = horizon + int(SCREEN_H * 0.06 / distance)
            trunk = pg.Rect(screen_x - size // 14, center_y - size // 8, max(4, size // 7), size // 2)
            pg.draw.rect(screen, (110, 70, 35), trunk)
            canopy = (screen_x, center_y - size // 3)
            for radius, color in (
                (size // 3, (40, 130, 55)),
                (size // 4, (55, 160, 70)),
                (size // 6, (80, 190, 90)),
            ):
                pg.draw.circle(screen, color, canopy, max(6, radius))

    draw_floor_hazards(screen, game, depths, horizon)

    for peer in game.remote_players:
        dx, dy = peer.x - game.x, peer.y - game.y
        distance = math.hypot(dx, dy)
        relative_angle = (math.atan2(dy, dx) - game.angle + math.pi) % (2 * math.pi) - math.pi
        if distance < 0.2 or abs(relative_angle) > FOV / 2 + 0.25:
            continue
        screen_x = int((0.5 + relative_angle / FOV) * SCREEN_W)
        ray_index = min(RAY_COUNT - 1, max(0, screen_x // RAY_WIDTH))
        # A nearer wall hides the other player.
        if distance >= depths[ray_index]:
            continue
        size = min(SCREEN_H, int(SCREEN_H * 0.42 / distance))
        center_y = horizon + int(SCREEN_H * 0.08 / distance)
        color = REMOTE_COLORS.get(peer.name, (255, 220, 160))
        body = pg.Rect(screen_x - size // 6, center_y - size // 2, size // 3, size)
        pg.draw.rect(screen, color, body, border_radius=max(3, size // 10))
        pg.draw.circle(screen, (30, 24, 20), (body.centerx, body.y + size // 8), max(4, size // 10))
        name = font.render(peer.name, True, color)
        screen.blit(name, name.get_rect(center=(screen_x, body.y - 14)))

    sprites = sorted(
        game.living_enemies,
        key=lambda enemy: math.hypot(enemy.x - game.x, enemy.y - game.y),
        reverse=True,
    )
    for drop in sorted(
        game.loot_drops,
        key=lambda item: math.hypot(item.x - game.x, item.y - game.y),
        reverse=True,
    ):
        dx, dy = drop.x - game.x, drop.y - game.y
        distance = math.hypot(dx, dy)
        relative_angle = (math.atan2(dy, dx) - game.angle + math.pi) % (2 * math.pi) - math.pi
        if distance < 0.1 or abs(relative_angle) > FOV / 2 + 0.2:
            continue
        screen_x = int((0.5 + relative_angle / FOV) * SCREEN_W)
        ray_index = min(RAY_COUNT - 1, max(0, screen_x // RAY_WIDTH))
        if distance >= depths[ray_index]:
            continue
        size = min(58, max(8, int(38 / distance)))
        center_y = horizon + int(SCREEN_H * 0.16 / distance)
        icon = pg.Rect(screen_x - size // 2, center_y - size // 2, size, size)
        pg.draw.circle(screen, (24, 22, 29), icon.center, size // 2 + 5)
<<<<<<< Updated upstream
        if drop.loot.name == "67 Shark":
            draw_shark(
                screen,
                icon.center,
                max(28, size * 2),
                phase=pg.time.get_ticks() * 0.006,
            )
=======
        if drop.loot.name == GOLDEN_KEY_LOOT.name:
            key_image = _load_golden_key_image()
            if key_image is not None:
                key_image = pg.transform.smoothscale(key_image, (size, size))
                screen.blit(key_image, key_image.get_rect(center=icon.center))
            else:
                pg.draw.rect(screen, drop.loot.color, icon, border_radius=max(2, size // 5))
                pg.draw.rect(screen, (240, 233, 202), icon, 2, border_radius=max(2, size // 5))
>>>>>>> Stashed changes
        else:
            pg.draw.rect(screen, drop.loot.color, icon, border_radius=max(2, size // 5))
            pg.draw.rect(screen, (240, 233, 202), icon, 2, border_radius=max(2, size // 5))
        if size >= 24:
            loot_label = font.render(drop.loot.name, True, (255, 239, 199))
            screen.blit(loot_label, loot_label.get_rect(center=(screen_x, icon.top - 10)))

    for enemy in sprites:
        if enemy.kind == "boss15" and enemy.invisible:
            continue
        dx, dy = enemy.x - game.x, enemy.y - game.y
        distance = math.hypot(dx, dy)
        relative_angle = (math.atan2(dy, dx) - game.angle + math.pi) % (2 * math.pi) - math.pi
        if abs(relative_angle) > FOV / 2 + 0.3 or distance < 0.1:
            continue
        screen_x = int((0.5 + relative_angle / FOV) * SCREEN_W)
        # Bear is largest (Bloxd: almost player height). Deer a bit shorter. Ghost tall/floaty.
        scale = (
            0.9 if enemy.kind == "boss6"
            else 0.88 if enemy.kind in BOSS_LEVEL_KINDS
            else 0.82 if enemy.kind == "boss3"
            else 0.78 if enemy.kind == "warden"
            else 0.95 if enemy.boss
            else 0.48
        )
        size = min(SCREEN_H, int(SCREEN_H * scale / distance))
        center_y = horizon + int(SCREEN_H * 0.08 / distance)
        sprite_rect = pg.Rect(screen_x - size // 3, center_y - size // 2, size * 2 // 3, size)
        ray_index = min(RAY_COUNT - 1, max(0, screen_x // RAY_WIDTH))
        if distance >= depths[ray_index]:
            continue
<<<<<<< Updated upstream
        if enemy.kind == "boss6":
            bounds = draw_boss_ghost(screen, screen_x, center_y, size, enemy.walk_phase)
=======
        if enemy.kind in BOSS_LEVEL_KINDS:
            boss_level = int(enemy.kind.removeprefix("boss"))
            boss_variant = boss_level % 3
            if boss_variant == 1:
                bounds = draw_boss_bear(screen, screen_x, center_y, size)
                boss_colors = ((255, 190, 130), (185, 75, 55))
            elif boss_variant == 2:
                bounds = draw_boss_ghost(screen, screen_x, center_y, size)
                boss_colors = ((150, 225, 255), (70, 145, 220))
            else:
                bounds = draw_boss_deer(screen, screen_x, center_y, size)
                boss_colors = ((240, 205, 145), (170, 115, 55))
            _draw_boss_chrome(
                screen,
                big_font,
                bounds,
                enemy.name.upper(),
                enemy.hp,
                enemy.max_hp,
                label_color=boss_colors[0],
                bar_color=boss_colors[1],
            )
        elif enemy.kind == "boss6":
            bounds = draw_boss_ghost(screen, screen_x, center_y, size)
>>>>>>> Stashed changes
            _draw_boss_chrome(
                screen,
                big_font,
                bounds,
                "BOSS 6",
                enemy.hp,
                enemy.max_hp,
                label_color=(220, 165, 255),
                bar_color=(155, 70, 220),
            )
        elif enemy.kind == "boss3":
            # Boss 3: Bloxd.io deer (beige + spots + antlers).
            bounds = draw_boss_deer(screen, screen_x, center_y, size, enemy.walk_phase)
            _draw_boss_chrome(
                screen,
                big_font,
                bounds,
                "DEER",
                enemy.hp,
                enemy.max_hp,
                label_color=(240, 220, 160),
                bar_color=(190, 140, 70),
            )
        elif enemy.kind == "boss7":
            bounds = draw_boss7(screen, screen_x, center_y, size, enemy.walk_phase, enemy.tier)
            _draw_boss_chrome(
                screen,
                big_font,
                bounds,
                f"BOSS {enemy.tier}",
                enemy.hp,
                enemy.max_hp,
                label_color=(255, 160, 90),
                bar_color=(220, 70, 30),
            )
        elif enemy.kind == "warden":
            # Boss 2: Bloxd-style ghost / spirit sheet.
            bounds = draw_boss_ghost(screen, screen_x, center_y, size, enemy.walk_phase)
            _draw_boss_chrome(
                screen,
                big_font,
                bounds,
                "GHOST",
                enemy.hp,
                enemy.max_hp,
                label_color=(190, 220, 255),
                bar_color=(130, 180, 255),
            )
        elif enemy.boss:
            # Boss 1: Bloxd.io big bear (light brown, red eyes).
            bounds = draw_boss_bear(screen, screen_x, center_y, size, enemy.walk_phase)
            _draw_boss_chrome(
                screen,
                big_font,
                bounds,
                "BEAR",
                enemy.hp,
                enemy.max_hp,
                label_color=(255, 200, 120),
                bar_color=(180, 70, 35),
            )
        else:
            if enemy.kind == "boss6_healer":
                body_color, highlight, eye_color = (100, 45, 145), (220, 130, 255), (255, 235, 120)
            elif enemy.kind == "boss6_guardian":
                body_color, highlight, eye_color = (45, 95, 145), (100, 190, 235), (255, 90, 90)
            else:
                body_color, highlight, eye_color = (65, 110, 67), (105, 145, 83), (255, 71, 51)
            if enemy.kind not in ("boss6_healer", "boss6_guardian"):
                # Bloxd.io-inspired blocky zombie: square green head, torso, and arms.
                head = pg.Rect(sprite_rect.centerx - size // 4, sprite_rect.y, size // 2, size // 3)
                pg.draw.rect(screen, (94, 145, 72), head)
                pg.draw.rect(screen, (70, 115, 58), (head.x, head.bottom - size // 10, head.width, size // 10))
                pg.draw.rect(screen, (76, 96, 72), (sprite_rect.centerx - size // 5, head.bottom, size * 2 // 5, size // 2))
                pg.draw.rect(screen, (62, 118, 67), (sprite_rect.left - size // 12, head.bottom + size // 10, size // 5, size // 2))
                pg.draw.rect(screen, (62, 118, 67), (sprite_rect.right - size // 7, head.bottom + size // 10, size // 5, size // 2))
                eye_y = head.centery
                pg.draw.rect(screen, eye_color, (head.x + size // 10, eye_y, size // 8, max(3, size // 15)))
                pg.draw.rect(screen, eye_color, (head.right - size // 5, eye_y, size // 8, max(3, size // 15)))
            else:
                pg.draw.ellipse(screen, (30, 43, 34), sprite_rect.inflate(size // 4, size // 12))
                pg.draw.rect(screen, body_color, sprite_rect, border_radius=max(2, size // 7))
                pg.draw.rect(screen, highlight, (sprite_rect.x + size // 9, sprite_rect.y + size // 10, size * 4 // 9, size // 4), border_radius=5)
                eye_y = sprite_rect.y + size // 3
                for eye_x in (sprite_rect.x + size // 5, sprite_rect.right - size // 5):
                    pg.draw.circle(screen, eye_color, (eye_x, eye_y), max(2, size // 20))

    draw_held_item(screen, game)
    draw_hud(screen, game, font)
    if game.message_timer > 0:
        message = font.render(game.message, True, (255, 230, 178))
        box = message.get_rect(center=(SCREEN_W // 2, 70)).inflate(24, 14)
        pg.draw.rect(screen, (11, 12, 22), box, border_radius=8)
        pg.draw.rect(screen, (98, 79, 104), box, 1, border_radius=8)
        screen.blit(message, message.get_rect(center=box.center))
    if game.won or game.health <= 0:
        overlay = pg.Surface((SCREEN_W, SCREEN_H), pg.SRCALPHA)
        overlay.fill((5, 6, 12, 190))
        screen.blit(overlay, (0, 0))
        title = big_font.render("DUNGEON CLEARED" if game.won else "YOU WERE LOST", True, (173, 246, 205) if game.won else (255, 125, 140))
        subtitle_text = (
            "R replay · Esc menu"
            if game.won
            else f"Respawning in {math.ceil(game.respawn_timer)} seconds — movement disabled"
        )
        subtitle = font.render(subtitle_text, True, (235, 231, 220))
        screen.blit(title, title.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 - 20)))
        screen.blit(subtitle, subtitle.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 + 28)))


# Original Minecraft-inspired 16×16 sword (diagonal tip → handle). Not Mojang art.
# . empty  O outline  L light blade  M mid blade  D dark blade  H handle  G guard
_MC_SWORD = (
    "................",
    "............LL..",
    "...........LLMM.",
    "..........LLMMD.",
    ".........LLMMD..",
    "........LLMMD...",
    ".......LLMMD....",
    "......LLMMD.....",
    ".....GMMMD......",
    "....GGMD........",
    "...HHGD.........",
    "..HHH...........",
    ".HHHH...........",
    ".HHH............",
    "..H.............",
    "................",
)

_MC_SWORD_PALETTES: dict[str, dict[str, tuple[int, int, int]]] = {
    "Crypt Blade": {
        "O": (40, 40, 48),
        "L": (230, 235, 240),
        "M": (180, 190, 200),
        "D": (120, 130, 145),
        "H": (110, 70, 40),
        "G": (90, 90, 100),
    },
    "Iron Sword": {
        "O": (50, 55, 65),
        "L": (230, 235, 245),
        "M": (175, 185, 200),
        "D": (110, 120, 135),
        "H": (100, 65, 35),
        "G": (95, 100, 110),
    },
    "Diamond Sword": {
        "O": (20, 70, 90),
        "L": (180, 250, 255),
        "M": (80, 220, 230),
        "D": (30, 160, 180),
        "H": (100, 65, 35),
        "G": (40, 140, 160),
    },
    "67 Shark": {
        "O": (20, 70, 80),
        "L": (180, 245, 235),
        "M": (64, 196, 188),
        "D": (20, 110, 120),
        "H": (90, 60, 40),
        "G": (40, 50, 70),
    },
    "Gold Sword": {
        "O": (120, 80, 20),
        "L": (255, 245, 160),
        "M": (255, 210, 70),
        "D": (200, 150, 30),
        "H": (100, 65, 35),
        "G": (180, 130, 40),
    },
    "Shadow Greatsword": {
        "O": (40, 20, 60),
        "L": (220, 190, 255),
        "M": (150, 100, 210),
        "D": (90, 50, 140),
        "H": (70, 45, 30),
        "G": (80, 50, 110),
    },
    "Grave Axe": {
        "O": (60, 35, 25),
        "L": (255, 200, 140),
        "M": (210, 120, 80),
        "D": (140, 70, 45),
        "H": (90, 55, 30),
        "G": (100, 70, 45),
    },
    "Void Blade": {
        "O": (40, 10, 70),
        "L": (230, 200, 255),
        "M": (160, 90, 255),
        "D": (90, 40, 160),
        "H": (50, 30, 40),
        "G": (120, 60, 200),
    },
}


def draw_shark(
    screen: pg.Surface,
    center: tuple[int, int],
    length: int,
    phase: float = 0.0,
) -> None:
    """Side-view shark. The tail swings around the body with `phase`."""
    cx, cy = center
    length = max(16, length)
    body_h = max(8, length // 3)
    body = pg.Rect(0, 0, int(length * 0.62), body_h)
    body.midleft = (cx - length // 2 + length // 10, cy)
    pg.draw.ellipse(screen, (78, 104, 122), body)
    belly = pg.Rect(body.x + body.w // 6, body.centery - 1, int(body.w * 0.7), body_h // 2)
    pg.draw.ellipse(screen, (226, 232, 236), belly)
    snout = [
        (body.right - 2, body.centery - body_h // 6),
        (body.right + length // 7, body.centery + 1),
        (body.right - 2, body.centery + body_h // 5),
    ]
    pg.draw.polygon(screen, (78, 104, 122), snout)
    dorsal = [
        (body.centerx - body_h // 3, body.top + 2),
        (body.centerx + body_h // 2, body.top + 2),
        (body.centerx - 2, body.top - body_h // 2),
    ]
    pg.draw.polygon(screen, (58, 78, 102), dorsal)
    eye = (body.right - body.w // 5, body.centery - body_h // 6)
    pg.draw.circle(screen, (16, 18, 22), eye, max(2, body_h // 6))
    pg.draw.circle(screen, (245, 245, 245), (eye[0] + 1, eye[1] - 1), max(1, body_h // 12))
    tooth_y = body.centery + body_h // 7
    for tooth_x in range(body.right - body.w // 4, body.right, max(3, body_h // 5)):
        pg.draw.polygon(
            screen,
            (245, 245, 245),
            [(tooth_x, tooth_y), (tooth_x + 2, tooth_y), (tooth_x + 1, tooth_y + max(2, body_h // 8))],
        )
    pivot_x, pivot_y = body.left + 2, body.centery
    swing = math.sin(phase) * 0.7
    cos_s, sin_s = math.cos(swing), math.sin(swing)
    tail_len = length * 0.42

    def tail_point(dx: float, dy: float) -> tuple[int, int]:
        return (
            int(pivot_x + dx * cos_s - dy * sin_s),
            int(pivot_y + dx * sin_s + dy * cos_s),
        )

    pg.draw.polygon(
        screen,
        (48, 62, 84),
        [
            tail_point(2, -body_h * 0.22),
            tail_point(-tail_len, -body_h * 0.9),
            tail_point(-tail_len * 0.45, 0),
            tail_point(-tail_len, body_h * 0.9),
            tail_point(2, body_h * 0.22),
        ],
    )


def _sword_palette(weapon_name: str) -> dict[str, tuple[int, int, int]]:
    return _MC_SWORD_PALETTES.get(weapon_name, _MC_SWORD_PALETTES["Crypt Blade"])


def build_minecraft_sword_surface(weapon_name: str, pixel: int = 8) -> pg.Surface:
    """Build a chunky pixel sword surface (Minecraft-like silhouette)."""
    size = 16 * pixel
    surf = pg.Surface((size, size), pg.SRCALPHA)
    colors = _sword_palette(weapon_name)
    for row, line in enumerate(_MC_SWORD):
        for col, ch in enumerate(line):
            if ch == ".":
                continue
            color = colors.get(ch, colors["M"])
            pg.draw.rect(surf, color, (col * pixel, row * pixel, pixel, pixel))
    return surf


def blit_minecraft_sword(
    screen: pg.Surface,
    weapon_name: str,
    center: tuple[int, int],
    pixel: int,
    angle_deg: float = -35.0,
) -> None:
    """Draw a rotated Minecraft-style pixel sword centered on a point."""
    sword = build_minecraft_sword_surface(weapon_name, pixel)
    rotated = pg.transform.rotate(sword, angle_deg)
    screen.blit(rotated, rotated.get_rect(center=center))


def draw_held_item(screen: pg.Surface, game: DungeonGame) -> None:
    """Draw a first-person view of whatever is in the selected hotbar slot."""
    # Slight idle bob + attack swing so the held item feels alive.
    bob = math.sin(pg.time.get_ticks() * 0.006) * 6
    swing = 0.0
    if game.attack_flash > 0:
        swing = (0.16 - game.attack_flash) / 0.16
    base_x = SCREEN_W - 160
    base_y = SCREEN_H - 130 + int(bob) + int(game.jump_height * 35)

    if game.selected_slot in (0, 2) and (game.selected_slot == 0 or game.weapon_bonus > 0):
        # Minecraft-style pixel sword in the lower-right (swings on attack).
        cx = base_x - int(swing * 110)
        cy = base_y - int(swing * 50)
        angle = -28.0 - swing * 55.0
        blit_minecraft_sword(screen, game.weapon_name, (cx, cy), pixel=10, angle_deg=angle)
<<<<<<< Updated upstream
    elif game.selected_slot == 4 and game.shark_kept:
        cx = base_x - int(swing * 110)
        cy = base_y - int(swing * 50)
        angle = -28.0 - swing * 55.0
        draw_shark(screen, (cx, cy), 150, phase=pg.time.get_ticks() * 0.006)
=======
    elif game.selected_slot == 3:
        recoil = int(swing * 35)
        pg.draw.rect(screen, (145, 150, 160), (base_x + 35 - recoil, base_y + 20, 118, 34), border_radius=8)
        pg.draw.rect(screen, (65, 68, 76), (base_x + 55 - recoil, base_y + 50, 38, 72), border_radius=7)
        pg.draw.circle(screen, (45, 48, 56), (base_x + 145 - recoil, base_y + 37), 16)
    elif game.selected_slot == 4:
        recoil = int(swing * 45)
        pg.draw.rect(screen, (105, 112, 122), (base_x - 15 - recoil, base_y + 22, 180, 38), border_radius=7)
        pg.draw.rect(screen, (70, 74, 82), (base_x + 60 - recoil, base_y + 56, 48, 55), border_radius=6)
        pg.draw.rect(screen, (48, 52, 60), (base_x - 45 - recoil, base_y + 28, 45, 18), border_radius=4)
    elif game.selected_slot == 5:
        swing_x = base_x - int(swing * 120)
        swing_y = base_y - int(swing * 70)
        pg.draw.rect(screen, (104, 73, 48), (swing_x + 84, swing_y + 50, 14, 105), border_radius=3)
        pg.draw.rect(screen, (117, 121, 127), (swing_x + 65, swing_y + 20, 52, 48), border_radius=3)
        pg.draw.rect(screen, (185, 190, 197), (swing_x + 71, swing_y + 26, 40, 36), border_radius=2)
        pg.draw.rect(screen, (95, 99, 105), (swing_x + 71, swing_y + 26, 12, 12))
        pg.draw.rect(screen, (95, 99, 105), (swing_x + 99, swing_y + 50, 12, 12))
>>>>>>> Stashed changes
    elif game.selected_slot == 1:
        # Health potion bottle in the lower-right hand.
        raise_y = int(swing * 50)
        bottle = pg.Rect(base_x + 95, base_y + 40 - raise_y, 52, 90)
        neck = pg.Rect(bottle.centerx - 10, bottle.y - 18, 20, 22)
        pg.draw.ellipse(screen, (40, 28, 36), bottle.inflate(18, 10).move(0, 70))
        pg.draw.rect(screen, (137, 54, 74), bottle, border_radius=12)
        pg.draw.rect(screen, (214, 112, 121), (bottle.x + 10, bottle.y + 28, 32, 40), border_radius=8)
        pg.draw.rect(screen, (90, 70, 58), neck, border_radius=4)
        pg.draw.rect(screen, (192, 169, 136), (neck.x - 2, neck.y - 6, 24, 10), border_radius=3)
        # Liquid shine
        pg.draw.line(
            screen,
            (255, 180, 190),
            (bottle.x + 14, bottle.y + 36),
            (bottle.x + 14, bottle.y + 70),
            3,
        )
        if game.health_potions <= 0:
            # Dim empty bottle
            empty = pg.Surface(bottle.inflate(8, 8).size, pg.SRCALPHA)
            empty.fill((10, 10, 16, 140))
            screen.blit(empty, bottle.inflate(8, 8).topleft)
    else:
        # Empty hand silhouette for unused slots.
        palm = [
            (base_x + 100, base_y + 120),
            (base_x + 160, base_y + 100),
            (base_x + 180, base_y + 150),
            (base_x + 110, base_y + 170),
        ]
        pg.draw.polygon(screen, (70, 52, 48), palm)
        pg.draw.polygon(screen, (40, 28, 26), palm, 2)


def draw_minimap(screen: pg.Surface, game: DungeonGame, font: pg.font.Font) -> pg.Rect:
    """Top-right tracker map: walls, player facing, zombies, and bosses."""
    dungeon = game.dungeon_map
    rows = len(dungeon)
    cols = len(dungeon[0]) if rows else 1
    top = 42 if getattr(game, "net_role", "solo") != "solo" else 14
    frame = pg.Rect(
        SCREEN_W - MINIMAP_SIZE - MINIMAP_MARGIN,
        top,
        MINIMAP_SIZE,
        MINIMAP_SIZE,
    )
    pg.draw.rect(screen, (8, 10, 18), frame, border_radius=8)
    pg.draw.rect(screen, (110, 120, 140), frame, 2, border_radius=8)

    pad = 8
    inner = frame.inflate(-pad * 2, -pad * 2)
    cell = min(inner.width / cols, inner.height / rows)
    map_w = cell * cols
    map_h = cell * rows
    origin_x = inner.x + (inner.width - map_w) / 2
    origin_y = inner.y + (inner.height - map_h) / 2

    def to_screen(wx: float, wy: float) -> tuple[int, int]:
        return (int(origin_x + wx * cell), int(origin_y + wy * cell))

    for row_i, row in enumerate(dungeon):
        for col_i, tile in enumerate(row):
            rect = pg.Rect(
                int(origin_x + col_i * cell),
                int(origin_y + row_i * cell),
                max(1, int(cell) + 1),
                max(1, int(cell) + 1),
            )
            if tile == "#":
                tile_color = (48, 52, 68)
            elif tile == "^":
                tile_color = (170, 176, 190)
            elif tile == "~":
                tile_color = (220, 80, 24)
            else:
                tile_color = (22, 26, 36)
            pg.draw.rect(screen, tile_color, rect)

    for enemy in game.living_enemies:
        if enemy.kind == "boss15" and enemy.invisible:
            continue
        px, py = to_screen(enemy.x, enemy.y)
        if enemy.boss or enemy.kind in ("boss6_healer", "boss6_guardian"):
            if enemy.kind == "boss3":
                color = (230, 190, 100)
            elif enemy.kind in ("warden", "boss6_healer"):
                color = (150, 200, 255)
            elif enemy.kind in ("boss6", "boss6_guardian"):
                color = (220, 80, 255)
            elif enemy.kind == "boss7":
                color = (255, 70, 30)
            else:
                color = (255, 120, 70)
            radius = max(3, int(cell * 0.55))
            pg.draw.circle(screen, color, (px, py), radius)
            pg.draw.circle(screen, (255, 255, 255), (px, py), radius, 1)
        else:
            pg.draw.circle(screen, (90, 210, 90), (px, py), max(2, int(cell * 0.35)))

    for peer in getattr(game, "remote_players", []):
        if peer.hp <= 0:
            continue
        px, py = to_screen(peer.x, peer.y)
        pg.draw.circle(screen, (255, 200, 80), (px, py), max(2, int(cell * 0.35)))

    # Cyan wedge = you, tip points where you are looking.
    you_x, you_y = to_screen(game.x, game.y)
    tip_len = max(6, int(cell * 1.1))
    tip = (
        you_x + int(math.cos(game.angle) * tip_len),
        you_y + int(math.sin(game.angle) * tip_len),
    )
    left = (
        you_x + int(math.cos(game.angle + 2.4) * tip_len * 0.55),
        you_y + int(math.sin(game.angle + 2.4) * tip_len * 0.55),
    )
    right = (
        you_x + int(math.cos(game.angle - 2.4) * tip_len * 0.55),
        you_y + int(math.sin(game.angle - 2.4) * tip_len * 0.55),
    )
    pg.draw.polygon(screen, (90, 230, 255), [tip, left, right])
    pg.draw.circle(screen, (255, 255, 255), (you_x, you_y), 2)

    screen.blit(font.render("MAP", True, (210, 220, 235)), (frame.x + 8, frame.y + 4))
    legend_y = frame.bottom + 6
    x = frame.x
    for color, label in (
        ((90, 230, 255), "you"),
        ((90, 210, 90), "zombie"),
        ((255, 120, 70), "boss"),
    ):
        pg.draw.circle(screen, color, (x + 4, legend_y + 7), 4)
        text = font.render(label, True, (170, 180, 195))
        screen.blit(text, (x + 12, legend_y))
        x += text.get_width() + 22
    return frame


def draw_hud(screen: pg.Surface, game: DungeonGame, font: pg.font.Font) -> None:
    panel_top = 42 if game.net_role != "solo" else 14
    panel = pg.Rect(16, panel_top, 270, 126)
    pg.draw.rect(screen, (10, 12, 21), panel, border_radius=8)
    pg.draw.rect(screen, (78, 78, 94), panel, 1, border_radius=8)
    screen.blit(font.render(f"HEALTH  {game.health}", True, (255, 146, 151)), (28, panel_top + 8))
    screen.blit(font.render(f"ZOMBIES  {sum(not e.boss for e in game.living_enemies)}", True, (180, 218, 163)), (28, panel_top + 32))
    screen.blit(font.render(f"WEAPON  {game.weapon_name}  (+{game.weapon_bonus})", True, (232, 187, 133)), (28, panel_top + 56))
    screen.blit(font.render(f"ARMOR  {game.armor_name}  (-{game.armor_value})", True, (178, 221, 175)), (28, panel_top + 78))
    if game.poison_timer > 0:
        screen.blit(font.render(f"POISON  {game.poison_timer:.1f}s", True, (120, 255, 120)), (28, panel_top + 102))
    minimap = draw_minimap(screen, game, font)
    if game.campaign_mode:
        stage_text = f"CAMPAIGN {game.stage_index + 1}/{len(CAMPAIGN_KEYS)}  {game.stage_name}"
    else:
        stage_text = f"ROOM  {game.stage_name}"
    stage_label = font.render(stage_text, True, (224, 204, 162))
    screen.blit(stage_label, (minimap.x - stage_label.get_width() - 12, minimap.y + 6))
    boss = next((enemy for enemy in game.living_enemies if enemy.boss), None)
    if boss is not None:
        boss_bar = pg.Rect(SCREEN_W // 2 - 170, 18, 340, 24)
        pg.draw.rect(screen, (13, 12, 20), boss_bar, border_radius=8)
        ratio = boss.hp / boss.max_hp
        fill = pg.Rect(boss_bar.x + 3, boss_bar.y + 3, int((boss_bar.width - 6) * ratio), boss_bar.height - 6)
        pg.draw.rect(screen, (168, 30, 65), fill, border_radius=6)
        if boss.kind == "boss6":
            protectors = sum(
                enemy.alive
                and enemy.kind in ("boss6_healer", "boss6_guardian")
                for enemy in game.enemies
            )
            status = f"PROTECTORS {protectors}" if protectors else "VULNERABLE"
            label_text = f"BOSS 6  {boss.hp}/{boss.max_hp}  {status}"
        else:
            status = "INVISIBLE" if boss.kind == "boss15" and boss.invisible else "VISIBLE"
            label_text = (
                f"BOSS {boss.name}  {boss.hp}/{boss.max_hp}  {status}"
                if boss.kind == "boss15"
                else f"BOSS {boss.name}  {boss.hp}/{boss.max_hp}"
            )
        label = font.render(label_text, True, (255, 239, 223))
        screen.blit(label, label.get_rect(center=boss_bar.center))
    cross = SCREEN_W // 2, SCREEN_H // 2
    pg.draw.line(screen, (235, 236, 220), (cross[0] - 8, cross[1]), (cross[0] + 8, cross[1]), 2)
    pg.draw.line(screen, (235, 236, 220), (cross[0], cross[1] - 8), (cross[0], cross[1] + 8), 2)
    draw_hotbar(screen, game, font)
    hint = font.render("WASD move  |  Mouse look  |  Space jump  |  1-7 select  |  Click use  |  R restart", True, (205, 206, 214))
    screen.blit(hint, hint.get_rect(center=(SCREEN_W // 2, SCREEN_H - 12)))


def draw_hotbar(screen: pg.Surface, game: DungeonGame, font: pg.font.Font) -> None:
    slot_width = 72
    slot_height = 66
    gap = 8
    total_width = HOTBAR_SIZE * slot_width + (HOTBAR_SIZE - 1) * gap
    start_x = (SCREEN_W - total_width) // 2
    top = SCREEN_H - slot_height - 34
    labels = (
        "Blade",
        "Potion",
        game.weapon_name[:9] if game.weapon_bonus else "",
        "Pistol",
        "Rifle",
        "Minecraft Mace",
        game.armor_name[:9] if game.armor_value else "",
<<<<<<< Updated upstream
        "67 Shark" if game.shark_kept else "",
=======
>>>>>>> Stashed changes
    )

    for index in range(HOTBAR_SIZE):
        x = start_x + index * (slot_width + gap)
        slot = pg.Rect(x, top, slot_width, slot_height)
        selected = index == game.selected_slot
        fill = (48, 42, 48) if selected else (17, 19, 29)
        border = (255, 207, 123) if selected else (91, 94, 111)
        pg.draw.rect(screen, fill, slot, border_radius=8)
        pg.draw.rect(screen, border, slot, 3 if selected else 1, border_radius=8)
        screen.blit(font.render(str(index + 1), True, (255, 221, 161) if selected else (184, 187, 200)), (x + 6, top + 4))

        if index == 0:
            blit_minecraft_sword(
                screen, game.weapon_name, (slot.centerx, top + 30), pixel=2, angle_deg=-35.0
            )
            count = "INF"
        elif index == 1:
            bottle = pg.Rect(x + 25, top + 19, 22, 27)
            pg.draw.rect(screen, (137, 54, 74), bottle, border_radius=5)
            pg.draw.rect(screen, (214, 112, 121), (x + 29, top + 30, 14, 12), border_radius=3)
            pg.draw.rect(screen, (192, 169, 136), (x + 31, top + 14, 10, 7), border_radius=2)
            count = str(game.health_potions)
        elif index == 2 and game.weapon_bonus:
            blit_minecraft_sword(
                screen, game.weapon_name, (slot.centerx, top + 30), pixel=2, angle_deg=-35.0
            )
            count = f"+{game.weapon_bonus}"
        elif index == 3:
            pg.draw.rect(screen, (145, 150, 160), (x + 18, top + 27, 38, 10), border_radius=3)
            pg.draw.rect(screen, (92, 96, 106), (x + 25, top + 35, 12, 12), border_radius=2)
            pg.draw.circle(screen, (55, 58, 68), (x + 49, top + 32), 5)
            count = "INF"
        elif index == 4:
            pg.draw.rect(screen, (105, 112, 122), (x + 12, top + 28, 48, 9), border_radius=3)
            pg.draw.rect(screen, (70, 74, 82), (x + 25, top + 36, 12, 9), border_radius=2)
            pg.draw.rect(screen, (50, 54, 62), (x + 10, top + 31, 12, 5), border_radius=2)
            count = "INF"
        elif index == 5:
            pg.draw.rect(screen, (104, 73, 48), (x + 34, top + 32, 6, 20), border_radius=2)
            pg.draw.rect(screen, (117, 121, 127), (x + 25, top + 14, 24, 21), border_radius=2)
            pg.draw.rect(screen, (185, 190, 197), (x + 28, top + 17, 18, 15))
            pg.draw.rect(screen, (95, 99, 105), (x + 28, top + 17, 6, 6))
            count = "INF"
        elif index == 6 and game.armor_value:
            pg.draw.polygon(
                screen,
                (177, 219, 167),
                [(x + 36, top + 16), (x + 49, top + 22), (x + 46, top + 38), (x + 36, top + 47), (x + 26, top + 38), (x + 23, top + 22)],
            )
            count = f"-{game.armor_value}"
        elif index == 4 and game.shark_kept:
            draw_shark(screen, (slot.centerx, top + 28), 46, phase=pg.time.get_ticks() * 0.006)
            count = "KEEP"
        else:
            count = ""

        label = font.render(labels[index], True, (230, 229, 221))
        screen.blit(label, label.get_rect(center=(slot.centerx, top + 54)))
        if count:
            count_text = font.render(count, True, (255, 227, 176))
            screen.blit(count_text, count_text.get_rect(topright=(slot.right - 5, top + 5)))


def menu_entries() -> list[tuple[str, str]]:
    """Solo maps, then create/join for same-WiFi co-op."""
    entries = [("campaign", "Full Campaign  (Crypt → Depths → Boss 3)")]
    for room in ROOM_MAPS:
        entries.append((room.key, f"{room.name}  —  {room.blurb}"))
    entries.append(("lan-create", "Create LAN room"))
    entries.append(("lan-join", "Join LAN room"))
    return entries


MENU_VISIBLE_COUNT = 7


def draw_menu(
    screen: pg.Surface,
    font: pg.font.Font,
    big_font: pg.font.Font,
    selected: int,
) -> None:
    """Map-select / campaign menu."""
    screen.fill((8, 10, 18))
    title = big_font.render("DUNGEON 67", True, (255, 220, 140))
    screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 48)))
    sub = font.render("Solo maps, or create / join a room on the same WiFi.", True, (180, 190, 210))
    screen.blit(sub, sub.get_rect(center=(SCREEN_W // 2, 88)))

    entries = menu_entries()
<<<<<<< Updated upstream
    row_h = 36
    gap = max(40, min(52, (SCREEN_H - 150) // max(1, len(entries))))
    for index, (_key, label) in enumerate(entries):
        y = 108 + index * gap
        row = pg.Rect(120, y, SCREEN_W - 240, row_h)
=======
    first_visible = _first_visible_menu_index(len(entries), selected)
    visible_entries = entries[first_visible : first_visible + MENU_VISIBLE_COUNT]
    for offset, (_key, label) in enumerate(visible_entries):
        index = first_visible + offset
        y = 112 + offset * 48
        row = pg.Rect(120, y, SCREEN_W - 240, 44)
>>>>>>> Stashed changes
        active = index == selected
        pg.draw.rect(screen, (50, 70, 50) if active else (22, 26, 38), row, border_radius=8)
        pg.draw.rect(screen, (180, 255, 160) if active else (70, 80, 100), row, 2, border_radius=8)
        color = (240, 255, 230) if active else (200, 205, 215)
        text = font.render(f"{index + 1}.  {label}", True, color)
        screen.blit(text, (row.x + 18, row.y + 12))

    hint = font.render("↑↓ / PgUp PgDn / wheel select   ·   Enter play   ·   Esc quit", True, (160, 170, 190))
    screen.blit(hint, hint.get_rect(center=(SCREEN_W // 2, SCREEN_H - 28)))


def _first_visible_menu_index(total: int, selected: int) -> int:
    if total <= MENU_VISIBLE_COUNT:
        return 0
    return max(0, min(selected - MENU_VISIBLE_COUNT // 2, total - MENU_VISIBLE_COUNT))


def draw_lan_bar(screen: pg.Surface, font: pg.font.Font, *, code: str, role: str, count: int) -> None:
    """Top bar with the room code, role, and player count."""
    bar = pg.Rect(0, 0, SCREEN_W, 32)
    pg.draw.rect(screen, (16, 28, 24), bar)
    pg.draw.line(screen, (120, 200, 140), (0, 31), (SCREEN_W, 31), 2)
    label = font.render(f"ROOM {code}    {role}    Players {count}", True, (220, 255, 220))
    screen.blit(label, (16, 8))


def _draw_choice_rows(
    screen: pg.Surface,
    font: pg.font.Font,
    entries: list[tuple[str, str]],
    selected: int,
    top: int,
) -> None:
    """Draw a vertical list of selectable rows."""
    first_visible = _first_visible_menu_index(len(entries), selected)
    visible_entries = entries[first_visible : first_visible + MENU_VISIBLE_COUNT]
    for offset, (_key, label) in enumerate(visible_entries):
        index = first_visible + offset
        y = top + offset * 48
        row = pg.Rect(120, y, SCREEN_W - 240, 40)
        active = index == selected
        pg.draw.rect(screen, (50, 70, 50) if active else (22, 26, 38), row, border_radius=8)
        pg.draw.rect(screen, (180, 255, 160) if active else (70, 80, 100), row, 2, border_radius=8)
        color = (240, 255, 230) if active else (200, 205, 215)
        text = font.render(f"{index + 1}.  {label}", True, color)
        screen.blit(text, (row.x + 18, row.y + 10))


def lobby_entries() -> list[tuple[str, str]]:
    """Maps the host can start once the room exists."""
    return menu_entries()[:-2]


def main() -> int:
    """Run the menu, solo crawler, or a same-WiFi co-op room."""
    pg.init()
    pg.display.set_caption("Dungeon 67: The Crypt Below")
    screen = pg.display.set_mode((SCREEN_W, SCREEN_H))
    clock = pg.time.Clock()
    font = pg.font.SysFont("consolas", 17)
    big_font = pg.font.SysFont("consolas", 44, bold=True)
    game = DungeonGame()
    scene = "menu"  # menu | lobby | join | wait | play
    menu_index = 0
    lobby_index = 0
    join_code = ""
    lan_status = ""
    hello_timer = 0.0
    session: LanSession | None = None
    running = True

    def close_session() -> None:
        """Leave the LAN room and return this window to solo."""
        nonlocal session
        if session is not None:
            session.close()
            session = None
        game.net_role = "solo"
        game.remote_players = []
        game.pending_attack = False

    def enter_play() -> None:
        nonlocal scene
        scene = "play"
        pg.mouse.set_visible(False)
        pg.event.set_grab(True)

    def leave_play() -> None:
        nonlocal scene
        close_session()
        scene = "menu"
        pg.event.set_grab(False)
        pg.mouse.set_visible(True)

    def start_solo(index: int) -> None:
        close_session()
        if index == 0:
            game.start_campaign()
        else:
            game.start_room(ROOM_MAPS[index - 1].key)
        enter_play()

    def create_lan() -> None:
        nonlocal session, scene, lan_status, lobby_index
        close_session()
        try:
            session = LanSession(create_room_code(), host=True)
        except (OSError, ValueError) as exc:
            lan_status = str(exc)
            return
        game.net_role = "host"
        game.net_id = session.player_id
        lobby_index = 0
        lan_status = ""
        scene = "lobby"

    def confirm_join() -> None:
        nonlocal session, scene, lan_status, hello_timer
        try:
            session = LanSession(validate_room_code(join_code), host=False)
        except (OSError, ValueError) as exc:
            lan_status = str(exc)
            return
        game.net_role = "client"
        game.net_id = session.player_id
        session.send_hello()
        hello_timer = 0.0
        lan_status = "Waiting for host…"
        scene = "wait"

    def start_hosted(index: int) -> None:
        if session is None:
            return
        if index == 0:
            game.start_campaign()
        else:
            game.start_room(lobby_entries()[index][0])
        game.net_role = "host"
        game.net_id = session.player_id
        enter_play()

    def activate_menu(index: int) -> None:
        nonlocal join_code, lan_status, scene
        key = menu_entries()[index][0]
        if key == "lan-create":
            create_lan()
        elif key == "lan-join":
            close_session()
            join_code = ""
            lan_status = "Type the 6-digit code, then Enter."
            scene = "join"
        else:
            start_solo(index)

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        menu_count = len(menu_entries())
        lobby_count = len(lobby_entries())
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            elif event.type == pg.KEYDOWN:
                if scene == "menu":
                    if event.key == pg.K_ESCAPE:
                        running = False
                    elif event.key in (pg.K_UP, pg.K_w):
                        menu_index = (menu_index - 1) % menu_count
                    elif event.key in (pg.K_DOWN, pg.K_s):
                        menu_index = (menu_index + 1) % menu_count
                    elif event.key == pg.K_PAGEUP:
                        menu_index = max(0, menu_index - MENU_VISIBLE_COUNT)
                    elif event.key == pg.K_PAGEDOWN:
                        menu_index = min(menu_count - 1, menu_index + MENU_VISIBLE_COUNT)
                    elif event.key in (pg.K_RETURN, pg.K_SPACE):
                        activate_menu(menu_index)
                    elif pg.K_1 <= event.key <= pg.K_9:
                        choice = event.key - pg.K_1
                        if choice < menu_count:
                            menu_index = choice
                            activate_menu(choice)
                elif scene == "lobby":
                    if event.key == pg.K_ESCAPE:
                        close_session()
                        scene = "menu"
                    elif event.key in (pg.K_UP, pg.K_w):
                        lobby_index = (lobby_index - 1) % lobby_count
                    elif event.key in (pg.K_DOWN, pg.K_s):
                        lobby_index = (lobby_index + 1) % lobby_count
                    elif event.key in (pg.K_RETURN, pg.K_SPACE):
                        start_hosted(lobby_index)
                    elif pg.K_1 <= event.key <= pg.K_9:
                        choice = event.key - pg.K_1
                        if choice < lobby_count:
                            lobby_index = choice
                            start_hosted(choice)
                elif scene == "join":
                    if event.key == pg.K_ESCAPE:
                        scene = "menu"
                    elif event.key == pg.K_BACKSPACE:
                        join_code = join_code[:-1]
                    elif event.key in (pg.K_RETURN, pg.K_SPACE) and len(join_code) == 6:
                        confirm_join()
                    elif event.unicode.isdigit() and len(join_code) < 6:
                        join_code += event.unicode
                        if len(join_code) == 6:
                            confirm_join()
                elif scene == "wait":
                    if event.key == pg.K_ESCAPE:
                        close_session()
                        scene = "menu"
                else:
                    if event.key == pg.K_ESCAPE:
                        leave_play()
                    elif event.key == pg.K_r and (game.health > 0 or game.won) and game.net_role != "client":
                        game.reset()
                        if session is not None and session.host:
                            game.net_role = "host"
                            game.net_id = session.player_id
                    elif game.health > 0 and pg.K_1 <= event.key <= pg.K_7:
                        game.select_slot(event.key - pg.K_1)
                    elif game.health > 0 and event.key == pg.K_SPACE:
                        game.jump()
            elif scene == "menu" and event.type == pg.MOUSEWHEEL:
                menu_index = (menu_index - event.y) % menu_count
            elif scene == "menu" and event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 4:
                    menu_index = (menu_index - 1) % menu_count
                elif event.button == 5:
                    menu_index = (menu_index + 1) % menu_count
            elif scene == "play" and event.type == pg.MOUSEMOTION and game.health > 0:
                game.angle += event.rel[0] * MOUSE_SENSITIVITY
                game.pitch = max(-1.1, min(1.1, game.pitch - event.rel[1] * MOUSE_SENSITIVITY))
            elif (
                scene == "play"
                and event.type == pg.MOUSEBUTTONDOWN
                and game.health > 0
                and event.button in (1, 3)
            ):
                game.use_selected_item()

        if scene == "menu":
            draw_menu(screen, font, big_font, menu_index)
            if lan_status:
                note = font.render(lan_status, True, (255, 180, 140))
                screen.blit(note, note.get_rect(center=(SCREEN_W // 2, SCREEN_H - 52)))
        elif scene == "lobby" and session is not None:
            session.poll()
            screen.fill((8, 10, 18))
            title = big_font.render(f"ROOM {session.code}", True, (255, 220, 140))
            screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 48)))
            count = 1 + len(session.peers)
            sub = font.render(
                f"HOST  ·  {count} player{'s' if count != 1 else ''}  ·  pick a map to start",
                True,
                (180, 220, 190),
            )
            screen.blit(sub, sub.get_rect(center=(SCREEN_W // 2, 96)))
            _draw_choice_rows(screen, font, lobby_entries(), lobby_index, 130)
            hint = font.render("Enter start   ·   Esc leave room", True, (160, 170, 190))
            screen.blit(hint, hint.get_rect(center=(SCREEN_W // 2, SCREEN_H - 28)))
        elif scene == "join":
            screen.fill((8, 10, 18))
            title = big_font.render("JOIN LAN ROOM", True, (255, 220, 140))
            screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 160)))
            code_label = big_font.render(join_code.ljust(6, "_"), True, (220, 255, 220))
            screen.blit(code_label, code_label.get_rect(center=(SCREEN_W // 2, 260)))
            note = font.render(lan_status or "Type the 6-digit code.", True, (180, 190, 210))
            screen.blit(note, note.get_rect(center=(SCREEN_W // 2, 330)))
            hint = font.render("Esc back", True, (160, 170, 190))
            screen.blit(hint, hint.get_rect(center=(SCREEN_W // 2, SCREEN_H - 28)))
        elif scene == "wait" and session is not None:
            session.poll()
            hello_timer += dt
            if hello_timer >= 0.4:
                session.send_hello()
                hello_timer = 0.0
            if session.rejected:
                lan_status = "That room is full (4 players)."
            elif session.snapshot is not None:
                game.apply_snapshot(session.snapshot)
                enter_play()
            else:
                found = session.lobby_count > 1
                lan_status = (
                    f"Host found ({session.lobby_count}). Waiting for the map…"
                    if found
                    else "Waiting for host…"
                )
            if scene == "wait":
                screen.fill((8, 10, 18))
                title = big_font.render(f"ROOM {session.code}", True, (255, 220, 140))
                screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 200)))
                note = font.render(lan_status, True, (180, 220, 190))
                screen.blit(note, note.get_rect(center=(SCREEN_W // 2, 280)))
                hint = font.render("Esc leave room", True, (160, 170, 190))
                screen.blit(hint, hint.get_rect(center=(SCREEN_W // 2, SCREEN_H - 28)))
        elif scene == "play":
            if session is not None and session.host:
                session.poll()
                for peer in session.take_attacks():
                    game.resolve_strike(
                        peer.x,
                        peer.y,
                        peer.angle,
                        peer.weapon_bonus,
                        striker_id=peer.player_id,
                    )
                game.remote_players = [
                    RemotePlayer(
                        player_id=peer.player_id,
                        name=peer.name,
                        x=peer.x,
                        y=peer.y,
                        angle=peer.angle,
                        hp=peer.hp,
                        weapon_bonus=peer.weapon_bonus,
                    )
                    for peer in session.peers.values()
                ]
                game.update(dt, pg.key.get_pressed())
                if session.snapshot_due():
                    session.send_snapshot(game.build_snapshot(), force=True)
            elif session is not None:
                session.poll()
                if session.snapshot is not None:
                    game.apply_snapshot(session.snapshot)
                game.update(dt, pg.key.get_pressed())
                attacking = game.pending_attack
                game.pending_attack = False
                session.send_pose(
                    x=game.x,
                    y=game.y,
                    angle=game.angle,
                    hp=game.health,
                    attack=attacking,
                    slot=game.selected_slot,
                    weapon_bonus=game.weapon_bonus,
                    force=attacking,
                )
            else:
                game.update(dt, pg.key.get_pressed())
            draw_world(screen, game, font, big_font)
            if session is not None:
                draw_lan_bar(
                    screen,
                    font,
                    code=session.code,
                    role="HOST" if session.host else "JOINED",
                    count=1 + len(session.peers) if session.host else max(session.lobby_count, 1 + len(game.remote_players)),
                )
        pg.display.flip()

    close_session()
    pg.event.set_grab(False)
    pg.mouse.set_visible(True)
    pg.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
