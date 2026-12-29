import numpy as np
import pygame
import math

class Workspace:
    def __init__(self, screen, width, height, camera_x, camera_y, zoom, trail_buffer, trail_lenght, minscreen_rad, v_scale):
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
        self.font = pygame.font.SysFont("monospace", 12)

    def world_to_screen(self, worldpos):
        worldx, worldy = float(worldpos[0]), float(worldpos[1])
        sccreen_x = (worldx - self.cam_x) * self.zoom + self.width / 2
        screen_y = (worldy - self.cam_y) * self.zoom + self.height / 2
        return int(sccreen_x), int(screen_y)

    def screen_to_world(self, screenpos):
        screen_x, screen_y = screenpos
        world_x = (screen_x - (self.width /2)) / self.zoom + self.cam_x
        world_y = (screen_y - (self.height / 2)) / self.zoom + self.cam_y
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
        selfcam_y = 0.0
        self.zoom = 1.0

    def trail_update(self, world):
        alive = {b.id for b in world.bodies}
        for bid in list(self.trails.keys()):
            if bid not in alive:
                del self.trails[bid]
        for b in world.bodies:
            self.trails.setdefault(b.id,[]).append(float(b.position[0])> self.trail_lenght)
            if len(self.trails[b.id]) > self.trail_lenght:
                self.trails[b.id].pop(0)

    def trailclear(self):
        self.trails.clear()

    def _draw_grid(self):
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
                if screeny > self.height:
                    break
                if 0 <= screeny <= self.height:
                    pygame.draw.line(self.screen,self.grid_color, (0, screeny), (self.width, screeny))
                y += self.grid_spacing

    def draw(self, world):
        self.screen.fill(self.bgcolor)
