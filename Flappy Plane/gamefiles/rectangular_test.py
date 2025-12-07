import pygame
import random
import math
import os


try:
    x_file = open("planecolor.txt", "r")
    opened_plane_color = eval(x_file.readlines()[0])
    x_file.close()
except:
    opened_plane_color = (200, 200, 200)  # Default grey if file missing

pygame.init()
FAILED = "CRITICAL ALTITUDE, YOU DIED"


def read_current_lev(path="current_lev.txt"):
    """Read the three lines in current_lev.txt and return (max_speed, fuel_eff, durab).
    Ensures max_speed is clamped to the 5-10 range and writes the file back if it was out of range.
    The file format is expected as: "<id> <value>" per line; the id/token[0] is preserved.
    """
    # sensible defaults
    defaults = [("0", 5), ("0", 5), ("0", 5)]
    try:
        with open(path, "r") as f:
            lines = [ln.strip() for ln in f.read().splitlines() if ln.strip()]
    except FileNotFoundError:
        lines = []

    parsed = []
    for i in range(3):
        if i < len(lines):
            parts = lines[i].split()
            token = parts[0] if len(parts) > 0 else defaults[i][0]
            try:
                val = int(parts[1]) if len(parts) > 1 else defaults[i][1]
            except Exception:
                try:
                    val = int(float(parts[1]))
                except Exception:
                    val = defaults[i][1]
            parsed.append((token, val))
        else:
            parsed.append(defaults[i])

    # clamp max_speed to 5..10
    token0, max_speed_val = parsed[0]
    clamped_max_speed = max(5, min(int(max_speed_val), 10))
    if clamped_max_speed != int(max_speed_val):
        # write back the corrected file preserving other tokens
        parsed[0] = (token0, clamped_max_speed)
        try:
            with open(path, "w") as f:
                for tk, vv in parsed:
                    f.write(f"{tk} {int(vv)}\n")
        except Exception:
            pass

    return clamped_max_speed, int(parsed[1][1]), int(parsed[2][1])


# read and clamp values
max_speed, fuel_eff, durab = read_current_lev()


# screen dimensions
w,h = 800,600
screen = pygame.display.set_mode((w, h), pygame.RESIZABLE)
# initial player starting positions
x, y = w // 2, h // 2

# important counters for the game to run
ticker = 0
score = ticker//10
build_ticker = 0
fail_ticker = 0

speed = 2

step = 0.005
DayCycle = 0

# Physics variables
vertical_velocity = 0  # Current upward/downward velocity
gravity = 0.15  # Gravity acceleration per frame
time_in_air = 0  # Time accumulator for gravity calculation

pygame.display.set_caption("render test");

# --- FIX 2: Handle missing icon ---
try:
    icon = pygame.image.load("icon.png");
    pygame.display.set_icon(icon)
except:
    pass

framerate = 144
anim_ticker = 1 / framerate
ticker_gravity = 1
ticker_copy = 1 / framerate


def set_pos_particle(position):
    x = position[0]
    y = position[1]

    def particle(XVelocity, YVelocity, GravityMultiplier, rad, colour, SpeedMultiplier):
        sm = SpeedMultiplier * GravityMultiplier
        nonlocal x, y
        v_x = XVelocity * sm;
        v_y = YVelocity * sm
        g = 9.8 * GravityMultiplier
        x -= v_x * anim_ticker;
        y += -v_y * anim_ticker + g * (ticker_gravity ** 2)
        pygame.draw.circle(screen, colour, (x, y), rad, 0)

    return particle


def blast(Xpos, Ypos, timescale, dirx, RadiusMultiplier, VelocityMultiplier, GravityMultiplier):
    t_ = timescale
    rd = RadiusMultiplier / (1 + anim_ticker / 2)
    vm = VelocityMultiplier
    gm = GravityMultiplier * (1 - anim_ticker / 10)
    Initial = (Xpos, Ypos)
    particle = set_pos_particle(Initial)
    particle_2 = set_pos_particle(Initial)
    particle_3 = set_pos_particle(Initial)
    particle_4 = set_pos_particle(Initial)
    particle(10 * dirx, 20 * vm, 1 * gm, 3 * rd, "red", t_)
    particle_2(14 * dirx, 22 * vm, 1 * gm, 4.5 * rd, "orange", t_)
    particle_3(20 * dirx, 23 * vm, 1 * gm, 3.7 * rd, "yellow", t_)
    particle_4(25 * dirx, 24 * vm, 1 * gm, 2.4 * rd, "white", t_)


def random_blast(x_pos, y_pos, crash_tick, gm, rm):
    # Render multiple frames' worth of particles for a visible blast
    for frame in range(max(0, crash_tick - 20), crash_tick + 1):
        if frame < 100:
            x = frame / 20 + 1
            x_ = frame / 200
            offset = 1 + frame / 100
            cod = offset
            blast(x_pos + cod, y_pos + cod, 1 * x, 0.9 * x, rm * 1.2 / x, 1, gm)
            blast(x_pos + cod, y_pos + cod, 1.1 * x, 1 * x, rm * 1.5 / x, 1, gm)
            blast(x_pos + cod, y_pos + cod, 1.2 * x, 1 * x, rm * 1.6 / x, 1, gm)
            blast(x_pos + cod, y_pos + cod, 1 * x, 1.1 * x, rm * 1.2 / x, 1, gm)
            blast(x_pos + cod, y_pos + cod, 1.1 * x, 1.3 * x, rm * 1.5 / x, 1, gm)
            blast(x_pos + cod, y_pos + cod, 1.2 * x, 1.1 * x, rm * 1.6 / x, 1, gm)


# allows for change of sky color in the daylightcycle loop
sky_color = (165, 200, 255)

clock = pygame.time.Clock()
framerate = 144
r = 10
r_cloud = 10

player_control = True

# Collision and crash variables
crashed = False
crash_tick = 0


def sequences(seq, color):
    newcolor = (color[0] - 10 * seq ** 0.5, color[1] - 10 * seq ** 0.5, color[2] - 10 * seq ** 0.5)
    return newcolor


# clouds shape calculated using desmos graphing
def cloud1(location, size, color):
    points = [
        (1 * size + location[0], -1 * size + location[1]),
        (2 * size + location[0], -1 * size + location[1]),
        (2 * size + location[0], -2 * size + location[1]),
        (4 * size + location[0], -2 * size + location[1]),
        (4 * size + location[0], -1.5 * size + location[1]),
        (5 * size + location[0], -1.5 * size + location[1]),
        (5 * size + location[0], -1 * size + location[1]),
        (6 * size + location[0], -1 * size + location[1]),
        (6 * size + location[0], -0 * size + location[1]),
        (1 * size + location[0], -0 * size + location[1])
    ]
    points.reverse()
    pygame.draw.polygon(screen, color, points, 0)


def cloud2(location, size, color):
    points = []
    points.reverse()
    pygame.draw.polygon(screen, color, points, 0)


# cloud pattern calculated through trial and error in the program
def cloudpattern_1(offset, Y, SpeedMultiplier, pattern_sequence, p_delta):
    off = offset
    y = Y + p_delta
    sm = SpeedMultiplier
    mult = pattern_sequence * 7
    cloud1((off + 1.2 * r_cloud * sm, y), 20, sequences(7 + mult, (255, 255, 255)))
    cloud1((off * 1.2 + 2.6 * r_cloud * sm, y), 25, sequences(6 + mult, (255, 255, 255)))
    cloud1((off * 1.6 + 2.1 * r_cloud * sm, y), 30, sequences(5 + mult, (255, 255, 255)))
    cloud1((off * 2.2 + 1.6 * r_cloud * sm, y), 20, sequences(4 + mult, (255, 255, 255)))
    cloud1((off * 1.9 + 1.7 * r_cloud * sm, y), 30, sequences(3 + mult, (255, 255, 255)))
    cloud1((off * 3.3 + 1.4 * r_cloud * sm, y), 40, sequences(2 + mult, (255, 255, 255)))
    cloud1((off + 1.2 * r_cloud * sm, y), 30, sequences(1 + mult, (255, 255, 255)))


def sky1(offset, pdelta_):
    cloudpattern_1(offset * 1.2, 200, 2, 5, pdelta_)
    cloudpattern_1(offset / 1.5, 150, 1.7, 3, pdelta_)
    cloudpattern_1(offset * 0.6, 190, 1, 2, pdelta_)
    cloudpattern_1(offset / 1.1, 100, 1.4, 1, pdelta_)


def building1(Rad, PlayerSpeed, thickness, color, HeightMultiplier, mousey, type):
    rad = PlayerSpeed * Rad
    height = 40 * HeightMultiplier
    if type == 1:
        points = [
            (rad + 0, mousey + 0),
            (rad + 0, mousey - 4 * height),
            (rad + 0.5 * thickness, mousey - 4 * height),
            (rad + 0.5 * thickness, mousey - 5 * height),
            (rad + 1.5 * thickness, mousey - 5 * height),
            (rad + 1.5 * thickness, mousey - 4 * height),
            (rad + 2 * thickness, mousey - 4 * height),
            (rad + 2 * thickness, mousey - 0 * height)
        ]
        pygame.draw.polygon(screen, color, points, 0)
    elif type == 2:
        points = [(rad + 0, mousey + 0), (rad + 0, mousey - 5 * height), (rad + 2 * thickness, mousey - 5 * height),
                  (rad + 2 * thickness, mousey - 0)]
        pygame.draw.polygon(screen, color, points, 0)
    elif type == 3:
        points = [(rad + 0, mousey + 0), (rad + 0, mousey - 5 * height), (rad + 1 * thickness, mousey - 5 * height),
                  (rad + 2 * thickness, mousey - 4 * height), (rad + 2 * thickness, mousey - 0)]
        pygame.draw.polygon(screen, color, points, 0)


def DayLightCycle(light_level):
    # We explicitly force the result to be between 0 and 255
    r = max(0, min(255, sky_color[0] - int(1.65*light_level//1)))
    g = max(0, min(255, sky_color[1] - int(2*light_level//1)))
    b = max(0, min(255, sky_color[2] - int(2.55*light_level//1)))
    return (r, g, b)


def rendered_building(offset, original_stretch, thickness_, building_color, darkness, type):
    stretch_factor = original_stretch + (y / 1000)
    r_shadow = max(0, min(255, int(building_color[0] - 200 * darkness)))
    g_shadow = max(0, min(255, int(building_color[1] - 200 * darkness)))
    b_shadow = max(0, min(255, int(building_color[2] - 200 * darkness)))
    r_buil = max(0, min(255, int(building_color[0] - 100 * darkness)))
    g_buil = max(0, min(255, int(building_color[1] - 100 * darkness)))
    b_buil = max(0, min(255, int(building_color[2] - 100 * darkness)))
    building_color_new = (r_buil, g_buil, b_buil)
    shadow_color = (r_shadow, g_shadow, b_shadow)
    building1(r + offset + thickness_ / 1.5, 1, thickness_, shadow_color, stretch_factor, 1.4 * h - y * 0.1, type)
    building1(r + offset, 1, thickness_, building_color_new, stretch_factor, 1.4 * h - y * 0.1, type)


def check_building_collision(buildings, player_x, player_y, plane_scale):
    """Check if plane collides with any building - uses plane bounding box"""
    # Plane bounding box: approximate plane size at given scale
    plane_width = plane_scale * 8  # Rough plane width
    plane_height = plane_scale * 2.5  # Rough plane height

    for b in buildings:
        building_x = r + b["offset"]
        building_width = b["thickness"]
        building_bottom = 1.4 * h - y * 0.1
        building_height = 40 * 5 * b["stretch"]
        building_top = building_bottom - building_height

        # AABB collision with plane bounding box
        if (building_x < player_x + plane_width and
                building_x + building_width > player_x - plane_width and
                building_top < player_y + plane_height and
                building_bottom > player_y - plane_height):
            return True
    return False


def generate_city_layout(number_of_buildings, start_offset):
    building_list = []
    current_x = start_offset

    for _ in range(number_of_buildings):
        width = random.randint(20, 40)
        height = random.choice([
            random.uniform(1.1, 3),
            random.uniform(1.4, 3),
            random.uniform(2, 3)
        ])
        gap = random.randint(50, 200)
        r_col = random.randint(100, 240)
        g_col = random.randint(100, 240)
        b_col = random.randint(100, 240)

        data = {
            "offset": current_x,
            "stretch": height,
            "thickness": width,
            "color": (r_col, g_col, b_col)
        }
        building_list.append(data)
        current_x += width + gap
    return building_list, current_x


def extend_city_layout(building_list, last_x, number_of_buildings, progress_multiplier=1.0):
    current_x = last_x
    for _ in range(number_of_buildings):
        width = random.randint(20, 40)
        height = random.choice([
            random.uniform(1.1, 1.3 + (0.2 * progress_multiplier)),
            random.uniform(2, 2.3 + (0.3 * progress_multiplier)),
            random.uniform(2.5, 2.7 + (0.5 * progress_multiplier))
        ])
        gap = random.randint(50, 200)

        r_col = random.randint(100, 240)
        g_col = random.randint(100, 240)
        b_col = random.randint(100, 240)

        data = {
            "offset": current_x,
            "stretch": height,
            "thickness": width,
            "color": (r_col, g_col, b_col)
        }
        building_list.append(data)
        current_x += width + gap

    return building_list, current_x


def get_rotated_point(x_raw, y_raw, angle_degrees, scale, posx, posy):
    rad = math.radians(angle_degrees)
    scaled_x = x_raw * scale
    scaled_y = -y_raw * scale
    R_x = scaled_x * math.cos(rad) - scaled_y * math.sin(rad)
    R_y = scaled_x * math.sin(rad) + scaled_y * math.cos(rad)
    rotated_x = -R_x
    rotated_y = R_y
    final_x = rotated_x + posx
    final_y = rotated_y + posy
    return (final_x, final_y)


def plane(posx, posy, body_color, scale, angle):
    body_points_raw = [(-2, 1), (-3, 0.5), (-3, 0), (4, 0), (5, 1)]
    wing_points_raw = [(-1.5, 0.6), (-1.3, 0.8), (2, 0.7), (1.5, 0.6)]
    up_tail_raw = [(3, 1), (3.6, 1.8), (4, 1.8), (3.8, 1)]
    side_tail_raw = [(4, 0.6), (3.8, 0.5), (4.5, 0.5), (4.9, 0.6)]
    c_win_raw = [(-2.3, 0.8), (-2.5, 0.7), (-2, 0.7), (-2, 0.8)]

    body_points = []
    for pt in body_points_raw:
        body_points.append(get_rotated_point(pt[0], pt[1], angle, scale, posx, posy))

    wing_points = []
    for pt in wing_points_raw:
        wing_points.append(get_rotated_point(pt[0], pt[1], angle, scale, posx, posy))

    up_tail = []
    for pt in up_tail_raw:
        up_tail.append(get_rotated_point(pt[0], pt[1], angle, scale, posx, posy))

    side_tail = []
    for pt in side_tail_raw:
        side_tail.append(get_rotated_point(pt[0], pt[1], angle, scale, posx, posy))

    c_win = []
    for pt in c_win_raw:
        c_win.append(get_rotated_point(pt[0], pt[1], angle, scale, posx, posy))

    pygame.draw.polygon(screen, body_color, body_points)
    pygame.draw.polygon(screen, "white", wing_points)
    pygame.draw.polygon(screen, "white", side_tail)
    pygame.draw.polygon(screen, "white", up_tail)
    pygame.draw.polygon(screen, "black", c_win)


held_replay = False

def replay_button(position, length, breadth, color_str, mousepos, rb=0, gb=0, bb=0):
    global held_replay  #Without this, 'held' is just a local variable.

    color = pygame.Color(color_str)
    if color[0] > 30: rb = 1
    if color[1] > 30: gb = 1
    if color[2] > 30: bb = 1
    backcolor = (color[0] - 100 * rb, color[1] - 30 * gb, color[2] - 30 * bb)
    text = pygame.font.SysFont("Times New Roman", 30)
    unheld_displaying = text.render("Replay", True, "black")
    held_displaying = text.render("Replay", True, "white")

    if mousepos[0] in range(int(position[0]), int(position[0] + length)) and mousepos[1] in range(int(position[1]), int(
            position[1] + breadth)):
        held_replay = True
    else:
        held_replay = False

    textpos = (position[0] + length // 7.5, position[1] + breadth // 4)

    if not held_replay:
        pygame.draw.rect(screen, backcolor, pygame.Rect(position[0], position[1], length + 3, breadth + 3))
        pygame.draw.rect(screen, color, pygame.Rect(position[0], position[1], length, breadth))
        screen.blit(unheld_displaying, textpos)
    else:
        pygame.draw.rect(screen, color, pygame.Rect(position[0] + 3, position[1] + 3, length, breadth))
        screen.blit(held_displaying, (textpos[0] + 3, textpos[1] + 3))


held_quit = False
def quit_button(position, length, breadth, color_str, mousepos, rb=0, gb=0, bb=0):
    global held_quit  # <--- THIS IS CRITICAL. Without this, 'held' is just a local variable.

    color = pygame.Color(color_str)
    if color[0] > 30: rb = 1
    if color[1] > 30: gb = 1
    if color[2] > 30: bb = 1
    backcolor = (color[0] - 100 * rb, color[1] - 30 * gb, color[2] - 30 * bb)
    text = pygame.font.SysFont("Times New Roman", 30)
    unheld_displaying = text.render("Quit", True, "black")
    held_displaying = text.render("Quit", True, "white")

    if mousepos[0] in range(int(position[0]), int(position[0] + length)) and mousepos[1] in range(int(position[1]), int(
            position[1] + breadth)):
        held_quit = True
    else:
        held_quit = False

    textpos = (position[0] + length // 7.5, position[1] + breadth // 4)

    if not held_quit:
        pygame.draw.rect(screen, backcolor, pygame.Rect(position[0], position[1], length + 3, breadth + 3))
        pygame.draw.rect(screen, color, pygame.Rect(position[0], position[1], length, breadth))
        screen.blit(unheld_displaying, textpos)
    else:
        pygame.draw.rect(screen, color, pygame.Rect(position[0] + 3, position[1] + 3, length, breadth))
        screen.blit(held_displaying, (textpos[0] + 3, textpos[1] + 3))


fl = 255
def fuelbar(fuel_left, max_fuel = 255):
    fuelfont = pygame.sysfont.SysFont("Consolas", 30)
    Displayed = fuelfont.render(f"Fuel : {fl//1}", "white", "black")
    full = (max_fuel - fuel_left, 255 - (max_fuel - fuel_left), 0)
    pygame.draw.rect(screen, "black", pygame.Rect(254, 570, 257 , 592), width=2)
    pygame.draw.rect(screen, full, pygame.Rect(max_fuel, 572, fuel_left, 594 ))
    screen.blit(Displayed, (255, 570))


def speedometer(disp_speed):
    pygame.draw.circle(screen, (70,70,70), (680, 600), 110)
    pygame.draw.circle(screen, "black", (680,600), 110, width = 4)
    pygame.draw.circle(screen, "black", (680, 600), 100, width=4)
    SPFONT = pygame.sysfont.SysFont("Consolas", 30, True, True)
    HUD_speed = SPFONT.render(f"{int(disp_speed*100//1)}", True, "White")
    HUD_speed_shadow = SPFONT.render(f"{int(disp_speed * 100 // 1)}", True, "black")
    pygame.draw.rect(screen, (120, 120, 120), pygame.Rect(630, 540, 100, 30))
    pygame.draw.rect(screen, "black", pygame.Rect(630,540,100,30), width = 2)

    screen.blit(HUD_speed_shadow, (642, 542))
    screen.blit(HUD_speed, (640, 540))


def altimeter(y_coordinate):
    #heads up display
    pygame.draw.rect(screen, "black", pygame.Rect(w-50, 200, 20,150))
    pygame.draw.rect(screen, "red", pygame.Rect(w-30, 200, 20, 10))
    pygame.draw.rect(screen, "orange", pygame.Rect(w-30, 210, 20, 15))
    pygame.draw.rect(screen, "yellow", pygame.Rect(w-30, 225, 20, 25))
    pygame.draw.rect(screen, "green", pygame.Rect(w-30, 250, 20, 100))
    pygame.draw.rect(screen, "grey", pygame.Rect(w-20, 200, 20, 150))
    y_coordinate = max(0, min(y_coordinate, 550))
    #pointer
    pygame.draw.rect(screen, "indigo", pygame.Rect(w-30, 200 + (y_coordinate / 4), 20, 10))

font = pygame.font.SysFont("Times new roman", 20)
b1_my_city, b1_width = generate_city_layout(10, 600)
b2_my_city, b2_width = generate_city_layout(10, 600)
b3_my_city, b3_width = generate_city_layout(10, 600)
max_city_width = max(b1_width, b2_width, b3_width)
running = True
debug_variable = False
total_control = True
current_angle = 0
target_angle = 0
replay_ticker = 0
down = False
up = False
falling = False
hit_bird = False

while running:
    hit_bird = False
    down = False
    up = False
    falling = False
    #fuel checker, variance with speed
    if not down and not up and not falling and not debug_variable:
        fl -= 0.004*speed/(1 + fuel_eff/10)
    if fl < 0:
        fl = 0

    if up:
        fl -= 0.09*(speed/3)

    if fl == 0 and not debug_variable:
        player_control = False
        y -= 0.01*speed
        speed -= 0.0002*speed
        time_in_air += 0.01
        falling = True
    #y constraint
    if y < 0:
        y = 0
    target_angle = 0
    score += 0.1
    DayCycle += step
    if DayCycle >= 100 or DayCycle <= -1:
        step *= -1
    try:
        screen.fill(DayLightCycle(DayCycle))
    except ValueError:
        if DayCycle < 0: screen.fill((0, 0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p and player_control and debug_variable:
                player_control = False
            elif event.key == pygame.K_p and not player_control and debug_variable:
                player_control = True
            else:
                continue

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and held_replay:
                crashed = False
                player_control = True
                total_control = True
                fl = 255
                crash_tick = 0
                replay_ticker = 0
                x, y = w // 2, h // 5
                speed = 2
                vertical_velocity = 0
                time_in_air = 0
                held_replay = False
                framerate = 144
                # (Optional) You might want to reset city generation here too
            if event.button == 1 and held_quit:
                quit()

    key = pygame.key.get_pressed()

    if key[pygame.K_RIGHT] and debug_variable:
        speed += 0.1
    elif key[pygame.K_LEFT] and debug_variable:
        speed -= 0.1
    elif key[pygame.K_KP9] and not debug_variable:
        debug_variable = True
        player_control = True
    elif key[pygame.K_KP3] and debug_variable:
        debug_variable = False

    if key[pygame.K_w] and total_control:
        target_angle = 9*(1 + speed/10)**2
        if speed > 0.5:
            if fl > 0:
                vertical_velocity = -speed * 0.5
                time_in_air = 0
            else:
                vertical_velocity = -speed * 0.5
                time_in_air = 0
                speed -= 0.001*(-vertical_velocity)
        if y > 0:
            if fl > 0:
                speed -= 0.001*speed
            else:
                speed -= 0.002*speed

            up = True

    elif key[pygame.K_s] and total_control:
        target_angle = -9*(1 + speed/10)**2
        y += 0.4 * speed
        speed += 0.002
        down = True
    elif key[pygame.K_a] and total_control:
        speed -= 0.01
    elif key[pygame.K_d] and player_control and total_control:
        speed += 0.005*(0.6 - speed/(max_speed*2))
    else:
        falling = True
        time_in_air += 0.01/(1 + speed/5)
        vertical_velocity = gravity * time_in_air * 0.4 / (0.1 + speed/10)
        target_angle = -(15 * min(1.0, 3/vertical_velocity) * (time_in_air / 10))/(0.01 + speed/10)


    if falling:
        speed += (-target_angle/15)*0.001
############################################
    if r_cloud < -1650:
        r_cloud = 10
############################################

    y += vertical_velocity

    delta = 0
    r += -speed * 1.1
    r_cloud += -speed * 1.1

    sky1(1200, -y / 6)
    ticker += 1

    if (r + max_city_width) < 2000:
        progress_mult = 1.0 + (ticker / 10000)
        b1_my_city, b1_width = extend_city_layout(b1_my_city, b1_width, 20, progress_mult)
        b2_my_city, b2_width = extend_city_layout(b2_my_city, b2_width, 20, progress_mult)
        b3_my_city, b3_width = extend_city_layout(b3_my_city, b3_width, 20, progress_mult)
        max_city_width = max(b1_width, b2_width, b3_width)

    b1_my_city = [b for b in b1_my_city if b["offset"] + r > -500]
    b2_my_city = [b for b in b2_my_city if b["offset"] + r > -500]
    b3_my_city = [b for b in b3_my_city if b["offset"] + r > -500]

    light_amount = 0.5 + (DayCycle / 1000)

    for b in b1_my_city: rendered_building(b["offset"], b["stretch"], b["thickness"], b["color"], light_amount, 1)
    for b in b2_my_city: rendered_building(b["offset"], b["stretch"], b["thickness"], b["color"], light_amount, 2)
    for b in b3_my_city: rendered_building(b["offset"], b["stretch"], b["thickness"], b["color"], light_amount, 3)

    # 7. CRASH LOGIC
    if not crashed and not (check_building_collision(b1_my_city, x - 30, y + 10, 5) or
                            check_building_collision(b2_my_city, x - 30, y + 10, 5) or
                            check_building_collision(b3_my_city, x - 30, y + 10, 5)):
        pass
    elif not crashed and not debug_variable:
        crashed = True
        player_control = False

    if crashed:
        total_control = False
        f = open("planecolor.txt", "r")
        cash = int(f.readlines()[1])//1

        newcash = str(int((cash + score*speed/10)//1))
        f.close()
        f_ = open("planecolor.txt", "w")
        f_.write(str(opened_plane_color) + "\n" + newcash)
        f_.close()

        score = 0

        replay_ticker += 1
        player_control = False

        if replay_ticker > 50:
            replay_button((w / 2.5 // 1, h / 1.8 // 1), 100, 50, "red", pygame.mouse.get_pos())
            quit_button((w/2.5//1, h/1.4 // 1), 100, 50, "red", pygame.mouse.get_pos())

    displaytext = f"score : {score//1}"
    if debug_variable:
        mousepoint = pygame.mouse.get_pos()
        displaytext = f"ticker: {ticker:.0f} | speed: {speed:.1f} | angle: {current_angle:.1f} | Control: {player_control}"

    ticker_text = font.render(displaytext, True, (0, 0, 0))
    screen.blit(ticker_text, (0, 0))

    if crashed:
        framerate = 30
        crash_tick += 1
        anim_ticker = crash_tick / 100.0
        ticker_gravity = crash_tick / 100.0
        random_blast(x, y, crash_tick, 1.1, 2.3)
        random_blast(x + 2, y + 3, crash_tick//2, 1.8, 2.5)
        die_font = pygame.font.SysFont("Times new roman", 60, bold=True)
        die_text = die_font.render("YOU DIED", True, "red")
        die_shadow = die_font.render("YOU DIED", True, "black")
        screen.blit(die_shadow, (w // 2 - 180, h // 2 - 35))
        screen.blit(die_text, (w // 2 - 185, h // 2 - 40))

        if crash_tick >= 100: framerate = 144

    if y > 600 and not crashed and not debug_variable:
        fail_ticker += 1
        if fail_ticker >= 12: crashed = True

    current_angle += (target_angle - current_angle) * 0.1

    plane(x, y, opened_plane_color, 10, current_angle)
    if not debug_variable:
        pygame.draw.circle(screen, opened_plane_color, (x, y), 1, width=0)
    else:
        pygame.draw.circle(screen, "black", (x, y), 30, width=1)



    if not debug_variable and not down and speed < max_speed:
        speed = max(0, min(speed, max_speed))

    if (speed > max_speed and not up and not down) or speed > max_speed:
        speed -= 0.001
    if speed > max_speed:
        speed -= 0.001


    speedometer(speed)
    altimeter(y)
    fuelbar(fl)
    pygame.display.flip()
    clock.tick(framerate)

pygame.quit()

