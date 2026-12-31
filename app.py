import pygame, numpy
from engine import step, World, Body
from viewport import Workspace
import math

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
    display = pygame.display.set_mode((1000, 700))
    pygame.display.set_caption("SPACE SIMULATOR")
    clock = pygame.time.Clock()

    world = World(G=1.0, softening=0.5, dt=0.01)
    vp = Workspace(display)
    solsys(world)
    
    running = True
    paused = False
    fps = clock.get_fps()
    creating_body = False
    Iname = ""
    Imass = ""
    Iradius = ""
    IcolorIDX = 0
    COLORS = [
        (255,255,255), (255,0,0), (0, 255, 0), (0,0, 255), (255,255,0), (255,165, 0), (128, 0, 128), (0,255,255),
    ]
    actfield="name"
    dialog = pygame.Rect(200,150,600,400)
    spawn_rect = pygame.Rect(dialog.centerx - 60, dialog.y + 300, 120, 30)
    paused= False
    def makebod():
        try:
            mass = float(Imass) if Imass else 1.0
        except ValueError:
            mass =1.0
        try:
            radius = float(Iradius) if Iradius else 5.0
        except ValueError:
            radius= 5.0
        wp = vp.screen_to_world((display.get_width() // 2, display.get_height() // 2))
        world.add_body(
            mass=mass,
            pos=[float(wp[0]), float(wp[1])],
            v=[0.0,0.0],
            r=radius,
            col=COLORS[IcolorIDX],
            name=Iname if Iname else "Body",
            kind="Body",
            collidable=True
        )

    while running:
        event = pygame.event.get()
        for e in event:
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if creating_body is True:
                    if actfield == "name":
                        if e.key == pygame.K_RETURN:
                            actfield="mass"
                        elif e.key == pygame.K_BACKSPACE:
                            Iname = Iname[:-1]
                        elif e.key == pygame.K_ESCAPE:
                            creating_body = False
                        elif len(e.unicode) == 1:
                            Iname += e.unicode

                    elif actfield == "mass":
                        if e.key == pygame.K_RETURN:
                            actfield = "radius"
                        elif e.key == pygame.K_BACKSPACE:
                            Imass = Imass[:-1]
                        elif e.key == pygame.K_ESCAPE:
                            creating_body = False
                        elif e.unicode.isdigit() or e.unicode == ".":
                            Imass += e.unicode

                    elif actfield == "radius":
                        if e.key == pygame.K_RETURN:
                            actfield = "color"
                        elif e.key == pygame.K_BACKSPACE:
                            Iradius = Iradius[:-1]
                        elif e.key == pygame.K_ESCAPE:
                            creating_body = False
                        elif e.unicode.isdigit() or e.unicode == ".":
                            Iradius += e.unicode

                    elif actfield == "color":
                        if e.key == pygame.K_LEFT:
                            IcolorIDX = (IcolorIDX - 1) % len(COLORS)
                        elif e.key == pygame.K_RIGHT:
                            IcolorIDX = (IcolorIDX + 1) % len(COLORS)
                        elif e.key == pygame.K_RETURN:
                            actfield = "spawn"
                        elif e.key == pygame.K_ESCAPE:
                            creating_body = False

                    elif actfield == "spawn":
                        if e.key == pygame.K_RETURN:
                            makebod()
                            creating_body=False
                            actfield="name"
                            Iname, Imass, Iradius = "", "", ""
                            IcolorIDX = 0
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
                        print("G presses", e.key)
                        creating_body = True
                        Iname = ""
                        Imass = ""
                        Iradius = ""
                        IcolorIDX = 0
                        actfield = "name"

            elif e.type == pygame.MOUSEBUTTONDOWN:
                if e.button == 4:
                    vp._zoom(1.1, e.pos)
                if e.button == 5:
                    vp._zoom(0.9, e.pos)
                if creating_body and spawn_rect.collidepoint(e.pos):
                    makebod()
                    creating_body = False
                    actfield="name"
                    Iname, Imass, Iradius = "", "", ""
                    IcolorIDX = 0
                
        if pygame.mouse.get_pressed()[2]:
            dx, dy = pygame.mouse.get_rel()
            if dx != 0 or dy !=0:
                vp.pan(dx, dy)
        if not paused:
            step(world)
            vp.trail_update(world)
        if not creating_body:
            vp.draw(world)
        else:
            overlay = pygame.Surface((display.get_width(), display.get_height()), pygame.SRCALPHA)
            overlay.fill((0,0,0,180))
            display.blit(overlay, (0,0))

            pygame.draw.rect(display, (40,40,60), dialog)
            pygame.draw.rect(display, (200,200,200),dialog,3)
                            
            title_font = pygame.font.SysFont("monospace", 18)
            title = title_font.render("Create Exo-Object", True, (255,255,255))
            display.blit(title, (dialog.centerx - title.get_width() // 2, dialog.y + 20))
                            
            def draw_field(label, value, active, y_offset):
                label_font = pygame.font.SysFont("monospace", 18)
                surf = label_font.render(f"{label}: {value}", True, (255,255,255) if active else (150,150,150))
                display.blit(surf, (dialog.x + 40, dialog.y + y_offset))
                            
            draw_field("Name", Iname, actfield == "name", 70)
            draw_field("Mass", Imass, actfield == "mass", 110)
            draw_field("Radius", Iradius, actfield == "radius", 150)
            draw_field("Color", str(COLORS[IcolorIDX]), actfield == "color", 190)
                         
            pygame.draw.rect(display, COLORS[IcolorIDX], (dialog.x + 220, dialog.y + 185, 30, 20))
            pygame.draw.rect(display, (255, 255, 255), (dialog.x + 220, dialog.y + 185,30,20), 2)
                            
            hintf = pygame.font.SysFont("monospace", 16)
            hint = hintf.render("To continue click Enter | To change color click Left/Right | To cancel click on Escape", True, (180,180,180))
            display.blit(hint, (dialog.centerx - hint.get_width() // 2, dialog.y + 340))
                            
                
            btn_color = (100,200,100) if actfield == "spawn" else (60,120,60)
            pygame.draw.rect(display, btn_color, spawn_rect)
            btn_text = hintf.render("Spawn", True, (255,255,255))
            display.blit(btn_text, (spawn_rect.centerx - btn_text.get_width() // 2, spawn_rect.centery - btn_text.get_height() // 2))
            pygame.display.flip()
        clock.tick(60)
        frames = getattr(main, "frames", 0) + 1
        main.frames = frames
        if frames % 60 == 0:
            print(f"Fps: {clock.get_fps():.1f} bodies: {len(world.bodies)}", flush= True)
    pygame.quit()

if __name__ == "__main__":
    main()
            
