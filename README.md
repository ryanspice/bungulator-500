# The BUNGULATOR 500

**Marble racing where Twitch, Kick and YouTube chat race in one heat — one giveaway across all three, no player cap.**

Fan-made, self-hosted, no subscriptions. Built after "the Bungulator 500" came up on stream — the
engine is called **Orbit Drop**; everything ships local and runs from a laptop.

**[▶ 60-second showcase](https://github.com/ryanspice/bungulator-500/releases/latest)** ·
**[Play the single-file demo](demo/index.html)** (download and open — no install) ·
**[Streamer checklist](STREAMER.md)**

---

## Highlights

| | |
|---|---|
| **Three chats, one race** | `!play` from Twitch, Kick or YouTube joins the same lobby. Entries are counted once per platform account, and the demo has tested 603 racers in a single heat. |
| **No artificial cap** | Entrant count is whatever your machine can render. 120-marble packs are routine; the classic look and skinned "avatar balls" both stay readable. |
| **Real course physics** | Banking and elevation push the marbles around. Boost pads, brake strips, bumpers, banana-throwing monkeys, rare jump ramps that can fling a ball off track — with auto-recovery. |
| **Randomised courses** | Same angled opening straight, then fresh turns, hills and scenery each lobby. Six track-name cards to pick (or type your own) — hidden on stream until you choose. |
| **Seven cameras + Director** | Chase, aerial, sweep, grandstand, overhead, finish and an auto-cutting Director. Standings and name labels follow what the camera can see. |
| **Meanut** | A dancing peanut mascot with 40+ pixel-art frames: idles, lead-change jumps, panic on slips, and a victory routine — 5-second orbit on the winner, then the podium pops up and she blows a kiss. |
| **Giveaways** | Open a prize, let the race or a random draw pick the winner, `!claim` verifies the winning platform account, redraws exclude previous winners, and pending winners survive a crash. |
| **Show modes** | Endless loop (finish wraps to `LAP 2 / LOOP`), avatar marbles, chat clouds floating on the screen edges, gold shout-out banners for cheers / super chats / raids / subs. |
| **Broadcast styling** | Sunset / Lagoon / Candy palettes, sponsor name on the top strip and gates, custom track title, spark and speed-trail effects — all live from the control room, never touching race odds. |
| **Career points** | Four quarter-checkpoints = 10 points each, every coin = 1 point, per platform account, persisted in a local `wins.db`. Points never affect speed or prize odds. |
| **Native + OBS** | The race renders in a native Rust/GPUI window at 60fps (pixel-art Mode-7 style) that OBS captures cleanly, plus an HTML feed and a Svelte control panel. A GPUI standings tower is included. |

## Quick start (Windows)

| Launch | What opens |
|---|---|
| **[Play.cmd](Play.cmd)** | Streamer mode: native race window + control room at `http://127.0.0.1:8766/` |
| **[Arcade.pyw](Arcade.pyw)** | Pure native arcade — no browser, no menus |
| **[Browser.cmd](Browser.cmd)** | Browser-hosted version (also the OBS browser source at `/site`, `/?obs`) |
| **[demo/index.html](demo/index.html)** | The shareable standalone demo — double-click, races in ~13 s |
| **[Tower.cmd](Tower.cmd)** | GPUI live standings tower |
| **[RaceFeed.cmd](RaceFeed.cmd)** | Race feed window only |

First run builds the native renderer (Rust, one-time). Everything is local; nothing phones home.

## Streamer setup (short version)

1. Install [Streamer.bot](https://docs.streamer.bot/), connect Twitch / YouTube / Kick, and start its
   WebSocket server on `127.0.0.1:8080` (optional password: `STREAMERBOT_PASSWORD`).
2. Run **Play.cmd**, open the control room, and check the **Quick connect** card.
3. In OBS capture the **Orbit Drop – Race Feed** window (client area) — or use the browser feed.
4. Under **Broadcast settings → Entries** pick All-three / Twitch-only / YouTube-only / Kick-only
   *before* viewers join (the first entry locks it). For Twitch simulcasts use Twitch-only entries —
   see [Twitch's simulcast guidelines](https://help.twitch.tv/s/article/simulcasting-guidelines).
5. Pick a track name, theme and sponsor; open a giveaway or start a heat.

The full pre-flight list — giveaway rules, disclosures, music licensing, privacy and launch-day
checks — lives in **[STREAMER.md](STREAMER.md)**. The marketing site, how-to guide and FAQ are in
[`website/`](website/) and served at `/site`, `/guide` and `/faq` while the host runs.

## Develop

Requirements: **Python 3.12+**, **Node 20+** (control panel), **Rust toolchain** (native renderer).

```bash
pip install aiohttp websockets pillow     # host + tooling
pip install playwright                    # only for the browser-based tests
node build-panel.mjs                      # rebuild the Svelte control panel
Native.cmd                                # build native/src/bin/race.rs -> race.exe
```

Run the tests (15 suites: race physics, fairness, giveaways, coins, cameras, native smoke, demo):

```bash
python test_game.py && python test_features.py && python test_fairness.py
python test_native.py && python test_native_race.py   # open a window; close the host first
```

| Path | What it is |
|---|---|
| `game.py` | Race engine, chat bridge, giveaways, WebSocket feed, HTTP host |
| `index.html` | Browser race view + streamer control room |
| `native/` | Rust/GPUI renderers (`race.rs` race feed, `main.rs` standings tower) |
| `Broadcast.svelte`, `build-panel.mjs` | Svelte broadcast settings panel |
| `meanut.py`, `meanut.json` | Meanut sprite art and animations |
| `demo/index.html` | Standalone shareable demo |
| `website/` | Marketing site, guide and FAQ |
| `test_*.py` | Test suites |

## Status & limits

- **Live platform chat is wired through Streamer.bot but untested against live channels** — the
  bundled simulator is what the tests use. Do a private test round before going live.
- Demo racers are fictional and never enter real giveaways. One person can still hold accounts on
  multiple platforms; entries are per platform account.
- `wins.db` (SQLite) holds career points and win counts locally — keep it private and backed up.
- Contest law, eligibility and prize terms are the streamer's responsibility (see STREAMER.md).
- This is a fan-made concept. Not affiliated with TheBurntPeanut, Twitch, YouTube or Kick.

## Credits

Built with GPUI, Svelte, aiohttp and a lot of pixel marbles. Optional music credits and licenses are
listed in [STREAMER.md](STREAMER.md).
