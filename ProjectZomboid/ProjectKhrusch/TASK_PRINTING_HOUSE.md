# Task: a printing house

A job of its own for a second developer (Codex), on the branch `printing-house` from `main`. Begin when `TASK_RADIO_PLANT.md` is merged. Last changed: December 31, 2026.

It is complex 2 of `INDUSTRIAL_COURTYARDS.md` (paper, print, furniture, toys), with a floor plan that isn't symmetric: a tall press hall on one side, workshops stacked on the other.

Everything in `TASK_RADIO_PLANT.md` holds here too: what to read, whose files are whose, what the game wants, and when it is done. What differs:

- **Files:** `Tools/khrusch_printing.py`, `Tools/tile_printing.py` (tileset 61, `khrusch_printing_01`), `"printing house"` in `Tools/draw_place.py`.
- **The press hall** has columns 0 to 23 of the middle and is open from А up to the roof. Rotary presses two floors high stand in it, rolls of paper in front of them, and above it runs a crane (`tile_power.py` has one). One bridge crosses it on Г, another one on Е, at another place.
- **The workshops** have columns 24 to 48, a full floor on each level, with windows to the presses. From Е down to А: paper stores, typesetting with cases of type, binding, woodwork and upholstery, toys and mannequins for shop windows, a showroom with a furnished flat, and dispatch.
- **The furnished flat** in the showroom looks like an ordinary one from the block, but stands in the middle of a hall and has only two walls. That is the landmark of its floor.
- **Mannequins:** leave the places for them free and list the squares. Claude puts them in, because scripts move them.
- Newspapers, posters and book covers in pictures: no readable text, and nothing from real papers.
