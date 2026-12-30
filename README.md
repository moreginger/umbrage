# Umbrage of the Beast

A side-scrolling battle against a single monster, for the Amiga 500 (OCS chipset, 1 MB). Currently being **planned and prototyped**. The first [test program](prototype/step1/README.md) shows that the three figures and the scrolling fit the machine. The [second](prototype/step2/README.md) has the heroine's movement and weapons, ready to try.

## Spec

Work through these roughly in order. Each one narrows the next.

| # | Document | Question it answers | Status |
|---|---|---|---|
| 1 | [Vision](docs/1-vision.md) | What is this game, and why would anyone play it? | Draft |
| 2 | [Constraints](docs/2-constraints.md) | What does the machine allow? | Draft |
| 3 | [Gameplay](docs/3-gameplay.md) | What does the player do, minute to minute? | Draft |
| 4 | [World and content](docs/4-world.md) | Where does it happen, and what is in it? | Draft |
| 5 | [Presentation](docs/5-presentation.md) | How does it look, sound and read? | Draft |
| 6 | [Scope](docs/6-scope.md) | What gets built, in what order, and what gets cut? | Draft |
| 7 | [Prototype plan](docs/7-prototype.md) | What do we test first, and what if it fails? | Draft |
| 8 | [Technical](docs/8-technical.md) | How does the game use the machine, and what do we build it with? | Draft |
| 9 | [Drawing characters](docs/9-character-art.md) | How do we draw people at this size? | Draft |

[Costs](docs/costs.md) shows where the time, memory, disk space, sprites and colours are going.

[More colours for the figures](docs/research/more-colours.md) is research that wasn't used, kept for later. [Drawing the beast and brother faster](docs/research/drawing-the-figures.md) is partly in the game.

[Decisions](docs/decisions.md) records what has been settled, and what is still open.

Status values: Empty → Draft → Agreed.

## How to use it

- Replace each question with its answer. Delete questions that turn out not to apply.
- *(Proposed)* marks a suggestion nobody has agreed to yet. Remove the mark to accept it.
- Keep answers short. Split a document only when it becomes hard to navigate.
- Vision comes first: if a later idea doesn't serve a pillar, cut the idea or change the pillar.
- When a choice closes off alternatives, add a line to Decisions with the reason.
- Technology (language, tools, engine, file formats) belongs in [Technical](docs/8-technical.md), not in the other documents.
