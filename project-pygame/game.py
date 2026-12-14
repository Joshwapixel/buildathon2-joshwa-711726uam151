"""
My Buildathon 2 project (Pygame)
TODO: change this line to your game's name

Run (terminal inside the project-pygame folder):
    python game.py

This boilerplate already works: a start screen, a player you move with the arrow keys,
and a game-over screen. Fill in the TODOs to turn it into YOUR game.

Game states:  "start"  ->  SPACE  ->  "playing"  ->  (your rule)  ->  "game_over"  ->  SPACE  ->  "playing"
"""
import pygame
import random
import math
import os

pygame.init()

# ---------------- WINDOW SETUP ----------------
WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CATCH THE BALL - ULTIMATE EDITION")

clock = pygame.time.Clock()
FPS = 60

# ---------------- COLOURS ----------------
BG = (13, 18, 38)
WHITE = (255, 255, 255)
BLUE = (65, 170, 255)
CYAN = (50, 240, 230)
GOLD = (255, 210, 60)
RED = (255, 75, 90)
GREEN = (70, 230, 140)
PURPLE = (175, 100, 255)

# ---------------- FONTS ----------------
font = pygame.font.SysFont("arial", 25, bold=True)
small_font = pygame.font.SysFont("arial", 18)
title_font = pygame.font.SysFont("arial", 65, bold=True)
big_font = pygame.font.SysFont("arial", 42, bold=True)

# ---------------- HIGH SCORE ----------------
HIGH_SCORE_FILE = "highscore.txt"

def load_high_score():
    try:
        with open(HIGH_SCORE_FILE, "r") as file:
            return int(file.read().strip())
    except (OSError, ValueError):
        return 0

high_score = load_high_score()

def save_high_score():
    with open(HIGH_SCORE_FILE, "w") as file:
        file.write(str(high_score))

# ---------------- GAME SETTINGS ----------------
PLAYER_SPEED = 8
BALL_RADIUS = 17

# Difficulty choices
DIFFICULTIES = {
    "EASY": 4,
    "NORMAL": 6,
    "HARD": 9
}

difficulty = "NORMAL"

# ---------------- BACKGROUND STARS ----------------
stars = [
    [random.randrange(WIDTH), random.randrange(HEIGHT),
     random.choice([1, 2, 3])]
    for _ in range(90)
]

def draw_background():
    screen.fill(BG)

    for star in stars:
        pygame.draw.circle(
            screen, (75, 100, 145),
            (star[0], star[1]), star[2]
        )

        star[1] += 0.5

        if star[1] > HEIGHT:
            star[0] = random.randrange(WIDTH)
            star[1] = 0

# ---------------- PARTICLES ----------------
particles = []

def create_particles(x, y, color):
    for _ in range(12):
        particles.append([
            x, y,
            random.uniform(-3, 3),
            random.uniform(-4, 2),
            random.randint(3, 6),
            color
        ])

def update_particles():
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 0.12
        p[3] += 0.08

        if p[4] <= 0:
            particles.remove(p)
        else:
            pygame.draw.circle(
                screen, p[5],
                (int(p[0]), int(p[1])),
                max(1, int(p[4]))
            )

# ---------------- GAME VARIABLES ----------------
def reset_game():
    global player, score, lives, level
    global objects, spawn_timer, particles
    global shield_timer, combo, combo_timer

    player = pygame.Rect(
        WIDTH // 2 - 45,
        HEIGHT - 85,
        90, 30
    )

    score = 0
    lives = 3
    level = 1

    objects = []
    particles = []

    spawn_timer = 0
    shield_timer = 0
    combo = 0
    combo_timer = 0

# ---------------- DRAW TEXT ----------------
def draw_text(text, font_type, color, x, y, center=True):
    image = font_type.render(str(text), True, color)
    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(image, rect)

# ---------------- PLAYER ----------------
def draw_player():
    color = CYAN if shield_timer <= 0 else PURPLE

    pygame.draw.rect(
        screen, color, player,
        border_radius=12
    )

    pygame.draw.rect(
        screen, WHITE, player,
        width=2, border_radius=12
    )

    # Player decoration
    pygame.draw.circle(
        screen, WHITE,
        (player.centerx, player.top + 8), 5
    )

    if shield_timer > 0:
        pygame.draw.circle(
            screen, PURPLE,
            player.center, 57, 3
        )

# ---------------- OBJECT CREATION ----------------
def create_object():
    chance = random.random()

    if chance < 0.65:
        obj_type = "ball"
        color = GOLD
        points = 10

    elif chance < 0.85:
        obj_type = "bomb"
        color = RED
        points = 0

    elif chance < 0.95:
        obj_type = "bonus"
        color = GREEN
        points = 30

    else:
        obj_type = "shield"
        color = PURPLE
        points = 0

    radius = BALL_RADIUS

    objects.append({
        "x": random.randint(radius, WIDTH - radius),
        "y": -radius,
        "radius": radius,
        "speed": random.randint(3, 5) + level // 2,
        "type": obj_type,
        "color": color,
        "points": points
    })

# ---------------- DRAW OBJECTS ----------------
def draw_objects():
    for obj in objects:
        x = int(obj["x"])
        y = int(obj["y"])
        r = obj["radius"]

        pygame.draw.circle(
            screen, obj["color"], (x, y), r
        )

        pygame.draw.circle(
            screen, WHITE, (x - 5, y - 6), 4
        )

        if obj["type"] == "bomb":
            pygame.draw.circle(
                screen, WHITE, (x, y), r, 2
            )

            pygame.draw.line(
                screen, WHITE,
                (x - 6, y - 6),
                (x + 6, y + 6), 3
            )

# ---------------- HUD ----------------
def draw_hud():
    pygame.draw.rect(
        screen, (30, 40, 70),
        (15, 15, WIDTH - 30, 55),
        border_radius=12
    )

    draw_text(
        f"SCORE: {score}", font,
        GOLD, 110, 43
    )

    draw_text(
        f"HIGH SCORE: {high_score}",
        small_font, WHITE, 340, 43
    )

    draw_text(
        f"LIVES: {lives}", font,
        RED, 550, 43
    )

    draw_text(
        f"LEVEL: {level}", font,
        CYAN, 755, 43
    )

# ---------------- MENU SCREEN ----------------
def draw_menu():
    draw_background()

    draw_text(
        "CATCH THE BALL",
        title_font, CYAN,
        WIDTH // 2, 170
    )

    draw_text(
        "ULTIMATE EDITION",
        big_font, GOLD,
        WIDTH // 2, 235
    )

    draw_text(
        "Choose Difficulty",
        font, WHITE,
        WIDTH // 2, 315
    )

    draw_text(
        "[1] EASY     [2] NORMAL     [3] HARD",
        small_font, GREEN,
        WIDTH // 2, 360
    )

    draw_text(
        f"Current Difficulty: {difficulty}",
        font, PURPLE,
        WIDTH // 2, 415
    )

    draw_text(
        "Press SPACE to Start",
        font, WHITE,
        WIDTH // 2, 475
    )

    draw_text(
        "Move: Arrow Keys / A and D",
        small_font, WHITE,
        WIDTH // 2, 525
    )

    draw_text(
        "Catch GOLD and GREEN | Avoid RED bombs",
        small_font, GOLD,
        WIDTH // 2, 560
    )

    draw_text(
        f"Best Score: {high_score}",
        small_font, CYAN,
        WIDTH // 2, 605
    )

# ---------------- PAUSE SCREEN ----------------
def draw_pause():
    draw_text(
        "GAME PAUSED",
        title_font, GOLD,
        WIDTH // 2, HEIGHT // 2 - 50
    )

    draw_text(
        "Press P to Resume",
        font, WHITE,
        WIDTH // 2, HEIGHT // 2 + 30
    )

    draw_text(
        "Press ESC to Exit",
        small_font, RED,
        WIDTH // 2, HEIGHT // 2 + 75
    )

# ---------------- GAME OVER SCREEN ----------------
def draw_game_over():
    draw_text(
        "GAME OVER",
        title_font, RED,
        WIDTH // 2, 220
    )

    draw_text(
        f"Your Score: {score}",
        big_font, GOLD,
        WIDTH // 2, 310
    )

    draw_text(
        f"Highest Score: {high_score}",
        font, CYAN,
        WIDTH // 2, 370
    )

    draw_text(
        "Press SPACE to Restart",
        font, WHITE,
        WIDTH // 2, 450
    )

    draw_text(
        "Press ESC to Exit",
        small_font, WHITE,
        WIDTH // 2, 500
    )

# ---------------- INITIALISE ----------------
reset_game()
state = "menu"
running = True

# ================= MAIN GAME LOOP =================

while running:

    clock.tick(FPS)

    # -------- EVENTS --------
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if state == "menu":

                if event.key == pygame.K_1:
                    difficulty = "EASY"

                elif event.key == pygame.K_2:
                    difficulty = "NORMAL"

                elif event.key == pygame.K_3:
                    difficulty = "HARD"

                elif event.key == pygame.K_SPACE:
                    reset_game()
                    state = "playing"

            elif state == "playing":

                if event.key == pygame.K_p:
                    state = "paused"

            elif state == "paused":

                if event.key == pygame.K_p:
                    state = "playing"

            elif state == "game_over":

                if event.key == pygame.K_SPACE:
                    reset_game()
                    state = "playing"

    # -------- BACKGROUND --------
    draw_background()

    # -------- PLAYING --------
    if state == "playing":

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= PLAYER_SPEED

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += PLAYER_SPEED

        player.clamp_ip(screen.get_rect())

        # Difficulty and levels
        level = 1 + score // 100

        # Spawn objects
        spawn_timer += 1

        spawn_limit = max(
            15,
            45 - level * 3
        )

        if spawn_timer >= spawn_limit:
            create_object()
            spawn_timer = 0

        # Shield timer
        if shield_timer > 0:
            shield_timer -= 1

        if combo_timer > 0:
            combo_timer -= 1
        else:
            combo = 0

        # Move objects and detect collisions
        for obj in objects[:]:

            obj["y"] += obj["speed"]

            object_rect = pygame.Rect(
                obj["x"] - obj["radius"],
                obj["y"] - obj["radius"],
                obj["radius"] * 2,
                obj["radius"] * 2
            )

            if player.colliderect(object_rect):

                obj_type = obj["type"]

                if obj_type == "ball":
                    score += 10
                    combo += 1
                    combo_timer = 90
                    create_particles(
                        obj["x"], obj["y"], GOLD
                    )

                elif obj_type == "bonus":
                    score += 30
                    create_particles(
                        obj["x"], obj["y"], GREEN
                    )

                elif obj_type == "shield":
                    shield_timer = FPS * 5
                    create_particles(
                        obj["x"], obj["y"], PURPLE
                    )

                elif obj_type == "bomb":

                    if shield_timer <= 0:
                        lives -= 1
                        create_particles(
                            obj["x"], obj["y"], RED
                        )
                    else:
                        score += 5

                objects.remove(obj)

            elif obj["y"] - obj["radius"] > HEIGHT:

                if obj["type"] in ("ball", "bonus"):
                    lives -= 1

                objects.remove(obj)

        # Combo reward
        if combo >= 5:
            score += 20
            combo = 0

        # Update high score
        if score > high_score:
            high_score = score
            save_high_score()

        if lives <= 0:
            state = "game_over"

        # Draw game
        draw_objects()
        draw_player()
        draw_hud()
        update_particles()

        if shield_timer > 0:
            draw_text(
                "SHIELD ACTIVE",
                small_font, PURPLE,
                WIDTH // 2, HEIGHT - 25
            )

        if combo > 1:
            draw_text(
                f"COMBO x{combo}",
                font, GOLD,
                WIDTH // 2, 100
            )

    # -------- MENU --------
    elif state == "menu":
        draw_menu()

    # -------- PAUSED --------
    elif state == "paused":

        draw_objects()
        draw_player()
        draw_hud()
        update_particles()
        draw_pause()

    # -------- GAME OVER --------
    elif state == "game_over":

        draw_game_over()

    pygame.display.flip()

# ---------------- EXIT ----------------
pygame.quit()