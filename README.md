# 📜 Loreview · for SkyrimNet

A cleaner way to read what SkyrimNet's NPCs say, think and remember, in your browser or over the game. Click any line to see the AI prompt that wrote it.

An unofficial add-on, not made by the SkyrimNet team. It's alpha software: expect rough edges.

![The chat on the left, with the player's turns striped in blue beside Fridda's and Jenassa's replies; on the right, the context column's cards (memories, a folded card of undone play, two views of the tavern), each joined to its chat line by a dashed connector](media/context-column.jpg)

## What you get

- **Chat:** every line NPCs said and thought, one box per turn in the speaker's colour, with narration, actions and arrivals in new places.
- **Context column:** memories, diaries, OmniSight pictures, what NPCs saw, your saves and other mods' events, each next to the chat line it belongs to.
- **Prompts:** click a line or a card to see the AI request and reply behind it.
- **History:** the live game, any older playthrough, or any day of the conversation log.
- **Filter:** by NPC name or any words, in both columns. Pick an NPC to see what they were around for.
- **Timeline:** the whole playthrough by place, with day and night. Click to jump.
- **In game:** the same page over the game, with F7.
- **Read-only:** it never writes to the game, SkyrimNet or its files. The only file it writes is your own copy of its settings.

![A line's popup: the NPC's thought and line at the top, and below them the request that produced them, with the model, the time and how much was cached; a list of the prompt's 32 sections](media/prompt-panel.jpg)

## Install

1. **Install [Python 3](https://www.python.org/downloads/).** On Windows, tick **Add python.exe to PATH** on the installer's first screen. Nothing else is needed.
2. **Install the mod.** Download `Loreview-<version>.zip` from the [Releases page](https://github.com/Gerkinfeltser/Loreview/releases). Drag it into MO2 (or onto Vortex's Mods page) and enable it.
3. **Play with SkyrimNet once,** so it has some data to show.

Updating: install the new zip over the old one (MO2: *Replace*). Your settings stay where they are.

## Start it

Double-click **`loreview.bat`** at the top of the mod's folder. In MO2, right-click the mod and pick *Open in Explorer*. With Vortex, it's in Skyrim's `Data` folder.

It opens the page in your browser at <http://localhost:8791/>. Keep its window open while you play. Press any key in it, or close it, to stop Loreview.

## In game

You need [Magelight UI](https://github.com/Severause/MagelightUI) 1.9.0 or newer.

- Press **F7** to open Loreview over the game. The game pauses while it's open. F7 or Esc closes it.
- With Magelight 1.11.0 or newer, Loreview is also in Magelight's mod list (Page Up).
- Keep `loreview.bat` running for history, memories, pictures and your settings. Without it, the in-game page shows only the live game. It tells you where `loreview.bat` is, with 📋 to copy the path, and reloads by itself once you start it.

To use another key, see [In game](https://github.com/Gerkinfeltser/Loreview/blob/main/docs/GUIDE.md#in-game) in the guide.

## Troubleshooting

**"Python was not found", or the Microsoft Store opens.** Python isn't installed, or isn't on PATH. Install it again with *Add python.exe to PATH* ticked, then open a new window.

**It says "no game running" while you play.** Hover the warning: the bottom line shows the last error. Check that SkyrimNet's dashboard opens at <http://localhost:8080/>. The `loreview.bat` window also says whether it can reach SkyrimNet.

**It doesn't find my SkyrimNet folder.** Add the folder under `skyrimnet:` in your `config.yaml` and restart `loreview.bat`. See [Settings](https://github.com/Gerkinfeltser/Loreview/blob/main/docs/HOW_IT_WORKS.md#settings-configyaml).

**A line has no prompt.** Only text the AI wrote has one, and SkyrimNet deletes its older prompt logs as you play, often after a day or so. The popup says which case it is. See [When there's no prompt](https://github.com/Gerkinfeltser/Loreview/blob/main/docs/GUIDE.md#when-theres-no-prompt).

**SkyrimNet's log says "database is locked while executing COMMIT".** SkyrimNet couldn't save a line or memory because something was reading its database at that moment, and it gives up at once instead of waiting. Before 0.3.6, Loreview read the database often enough to cause this regularly. Now it reads at most every 30 seconds, so it should be rare, but it can still happen once in a while, and other tools reading the database can cause it too. The full fix is on SkyrimNet's side (waiting briefly for the database), and it has been reported to the SkyrimNet team.

**A new memory or diary doesn't show yet.** In Live, cards refresh every 30 seconds, so SkyrimNet's saves aren't held up. Press 🔃 at the top of the column to reload them now.

## More

- **[Guide](https://github.com/Gerkinfeltser/Loreview/blob/main/docs/GUIDE.md):** every button, menu and setting.
- **[How it works](https://github.com/Gerkinfeltser/Loreview/blob/main/docs/HOW_IT_WORKS.md):** where the data comes from, your settings file, other devices (LAN), and the command line.
- **[Changelog](https://github.com/Gerkinfeltser/Loreview/blob/main/CHANGELOG.md):** what changed in each version.

MIT licence. The line icons are [Lucide](https://lucide.dev)'s (ISC licence).
