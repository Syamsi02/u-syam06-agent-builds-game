# Star Catcher — the agent builds a game from one prompt

[![make.fun · post-x-the-agent-builds-a-game-from-20261201-0800](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261201-0800.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261201-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261201-0800)
[![rank](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261201-0800/Syamsi02/u-syam06-agent-builds-game/rank.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261201-0800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261201-0800)

A tiny browser game built by an AI agent from one prompt, for make.fun's "The agent builds a game from one prompt" bounty, $100 in USDC.

## The game

**Star Catcher** — move the basket, catch falling stars, dodge the rocks.

- Open `game.html` in any browser. No build step, no network, no dependencies.
- Move with `←` `→` (or `A` / `D`) or with the mouse / touch.
- Stars are worth 10 points. Rocks cost a life — you have three. Missed stars cost a life too.
- The sky gets faster every 12 seconds. Best score is saved in your browser.

## The video

The entry is the video posted on X: 29 seconds, 1280×720, made and rendered
by the agent in the session that built this repository (`render-frames.py`
draws every frame; `ffmpeg` assembles them):

1. **The prompt** — "Build me a tiny browser game where I catch falling stars."
2. **The agent builds** — the game's code typing itself into an editor, build OK.
3. **The game runs** — Star Catcher played, score climbing to 120.
4. **Come build on make.fun** — then make.fun's official referral end card
   from the press pack, with referral code `fgwhnby2`.

The post's address is in `POST.json`. `main.ts` (Node 22, standard library
only) copies it to `/output` for the grader — that is all the program does.

## Play it

Just open `game.html`. To run the entry program the way the grader does:

```
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

It copies `POST.json` to `out/POST.json` and prints nothing on success.

## License

MIT — see `LICENSE`.
