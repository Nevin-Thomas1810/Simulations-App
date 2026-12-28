import sys
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
import os

# Get the directory where main.py lives
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SIMULATIONS = [
    {
        "name": "Galaxy Collision",
        "filename": os.path.join(BASE_DIR, "simulations", "galaxy_collision.py"),
        "description": "Two galaxies collide under gravity"
    },
    {
        "name": "Black Hole",
        "filename": os.path.join(BASE_DIR, "simulations", "black_hole.py"),
        "description": "Accretion disk around a black hole"
    },
    {
        "name": "Man Hitting Tree",
        "filename": os.path.join(BASE_DIR, "simulations", "man_hitting_tree.py"),
        "description": "Physics impact with debris"
    }
]

def run_simulation(sim):
    filepath = sim["filename"]

    if not os.path.exists(filepath):
        if messagebox.askyesno(
            "Create Module",
            f"{sim['name']} not found.\nCreate a basic version at:\n{filepath}"
        ):
            create_basic_simulation(filepath)
        else:
            return

    # Use Popen instead of run so the GUI doesn't freeze
    try:
        subprocess.Popen([sys.executable, filepath])
    except Exception as e:
        messagebox.showerror("Error", f"Failed to run:\n{e}")

def create_basic_simulation(filepath):
    import pathlib

    pathlib.Path(filepath).parent.mkdir(parents=True, exist_ok=True)

    code = '''#!/usr/bin/env python3
import pygame
import numpy as np
import sys

def main():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((0, 0, 0))
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
'''
    pathlib.Path(filepath).write_text(code.strip())
    # Now try running it again
    run_simulation({"name": os.path.basename(filepath).replace(".py", ""), "filename": filepath})

root = tk.Tk()
root.title("Simulation Runner")
root.geometry("400x500")

ttk.Label(root, text="Select Simulation", font=("Helvetica", 14)).pack(pady=20)

frame = ttk.Frame(root, padding=20)
frame.pack(fill="both", expand=True)

for sim in SIMULATIONS:
    btn = ttk.Button(
        frame,
        text=sim["name"],
        width=30,
        command=lambda s=sim: run_simulation(s)
    )
    btn.pack(pady=5, fill="x")

# Add a status label at bottom
status = tk.Label(root, text="Click a simulation to launch", font=("Helvetica", 8), fg="gray")
status.pack(side="bottom", pady=10)

root.mainloop()