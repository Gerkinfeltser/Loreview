# How Loreview works

Where its data comes from, your settings, other devices, and the command line. For using the page, see the [guide](GUIDE.md).

Loreview is two pieces: a page (`index.html`) and a small helper (`serve.py`, started by `loreview.bat`) that reads SkyrimNet's files for it. Both only read. The one file the helper writes is your own copy of its settings.

- [Finding SkyrimNet](#finding-skyrimnet)
- [Settings (config.yaml)](#settings-configyaml)
- [Where the data comes from](#where-the-data-comes-from)
- [In game](#in-game)
- [Other devices (LAN)](#other-devices-lan)
- [Command line](#command-line)
- [Files](#files)
- [Backlog](#backlog)

## Finding SkyrimNet

When it starts, the helper looks for SkyrimNet folders in this order (restart it after adding one):

1. The folders listed under `skyrimnet:` in your `config.yaml`.
2. Every MO2 instance's overwrite folder: a `ModOrganizer.ini` up to two folders deep on any local drive, or a global instance in `%LOCALAPPDATA%\ModOrganizer`.
3. The game's own `Data` folder (Vortex, manual installs).
4. Any `<drive>:\Modlists\*\overwrite` folder.

The one whose database was written most recently is the one being played, and *Live* reads it.

## Settings (config.yaml)

Your settings are `SKSE/Plugins/Loreview/config.yaml`, beside SkyrimNet's own folder. In MO2 that's in the overwrite folder. The `loreview.bat` window names it.

The helper copies the default there on its first run and reads your copy from then on, so updating the mod leaves your changes alone. Reload the page after editing. The page reads it only when `loreview.bat` serves the page. `skyrimnet:` is also read from the default next to `serve.py`.

```yaml
skyrimnet:                  # SkyrimNet folders the helper doesn't find by itself (restart the helper)
  - 'E:\MO2\overwrite\SKSE\Plugins\SkyrimNet'
lan: no                     # other devices (restart the helper): see "Other devices (LAN)"

hide:                       # lines to leave out: regular expressions, case-insensitive
  - 'continues the conversation\.?$'

memories: yes               # no = no 🧠 cards, markers or toggle
diary: yes                  # no = no 📔 cards, markers or toggle
omnisight: yes              # no = no 📷 cards, markers or toggle

column:                     # event groups shown as cards in the context column instead of the chat
  - label: IntelEngine      # toggle text (an emoji works)
    hue: 190                # card colour, 0-360
    types: '^(intel_.*|follower_recruited)$'   # event types (see serve.py --types)
  - label: PoliticalEngine
    hue: 42
    types: '^political_'
    # shown: no            # the toggle starts off
```

Keep patterns in single quotes. The reader understands a small part of YAML: `key: value`, lists of values, lists of maps, and `# comments` on their own lines or after a value.

## Where the data comes from

Paths are inside the SkyrimNet folder (for MO2, `overwrite/SKSE/Plugins/SkyrimNet`).

| Source | Used for |
|---|---|
| SkyrimNet's web API, `http://127.0.0.1:8080` (or `http://[::1]:8080`) | Live events, and the request log since the game started |
| `data/SkyrimNet-*.db` (opened read-only) | Playthroughs: events, memories, diaries, names, OmniSight records |
| `logs/conversation_log*.log`, `logs/_archive/` | History by real day |
| `logs/openrouter_input*.log`, `logs/openrouter_output*.log` | Prompts for older lines |
| `screenshots/omnisight/*.png` | OmniSight pictures |
| Save files (`.ess`): each MO2 profile's `saves` folder, or `Documents/My Games/Skyrim…/Saves` | 💾 saves (the header and screenshot only) |

Some PCs' SkyrimNet answers only on IPv6 (its dashboard opens at `localhost:8080` but not `127.0.0.1:8080`). The page tries both addresses.

In Live, the helper reads SkyrimNet's database at most every 30 seconds, and briefly. SkyrimNet can't save while anything reads its database, and gives up at once if it can't, so reading more often made it lose lines ("database is locked").

### What SkyrimNet doesn't keep

So the page can't show it:

- **Spoken audio.** The voice plays from memory and is never saved.
- **Older prompts.** Playthroughs keep the events, not the prompts behind them. Those live only in SkyrimNet's request log (in memory, while the game runs) and its `openrouter_input` log files. It keeps the last five or so and deletes the oldest as it starts a new one, so a day or two of heavy play can push a playthrough's prompts out for good. The reply logs last longer, but a prompt can't be rebuilt from them.
- **Older OmniSight pictures.** OmniSight keeps one picture per name (a person, or a place such as *Wilderness*, which is many places) and replaces it when it takes that name again. A place's card whose picture was retaken shows no picture and says when, rather than a picture of somewhere else. A person's or an item's still looks like itself, so theirs shows the newer picture, with its date.
- **Pictures of what NPCs saw (👁️).** SkyrimNet keeps only the latest one, in memory, and the prompt log drops the image. The page keeps the ones it sees while the live view is open.

## In game

Magelight UI opens its pages from the mod's own folder, and its rules for pages stop them from reading files or loading `localhost:8791`. So the in-game page asks the helper by address (`127.0.0.1:8791`), and the helper answers it because the request comes from Magelight's own browser (Ultralight). Websites can't pass for that browser, so they still get nothing.

The in-game page also reads SkyrimNet's live feed through the helper (`/sn/…`), because Magelight's pages can't reach SkyrimNet's IPv6 address themselves. The helper tries `127.0.0.1` and then `[::1]`, never through a system proxy, and its window says which one answered, or why neither did.

The helper's window also shows:

- *In-game view connected* (with what the in-game browser sent), the first time it asks.
- When it refuses a request from the in-game page.
- ⏱ How long each step of the first Live load took: when the events, lines and cards were in (seconds since the page opened), then how long the prompt log took.

## Other devices (LAN)

By default only this PC can open the page. `lan:` in your settings opens it to other devices at `http://<this PC's address>:8791/` (restart the helper):

| Setting | Who can open it |
|---|---|
| `lan: no` | This PC only (the default). `lan: 127.0.0.1` means the same. |
| `lan: tailscale` | Your own Tailscale devices, at this PC's 100.x address. |
| `lan: yes` | Every network this PC is on: your home network as well as Tailscale. |
| `lan: 192.168.1.20` | That one address of this PC. |

**Anyone who can reach that address can read your dialogue, memories and diaries.**

- A page opened from another device reaches SkyrimNet through the helper (`/sn/…`), since SkyrimNet answers only on this PC. Only the read-only calls the page makes go through: the event feed, the request log, and OmniSight's current scene and its picture.
- Open it by the address, not by the PC's Tailscale name. Names other than `localhost` are refused, so a website can't reach the helper by pointing its own name at your PC.
- `lan: tailscale` finds this PC's Tailscale address when the helper starts. Started before Tailscale connects (just after a reboot, say), it stays on this PC and says so until restarted. When an address can't be used, the window says why.

## Command line

`loreview.bat` runs `python serve.py`. If Python is missing or the helper stops with an error, its window stays open to say why.

| Command | What it does |
|---|---|
| `python serve.py` | Start the helper and open the page |
| `python serve.py <SkyrimNet folder>` | Read only that folder |
| `python serve.py --no-browser` | Don't open a browser tab |
| `python serve.py --check` | Self-test against this PC's SkyrimNet data |
| `python serve.py --types` | List every event type with counts, for `column:` patterns |
| `python serve.py --package` | Make the mod zip, `dist/Loreview-<version>.zip` |

**Opening `index.html` from disk** also works for the live game, but without history, memories, older prompts or your settings. The page says so where those would be. `?host=http://…:8080` points it at another SkyrimNet server.

**From the source:** `git clone`, then `python serve.py`. `main` is the newest release. `python serve.py --package` builds the mod zip. Releases before v0.2.0 have only the source zip.

## Files

| File | What it is |
|---|---|
| `index.html` | The page: markup, style and script in one file |
| `serve.py` | The helper: Python standard library only, read-only except for your settings copy |
| `loreview.bat` | Double-click launcher |
| `config.yaml` | The default settings (`config.default.yaml` in the mod) |
| `icon.png` | The icon in Magelight's mod list |
| `CHANGELOG.md` | What changed, by version |
| `LICENSE` | MIT. The line icons are [Lucide](https://lucide.dev)'s (ISC licence). |

In the mod zip: `loreview.bat` at the top, the helper and page in `SKSE/Plugins/Loreview/`, and the in-game view in `Magelight/Loreview/`.

The helper listens on 127.0.0.1 only (all addresses with `lan: yes`; 127.0.0.1 plus one address with `lan: tailscale` or an IP), and answers only requests addressed to `localhost`, or to an IP address with `lan` on.

## Backlog

Not built yet:

- **Keep the prompt logs:** the helper keeps its own compressed copy of each `openrouter_input` log before SkyrimNet deletes it, so older lines keep their prompts.
- **🧾 for any mod's requests:** a general match from a mod's events to the requests it made, like Narrative Engine's and IntelEngine's.
- **📱 Phone screens:** a layout for a narrow window (opened over `lan`): the context column at full width, 🗂️ switching between the two, and popups that fit. Untested on phones; tablets work as on a PC.
- **🎮 A present-focused in-game view:** an easy mode for Magelight that swaps the chat history for the prompt view of the latest reply, with 🏷️ sections picked for you. Suggested by Gon on Discord.
- **Live through loreview.bat:** Live's first load read from SkyrimNet's database in one request, instead of 100 events at a time over its API, for a whole long playthrough in the browser.
- **In-game Live without loreview.bat:** memories, diaries and OmniSight from SkyrimNet's own API, so the in-game page needs the helper only for History, saves and older prompts. It would also mean Loreview never opens the database during play.
- **Start loreview.bat from in game:** Magelight has no way for a mod to start a program yet; asked its author.
