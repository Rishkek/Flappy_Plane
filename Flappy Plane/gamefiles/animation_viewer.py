import pygame
import math
import os
import random

import pygame.sysfont
def clamper(value, maximum):
    val = value
    val = max(0, min(val, maximum))
    return val




cash = open("planecolor.txt", "r").readlines()[1]
cs = int(cash)
cs = clamper(cs, 2**8)
# Initialize planecolor.txt if it doesn't exist
if not os.path.exists("planecolor.txt"):
    with open("planecolor.txt", "w") as f:
        f.write(f"(100, 100, 100) \n {cash}")  # Default grey plane










pygame.init()
screen = pygame.display.set_mode((800,600))
R,G,B = 0,0,0
bck = (R,G,B)  # black background
pygame.display.set_caption("Animation Viewer")
clock = pygame.time.Clock()
running = True


PLN = eval(open("planecolor.txt", "r").readlines()[0])
P_R = PLN[0]
P_G = PLN[1]
P_B = PLN[2]


intro_ticker = 0
randum_w = random.randint(-300,300)
random_h = random.randint(-300,300)
def Intro(w,h, timer):
    red_control = 255 - (timer - 1320)
    shadow_control = 155 - (timer - 1320)
    red_control = max(0, min(red_control, 255))
    shadow_control = max(0, min(shadow_control, 155))
    blue_control = timer - 1900
    blue_control = max(0, min(blue_control, 255))
    shadow_control_b = timer - 2000
    shadow_control_b = max(0, min(shadow_control, 155))

    Intro_font = pygame.font.SysFont("Impact", 40)
    Title_font = pygame.font.SysFont("Impact", 80)
    Plane_font = pygame.font.SysFont("Papyrus", 60, bold=True)
    #first round rendering
    Studio = Intro_font.render("Studio", True, "White")
    eight = Intro_font.render("Eight", True, "Blue")
    games = Intro_font.render("Games", True, "White")
    #second round rendering
    Studiob = Intro_font.render("Studio", True, "Black")
    eightb = Intro_font.render("Eight", True, "Turquoise")
    gamesb = Intro_font.render("Games", True, "Black")
    #only another variable required for red screen rendering
    eightc = Intro_font.render("Eight", True, "yellow")
    #final titlecard rendering
    TITLECARD = Title_font.render("STUDIO 8 GAMES", True, (red_control, 0, 0))
    TITLECARD_SHADE = Title_font.render("STUDIO 8 GAMES", True, (shadow_control, 0, 0))
    PLANECARD_w = Plane_font.render(" ''FLAPPY PLANE'' ", True, (0, 100, blue_control))
    PLANECARD_SHADE_w = Plane_font.render(r" ''FLAPPY PLANE'' ", True, (0, 100, shadow_control_b))
    PLANECARD = Plane_font.render(" ''FLAPPY PLANE'' ", True, (0, 0, blue_control))
    PLANECARD_SHADE = Plane_font.render(r" ''FLAPPY PLANE'' ", True, (0, 0, shadow_control_b))
    x = timer - 2200; x = max(0, min(x, 255))
    w2b = (255 -x ,255 - x,255 - x)


    if timer < 300:
        screen.blit(Studio, (timer, h))
    if (timer > 300) and (timer < 600):
        screen.blit(Studio, (300, h))
        screen.blit(eight, ((timer - 300)*1.4,h))
    if (timer > 600) and (timer < 900):
        screen.blit(Studio, (300, h))
        screen.blit(eight, (300*1.4, h))
        screen.blit(games, ((timer - 600),h*1.1))

    if timer > 900:
        screen.blit(Studio, (300, h))
        screen.blit(eight, (300*1.4, h))
        screen.blit(games, (300, h * 1.1))

    if (timer > 1200) and (timer < 1250):
        screen.fill("white")
        screen.blit(Studiob, (300 - randum_w, h - random_h))
        screen.blit(eightb, (300 * 1.4 - randum_w, h - random_h))
        screen.blit(gamesb, (300 - randum_w, h * 1.1 - random_h))

    if (timer > 1250) and (timer < 1320):
        screen.fill("red")
        screen.blit(Studio, (300 + randum_w, h + random_h))
        screen.blit(eightc, (300 * 1.4 + randum_w, h + random_h))
        screen.blit(gamesb, (300 + randum_w, h * 1.1 + random_h))

    if (timer > 1320) and (timer < 1900):
        screen.fill("Black")
        screen.blit(TITLECARD_SHADE, (162, h+2))
        screen.blit(TITLECARD, (160, h))

    if 1900< timer < 2200:
        screen.fill(w2b)
        screen.blit(PLANECARD_SHADE_w, (115, h + 3))
        screen.blit(PLANECARD_w, (112, h))

    if timer > 2200:
        screen.fill(w2b)
        screen.blit(PLANECARD_SHADE, (115, h + 3))
        screen.blit(PLANECARD, (112, h))




def button(position, text, textcolor, buttoncolor, length, breadth, font_name, fontsize):
    """Draw a button and return its horizontal and vertical ranges for click testing."""
    rect = pygame.Rect(position[0], position[1], length, breadth)
    pygame.draw.rect(screen, buttoncolor, rect)
    Font = pygame.font.SysFont(font_name, fontsize)
    displayed = Font.render(text, True, textcolor)
    # center text inside the rect
    tx = position[0] + (length - displayed.get_width()) // 2
    ty = position[1] + (breadth - displayed.get_height()) // 2
    screen.blit(displayed, (tx, ty))

    return range(position[0], position[0] + length), range(position[1], position[1] + breadth)

def click(mousepos, button_ranges):
    """Return True if mousepos is inside the button_ranges (h_range, v_range)."""
    h_range, v_range = button_ranges
    return (mousepos[0] in h_range) and (mousepos[1] in v_range)

def get_rotated_point(x_raw, y_raw, angle_degrees, scale, posx, posy):
    # 1. Convert to radians
    rad = math.radians(angle_degrees)

    # 2. Scale
    scaled_x = x_raw * scale
    scaled_y = -y_raw * scale


    # 3. Rotate
    R_x = scaled_x * math.cos(rad) - scaled_y * math.sin(rad)
    R_y = scaled_x * math.sin(rad) + scaled_y * math.cos(rad)
    rotated_x = -R_x
    rotated_y = R_y


    # 4. Translate
    final_x = rotated_x + posx
    final_y = rotated_y + posy

    return (final_x, final_y)




levelfile = open("current_lev.txt", "r")
levs = levelfile.readlines()
top_sp = int(levs[0].split(" ")[1])
fuel_eff = int(levs[1].split(" ")[1])
durab = int(levs[2].split(" ")[1])

initial_cost_speed = int(levs[0].split(" ")[0])

initial_cost_eff = int(levs[1].split(" ")[0])

initial_cost_durab = int(levs[2].split(" ")[0])

initial_val_speed, initial_val_eff, initial_val_durab = 0,0,0


levelfile.close()

def upgrader(Variable,  Parameter, position, levels, color, mouse, event_list):
    global initial_val_speed
    global initial_val_eff
    global initial_val_durab
    global initial_cost_speed
    global initial_cost_durab
    global initial_cost_eff
    global cash
    param_font = pygame.sysfont.SysFont("Ubuntu Mono", 30)
    Param = param_font.render(Parameter, True, color)


    text_position = (position[0] + 15*levels, position[1])
    screen.blit(Param, text_position)

    posx = position[0]
    posy = position[1]
    if Parameter == "top speed":
        pygame.draw.rect(screen, color, (posx, posy, 5*(Variable + initial_val_speed), 30))
    if Parameter == "efficiency":
        pygame.draw.rect(screen, color, (posx, posy, 5*(Variable + initial_val_eff), 30))
    if Parameter == "durability":
        pygame.draw.rect(screen, color, (posx, posy, 5*(Variable + initial_val_durab), 30))

    pygame.draw.rect(screen, "white", pygame.Rect(posx, posy, 10*levels, 30), width=4)
    add = button((posx + 10*levels, posy), "+", "black", color, 30,30, "impact", 30)
    add_border = pygame.draw.rect(screen, "white", pygame.Rect(posx + 10*levels, posy, 30, 30), width = 4)
    for event in event_list:
        if event.type == pygame.MOUSEBUTTONDOWN:
            if click(mouse, add):
                if Parameter == "top speed":
                    if int(cash) > initial_cost_speed and initial_val_speed < levels:
                        cash = str(int(cash) - initial_cost_speed)
                        initial_val_speed += 1
                        initial_cost_speed *= (1 + initial_val_speed / 1000)
                        initial_cost_speed = int(initial_cost_speed // 1)

                if Parameter == "efficiency":

                    if int(cash) > initial_cost_eff and initial_val_eff < levels:
                        initial_val_eff += 1
                        cash = str(int(cash) - initial_cost_eff)
                        initial_cost_eff*=(1 + initial_val_eff/1000)
                        initial_cost_eff = int(initial_cost_eff//1)

                if Parameter == "durability":

                    if int(cash) > initial_cost_durab and initial_val_durab < levels:
                        initial_val_durab += 1
                        cash = str(int(cash) - initial_cost_durab)
                        initial_cost_durab*=(1 + initial_val_durab/1000)
                        initial_cost_durab = int(initial_cost_durab//1)

        nf = open("current_lev.txt", "w")
        sample = f"{initial_cost_speed} {top_sp + initial_val_speed}\n{initial_cost_eff} {fuel_eff + initial_val_eff}\n{initial_cost_durab} {durab + initial_val_durab}"
        nf.write(sample)
        nf.close()


def upgrading(eventlist):
    global top_sp; global fuel_eff; global durab
    upgrader(top_sp, "top speed", (300, 400), 10, "green", mousepoint, eventlist);
    upgrader( fuel_eff, "efficiency", (300, 450), 10, "green", mousepoint, eventlist);
    upgrader( durab, "durability", (300,500), 10, "green", mousepoint, eventlist);


def plane(posx, posy, body_color, scale, angle):
    # 1. DEFINE RAW POINTS ONLY (No math here!)
    # I removed 's' and 'posx' from here. Just clean relative coordinates.
    body_points_raw = [(-2, 1), (-3, 0.5), (-3, 0), (4, 0), (5, 1)]
    wing_points_raw = [(-1.5, 0.6), (-1.3, 0.8), (2, 0.7), (1.5, 0.6)]
    up_tail_raw = [(3, 1), (3.6, 1.8), (4, 1.8), (3.8, 1)]
    side_tail_raw = [(4, 0.6), (3.8, 0.5), (4.5, 0.5), (4.9, 0.6)]
    c_win_raw = [(-2.3, 0.8), (-2.5, 0.7), (-2, 0.7), (-2, 0.8)]

    # 2. Process the points
    # We apply the scale and position HERE using the helper function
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

    # 3. Draw
    pygame.draw.polygon(screen, body_color, body_points)
    pygame.draw.polygon(screen, "white", wing_points)
    pygame.draw.polygon(screen, "white", side_tail)
    pygame.draw.polygon(screen, "white", up_tail)
    pygame.draw.polygon(screen, "black", c_win)




settings = False
mainscreen = True
play_screen = False
choose_plane = False
scores_screen = False
upgrade_screen = False
btn_w, btn_h = 300, 64
start_x = (800 - btn_w) // 2
ys = [160, 260, 360, 460]
blue_play = (30, 144, 255)
blue_choose = (30, 144, 255)
blue_scores = (30, 144, 255)
blue_upgrade = (30, 144, 255)
grey_1 = (200, 200, 200)
grey_2 = (200,200,200)
grey_3 = (200,200,200)
grey_4 = (200,200,200)
red_cash = (200, 0, 0)
yellow_cash = (180,180, 0)





while running:
    intro_ticker += 1

    screen.fill(bck)

    if intro_ticker < 2450:
        Intro(800, 300, intro_ticker)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    intro_ticker = 2451




    if intro_ticker > 2450:
        mousepoint = pygame.mouse.get_pos()
        if mainscreen:
            # Home screen with three centered blue buttons and grey text on black background

            button_font = "Times new Roman"
            btn_play = button((start_x, ys[0]), "PLAY", grey_1, blue_play, btn_w, btn_h, button_font, 36)
            btn_choose = button((start_x, ys[1]), "CUSTOMIZE PLANE", grey_2, blue_choose, btn_w, btn_h, button_font, 26)
            btn_scores = button((start_x, ys[2]), "PREVIOUS SCORES", grey_3, blue_scores, btn_w, btn_h, button_font, 22)
            btn_cash = button((0,0), f"CASH: ${cash}  [+]", yellow_cash,red_cash, btn_w*2//3, btn_h//2, button_font, 26 )
            btn_upgrade = button((start_x, ys[3]), "UPGRADE", grey_4, blue_upgrade, btn_w, btn_h, button_font, 26)

            if click(mousepoint, btn_play):
                blue_play = "blue"
                grey_1 = "white"
            elif click(mousepoint, btn_choose):
                blue_choose = "blue"
                grey_2 = "white"
            elif click(mousepoint, btn_scores):
                blue_scores = "blue"
                grey_3 = "white"
            elif click(mousepoint, btn_cash):
                red_cash = (150, 0, 0)
                yellow_cash = (210, 210, 210)

            elif click(mousepoint, btn_upgrade):
                blue_upgrade = "blue"
                grey_4 = "white"

            else:
                blue_play = (30, 144, 255)
                blue_choose = (30, 144, 255)
                blue_scores = (30, 144, 255)
                blue_upgrade = (30, 144, 255)
                red_cash = (200, 0, 0)
                yellow_cash = (200, 200, 0)
                grey1, grey_2, grey_3 = (200,200,200),(200,200,200),(200,200,200)







            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if click(mousepoint, btn_play):
                        mainscreen = False
                        play_screen = True
                    elif click(mousepoint, btn_choose):
                        mainscreen = False
                        choose_plane = True
                    elif click(mousepoint, btn_scores):
                        mainscreen = False
                        scores_screen = True
                    elif click(mousepoint, btn_upgrade):
                        mainscreen = False
                        upgrade_screen = True

                if event.type == pygame.MOUSEWHEEL:
                    key = pygame.key.get_pressed()
                    sgn = -event.y / abs(event.y)
                    if key[pygame.K_r]:
                        R = bck[0] + 1*sgn
                    if key[pygame.K_g]:
                        G = bck[1] + 1*sgn
                    if key[pygame.K_b]:
                        B = bck[2] + 1*sgn


                    R = max(0, min(R, 255))
                    G = max(0, min(G, 255))
                    B = max(0, min(B, 255))

                    bck = (R,G,B)





        elif play_screen:
            intro_ticker = 32767
            os.system("py rectangular_test.py")
            play_screen = False
            cash = str(open("planecolor.txt", "r").readlines()[1])
            f_ = open("planecolor.txt", "w")
            f_.write(str(PLN) + "\n" + cash)
            f_.close()
            mainscreen = True

        elif choose_plane:
            plane(400,300, PLN, 50, 0)

            # Display current RGB values and buttons
            color_btn_h = 40
            color_btn_w = 60
            r_val_text = f"R: {PLN[0]}"
            g_val_text = f"G: {PLN[1]}"
            b_val_text = f"B: {PLN[2]}"

            font_small = pygame.font.SysFont("Arial", 20)

            # R controls
            r_up = button((100, 100), "R+", (200,200,200), (220, 50, 50), color_btn_w, color_btn_h, "Arial", 18)
            r_down = button((100, 150), "R-", (200,200,200), (220, 50, 50), color_btn_w, color_btn_h, "Arial", 18)
            r_text = font_small.render(r_val_text, True, (255, 100, 100))
            screen.blit(r_text, (180, 115))

            # G controls
            g_up = button((300, 100), "G+", (200,200,200), (50, 220, 50), color_btn_w, color_btn_h, "Arial", 18)
            g_down = button((300, 150), "G-", (200,200,200), (50, 220, 50), color_btn_w, color_btn_h, "Arial", 18)
            g_text = font_small.render(g_val_text, True, (100, 255, 100))
            screen.blit(g_text, (380, 115))

            # B controls
            b_up = button((500, 100), "B+", (200,200,200), (50, 50, 220), color_btn_w, color_btn_h, "Arial", 18)
            b_down = button((500, 150), "B-", (200,200,200), (50, 50, 220), color_btn_w, color_btn_h, "Arial", 18)
            b_text = font_small.render(b_val_text, True, (100, 100, 255))
            screen.blit(b_text, (580, 115))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        choose_plane = False
                        mainscreen = True
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if click(mousepoint, r_up):
                        PLN = (min(255, PLN[0] + 5), PLN[1], PLN[2])
                        with open("planecolor.txt", "w") as f:
                            f.write(f"{str(PLN)} \n {cash}")
                    elif click(mousepoint, r_down):
                        PLN = (max(0, PLN[0] - 5), PLN[1], PLN[2])
                        with open("planecolor.txt", "w") as f:
                            f.write(f"{str(PLN)} \n {cash}")
                    elif click(mousepoint, g_up):
                        PLN = (PLN[0], min(255, PLN[1] + 5), PLN[2])
                        with open("planecolor.txt", "w") as f:
                            f.write(f"{str(PLN)} \n {cash}")
                    elif click(mousepoint, g_down):
                        PLN = (PLN[0], max(0, PLN[1] - 5), PLN[2])
                        with open("planecolor.txt", "w") as f:
                            f.write(f"{str(PLN)} \n {cash}")
                    elif click(mousepoint, b_up):
                        PLN = (PLN[0], PLN[1], min(255, PLN[2] + 5))
                        with open("planecolor.txt", "w") as f:
                            f.write(f"{str(PLN)} \n {cash}")
                    elif click(mousepoint, b_down):
                        PLN = (PLN[0], PLN[1], max(0, PLN[2] - 5))
                        with open("planecolor.txt", "w") as f:
                            f.write(f"{str(PLN)} \n {cash}")

        elif scores_screen:
            Font = pygame.font.SysFont("Times New Roman", 28)
            txt = Font.render("Previous Scores (placeholder) - ESC to return", True, (200,200,200))
            screen.blit(txt, (40, 280))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        scores_screen = False
                        mainscreen = True


        elif upgrade_screen:

            Font_header = pygame.font.SysFont("Ubuntu Mono", 28)
            text = Font_header.render("Upgrade your plane", True, (200,200,200))
            screen.blit (text, (10, 10))
            btn_cash = button((0,0), f"CASH: ${cash}  [+]", yellow_cash,red_cash, btn_w*2//3, btn_h//2, button_font, 26 )

            plane(400, 300, PLN, -30, 180)
            upgrading(pygame.event.get())

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    x = open("planecolor.txt", "w")
                    x.write(f"{str(PLN)} \n {cash}")
                    x.close()
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        x = open("planecolor.txt", "w")
                        x.write(f"{str(PLN)} \n {cash}")
                        x.close()
                        upgrade_screen = False
                        mainscreen = True






    clock.tick(1440)
    pygame.display.flip()


pygame.quit()