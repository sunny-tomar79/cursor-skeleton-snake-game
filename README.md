# Cursor Skeletal Snake Game

A procedural cursor-steering snake game built with **Python** (`pygame-ce`) using distance-constrained spine segments, rib tapering, and two-bone inverse kinematics (IK) stepping limbs—plus a browser-playable canvas version hosted on GitHub Pages.

> **Play in Browser:** https://sunny-tomar79.github.io/cursor-skeleton-snake-game/

## Features
- **Cursor Steering & Slither Wave:** Smooth head tracking with chained segment constraints.
- **Procedural Skeleton & Limbs:** Tapered ribcage and 2-bone IK limbs with foot-lift stepping.
- **Arcade Loop:** Pulsing orbs, combo multiplier, tail growth, `R` to reset, `ESC` to quit.

## Run Locally (Windows / Python)
```bash
pip install -r requirements.txt
python cursor_skeleton_game.py
