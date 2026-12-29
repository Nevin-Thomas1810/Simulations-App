import math

import numpy as np

from engine import Body, World, step

def total_energy(world):
    e = 0.0
    bodies = world.bodies
    for i, b in enumerate(bodies):
        e += 0.5 * b.mass * float(np.dot(b.velocity, b.velocity))
        for j in range(i + 1, len(bodies)):
            c = bodies[j]
            e -= world.G * b.mass * c.mass / np.linalg.norm(c.position - b.position)

    return e

def total_momentum(world):
    return sum((b.mass * b.velocity for b in world.bodies), np.zeros(2))

def test_circular_orbit_is_stable():
    G = 1.0
    M, m, r = 1_000_000.0, 1.0, 100.0
    v = math.sqrt((G * M / r))
    world = World(
        bodies=[
            Body(0, M, [0.0, 0.0], [0.0, 0.0], 10.0, collidable = False, name="Star"),
            Body(1, m, [r,0.0], [0.0, v], 1.0, collidable=False, name="Planet"),
        ],
        G=G, softening=0.01, dt=0.005,
    )

    e0 = total_energy(world)
    period = 2 * math.pi * r / v
    steps = int(round(2 * period / world.dt))

    radii = []
    for _ in range(steps):
        step(world)
        radii.append(np.linalg.norm(world.bodies[1].position - world.bodies[0].position))

    drift = abs((total_energy(world) - e0) / e0)
    print(f"orbit: r {min(radii):.4f}..{max(radii):.4f} (mean {np.mean(radii):.4f}), "
          f"energy drift {drift:.2e}")

    assert max(radii) / min(radii) < 1.02, "orbit radius is changing too much"
    assert drift < 1e-3, f"energy drifted: {drift:.2e}"

def test_merge_conserves_mass_and_momentum():
    world = World(G=0.0, softening=0.0, dt=0.01)
    b1 = Body(0, 3.0, [0.0, 0.0], [1.0, 0.0], 5.0)
    b2 = Body(1, 5.0, [1.0, 0.0], [-2.0, 0.5], 5.0)
    world.bodies = [b1, b2]

    p_before = total_momentum(world)
    step(world)

    assert len(world.bodies) == 1, "overlapping bodies should merge"
    b = world.bodies[0]
    assert abs(b.mass - 8.0) < 1e-9, f"merged mass wrong: {b.mass}"
    assert np.allclose(b.mass *b.velocity, p_before, atol=1e-9), "momentum not conserved"
    print(f"merge OK: mass {b.mass}, radius {b.radius:.3f}")

def test_no_false_merge():
    world = World(G=0.0, softening=0.0, dt=0.01)
    b1 = Body(0, 1.0, [0.0, 0.0], [0.0,0.0], 1.0)
    b2 = Body(1, 1.0, [100.0, 0.0], [0.0, 0.0], 1.0)
    world.bodies = [b1, b2]
    step(world)
    assert len(world.bodies) == 2
    print("no false merge OK")

def test_momentum_conserved_in_free_fall():
    world = World(G= 1.0,softening=0.1,dt=0.01)
    b1 = Body(0, 1.0, [0.0,0.0], [0.0,0.0], 1.0)
    b2 = Body(1, 3.0, [20.0, 0.0], [0.0, 0.0], 2.0)
    world.bodies = [b1, b2]

    p0 = total_momentum(world)
    for _ in range(1000):
        step(world)
    p1 = total_momentum(world)

    print(f"free fall: COM moved {np.linalg.norm(p1):.2e}")
    assert np.linalg.norm(p1-p0) < 1e-9, "momentum not conserved"
    assert np.linalg.norm(b1.position) < 20.0, "bodies should have moved together"

if __name__ == "__main__":
    test_circular_orbit_is_stable()
    test_merge_conserves_mass_and_momentum()
    test_no_false_merge()
    test_momentum_conserved_in_free_fall()
    print("all engines tests passed")


