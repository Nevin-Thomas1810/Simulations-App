import pygame

class RigidBody:
    def __init__(self, position, velocity, rotation):
        #Position, velocity, angular velocity
        pass

    def apply_force(self, force, dt):
        #F = ma(basic physics bruh), update v and position
        pass

class Tree:
    def __init__(self,position,radius):
        #Trunk and branches
        #Can have destructible parts
        pass
    def impact(self,rigid_body, velocity):
        #Calc damage/debris based on impact
        pass
