import numpy as np
import pygame
import math

pygame.init()
class Workspace:
    def __init__(self, screen, width=None, height=None, camera_x=0.0, camera_y=0.0, zoom=1.0, trail_buffer=None,gird_spacing=100.0, trail_lenght=100, minscreen_rad=3.0, v_scale=0.1):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.cam_x = 0.0
        self.cam_y = 0.0
        self.zoom = 1.0
        self.trail_lenght = trail_lenght
        self.minscreen_rad = minscreen_rad
        self.v_scale = v_scale
        self.trails = {}
        self.bgcolor = (2, 2, 11)
        self.grid_color = (6, 1, 50)
        self.com_color = (255, 0, 0)
        self.v_color = (255, 255, 255)
        self.labelcolor = (230, 230, 230)
        self.font = pygame.font.SysFont("monospace", 12, bold=False, italic=False, constructor=None)
        self.grid_spacing = gird_spacing
        self.effects= []

    def add_merge_effects(self,pos, mass, color):
        self.effects.append({"pos": np.array(pos, dtype = float), "mass": float(mass), "color": tuple(color[:3]), "t": 0.0})
    def update_effects(self, dt):
        if dt<=0:
            return
        for e in self.effects:
            e["t"] += dt
        self.effects = [e for e in self.effects if e["t"] < 1.0]

    def draw_effects(self):
        for e in self.effects:
            t = e["t"]
            if t >= 1.0:
                continue
            r = 10.0 + 140.0 * t
            a = max(0, int(255 * (1-t)))
            screenx,screeny = self.world_to_screen(e["pos"])
            size = int(r*2)+8
            surf = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*e["color"], a), (size // 2, size // 2), int(r), 2)
            self.screen.blit(surf, (int(screenx - size // 2), int(screeny - size // 2)))


    def world_to_screen(self, worldpos):
        worldx, worldy = float(worldpos[0]), float(worldpos[1])
        sccreen_x = (worldx - self.cam_x) * self.zoom + self.width / 2
        screen_y = -(worldy - self.cam_y) * self.zoom + self.height / 2
        return int(sccreen_x), int(screen_y)

    def screen_to_world(self, screenpos):
        screen_x, screen_y = screenpos
        world_x = (screen_x - (self.width /2)) / self.zoom + self.cam_x
        world_y = -(screen_y - (self.height / 2)) / self.zoom + self.cam_y
        return np.array([world_x, world_y], dtype=float)

    def pan(self, dx, dy):
        self.cam_x -= dx / self.zoom
        self.cam_y += dy / self.zoom


    def _zoom(self, factor, screen_pos):
        before = self.screen_to_world(screen_pos)
        self.zoom = max(0.01, min(100.0, self.zoom * factor))
        after = self.screen_to_world(screen_pos)
        self.cam_x += (before[0] - after[0])
        self.cam_y += (before[1] - after[1])


    def reset_cam(self):
        self.cam_x = 0.0
        self.cam_y = 0.0
        self.zoom = 1.0

    def trail_update(self, world):
        alive = {b.id for b in world.bodies}
        for bid in list(self.trails.keys()):
            if bid not in alive:
                del self.trails[bid]
        for b in world.bodies:
            self.trails.setdefault(b.id,[]).append((float(b.position[0]), float(b.position[1])))
            if len(self.trails[b.id]) > self.trail_lenght:
                self.trails[b.id].pop(0)

    def trailclear(self):
        self.trails.clear()
    
    def dgrid(self):
        spacing = self.grid_spacing * self.zoom
        if spacing < 50:
            return

        xstart = self.cam_x - self.width / (2*self.zoom)
        first = math.floor(xstart / self.grid_spacing) * self.grid_spacing
        x = first
        while True:
            screenx, _ = self.world_to_screen((x,0))
            if screenx > self.width:
                break
            if 0 <= screenx <= self.width:
                pygame.draw.line(self.screen, self.grid_color, (screenx, 0), (screenx, self.height))
            x += self.grid_spacing

        ystart = self.cam_y - self.height / (2 * self.zoom)
        first = math.floor(ystart / self.grid_spacing) * self.grid_spacing
        y = first
        while True:
                _, screeny = self.world_to_screen((0, y))
                if screeny < 0:
                    break
                if 0 <= screeny <= self.height:
                    pygame.draw.line(self.screen,self.grid_color, (0, screeny), (self.width, screeny))
                y += self.grid_spacing
    
    def db(self, world):#cooper lol
        for b in world.bodies:
            screenx, screeny = self.world_to_screen(b.position)
            drawr = max(b.radius *self.zoom, self.minscreen_rad)
            
            #The star glowing and stars are not collidable.
            if not b.collidable or getattr(b, "kind", "") == "star":
                glowr = int(drawr * 2.5)
                glow = pygame.Surface((glowr * 2, glowr * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow, (*b.color[:3],60),(glowr, glowr),glowr)
                self.screen.blit(glow, (screenx - glowr, screeny - glowr))
            #label da stars only when zoomed in enough
            pygame.draw.circle(self.screen, b.color, (screenx, screeny), int(drawr))
            if drawr > 12 and b.name and self.font is not None:
                text = self.font.render(b.name, True, self.labelcolor)
                self.screen.blit(text, (screenx - text.get_width()//2, screeny- int(drawr)-14))

    def dtrails(self):
        for bodyid, pts in self.trails.items():
            if self.zoom < 0.3:
                return
            n = len(pts)
            if n < 2:
                continue
            for i in range(1,n):
                screen1 = self.world_to_screen(pts[i -1])
                screen2 = self.world_to_screen(pts[i])
                pygame.draw.line(self.screen, (100, 100, 180), screen1, screen2, 1)

    def dvelvectors(self, world):
        if self.zoom <0.5:
            return
        for b in world.bodies:
            v = float(np.linalg.norm(b.velocity)) if hasattr(b,"velocity") else 0.0
            if v < 1e-6:
                continue
            screenx , screeny = self.world_to_screen(b.position)
            vx, vy = float(b.velocity[0]), float(b.velocity[1])
            endx = screenx + vx * self.zoom * self.v_scale
            endy = screeny - vy * self.zoom * self.v_scale
            pygame.draw.line(self.screen,self.v_color, (screenx, screeny), (int(endx), int(endy)), 1)

            angle = math.atan2((vy), vx)
            headlen = 6
            for side in (-1,1):
                a=angle+side *2.6
                heightx = int(endx + headlen * math.cos(a))
                heighty = int(endy + headlen * math.sin(a))
                pygame.draw.line(self.screen, self.v_color, (int(endx), int(endy)), (heightx,heighty), 1)

    def drawcom(self, world):
        if not world.bodies:
            return
        total_mass = sum(b.mass for b in world.bodies)
        if total_mass ==0:
            return
        com=np.zeros(2)
        for b in world.bodies:
            com+=b.mass*b.position

        com/=total_mass
        screenx, screeny = self.world_to_screen(com)
        size=6
        pygame.draw.line(self.screen, self.com_color, (screenx-size, screeny), (screenx+size,screeny), 1)
        pygame.draw.line(self.screen,self.com_color,(screenx,screeny-size),(screenx, screeny+size), 1)

    def drawhud(self,world):
        lines = [
            f"bodies:{len(world.bodies)}",
            f"zoom:{self.zoom:.2f}x",
            f"G:{world.G:.3f} dt:{world.dt:.4f}",
        ]
        y=8
        if self.font is not None:
            for line in lines:
                text = self.font.render(line,True,(180,180,180))
                self.screen.blit(text,(8,y))
                y+=14

    def draw(self, world):
        self.screen.fill(self.bgcolor)
        self.dgrid()
        self.dtrails()
        self.db(world)
        self.dvelvectors(world)
        self.drawcom(world)
        self.drawhud(world)
        self.draw_effects()

    def body_atscreen(self,screen_pos,world):
        for b in reversed(world.bodies):
            screenx, screeny=self.world_to_screen(b.position)
            drawr=max(b.radius*self.zoom,self.minscreen_rad)
            if (screen_pos[0] - screenx) ** 2+ (screen_pos[1]-screeny) ** 2 <=drawr**2:
                return b
        return None

