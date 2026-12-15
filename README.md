# Structural Collapse

A Project Zomboid Build 42 mod. When nothing is left holding an upper floor up, that floor and everything above it come down one level, keeping their shape.

## What it does

- **Supports:** walls (door and window frames, garage and truck doors included), pillars and stairs on the level below. An upper floor with its walls and pillars is one structure; one support left anywhere under it holds the whole thing.
- **Collapse:** the structure drops one level, with every level above it. The landing floor stays and the one below breaks (with its materials). Overlapping furniture moves to the nearest free tile without crossing walls, or breaks and drops its contents and materials.
- **Under it:** players are hit on the head (helmets reduce it), zombies are killed (health -3.7: all on normal and fragile toughness, about 99% on random, about two thirds on tough; the rest are knocked down), animals are hurt, vehicles lose part condition. Corpses and items fall with the floor; a car on an upper floor falls when the floor goes.
- **Roofs:** a roof layer with no wall, floor, ceiling or roof under it drops one level. The bare roof frames of half-built houses (timber trusses and the beams between them) count as roof.
- **Free-standing and hanging objects:** street light heads, sign tops, billboards, tanks and lattice towers fall when what they stand on is removed (pieces of one object fall together). Grass is nothing to stand on. Ceiling lights and other hanging objects fall when what they hang on goes.
- **Utility poles:** sledging the foot of a wooden utility pole brings the pole down one level with the street lamp and straps on it (a fence it stands in does not hold it), and breaks the wires hanging on it (some `Base.ElectricWire` drops). A high-voltage pylon stands while any of its 12 legs is left; when the last one goes the tower falls and its lines break.
- **Dismantled floor tiles:** what stood on the tile falls, and a part of the floor cut off from every support comes down.
- **Dismantle roofs:** right-click a roof piece on your own level and choose *Dismantle roof* (needs a hammer). Drops by roof kind (from the roof sheets): shingles give `Base.Nails` 50%, `Base.Plank` 20%, `Base.UnusableWood` 20%; wooden boards nails 50%, planks 30%; sheet metal `Base.SmallSheetMetal` 40%, `Base.ScrapMetal` 30%; flat roofs and trims unusable wood 20%. +3% per level of Carpentry (Metalworking for metal), at most 95%.
- Big collapses run over several ticks (2 ms per tick), starting next to the removed support. A collapse cut off by saving finishes after loading.

Checks happen only when an object is removed (no timed scans).

## Install

- Steam Workshop: https://steamcommunity.com/sharedfiles/filedetails/?id=3837209498
- Manual: copy `Contents/mods/StructuralCollapse` into `%USERPROFILE%\Zomboid\mods\`.

## Compatibility

- Lua only, no vanilla files replaced. The collapse (`media/lua/server`) runs where the world is simulated: single player, or the server in multiplayer. The roof menu is in `media/lua/client`, the dismantle action in `media/lua/shared`.
- Multiplayer: works (checked in play). Since 1.2.2 a car on a falling floor also falls in multiplayer: the server lets the nearest player's game (within 30 squares) simulate the fall, or moves the car down itself and tells the clients (`media/lua/client/StructuralCollapse_CarDown.lua`). Checked on a hosted server (build 42.23.0, 48 checks, 0 FAIL); the other automated tests are single player.
- Safe to add to an existing save: vanilla buildings only move when you remove their supports. Removing the mod keeps what already came down where it is (emptied upper squares count as indoor rooms again after loading).
- Checked on build 42.23.0 (single player, 186 checks, 0 FAIL; hosted multiplayer car drop, 48 checks, 0 FAIL; 2026-12-15). Vanilla code it relies on: `vanilla-deps.txt`.

## Testing

In-game tests use [PZTestHarness](../PZTestHarness): `bash ../PZTestHarness/pzt live` from this folder runs every scene (`tests/StructuralCollapse_Test.lua`) in one client. The save round trip uses two runs:

```
PZT_STEPS="wait 120;lua StructuralCollapseTest.persistStart();wait 40" bash ../PZTestHarness/pzt run
PZT_STEPS="wait 120;wait 300;lua StructuralCollapseTest.persistCheck()" bash ../PZTestHarness/pzt run KEEP_SAVE=1
```

`tools/mapcheck` holds the offline map check (rules applied to the whole vanilla map). The multiplayer car drop is tested on a hosted server from `../_mptest` (scenarios `sc`, `scfar`, `scmid`, `scmid60`).

## Changes

- 1.2.2: a car on a floor that falls now also comes down in multiplayer (1.2.1 only woke its physics, which a server does not run).

## Support

If this mod helps you, you can support it via [Ko-fi](https://ko-fi.com/talkinghands2285) or [PayPal](https://www.paypal.com/paypalme/TalkingHands619/3). It's optional; every feature stays free.

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/talkinghands2285)
