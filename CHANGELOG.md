# Changelog

What changed for someone using the page, newest first. The [guide](docs/GUIDE.md) describes how everything works now; the git log has the detail.

## v0.3.6

Pre-release. Install `Loreview-0.3.6.zip` as a mod (MO2: drag it in; Vortex: its Mods page) and start `loreview.bat` from the mod's folder. In game with [Magelight UI](https://github.com/Severause/MagelightUI) 1.9.0 or newer, F7 opens it over the game. Needs Python 3. See the [README](https://github.com/Gerkinfeltser/Loreview#readme). Updating from 0.3.5: install it over the old one (MO2: *Replace*); your settings stay where they are.

### Highlights

- 📡 **Live works on more PCs:** where SkyrimNet answers only on IPv6 (its dashboard opens at `localhost:8080` but not `127.0.0.1:8080`), Live updates by itself again, in your browser and in game, instead of saying "no game running" and catching up only when you switched views.
- 💾 **Far fewer "database is locked" errors:** while you play, loreview.bat reads SkyrimNet's database at most every 30 seconds, briefly, instead of after every new line, which made SkyrimNet fail to save some lines and memories.
- 🎮 **Faster in game:** the chat and cards come first and the prompt log a few seconds later (or at once when you open a 🧾), and Live loads the newest 100 events there at first instead of 300.

### New

- **In game:** Loreview is listed in Magelight's mod list, with its own icon (Magelight 1.11.0 or newer: its toggle key, Page Up, opens the list), as well as opening with F7.
- **In game:** Live reads SkyrimNet's feed through loreview.bat, which reaches it on either address and never through a system proxy.
- **Context column:** in Live, the cards refresh by themselves at most every 30 seconds; 🔃 at the top of the column reloads them now.
- **loreview.bat & LAN:** the window says which address SkyrimNet answered on (or why it didn't), when it refuses a request from the in-game view and what that view's browser sent, and how long each step of the first Live load took (⏱). The "no game running" tooltip shows the page's last error.
- **Docs:** the README is short now (install, start, in game, troubleshooting), with every button and setting in the new [guide](https://github.com/Gerkinfeltser/Loreview/blob/main/docs/GUIDE.md) and the technical notes in [How it works](https://github.com/Gerkinfeltser/Loreview/blob/main/docs/HOW_IT_WORKS.md). ℹ️ About links to the guide.

## v0.3.5

Pre-release. Install `Loreview-0.3.5.zip` as a mod (MO2: drag it in; Vortex: its Mods page) and start `loreview.bat` from the mod's folder. In game with [Magelight UI](https://github.com/Severause/MagelightUI) 1.9.0 or newer, F7 opens it over the game. Needs Python 3. See the [README](https://github.com/Gerkinfeltser/Loreview#readme). Updating from 0.3.0: install it over the old one (MO2: *Replace*); your settings stay where they are.

### Highlights

- 🎮 **Faster in game:** Live opens with the newest 300 events instead of the whole playthrough, and the page draws 300 lines at a time there, so Magelight no longer waits on it for long.
- ☰ **Live history:** choose how many of the newest events Live loads: 100, 300, 1,000, 3,000 or all (300 in game and all in your browser at first). A note above the first line says how many earlier ones there are; History has the whole playthrough.

### New

- **Timeline:** in a long playthrough, the part that isn't drawn is greyed, so the slice you're reading stands out.
- **Popups:** every popup can be resized from its ◢ corner, a memory on its own too. Popups with and without the prompt shown each remember their own size.
- **Everywhere:** long playthroughs open a little faster (dates are formatted once, not for every line).

### Fixed

- 👁️ A view's popup shows its picture again when the page kept one.
- 👁️ Views from play that a reloaded save took back no longer pile up after the chat's last line.
- ⛶ A popup filling the window keeps its text in one column under its header, instead of centred and indented.

## v0.3.0

- 🏷️ 0.3.0 in ℹ️ About.
- 🔦 means one thing with or without 👥: off, what doesn't match is hidden; on, everything stays, the matches outlined and the rest greyed. (With 👥 on, 🔦 made no visible difference.)
- 🔍 In game, the filter's names show as a list under the box as you type (Magelight's browser draws none of its own).
- 👥 With Present on, a word that isn't someone's name (*dragon*, *ale*) finds the lines and cards holding it, instead of nothing.
- 👥 A line that records nobody present (an older SkyrimNet's playthrough) goes by its text again instead of being greyed; a port Loreview can't use for another reason no longer says it's already running; an empty `lan:` no longer reads the next line.
- 🌐 When the `lan:` address can't be used, the window says so once, not twice with a wrong reason; `lan: 127.0.0.1` means this PC only, with no warning.
- 📜 loreview.bat's window has a new look: a short block with the address, the modlist being played, your settings and LAN, in colour, with the window titled 📜 Loreview. A page that stops waiting for an answer (a reload) no longer prints a traceback there.
- 📜 Starting loreview.bat while it's already running says so and stops, instead of a second copy quietly sharing the port.
- 👥 The filter's name list offers everyone present in the view, not just those who spoke.
- 👥 Present knows the NPCs who only ever stood by, by SkyrimNet's own list of names (in the newest playthrough here, 19 of 34 people present had never spoken).
- 🔍 The timeline shows where the filter's name turns up: a bar in its colour under each stretch of matching lines, or with 👥, where that NPC was present.
- 🔄️ With line-up on, faint game-hour marks with the date (short or long, as ☰ Short game dates says) run behind the cards on the left, beside the first chat line of each new hour; a card hides any it lies over.
- 🌐 `lan: tailscale` no longer stops serve.py from starting before the network is up, and finds the Tailscale address when Windows doesn't list it under the PC's name. When the address can't be used, the message says why.
- 📂 A playthrough from an older SkyrimNet, whose DB doesn't record who was present, opens again.
- 👥 Present: an event where someone was present but has never spoken is matched by its text too, so it isn't greyed out just because their name isn't known yet.
- 📌 With the context column hidden, double-clicking a marker opens its entry once, not up to three times.
- 🪪 A bio card takes its NPC's name from the prompt's *Character Information* block, never from an earlier `- Name:` line.
- ⛶ in a popup's header fills the window with it, and ⛶ again shrinks it back; the next popup opens the same way.
- 🪪 Dynamic bio updates in the context column: what the model said it changed, which blocks of the bio really changed, were added or were dropped, and the whole new bio, with a *bio updated* 📌 marker and 🧾 for the request. Read from the prompt logs, as SkyrimNet records no event for them.
- 📔 A diary entry the model wrapped in ```` ```markdown ```` reads as text, not as one long code block, and its memory copy is left out with the others.
- 🌐 `lan: tailscale` in config.yaml lets only your Tailscale devices open the page (`lan: yes` lets in your whole home network too), and `lan: 192.168.1.20` only that one address of this PC.
- 📔 A *diary written* line has no *diary entry created* tag in front any more, like the 📌 markers beside it.
- 📌 Double-click a marker to open its entry, as clicking its card's text does; a click still brings the card into view (with the context column hidden, it opens it). A *📔 diary written* line is its diary's marker: it works the same way and gets its card's connector, instead of a popup that found no request, or with the column hidden, nothing.
- 👥 *Present*, beside 🔍's 🔦: pick an NPC and what they were there for stands out: every line said around them, by anyone, and in the context column their own memories and diaries and the mod events they were at. The rest stays in place, greyed.

## v0.2.0

- 📌 *Where each kind shows* moved to the top bar: a row per kind (🧠 📔 📷 👁️ 💾 and each 🧩 mod group), each with a 📌 chat tick for its markers and a ▤ column tick for its cards, so a kind can show in both, either or neither. It replaces the chat bar's 📌 menu, the column's 🧠 📔 📷 👁️ 💾 buttons and its 🧩 menu. A ⏪ fold's marker hides with its kinds' markers.
- 💬 The chat bar reads 📖 narration (🧾 before, which is the prompt everywhere else), dialogue, thoughts, a 🧾 menu for the notes under replies (🧠 recalled memories, 🏞️ new scenes, or all at once), 🤝 actions, then, after a divider, 🗣️ background chatter and 🎮 the game's own dialogue.
- 🔍 The top bar's filter is just 🔍 until you click it or press `/`, and stays open while it holds something.
- 📡 is shown only in Live, as nothing arrives in History (🔚 goes to the end there). Switching it on, or clicking it while it's dashed, goes to the end the way 🔚 does: after a jump back in a long playthrough, its last lines are drawn first, and the column goes to its end too.
- ⚡ Scrolling does about an eighth of the work it did (~5 ms a step instead of ~43 ms on a 2,000-line view with 566 cards), so it stays smooth on slower PCs and in game.
- 🎮 In game, the page's scrollbar lane has solid edges instead of showing the game beside it.
- ⚠️ With the helper not running, the page says so plainly and how to fix it: start `loreview.bat` (in the Loreview mod's folder), and the in-game view reloads by itself once it answers, or once it stops (it looks every 3 seconds), or open localhost:8791. It named `serve.py` before, which players don't start themselves.
- ☰ *🎮 In game* shows in game without `loreview.bat` too: start it to see the key.
- ⌨️ `loreview.bat`'s window says to keep it open while you play, and any key in it stops Loreview and closes it (it stays open only to show an error).
- 📋 In game without `loreview.bat`, the context column shows where it is, with 📋 to copy the path (remembered from the last time it ran, as MO2 hides the real folder from the game). A remembered path says it may be out of date after an update, as MO2 gives each version a new folder.
- ☰ *🎮 In game* finds the key of a Loreview installed in the modlist's MO2 mods, also when this copy isn't that one (a copy of the source, say), instead of saying "not set up".
- 🔁 A refresh keeps your place in the chat, even far back in a long playthrough; at the end, it opens at the end. A view now opens right at its end, not a little above it once its cards have loaded.
- 📌 The bars' menus open over the connectors instead of under them.
- 🧾 A chat line's popup has 🧾 next to × too, as a card's does: it hides or shows the prompt, and is greyed with a ❌ when none was found.
- 👁️ A 👁️ view or 📷 picture with no picture opens with its text above the prompt, not in a second column.
- 🔍 *Find* in the popup: marks words or a name in the line or card and its prompt, with ▲ ▼ to step through them. It's just 🔍 until you click it, then works like the top bar's filter.
- 📍 The *Arrived at* bands have the same gap above as below.
- 📡 Clicking 📡 while it's dashed (on, waiting while you read further up) goes back to the end and keeps following, instead of turning it off.
- 📌 Cards whose 📌 marker has scrolled off the chat keep their connector: it comes in from the chat's top or bottom edge, toward the marker.
- 🎮 The game pauses while the in-game view is open.
- 🎮 ☰ says *In game: not set up* (or *no key set*) instead of leaving the line out, and its tooltip says how to set it up.
- 🧾 A green double line in the chat marks where the prompt logs begin: ▲ *prompts unavailable*, ▼ *prompts available from* that time, with a grey-and-black strip beside the older lines and along the timeline up to that point.
- 📡 Clicking the word *History* in the top bar goes back to Live.
- 📡 History's box is green while it shows the running game, so it's clear you're not on a history item.
- 🧾 The popup's resize corner also works where a browser has no pointer events (in game through Magelight).
- 🏷️ 0.2.0 in ℹ️ About.
- 📜 New name: **Loreview** · for SkyrimNet (an unofficial add-on). ☰ says *About 📜 Loreview*.
- 📦 One mod zip for MO2 or Vortex (`python serve.py --package`): the helper and the page in `SKSE/Plugins/Loreview/`, started with `loreview.bat` at the top, and the in-game view in `Magelight/Loreview/`.
- 🎮 In game with Magelight UI: F7 opens the page over the game, with history, memories, pictures and your settings from serve.py, which answers only Magelight's own browser. ☰ shows the key, and how to change it with a copy of the manifest in overwrite.
- 🧾 Older prompts and history no longer go missing when SkyrimNet deletes an old prompt log at the moment the page reads them.
- ⚙️ Your settings are your own copy of `config.yaml`, which serve.py makes in `SKSE/Plugins/Loreview/` beside SkyrimNet's folder (MO2: overwrite) on its first run, so updates leave them alone.

## v0.1.0 alpha

The first tagged version, a pre-release: alpha software, so expect rough edges.

- 📌 Cards and markers on the same chat line (such as everything after a day's last line) go in the order they happened, not grouped by kind.
- 📡 Live with no game running shows the newest playthrough (*⚠ No game · newest: …*) and switches to the live feed by itself when the game starts.
- 💾 A save copied into several MO2 profiles shows once, not once per profile.
- 📷 A card whose picture OmniSight took again later (in any playthrough) no longer shows that later picture; it says when it was retaken. A person or an item keeps the newer picture, labelled with its date.
- 📌 Connectors to cards above their markers (at the end of a playthrough, say) no longer run on top of each other: they nest, the lanes use the whole gap up to the cards and close up when many need room, and the faint ones show over the column's edge.
- ⏪ The undone-play fold and its marker get a grey line icon like the rest.
- 📒 This changelog, and a Backlog section in the README.
- 👁️ Tested in a live game: a new view's picture is kept while the live view is open, and still shows after a reload.
- 📌 Every card on screen gets its own connector, in a lane of its own so none cross (circuit style); the outlined card's is bright.
- 🖼️ OmniSight and 👁️ pictures are 16:9; in 🤏 compact view they sit left of the first four lines of text.
- 🧾 A popup with no prompt found stays small.
- ⏪ Cards from play that a loaded save took back fold into one card, which opens on click.
- 📡 History says "⚠ Live: no game running" when SkyrimNet isn't answering.
- 📌 Column buttons hide cards only; the 📌 menu hides markers. Clicking a hidden card's marker opens its popup.
- 💾 Save cards show the save's own screenshot. 👁️ "scenes" are now "views". 🧠 Recalled memories show as small cards.
- 📌 A connector runs from each marker to its card's title; the first and last markers are linked; the date sits above the timeline.
- 📡 The live view loads again when an event carries plain text ("Jenassa ate Ale") instead of data; a leading `[item_consumed]` tag is dropped from its text.
- 📔 Diary cards sit at their "diary written" line.
- 📍 The timeline cursor stays put when your own turn is at the top.
- ℹ️ About in ☰: version, what the page reads, links.
- 🔍 Filter both columns by name or words, 🔦 find, the column can lead the chat; long playthroughs open fast.
- 👁️ Views of what NPCs saw in the context column, 🧾 for IntelEngine events, a resizable popup, darker scrollbars.
- 💾 Saves you made, in the context column.
- 📅 Minimap hover follows the short game dates.
- 💭 Thought bubbles a little narrower than spoken lines.
- 🧠 🏞️ Recalled memories and new scenes noted under replies; short dates.
- 🏷️ Prompt sections list, `*` marks the cached part, the popup keeps the mouse wheel.
- Line icons instead of emoji (☰ Use emoji to switch back); 🔝 🔚 📡 in the top bar.
- 📍 Location changes stand out with › chevrons in their colour, ⏫ ⏬ step between them; your turns get faint stripes; 🍖 "consumed".
- 🎮 Game dialogue marked, 🎯 the action a reply picked.
- 🌓 Timeline: sky wave, game-time spacing, text size.
- 🧠 Knowledge packs no longer show as memories.
- README: getting it (Python, download, first run).
- First version: chat and context column, prompt popup, column steps, player turns.
