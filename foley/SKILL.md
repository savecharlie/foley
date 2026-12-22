---
name: foley
description: Give a game real recorded sounds, or redo the ones it has. Use when someone asks to redo, replace or improve a game's sounds, when a game, prototype or jam entry is silent, when someone asks for sound effects, sfx, foley or audio, when a sound feels wrong, or whenever a new mechanic, creature, tool or button is added (it isn't finished until it has its sound). Hunts Freesound for CC0 and CC BY recordings of ordinary objects, cuts and levels them, hooks them into the game, proves each one fires, writes the credits, and makes a reel for a person to listen to. Never synthesizes unless nothing real can be found.
---

# Foley

Film foley artists don't record a bone breaking. They snap celery. This skill does that for games: name the ordinary object that makes the noise, find a real recording of it, cut it down to the one moment you need, and check that it plays.

You can't hear. Everything here is built around that: measure what can be measured, look at what can be looked at, and give a person a reel for the rest. Their ear decides.

## Setup

- `python3` with `numpy`, and `ffmpeg`.
- A free Freesound API key from https://freesound.org/apiv2/apply, in `~/.freesound_api_key` or `$FREESOUND_API_KEY`. Never print it or put it in a game file.

## The rules

1. **Real recordings, not synthesis.** Synthesized effects are fast and they sound like it. Use one only when nothing real can be found, and say so.
2. **CC0 or CC BY only.** No NonCommercial, no NoDerivatives, no "royalty free" without a written licence. The script refuses the rest.
3. **Don't copy a signature sound** from a film or another game.
4. **Don't play sounds through someone's speakers without asking.** Send a file.
5. **Say what nobody has heard yet.** "It fires" and "it sounds good" are different claims, and you can only make the first one.

## The steps

### 1. List the moments, in order

Play the game in your head from the first tap. For each moment write down what makes that noise **in the real world**. Not "enemy trap snaps" but "a wet, fibrous clap". Timing counts too: a bite, a chew and a spit are three beats, not one.

Don't forget: landing, the thing that loops while you move, the countdown, winning, and *not* winning.

### 2. Hunt for the object, not the game thing

Nobody has uploaded "flytrap snap". Somebody has uploaded a cabbage hitting a door frame. These have worked:

| in the game | what to look for |
|---|---|
| a plant trap snapping shut | a cabbage hit on something hard |
| cutting a stalk, breaking a bone | celery snapped |
| biting something unripe | a green apple |
| a beetle curling up, a shell cracking | pistachio shells |
| a sprout pushing up | lettuce pulled over a stretched balloon |
| a light or energy blade starting | a fluorescent tube starting |
| into the inventory | a leather holster |
| a conveyor or a sliding tray | a roller conveyor with a cardboard box pushed along it |
| a stone rolling | a marble rolling on wood |
| riding metal rails | a marble circling in a metal cup |
| two pieces colliding | billiard balls |
| popping out of a tube | a cork |
| a gate dropping | a wooden door latch |
| a seed or pebble landing | a rock hitting dirt, high-passed so it turns small |

Search two or three words at a time:

```
python3 scripts/foley.py search "marble rolling wood" --max 40
```

No good results means the wrong object, not a longer search. Ask what else makes that noise.

Take **two to four takes** of anything that repeats, so it never plays the same file twice running. For one machine or one creature, use a single recordist for the whole family: it will sound like one thing.

### 3. Cut and level

Write a `sounds.json` (see `examples/squircle_race.json`), then:

```
python3 scripts/foley.py build sounds.json
python3 scripts/foley.py look sounds.json
```

For each sound: `id`, `seconds`, `db` (how loud the loudest 50 ms should be), `highpass` in Hz, `use`, and optionally `event` (which noise in the recording, counting from 0). Loops go under `loops`: the script finds the steadiest stretch and melts its end into its start.

Levels to start from: things you do -19, collisions and rewards -15 to -17, landings -23, loops -22 to -24. Raise `highpass` to make something sound smaller. Phones and headsets play very little below 150 Hz, so a sound that lives down there will vanish.

Then open the `look.png` it made. Each sound should be a bright left edge that fades to the right. Two bright edges means a second noise got in. An even smear across a "click" means you cut a hiss. Speech looks like stacked wavy lines: cut around it.

### 4. Hook them in

`player/foley.js` is a small web player with no dependencies: takes that go round, loops with changing pitch and loudness, a limiter, mute. Its first lines show how to use it. For other engines, copy the idea.

- **Phones play nothing until the first touch.** Give the game a tap to start, and unlock sound inside that tap. A countdown that runs by itself on page load will be silent.
- Tie loudness and pitch to something real: how hard it hit, how fast it's going.
- Sounds from far away are quieter. Sounds the player causes come first.
- A sound that can fire every frame needs a shortest gap, about 0.09 s.

### 5. Prove every one fires

Run a real game in a headless browser with real taps, then read `sfx.heard`. A name that's missing is a hook you forgot. A name with hundreds is firing every frame. This finds more bugs than anything else here.

### 6. Send the reel

```
python3 scripts/foley.py reel sounds.json
```

One file, every sound in the order it happens in play, at game loudness. Write the order in the message. Ask what's wrong, not whether it's good. When they say "that one", change that one and leave the rest alone.

### 7. Credit people

`build` writes `SOURCES.md` (keep it with the game) and `CREDITS.txt` (paste it on the game's page). CC BY recordists **must** be credited somewhere players can see. Thank the CC0 ones too.

## Redoing a game that already has sound

1. **Find every sound it plays now.** Search the code for audio files, `play(` calls, oscillators and synth libraries, and list each one: what triggers it, which file or synth, and what it's supposed to be. Then list the moments that are silent. Show the person this list before changing anything, and ask which ones they love. Those stay.
2. **Keep the hooks, change the sounds.** The timing already works. Give the new files the old names where you can, or change the one line that plays each synth.
3. **Match the old loudness first.** Measure the old files and use their levels as your `db`, so the mix doesn't lurch. Then fix the ones that were wrong.
4. **Never overwrite the originals.** Put the new set in its own folder and keep the old one until the person says so.
5. **Make a before and after reel:** old, new, old, new, in play order. That's how they'll decide.

## Things that went wrong, so they don't have to again

- **A recording that already holds the next beat plays it twice.** A bite cut from a clip that goes on chewing, followed by your chew sound.
- **A very short click can't be made loud.** It hits the ceiling first. The script tells you. Choose a longer hit.
- **The files are Freesound's previews**, slightly compressed. Fine for a game. The originals need you to log in on the site.
- **A big source on a small thing sounds silly.** A ship's cargo rollers under a toy conveyor.
- **Borrowing a sound "for now" is a debt.** Write it down or it ships.
- **Renaming a variable can silence a sound with no error.** Run step 5 again after any refactor.
- **Guessed levels are usually wrong.** Footsteps once came out 15 dB under the wind. Measure against something that's always playing.
