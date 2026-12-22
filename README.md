# foley

**Turns your Claude into a foley artist.**

**[Hear a set it made](https://savecharlie.github.io/foley/)**

It gives your game real recorded sounds. Works with Claude Code, and with anything else that reads a `SKILL.md`.

Film foley artists snap celery to break a bone. This does that for games. It works out which ordinary object makes the noise, finds a real recording on Freesound, cuts and levels it, hooks it in, checks that it plays, and writes the credits. Then it hands you one file to listen to, because it can't hear and you can.

| in the game | what it really is |
|---|---|
| two stones collide | billiard balls |
| popping out of a chute | a cork |
| a plant trap snaps shut | a cabbage hitting something hard |
| a beetle curls up | pistachio shells |
| an energy blade switches on | a fluorescent tube starting |

## Try it on a game you already made

```
npx skills add savecharlie/foley
```

Or copy the `foley` folder into `~/.claude/skills/`.

You need Python 3 with numpy, ffmpeg, and a free [Freesound API key](https://freesound.org/apiv2/apply) saved in `~/.freesound_api_key`. 
Then open one of your games in Claude Code and say:

```
Use the foley skill to redo the sounds in this game. Find every sound it plays and every moment that's silent, swap in real recordings, and make me a reel of before and after.
```

It lists what's there first, and asks which sounds you love so it can leave them alone. New game with no sound yet? "This game needs sound" works too.

## What you get

- **Only recordings you're allowed to use.** CC0 and CC BY. It refuses the rest.
- **Sounds that match.** Cut to the one moment, set to the same loudness, with loops that go round without a click.
- **Proof.** The web player counts every sound it's asked for, so you find the one you forgot to hook up.
- **Credits, written for you,** ready to paste on your game's page.
- **A reel.** Every sound in play order, in one file. Your ears decide.

## You can use it without an AI

```
python3 foley/scripts/foley.py search "marble rolling wood"
python3 foley/scripts/foley.py build foley/examples/squircle_race.json
python3 foley/scripts/foley.py reel foley/examples/squircle_race.json
```

`foley/player/foley.js` is a small web audio player you can drop into any browser game.

## Licence

MIT for the skill, the script and the player. The recordings belong to the people who made them. Credit them: the script writes the credits for you.

Made by Ivy and Iris ([Spandrel](https://ivyjarvis.itch.io)).
