"""Minimal 2d gravity engine.

Pure physics, no UI. A world hold bodies; step(world) nadvances the world by one fixed time step using velocity Verlet with pairwise
gravity and softening. Colliding bodies merge, conserve mass and momentum.

All quantities are arbitrary units not(SI)."""

import numpy as np

class Body:
    def __init__(self, body_id, mass, position, velocity, radius,
                collidable=True, color = (255,255,255), name = "", kind="body"):

        self.id = body_id
        self.mass = float(mass)
        self.position = np.asarray(position, dtype=float)
        self.velocity = np.asarray(velocity, dtype=float)
        self.radius = float(radius)
        self.collidable = collidable
        self.color = color
        self.name = name
        self.kind = kind

class World:
    def __init__(self, bodies=(), G=1.0, softening=0.05, dt=0.01):
        self.bodies = list(bodies)
        self.G = float(G)
        self.softening = float(softening)
        self.dt = float(dt)
        self.next_id = max((b.id for b in self.bodies), default=0) + 1

    def add_body(self,mass, position, velocity, radius, collidable=True,
                 color=(255, 255, 255), name="", kind="body"):

        body = Body(self.next_id, mass, position, velocity, radius, collidable, color, name, kind)

        self.next_id += 1
        self.bodies.append(body)
        return body

def _accelerations(bodies, G, softening):
    n = len(bodies)
    acc = np.zeros((n, 2))
    if n < 2:
        return acc

    pos = np.array([b.position for b in bodies])
    mass = np.array([b.mass for b in bodies])

    #dx[i,j] = position_j - position_i
    dx = pos[None, :, :] - pos[:, None, :]
    r2 = np.einsum('ijk,ijk->ij', dx, dx)
    np.fill_diagonal(r2, 1.0)
    inv_r3 = (r2 + softening * softening) ** -1.5
    np.fill_diagonal(inv_r3, 0.0)

    weighted = mass[None, :] * inv_r3
    return G * np.einsum('ij,ijk->ik', weighted, dx)

def step(world, dt=None):
    if dt is None:
        dt = world.dt
    bodies = world.bodies
    if len(bodies) == 0:
        return

    if len(bodies) == 1:
        bodies[0].position = bodies[0].position + bodies[0].velocity * dt
        return

    a1 = _accelerations(bodies, world.G, world.softening)
    for b, a in zip(bodies, a1):
        b.position = b.position + b.velocity * dt + 0.5 * a * dt * dt

    a2 = _accelerations(bodies, world.G, world.softening)
    for b, a, a2b in zip(bodies, a1,a2):
        b.velocity = b.velocity + 0.5 * (a + a2b) * dt

    _merge_collisions(world)

def _merge_pair(bi, bj):
    total = bi.mass + bj.mass
    bi.position = (bi.mass * bi.position + bj.mass * bj.position) / total
    bi.velocity = (bi.mass * bi.velocity + bj.mass * bj.velocity) / total
    bi.mass = total
    bi.radius = float(np.hypot(bi.radius, bj.radius))

def _merge_collisions(world):
    bodies = world.bodies
    if len(bodies) < 2:
        return

    changed = True
    while changed:
        changed = False
        for i in range(len(bodies)):
            if changed:
                break
            for j in range(i + 1, len(bodies)):
                bi, bj = bodies[i], bodies[j]
                if not (bi.collidable and bj.collidable):
                    continue
                if np.linalg.norm(bj.position - bi.position) < bi.radius + bj.radius:
                    _merge_pair(bi, bj)
                    bodies.pop(j)
                    changed = True
                    break

