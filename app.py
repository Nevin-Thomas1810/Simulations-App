import pygame, numpy
from engine import step, World, Body
from viewport import Workspace
import math

MAX_CHAR_NAME = 18
MAX_CHAR_NUM = 12
MASS_MIN, MASS_MAX = 0.1, 10000000.0
RADIUS_MIN, RADIUS_MAX = 0.5, 50.0

TYPES = [
    ("Planet", 1.0, 5.0, (100, 150, 255), "planet", True),
    ("Star", 100000.0, 25.0, (255,200,60), "star", False),
    ("Asteroid", 1.0, 2.0, (150, 150, 150), "body", True),
    ("Black Hole", 1000000.0, 12.0, (25, 25, 25), "black_hole", True),
    ("Debris", 0.5, 1.0, (180, 120, 90), "body", True),
    ("Moon", 0.5, 2.0, (200,200,200), "moon", True),
]
COLORS = [
    (255,255,255), (255,0,0), (0, 255, 0), (0,0, 255), (255,255,0), (255,165, 0), (128, 0, 128), (0,255,255),
]
def parse_numbers(s, lo, hi, label):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None, f"{label}: not a number"
    if not (lo<=v<=hi):
        clamped = max(lo, min(hi, v))
        return clamped, f"{label} clamped to {clamped:g}"
    return v, ""

def solsys(world):
    G = world.G
    MASS, mass1, mass2 = 1e5, 10.0, 10.0
    r1, r2 = 150.0, 300.0
    v1 = math.sqrt(G * MASS/ r1)
    v2  = math.sqrt(G * MASS/r2)
    MAX_BODIES=80
    if len(world.bodies) + 3 <= MAX_BODIES:
        world.add_body(mass = MASS, pos=[0.0,0.0], v=[0.0,0.0],r=25.0,col=(232,111 ,6), name="Canopus", kind="star", collidable=False)
        world.add_body(mass=mass1, pos=[r1,0.0],v=[0.0,v1],r=5.0,col=(205,104,104), name="Arrakis")
        world.add_body(mass=mass2, pos=[0.0,r2],v=[-v2,0.0],r=5.0, col=(79,136,13),name="Caladan")
    else:
        print("Warning: exceeded body count")
def binarystar(world):
    G=world.G
    MASS=5e4
    r=100.0
    v=math.sqrt(G*MASS/(2*r))
    if len(world.bodies) + 2 > 80:
        print("Warning: exceeded body count")
        return
    world.add_body(mass=MASS, position=[-r,0.0], v=[0.0,v],r=20.0,col=(255,165,70),name="Sitha", kind="star", collidable=False)
    world.add_body(mass=MASS,position=[r,0.0],v=[0.0,-v],radius=20.0,col=(255,120,40),name="Onos",kind="star",collidable=False)
def rand_scatter(world,n=30):
    import random
    rng= random.Random(42)
    n = min(n, 80 - len(world.bodies))
    if n <=0 :
        print("Warning: exceeded body count.")
        return
    for i in range(n):
        x=rng.uniform(-300.0,300.0)
        y=rng.uniform(-300.0,300.0)
        vx=rng.uniform(-5.0,5.0)
        vy=rng.uniform(-5.0,5.0)
        m=rng.uniform(0.5,3.0)
        radius=1.0 + m *0.5
        color=(rng.randint(150,255),rng.randint(100,200), rng.randint(100,200))
        world.add_body(mass=m,pos=[x,y],v=[vx,vy],r=radius,col=color,name="",kind="debris")
def main():
    pygame.init()
    display = pygame.display.set_mode((1000, 700), pygame.RESIZABLE)
    pygame.display.set_caption("SPACE SIMULATOR")
    clock = pygame.time.Clock()

    world = World(G=1.0, softening=0.5, dt=0.01)
    vp = Workspace(display)
    solsys(world)
    
    running = True
    paused = False
    fps = clock.get_fps()
    creating_body = False
    user_rgb = None
    Iname = ""
    Imass = ""
    Iradius = ""
    IcolorIDX = ""
    Ihex = ""
    Ierror = ""
    ITYPEIDX = 0
    actfield="name"
    WIDTHDIALOG, HEIGHTDIALOG = 600, 400
    dialog = pygame.Rect(
        (display.get_width() - WIDTHDIALOG) // 2,
        (display.get_height() - HEIGHTDIALOG) // 2,
        WIDTHDIALOG, HEIGHTDIALOG
    )
    spawn_rect = pygame.Rect(dialog.centerx - 60, dialog.y + 340, 120, 30)
    paused= False

    def colornow():
        if user_rgb is not None:
            return user_rgb
        if Ihex and len(Ihex) == 6:
            try:
                return (int(Ihex[0:2], 16), int(Ihex[2:4], 16), int(Ihex[4:6], 16))
            except ValueError:
                pass
        try:
            return COLORS[IcolorIDX]
        except (IndexError, TypeError):
            return (255, 255, 255)
        
    def makebod():
        mass,err1 = parse_numbers(Imass or "1", MASS_MIN, MASS_MAX, "Mass")
        radius, err2 = parse_numbers(Iradius or "5", RADIUS_MIN, RADIUS_MAX, "Radius")
        if mass is None:
            mass =1.0
        if radius is None:
            radius = 5.0
        if err1 or err2:
            Ierror = " ".join(x for x in (err1, err2) if x)

        somethin1, somethin2, somethin3, somethin4, kind, coll = TYPES[ITYPEIDX]
        wp = vp.screen_to_world((display.get_width() // 2, display.get_height() // 2))
        world.add_body(
            mass=mass,
            pos=[float(wp[0]), float(wp[1])],
            v=[0.0,0.0],
            r=radius,
            col=colornow(),
            name=Iname if Iname else TYPES[ITYPEIDX][0],
            kind=kind,
            collidable=coll
        )
    def creatoreset():
        nonlocal Iname, Imass, Iradius, Ihex, user_rgb, IcolorIDX, ITYPEIDX, Ierror, actfield
        Iname, Imass, Iradius = "","", ""
        Ihex = ""
        user_rgb = None
        IcolorIDX = 0
        ITYPEIDX = 0
        Ierror = ""
        actfield = "name"
    while running:
        event = pygame.event.get()
        dt = clock.tick(60)/ 1000.0
        for e in event:
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.VIDEORESIZE:
                display = pygame.display.set_mode((e.w, e.h), pygame.RESIZABLE)
                vp.screen = display
                vp.width, vp.height = e.w, e.h
            elif e.type == pygame.KEYDOWN:
                if creating_body is True:
                    if actfield == "name":
                        if e.key == pygame.K_RETURN:
                            actfield="mass"
                            Ierror = ""
                        elif e.key == pygame.K_BACKSPACE:
                            Iname = Iname[:-1]
                        elif e.key == pygame.K_ESCAPE:
                            creating_body = False
                        elif len(e.unicode) == 1 and len(Iname) < MAX_CHAR_NAME:
                            Iname += e.unicode
                    elif actfield == "mass":
                        if e.key == pygame.K_RETURN:
                            val, err = parse_numbers(Imass or "1", MASS_MIN, MASS_MAX, "Mass")
                            if val is not None:
                                Imass = f"{val:g}"
                                Ierror=err
                                actfield = "radius"
                            else:
                                Ierror = err
                        elif e.key == pygame.K_BACKSPACE:
                            Imass = Imass[:-1]
                        elif e.key == pygame.K_ESCAPE:
                            creating_body = False
                        elif e.unicode.isdigit() or e.unicode == ".":
                            if e.unicode == "." and "." in Imass:
                                pass
                            else:
                                Imass = (Imass + e.unicode)[:MAX_CHAR_NUM]

                    elif actfield == "radius":
                        if e.key == pygame.K_RETURN:
                            val, err = parse_numbers(Iradius or "5", RADIUS_MIN, RADIUS_MAX, "Radius")
                            if val is not None:
                                Iradius = f"{val:g}"
                                Ierror = err
                                actfield = "type"
                            else:
                                Ierror = err
                        elif e.key == pygame.K_BACKSPACE:
                            Iradius = Iradius[:-1]
                        elif e.key == pygame.K_ESCAPE:
                            creating_body = False
                        elif e.unicode.isdigit() or e.unicode == ".":
                            if e.unicode == "." and "." in Iradius:
                                pass
                            else:
                                Iradius = (Iradius + e.unicode)[:MAX_CHAR_NUM]
                    elif actfield == "type":
                        if e.key == pygame.K_LEFT:
                            ITYPEIDX = (ITYPEIDX - 1) % len(TYPES)
                            if not Imass:
                                Imass = f"{TYPES[ITYPEIDX][1]:g}"
                            if not Iradius:
                                Iradius = f"{TYPES[ITYPEIDX][2]:g}"
                            Ierror = ""
                        elif e.key == pygame.K_RIGHT:
                            ITYPEIDX = (ITYPEIDX + 1) % len(TYPES)
                            if not Imass:
                                Imass = f"{TYPES[ITYPEIDX][1]:g}"
                            if not Iradius:
                                Iradius = f"{TYPES[ITYPEIDX][2]:g}"
                            Ierror = ""
                        elif e.key == pygame.K_RETURN:
                            actfield = "color"
                        elif e.key == pygame.K_ESCAPE:
                            creating_body = False
                    elif actfield == "color":
                        if e.key == pygame.K_LEFT:
                            IcolorIDX = (IcolorIDX - 1) % len(COLORS)
                            Ihex = ""
                            user_rgb = None
                            Ierror = ""
                        elif e.key == pygame.K_RIGHT:
                            IcolorIDX = (IcolorIDX + 1) % len(COLORS)
                            Ihex = ""
                            user_rgb = None
                            Ierror = ""
                        elif e.key == pygame.K_RETURN:
                            if Ihex and len(Ihex) == 6:
                                try:
                                    user_rgb = (int(Ihex[0:2], 16),int(Ihex[2:4], 16),int(Ihex[4:6], 16))
                                    Ihex = ""
                                except ValueError:
                                    Ierror = "Invalid hex color"
                            actfield = "spawn"
                            Ierror = ""
                        elif e.key == pygame.K_ESCAPE:
                            creating_body = False
                        elif e.unicode in "0123456789abcdefABCDEF":
                            Ihex = (Ihex + e.unicode.lower())[:6]
                            if len(Ihex) == 6:
                                try:
                                    user_rgb = (int(Ihex[0:2],16), int(Ihex[2:4], 16), int(Ihex[4:6], 16))
                                    Ihex = ""
                                except ValueError:
                                    pass
                    elif actfield == "spawn":
                        if e.key == pygame.K_RETURN:
                            makebod()
                            creating_body=False
                            creatoreset()
                else:
                    if e.key == pygame.K_SPACE:
                        paused = not paused
                    elif e.key == pygame.K_c:
                        world.bodies.clear()
                        vp.trailclear()
                    elif e.key == pygame.K_1:
                        world.bodies.clear()
                        vp.trailclear()
                        solsys(world)
                    elif e.key == pygame.K_2:
                        world.bodies.clear()
                        vp.trailclear()
                        binarystar(world)
                    elif e.key == pygame.K_3:
                        world.bodies.clear()
                        vp.trailclear()
                        rand_scatter(world)
                    elif e.key == pygame.K_g:
                        creating_body = True
                        creatoreset()
            elif e.type == pygame.MOUSEBUTTONDOWN:
                if e.button == 4:
                    vp._zoom(1.1, e.pos)
                if e.button == 5:
                    vp._zoom(0.9, e.pos)
        if pygame.mouse.get_pressed()[2]:
            dx, dy = pygame.mouse.get_rel()
            if dx != 0 or dy !=0:
                vp.pan(dx, dy)
        if not paused:
            step(world)
            for ev in world.eventmerge:
                vp.add_merge_effects(ev[0], ev[1], ev[3])
            world.eventmerge.clear()
            vp.trail_update(world)
        
        if not creating_body:
            vp.update_effects(dt)
            vp.draw(world)
        else:
            wid_win, hi_win = display.get_width(), display.get_height()
            dw = max(340, min(820, wid_win - 100))
            dh = max(240, min(520, hi_win - 100))
            dialog = pygame.Rect((wid_win - dw) // 2, (hi_win - dh) // 2, dw, dh)
            spawn_rect = pygame.Rect(dialog.centerx - 80, dialog.y + dialog.h - 70, 160, 40)
            overlay = pygame.Surface((wid_win, hi_win), pygame.SRCALPHA)
            overlay.fill((0,0,0,200))
            display.blit(overlay, (0,0))

            pygame.draw.rect(display, (40,40,60), dialog)
            pygame.draw.rect(display, (200,200,200),dialog,3)
                            
            title_font = pygame.font.SysFont("monospace", 28)
            title = title_font.render("Create Exo-Object", True, (255,255,255))
            display.blit(title, (dialog.centerx - title.get_width() // 2, dialog.y + 20))
                            
            def draw_field(label, value, active, y_offset):
                label_font = pygame.font.SysFont("monospace", 22)
                color = (255,255,255) if active else (150,150,150)
                display.blit(label_font.render(f"{label}: {value}", True, color), (dialog.x + 40, dialog.y + y_offset))
                            
            draw_field("Name", f"{Iname}  [{len(Iname)}/{MAX_CHAR_NAME}]", actfield == "name", 90)
            draw_field("Mass", f"{Imass or '1'}  [{len(Imass)}/{MAX_CHAR_NUM}]", actfield == "mass", 140)
            draw_field("Radius", f"{Iradius or '5'}  [{len(Iradius)}/{MAX_CHAR_NUM}]",actfield == "radius", 190)
            draw_field("Type", TYPES[ITYPEIDX][0], actfield == "type", 240)
            color_now = colornow()
            draw_field("Color", str(color_now) + (f"  hex:{Ihex}" if Ihex else ""), actfield == "color", 290)
                         
            pygame.draw.rect(display, color_now, (dialog.x + 440, dialog.y + 285, 60, 40))
            pygame.draw.rect(display, (255, 255, 255), (dialog.x + 440, dialog.y + 285,60,40), 3)
            if Ierror:
                errf = pygame.font.SysFont("monospace", 18)
                display.blit(errf.render(Ierror, True, (255, 120, 120)), (dialog.x + 40, dialog.y + dialog.h - 100))
                            
            hintf = pygame.font.SysFont("monospace", 18)
            hint = hintf.render("Enter = next | Left/Right = color | Esc = cancel", True, (180,180,180))
            display.blit(hint, (dialog.centerx - hint.get_width() // 2, dialog.y + 470))
                            
                
            btn_color = (100,200,100) if actfield == "spawn" else (60,120,60)
            pygame.draw.rect(display, btn_color, spawn_rect)
            btn_text = hintf.render("Spawn", True, (255,255,255))
            display.blit(btn_text, (spawn_rect.centerx - btn_text.get_width() // 2, spawn_rect.centery - btn_text.get_height() // 2))
        pygame.display.flip()
    pygame.quit()
if __name__ == "__main__":
    main()
            
