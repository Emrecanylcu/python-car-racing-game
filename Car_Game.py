import pygame
import random
import sys
import os

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 520, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Traffic Racer Pro")
clock = pygame.time.Clock()

WHITE = (240, 240, 240)
BLACK = (10, 10, 10)
GRAY = (45, 45, 45)
DARK_GRAY = (30, 30, 30)
YELLOW = (255, 220, 0)
GREEN = (35, 130, 45)
BLUE = (35, 120, 255)
RED = (220, 45, 45)
ORANGE = (255, 140, 0)
CYAN = (120, 220, 255)

LEFT_BORDER = 80
RIGHT_BORDER = 440
LANES = [120, 220, 320]

font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 48)

HIGH_SCORE_FILE = "high_score.txt"

def load_high_score():
    if os.path.exists(HIGH_SCORE_FILE):
        with open(HIGH_SCORE_FILE, "r") as f:
            return int(f.read() or 0)
    return 0

def save_high_score(value):
    with open(HIGH_SCORE_FILE, "w") as f:
        f.write(str(value))

high_score = load_high_score()

player = pygame.Rect(235, 590, 50, 92)
player_speed = 8

enemy_speed = 4
min_speed = 2
max_speed = 12

score = 0
fuel = 100
coins = 0
road_line_y = 0
shake_timer = 0

game_state = "menu"
difficulty = "Easy"
night_mode = False
rain_mode = False

enemies = []
trees = []
raindrops = []
fuel_items = []
coin_items = []
explosions = []

def text_center(text, y, color=WHITE, use_big=False):
    f = big_font if use_big else font
    img = f.render(text, True, color)
    screen.blit(img, (WIDTH // 2 - img.get_width() // 2, y))

def set_difficulty(name):
    global difficulty, enemy_speed, min_speed, max_speed
    difficulty = name
    if name == "Easy":
        enemy_speed = 4
        min_speed = 2
        max_speed = 10
    elif name == "Medium":
        enemy_speed = 5
        min_speed = 3
        max_speed = 13
    else:
        enemy_speed = 6
        min_speed = 4
        max_speed = 16

def create_enemy():
    w, h = random.choice([(50, 92), (60, 115), (42, 78)])
    return pygame.Rect(random.choice(LANES), random.randint(-900, -140), w, h)

def create_tree(y=None):
    side = random.choice(["left", "right"])
    x = random.randint(10, LEFT_BORDER - 45) if side == "left" else random.randint(RIGHT_BORDER + 10, WIDTH - 45)
    return {"x": x, "y": random.randint(-800, -40) if y is None else y, "size": random.randint(18, 30)}

def create_rain():
    return {"x": random.randint(0, WIDTH), "y": random.randint(-HEIGHT, 0), "speed": random.randint(8, 14)}

def create_item(kind):
    return {
        "kind": kind,
        "rect": pygame.Rect(random.choice(LANES) + 10, random.randint(-1400, -300), 30, 30)
    }

def reset_game():
    global score, fuel, coins, road_line_y, shake_timer, night_mode, rain_mode
    global enemies, trees, raindrops, fuel_items, coin_items, explosions

    player.x, player.y = 235, 590
    score = 0
    fuel = 100
    coins = 0
    road_line_y = 0
    shake_timer = 0

    night_mode = random.choice([False, True])
    rain_mode = random.choice([False, True])

    enemies = [create_enemy() for _ in range(2)]
    trees = [create_tree(i * 90) for i in range(10)]
    raindrops = [create_rain() for _ in range(70)]
    fuel_items = [create_item("fuel")]
    coin_items = [create_item("coin") for _ in range(3)]
    explosions = []

def draw_car(rect, color, enemy=False):
    pygame.draw.ellipse(screen, (0, 0, 0), (rect.x - 5, rect.y + rect.height - 10, rect.width + 10, 18))
    pygame.draw.rect(screen, color, rect, border_radius=14)

    pygame.draw.polygon(screen, color, [
        (rect.x + 8, rect.y + 4),
        (rect.x + rect.width - 8, rect.y + 4),
        (rect.x + rect.width - 3, rect.y + 26),
        (rect.x + 3, rect.y + 26)
    ])

    pygame.draw.rect(screen, (120, 210, 255), (rect.x + 10, rect.y + 14, rect.width - 20, 18), border_radius=6)
    pygame.draw.rect(screen, (120, 210, 255), (rect.x + 10, rect.y + rect.height - 35, rect.width - 20, 18), border_radius=6)

    darker = (max(color[0] - 80, 0), max(color[1] - 80, 0), max(color[2] - 80, 0))
    pygame.draw.rect(screen, darker, (rect.x + 14, rect.y + 38, rect.width - 28, 18), border_radius=6)

    pygame.draw.rect(screen, BLACK, (rect.x - 6, rect.y + 15, 8, 22), border_radius=4)
    pygame.draw.rect(screen, BLACK, (rect.x + rect.width - 2, rect.y + 15, 8, 22), border_radius=4)
    pygame.draw.rect(screen, BLACK, (rect.x - 6, rect.y + rect.height - 38, 8, 22), border_radius=4)
    pygame.draw.rect(screen, BLACK, (rect.x + rect.width - 2, rect.y + rect.height - 38, 8, 22), border_radius=4)

    if not enemy:
        pygame.draw.circle(screen, YELLOW, (rect.x + 12, rect.y + 5), 5)
        pygame.draw.circle(screen, YELLOW, (rect.x + rect.width - 12, rect.y + 5), 5)
        if night_mode:
            pygame.draw.polygon(screen, (255, 255, 120), [
                (rect.x + 5, rect.y),
                (rect.x - 35, rect.y - 80),
                (rect.x + 25, rect.y)
            ])
            pygame.draw.polygon(screen, (255, 255, 120), [
                (rect.x + rect.width - 5, rect.y),
                (rect.x + rect.width + 35, rect.y - 80),
                (rect.x + rect.width - 25, rect.y)
            ])
    else:
        pygame.draw.circle(screen, RED, (rect.x + 12, rect.y + rect.height - 6), 5)
        pygame.draw.circle(screen, RED, (rect.x + rect.width - 12, rect.y + rect.height - 6), 5)

def draw_tree(tree):
    x, y, s = tree["x"], tree["y"], tree["size"]
    pygame.draw.rect(screen, (95, 55, 25), (x + s // 2 - 4, y + s, 8, 26), border_radius=3)
    pygame.draw.circle(screen, (20, 100, 35), (x + s // 2, y + s // 2), s)
    pygame.draw.circle(screen, (25, 130, 45), (x + 5, y + s), s - 5)
    pygame.draw.circle(screen, (25, 130, 45), (x + s, y + s), s - 5)

def draw_road():
    global road_line_y

    grass = (10, 60, 25) if night_mode else GREEN
    road = DARK_GRAY if night_mode else GRAY

    screen.fill(grass)
    pygame.draw.rect(screen, road, (LEFT_BORDER, 0, RIGHT_BORDER - LEFT_BORDER, HEIGHT))
    pygame.draw.line(screen, WHITE, (LEFT_BORDER, 0), (LEFT_BORDER, HEIGHT), 5)
    pygame.draw.line(screen, WHITE, (RIGHT_BORDER, 0), (RIGHT_BORDER, HEIGHT), 5)

    road_line_y += enemy_speed
    if road_line_y >= 80:
        road_line_y = 0

    for y in range(-80, HEIGHT, 80):
        pygame.draw.rect(screen, YELLOW, (WIDTH // 2 - 5, y + road_line_y, 10, 45), border_radius=3)

def update_trees():
    for tree in trees:
        tree["y"] += enemy_speed
        if tree["y"] > HEIGHT + 50:
            new_tree = create_tree()
            tree.update(new_tree)
        draw_tree(tree)

def update_rain():
    if not rain_mode:
        return
    for drop in raindrops:
        drop["y"] += drop["speed"]
        drop["x"] -= 2
        if drop["y"] > HEIGHT:
            drop.update(create_rain())
        pygame.draw.line(screen, CYAN, (drop["x"], drop["y"]), (drop["x"] - 5, drop["y"] + 12), 2)

def draw_items():
    global fuel, coins, score

    for item in fuel_items + coin_items:
        rect = item["rect"]
        rect.y += enemy_speed

        if rect.y > HEIGHT:
            rect.y = random.randint(-1400, -300)
            rect.x = random.choice(LANES) + 10

        if item["kind"] == "fuel":
            pygame.draw.rect(screen, ORANGE, rect, border_radius=6)
            screen.blit(font.render("F", True, BLACK), (rect.x + 7, rect.y - 1))
        else:
            pygame.draw.circle(screen, YELLOW, rect.center, 15)
            screen.blit(font.render("$", True, BLACK), (rect.x + 7, rect.y - 2))

        if player.colliderect(rect):
            if item["kind"] == "fuel":
                fuel = min(100, fuel + 30)
            else:
                coins += 1
                score += 2

            rect.y = random.randint(-1400, -300)
            rect.x = random.choice(LANES) + 10

def create_explosion(x, y):
    for _ in range(18):
        explosions.append({
            "x": x,
            "y": y,
            "dx": random.randint(-6, 6),
            "dy": random.randint(-6, 6),
            "life": random.randint(15, 30)
        })

def update_explosions():
    for p in explosions[:]:
        p["x"] += p["dx"]
        p["y"] += p["dy"]
        p["life"] -= 1
        pygame.draw.circle(screen, ORANGE, (int(p["x"]), int(p["y"])), max(2, p["life"] // 4))
        if p["life"] <= 0:
            explosions.remove(p)

def enemies_too_close(current):
    for enemy in enemies:
        if enemy is not current and abs(enemy.y - current.y) < 230:
            return True
    return False

def draw_hud():
    screen.blit(font.render(f"Score: {score}", True, WHITE), (15, 15))
    screen.blit(font.render(f"High: {high_score}", True, WHITE), (15, 45))
    screen.blit(font.render(f"Speed: {enemy_speed:.1f}", True, WHITE), (15, 75))
    screen.blit(font.render(f"Coins: {coins}", True, WHITE), (15, 105))

    pygame.draw.rect(screen, BLACK, (360, 20, 120, 18))
    pygame.draw.rect(screen, ORANGE, (360, 20, int(120 * fuel / 100), 18))
    screen.blit(font.render("Fuel", True, WHITE), (385, 40))

def menu_screen():
    screen.fill(BLACK)
    text_center("TRAFFIC RACER", 120, YELLOW, True)
    text_center("1 - Easy", 230)
    text_center("2 - Medium", 270)
    text_center("3 - Hard", 310)
    text_center("ENTER - Start", 390, GREEN)
    text_center("Controls: A/D or Arrows | W/S Speed", 460)
    text_center("ESC - Quit", 510, RED)
    pygame.display.update()

def game_over_screen():
    screen.fill(BLACK)
    text_center("GAME OVER", 170, RED, True)
    text_center(f"Score: {score}", 260)
    text_center(f"High Score: {high_score}", 300)
    text_center("R - Restart", 390, GREEN)
    text_center("M - Menu", 430, YELLOW)
    text_center("Q - Quit", 470, RED)
    pygame.display.update()

reset_game()

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_state == "menu" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                set_difficulty("Easy")
            elif event.key == pygame.K_2:
                set_difficulty("Medium")
            elif event.key == pygame.K_3:
                set_difficulty("Hard")
            elif event.key == pygame.K_RETURN:
                reset_game()
                game_state = "play"
            elif event.key == pygame.K_ESCAPE:
                running = False

        elif game_state == "gameover" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                reset_game()
                game_state = "play"
            elif event.key == pygame.K_m:
                game_state = "menu"
            elif event.key == pygame.K_q:
                running = False

    if game_state == "menu":
        menu_screen()

    elif game_state == "play":
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += player_speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            enemy_speed = min(max_speed, enemy_speed + 0.08)
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            enemy_speed = max(min_speed, enemy_speed - 0.08)

        player.x = max(LEFT_BORDER + 15, min(player.x, RIGHT_BORDER - player.width - 15))

        fuel -= 0.035 + enemy_speed * 0.004
        if fuel <= 0:
            fuel = 0
            create_explosion(player.centerx, player.centery)
            game_state = "gameover"

        draw_road()
        update_trees()
        draw_items()

        for enemy in enemies:
            enemy.y += enemy_speed

            if enemy.y > HEIGHT:
                enemy.y = random.randint(-900, -150)
                enemy.x = random.choice(LANES)
                while enemies_too_close(enemy):
                    enemy.y = random.randint(-900, -150)
                score += 1

            color = random.choice([RED, (170, 70, 220), (240, 150, 50)])
            draw_car(enemy, color, enemy=True)

            if player.colliderect(enemy):
                create_explosion(player.centerx, player.centery)
                shake_timer = 20
                game_state = "gameover"

        draw_car(player, BLUE)
        update_rain()
        update_explosions()
        draw_hud()

        if score > high_score:
            high_score = score
            save_high_score(high_score)

        pygame.display.update()

    elif game_state == "gameover":
        update_explosions()
        game_over_screen()

pygame.quit()
sys.exit()