# 📜 Loreview · for SkyrimNet

A cleaner page for reading what SkyrimNet's NPCs say, think and remember, in your browser or over the game. An unofficial add-on: not made by the SkyrimNet team.

## TL;DR

- **Chat** (left): every line NPCs said and thought, one box per turn in the speaker's colour, with narration, actions and arrivals in each new place. Under replies: 🎯 the action the model picked, 🧠 the memories it recalled, 👁️ a new scene it saw.
- **Context column** (right): memories, diaries, OmniSight pictures, 👁️ views, 💾 saves and other mods' events (IntelEngine, PoliticalEngine, any mod's event type), each with a 📌 marker after its chat line. 🔄️ lines each card up beside its line; otherwise the column follows what you read, and scrolling it brings the chat along.
- **Prompts:** click any line, or a card's 🧾, to see the LLM request and reply that wrote it: every message as markdown, 🏷️ a section picker, the cached part marked, in a resizable popup. Mod-written memories and events link to the mod's own request (Narrative Engine plans, IntelEngine story requests).
- **History:** the live game, any older playthrough, or any day of the conversation log, for every SkyrimNet install it finds (MO2 instances included).
- **🔍 Filter and 🔦 find:** by NPC name or any words, in both columns, with ▲ ▼ to step through the matches.
- **Timeline:** the whole playthrough by place, with the sun's day and night; click to jump.
- **Long playthroughs:** opens with the latest 2,000 lines drawn and draws more as you scroll back, so a 15,000-line playthrough opens in about 2 seconds.
- **🎮 In game:** with Magelight UI, the same page opens over the game on F7.
- **Read-only, one mod to install** plus Python: a small helper (`serve.py`, standard library only) and one HTML page. Nothing writes to the game, SkyrimNet or its files; the one file it writes is your own copy of its settings.

![The page with 🔄️ on, at the Bannered Mare: the player's own turns striped in blue beside Fridda's and Jenassa's replies, 📌 markers with dashed connectors to their cards, a ⏪ card folding 10 cards from play a loaded save took back, and two 👁️ views of the tavern, the second with the picture the page kept while the live view was open](media/context-column.jpg)

![Jenassa's line clicked: the popup shows her thought and line from the same reply at the top, and below them the dialogue request that produced them (model, time, 62% cached), starting with her character profile; 🏷️ lists the prompt's 32 sections](media/prompt-panel.jpg)

## Getting it

It's alpha software: it reads SkyrimNet's files and never writes to them, but expect rough edges and things that change between versions.

1. Install [Python 3](https://www.python.org/downloads/). On Windows, tick **Add python.exe to PATH** on the installer's first screen. Nothing else is needed.
2. On the [Releases page](https://github.com/Gerkinfeltser/Loreview/releases), download **`Loreview-<version>.zip`** and install it like any mod: drag it into MO2 (or onto Vortex's Mods page) and enable it. It holds `loreview.bat`, which starts it, `SKSE/Plugins/Loreview/`, the helper and the page (where SkyrimNet and other mods keep theirs), and `Magelight/Loreview/`, the in-game view. Releases before v0.2.0 have only the source zip. From the source (`git clone`; `main` is the newest release, `dev` the work after it), `python serve.py --package` makes the mod zip in `dist/`.
3. Play with SkyrimNet at least once, so it has written its data, then follow *Running it* below. The helper finds your SkyrimNet folder by itself; if it doesn't, list the folder under `skyrimnet:` in `config.yaml`.

If double-clicking `loreview.bat` says Python was not found, or opens the Microsoft Store, Python isn't installed or isn't on PATH: install it again with the PATH option ticked, then open a new window.

## Running it

Double-click `loreview.bat` at the top of the mod (in MO2: right-click the mod, *Open in Explorer*; with Vortex: Skyrim's `Data` folder). It starts a small helper on <http://localhost:8791/> and opens the page in your browser. Keep its window open while you play; press any key in it (or close it) to stop it. If Python is missing or the helper stops with an error, the window stays open to say why.

From a terminal: `python serve.py` (Python 3, standard library only). Options:

| Command | What it does |
|---|---|
| `python serve.py <SkyrimNet folder>` | Read only that SkyrimNet folder (default: every one it finds, see below) |
| `python serve.py --no-browser` | Don't open a browser tab |
| `python serve.py --check` | Self-test against the real folder |
| `python serve.py --types` | List every event type with counts, for `config.yaml` |
| `python serve.py --package` | Make the mod zip, `dist/Loreview-<version>.zip` |

Opening `index.html` straight from disk also works for the live game, but without history, memories, older prompts or `config.yaml`. The page says so where those would be. `?host=http://…:8080` points it at another SkyrimNet server.

### In game, with Magelight UI

With [Magelight UI](https://github.com/Severause/MagelightUI) (1.9.0 or newer), press **F7** in game: the page opens over the game, which pauses while it's open; F7 or Esc closes it. With Magelight 1.11.0 or newer it's also in Magelight's mod list, which its toggle key (Page Up) opens. Keep `loreview.bat` running while you play for history, memories, pictures and your settings; without it the in-game page is live-only and says so in History's box, and the context column shows where `loreview.bat` is, with 📋 to copy it (Win+R, paste, Enter: the page looks for it every few seconds and reloads once it answers (and when it stops, so it says so instead of showing what it had)). Under MO2 the game sees the mod inside `Data`, so that path is only right once Loreview has been opened in game while `loreview.bat` ran: it remembers the real one then. Until then, it's in the Loreview mod's folder (right-click it in MO2: Open in Explorer).

Magelight opens its pages from the mod's folder and won't let them load `localhost:8791`, so the in-game page asks serve.py by address, and serve.py answers it because it comes from Magelight's own browser (Ultralight). Websites can't pass for that browser, so they still get nothing. When the in-game page first connects, serve.py's window says *In-game view connected*.

☰ shows the key (🎮 *In game*): read from the Loreview mod in your modlist (also when the helper runs from another copy), *no key set* when its manifest has none, *not set up* when the in-game view isn't installed. In game without `loreview.bat` it says to start it to see the key (Magelight doesn't let the page read its own mod's files). Hover it for how to set it up or change it. To use another one, copy `Magelight/Loreview/manifest.json` from the mod to the same place in MO2's overwrite (or a mod that loads after this one: the game follows the load order, but ☰ then shows the newest copy in your mods, which may not be that one), change `"hotkey"` in the copy (`"hotkeyPause": false` keeps the game running while it's open), and restart the game: Magelight reads its mods once, at start. Updating the mod leaves your copy alone.

## The page

**Top bar:** where you are (follows your scrolling), the 🔍 filter (below), 📌 where each kind of card shows (below), 🔝 🔚 both columns to the start or the end, 📡 follow live (Live only, as nothing arrives in History: keep the newest line in view as new lines arrive, while you're at the end: scroll up to read and it waits, its button dashed and faded, until you're back at the end or press 🔚 or the dashed 📡; switching it on goes to the end, the way 🔚 does; off: new lines are added below without scrolling), 🎨 coloured names, 🌓 timeline by game time (space the timeline by game time instead of an even share per event, so a sleep or a long journey takes room; off at first), the **History** picker, 🗂️ the context column, and **☰**. A refresh (F5) keeps your place: the same line at the same height, in that tab and that view (another tab, or another day or playthrough, opens at the end).

- Modlist (in ☰, shown when there is more than one): every SkyrimNet folder the helper finds when it starts (restart it after adding one): the folders listed under `skyrimnet:` in `config.yaml`, then every MO2 instance's overwrite folder (a `ModOrganizer.ini` up to two folders deep on any local drive, or a global instance in `%LOCALAPPDATA%\ModOrganizer`), then the game's own `Data` folder (Vortex, manual installs), then any `<drive>:\Modlists\*\overwrite` folder. Each is named after its MO2 instance, mod or game folder; folders that share a name all get their parent folder added, such as *ADT (Modlists)*. ● marks the one being played, or played last: the page starts there, and *Live* always reads it. Picking another modlist opens its newest playthrough. The address keeps the modlist and view (`#ml=…&view=…`), so a refresh or a bookmark opens them again. A refresh also keeps your place in the chat: the line at the top stays where it was, unless you were at the end, where it opens at the end again.

- History: *Live (current save)*, then **playthroughs** (newest first, named after your character), then the **conversation log** by real day. With Live picked and no game running, the page shows the modlist's newest playthrough instead (*⚠ No game · newest: Omicron 11/28*, in an amber box; *Live* with the game running has a green box) and switches to the live feed by itself when the game starts. Clicking the word *History* goes back to Live. If the game closes while you watch, its lines stay, with *⚠ Live: no game running*.
- A playthrough's events are cut back to the save point when you load an older save. The conversation log keeps every line ever said, but has no locations or game time.
- The memories, OmniSight pictures, saves and mod events from play an older save took back keep no chat line, so they fold into one **⏪ N from play a loaded save took back** card (with a ⏪ *N from undone play* marker) at the last line before it. Click it to show them, again to fold them. It hides when all the kinds in it have their cards switched off in 📌, and its marker when all of them have their markers off.

**Chat column**

- Each turn, an NPC's or yours, is one box outlined in the speaker's colour (yours in the player blue, shifted to the right, with thick sides and a striped backing), its thoughts and lines together. The header shows name, game date and time, and the place within the cell. Inside the box:
  - 💭 thoughts: a paler bubble, a little narrower than spoken lines so the two stand apart.
  - Spoken lines start with **To *listener*:**, with the listener's name in their own colour.
  - 🗣️ marks background chatter.
  - 🎮 marks the game's own dialogue, in a dashed outline with no fill: a line you picked in its dialogue menu, or an NPC's recorded reply. SkyrimNet didn't write these, so their 🧾 doesn't look for a matching reply; it lists the model requests made around them (reactions, actions they set off).
- Narration is in gold italics, with 📖 books and 💤 sleep.
- Actions get their own line behind their kind's icon. The 🤝 menu in the bar switches each kind (counts beside them), or all at once:
  🎬 custom actions, 🪙 trades and purchases, 💰 gold and debts, 🎁 items given and taken, 🗝️ looting, 🍖 consumed (food, drink, potions: "Jenassa consumed Ale"), 👊 brawls and fights, 🫳 pickpocketing, 🧭 followers (joining, leaving, waiting), 🪑 furniture, 🎯 actions a reply picked, and, off at first, ⚠️ failed actions (couldn't find, couldn't reach…) and 📊 relationship checks.
- 🎯 An action the model picked in an NPC's reply (`ACTION: drink_alcohol PARAMS: …`), under the line from that reply. SkyrimNet takes that part out of the line it saves, but the prompt logs keep the whole reply, so this needs serve.py or the live game, and only shows while those logs exist. It is what the NPC tried: SkyrimNet drops an action that isn't allowed at that moment, so it may not have happened. Made-up stubs (`speak`, `None`) and the game master's directions are left out.
- 🧠 *recalled 2 memories* under an NPC's reply (once for its thought and line, after the last, like 🎯) when the prompt that wrote it had recalled memories. Hover it to read them; click it to open the line with only its memories, each as a small card (when, emotion, ★ importance, the text, its tags), in a popup only as big as they need (your 🏷️ picks and dragged popup size stay as they were). Like 🎯, only while the prompt logs exist.
- 🏞️ *saw a new scene: The interior space is…* under the reply whose prompt had a new OmniSight scene for that NPC (*What You Currently See Around You*, written by a vision request each time OmniSight looks again, so the same room reworded counts as new). Each NPC is compared with their own last reply, so two NPCs standing apart don't set it off on every line. Hover it for the whole scene and who was in view; click it to open the scene with the vision request that described it (its instructions, the people in view, and the reply), and its picture when the page kept one (see 👁️ in the context column). Only while the prompt logs exist.
- 💤 marks going to sleep and waking up.
- Your own lines are blue.
- A band with faint › chevrons in its own colour across its right two thirds, edged like your turns (thick sides), in the colour of the cell's block in the timeline, marks each change of cell: "📍 Arrived at **Whiterun** from Drunken Huntsman" (where you came from greyed, so a door and a jump across the map, such as `coc` or fast travel, read differently), with the rest of the location beside it, and under it the game date and time and *Here for* (the real time from the first line there to the last, gaps over 20 minutes left out; shown once it reaches a minute).
- The chat ends with **● Now** and the game time of the latest line (live), or *End of this playthrough* / *End of this day* in History.
- 📌 Markers such as *🧠 Hadvar memory created ┄┄┄*, *📔 Camilla Valerius diary written* and *📷 Embershard Mine captured* (and *🧩 IntelEngine · follower recruited* for 🧩 groups) sit after the line each card in the context column belongs to. Click one to bring its card into view (with the context column hidden, it opens instead); double-click to open it, as clicking the card's text does: a diary, bio or OmniSight picture to read (its 🧾 adds the prompt), a memory or mod event with its prompt. A *📔 diary written* line in the chat is its diary's marker and works the same way.
- Bar: 📖 narration, 💬 dialogue, 💭 thoughts, the 🧾 prompt notes menu (the 🧠 recalled-memories and 🏞️ new-scene notes under replies, or all of them at once), the 🤝 actions menu, then, after a divider, 🗣️ background chatter and 🎮 the game's own dialogue, each with counts; ⏫ ⏬ previous and next place (scroll to where you arrived in a cell; ⏫ before the first one goes to the top of the chat, ⏬ after the last one to its end).
- **🔍 Filter** (top bar; just 🔍 until you click it or press `/`, and open while it holds something): type a name or any words and the chat shows only the lines holding them: in what was said, thought or narrated, or as who said it and to whom ("Hadvar" keeps his lines, lines to him and "Thongar whispered to Widulf about Hadvar…"; "dragon" keeps every line about dragons). The context column keeps only the cards holding them. The list offers everyone who spoke or was spoken to. Places, speaker boxes and 📌 markers with no match are hidden too. Beside it: × to clear it, the number of matching lines · cards, and ▲ ▼ to the previous or next run of matches (a new run starts in a new place or after 5 real minutes without one).
- **🔦 Find** (beside the filter while it holds something, off at first): nothing is hidden; matching lines and cards are outlined in amber, the rest is greyed in place, and ▲ ▼ step through the matching lines one by one. Off, what doesn't match is hidden. With 👥 too: 👥 decides what matches, 🔦 whether the rest is hidden or greyed.
- **👥 Present** (beside 🔦, off at first): the filter's name stands for a person, and what they were there for stands out, the way SkyrimNet records who was around for each event: every line said or thought near them, by anyone, whether or not it names them. With 🔦 off you see only what they were there for; with 🔦 on, what they weren't there for stays in place, greyed, so you see what they took in and what passed them by. In the context column, what stays bright is their own memories and diaries and the mods' events they were at (OmniSight and other picture cards still go by their text). Names come from SkyrimNet's own list of the NPCs it has met (with loreview.bat running), so someone who only ever stood by counts too; opened from disk, only someone who has said or thought something, or been spoken to, is known by name. Words that aren't the name of someone in this view (*dragon*, *ale*) go by the text. A conversation-log day records nobody around, so there it goes by the text as before. Works with 🔦 too.
- **📌 Where each kind shows** (top bar, with the number of markers): a row per kind of card (🧠 memories, 📔 diaries, 📷 OmniSight pictures, 👁️ views, 💾 saves, then each 🧩 group under *other mods*), only the kinds this view has. Each row has two ticks: **📌 chat**, its markers after the lines, and **▤ column**, its cards in the context column. They're separate, so a kind can show in both, either or neither. *all* ticks or unticks a whole column of them (half-ticked when they're mixed).

**Context column** (right; 🗂️ next to ☰ shows or hides it). Which kinds of card it shows is set in 📌 in the top bar. In Live its cards are read from SkyrimNet's database at most every 30 seconds, so a new memory or diary can take that long to show (🔃 at the top of the column reads them now): SkyrimNet can't save while the database is being read, and reading it after every line made its saves fail ("database is locked").

| Kind | Cards |
|---|---|
| 🧠 | NPC memories: owner, emotion, importance, kind (background knowledge entries are left out; so is SkyrimNet's memory copy of a diary entry while 📔 cards are loaded) |
| 🧩 | other mods' events, taken out of the chat: the `config.yaml` column groups (IntelEngine, PoliticalEngine…) plus a group of its own for any event type the page has no line style for (`dragonsense_event` → *dragonsense*; give it a `column:` group to rename or recolour it). Each group is a row of its own in 📌 |
| 📔 | NPC diary entries, rendered as markdown, at their *diary written* line (or, with none in the chat, after the last event the entry covers). That line is its marker (see 📌 above) |
| 📷 | OmniSight screenshots with their descriptions (click the picture or the description to see both large, middle-click the picture for a new tab) |
| 👁️ | what OmniSight saw just before NPCs spoke (off by default): each "what's visible right now" description, with the place and game time, from the vision requests in the prompt logs. SkyrimNet saves no picture of these: it keeps only the latest one, in memory. So while the live view is open the page fetches each new one and keeps it in this browser (the newest 400, about 1–2 MB each), and its card shows it; a view from before, or one made with no page open, says it has no picture. Views from play that loading an older save took back are left out: SkyrimNet deletes that play's events, but its prompt log keeps the views. OmniSight takes one each time you press an input key (speak, type, think…), so one more than a few seconds after the last line is from such play too, even with nothing after it yet (a save you keep reloading); live, it shows once your line arrives. Each has a *👁️ place viewed* 📌 marker in the chat |
| 🪪 | dynamic bio updates: the model's own note on what it changed, and below it the bio's blocks (summary, personality, relationships…) that actually changed, were added or were dropped, checked against the bio it was given, since a reply that says *No significant updates warranted* often rewrote several. Click the text for the whole new bio, under the model's note; 🧾 for the request. SkyrimNet records no event for these, so they come from the prompt logs, and only while those last. Each has a *🪪 bio updated* 📌 marker in the chat |
| 💾 | saves you made (off by default): the save's name and screenshot, when it was saved, the character, level, race, play time and location, with a *💾 name saved* marker in the chat where it happened. Read from the save files' headers (with MO2, each profile's own `saves` folder; otherwise `Documents/My Games/Skyrim…/Saves`). The game's autosaves and quicksaves are left out, and a save made from the game's menu shows as *Save 12*. A save made from the console (`save name`) has a black screenshot, so its card has no picture. A save copied into several MO2 profiles (copying a profile copies its saves) shows once. SkyrimNet writes its playthrough id into each save's SKSE cosave (the `.skse` file beside it), so a playthrough lists exactly its own saves, and a conversation-log day lists that day's saves from any of the modlist's playthroughs. Saves made without SkyrimNet don't show, and only saves still on disk can |

- **Following you:** cards whose 📌 marker (or line) is still below the bottom of the chat are dimmed; every card whose marker you can see is lit (not with 🔄️ on, where position shows it). The outlined card is the one whose 📌 marker (or line) is nearest the middle of the chat, or, over the first and last half screen, nearer its top or bottom, so the first and last markers get their turn (its marker and connector are brighter, and its connector points to the column's top or bottom edge when the card is scrolled off), and ⤓ keeps it in view, gliding the column to each new one (it jumps when the new one is far away, as after picking another view). It works the other way too: scroll the column yourself and the chat follows, bringing the 📌 marker of the card in the column's middle level with it.
- **🤏 Compact:** each OmniSight picture (📷 and 👁️) small, 16:9, with the first four lines of its description beside it, and the start of each diary (an OmniSight picture's popup still has the whole description). Off: whole descriptions and diaries.
- **🔄️ Line up:** each card sits beside the chat line it belongs to and the column scrolls with the chat (the mouse wheel over the column scrolls the chat). Where cards crowd, the column moves faster than the chat, but never more than 2.5 times as fast: it starts moving before a bunch of markers and catches up after it, so each card there sits a little ahead of or behind its marker instead of flying past. Over the last screen of the chat it runs a little ahead, so the last cards come fully into view as the chat reaches its end. Faint hour marks on the left (*8/18/201 4:00 AM, Mor.*, written out in full with ☰ Short game dates off) sit behind the cards, beside the first chat line of each new game hour, so the empty stretches of the column still tell the time; a card covers any it lies over. Off: the column scrolls on its own and ⤓ applies. Where cards have drifted from their markers, the marker picked the same way is brighter and its connector runs to its card, as with line-up off.
- **⏫ ⏬ Previous / next card** (shown only with 🔄️ on): scrolls the chat to the previous or next visible card's 📌 marker, a third of the way down the chat, with the card lined up beside it and outlined for a moment. ⏫ before the first card goes to the top of the chat, ⏬ after the last one to its end. Press again while it glides to step on.
- A kind's cards and its 📌 markers switch separately (in 📌), so its markers can stay in the chat with its cards hidden, or the other way round. Clicking the marker of a hidden card opens its popup.
- **Connectors:** each 📌 marker on screen whose card is on screen too runs on from the chat's edge to its card, circuit style: straight in when the card is level with it, otherwise turning up or down in a lane of its own in the gap, picked so no two connectors cross. A marker whose card is scrolled off ends at the chat's edge with a ▸; one whose card is hidden in the column has no ▸. A card whose marker is scrolled off the chat gets its connector from the chat's top or bottom edge, toward the marker. The outlined card's also stays when its card scrolls off, running off the column's top or bottom edge toward it.
- **Find a card's line:** clicking a card (its header or footer, for memories, diaries and pictures) lights up its 📌 marker (or its line) and the card, and the connector between them (when both are on screen). The chat scrolls only if the marker is off screen.
- **Names:** names inside the cards are coloured, as in the chat (🎨 in the top bar turns both off).

**Timeline** (bottom)

- One block per stay in a cell, as wide as its share of the events, or with 🌓 timeline by game time, its share of the time. There, an hour or more with nothing happening (sleeping, waiting, fast travel) is greyed out. Hover a block for its time span and real time.
- A wave over the blocks follows the sun, glowing like the sky at that hour (gold at noon, orange at sunrise and sunset, nothing at night): high at noon, flat at midnight. Spaced by event it bends with how busy each hour was; by game time it is an even wave. The conversation log has only real time, so it has no wave and is spaced by real time.
- The cursor shows the date and time of what you're reading, just above the timeline. Coloured ticks mark memories. While the 🔍 filter holds a name, a bar in its colour runs along the bottom under each stretch of matching lines (with 👥, where that NPC was present).
- Click or drag to jump. It always spans the whole playthrough; letting go over a stretch that isn't drawn yet draws the lines around it (see below).

**Long playthroughs:** only the latest 2,000 lines are drawn when a view opens, so a 15,000-line playthrough opens in about 2 seconds instead of 9. A *▲ N earlier lines* bar sits at the top of the chat: scroll near it (or click it) and the next 2,000 earlier lines are drawn above, while the line you're reading stays where it is. At most 5,000 lines stay drawn: past that, the far end is let go and gets its own *▼ N later lines* bar. 🔝 and 🔚 draw the start or the end of the playthrough. On the timeline the drawn stretch keeps its colour and the rest is greyed, so you can see which slice you're reading; click a grey stretch to draw it. The context column shows the cards for the drawn lines, and the counts in the bars count drawn lines. The 🔍 filter's count covers the whole playthrough, while ▲ ▼ step through the drawn lines (going past the first draws more). In game the page draws 300 at a time and keeps at most 1,000, because Magelight's browser lays out a page far more slowly than a desktop one and every Magelight view waits while it does. Live in game loads only the latest 100 events (☰ Live history), with a note at the top saying how many earlier ones there are; pick the playthrough in History (or use the page in your browser) to read the whole thing. When a view opens, the chat and cards come first and the prompt log a few seconds later (it's tens of MB): until then 🧾 buttons aren't greyed yet, and 🎯 notes and 👁️ cards are still to come. Opening a 🧾 reads it at once. loreview.bat's window says how long each step of the first Live load took (⏱ when its events, lines and cards were in, in seconds since the page opened, then how long the prompt log took).

**Prompt popup:** click any line.

- A popup opens with the line at the top, as it reads in the chat, and below it the request that produced it, found by matching the reply text: model, tokens, time, then each message as rendered markdown, and at the end the event's JSON. 🧾 (next to ×) hides or shows the prompt, as in a card's popup; greyed with a ❌ when none was found (hover it for why). × or Esc closes it.
- One reply often holds a thought and a line of dialogue (sometimes more). Once its request is found, the top of the popup shows every line of that speaker's box that came from the same reply, and they stay highlighted in the chat. When a speaker has several such pairs in a row, each pair has its own reply, so each line shows only its own pair.
- Consecutive messages from one role (the event history comes as many short user messages) share one label, such as *USER · 15 messages*, and one box, with a dashed line between messages.
- **source** (above the prompt) shows the exact text.
- The dropdown above the prompt lists the messages and headings. It follows your scrolling; pick one to jump there.
- 🏷️ (before the dropdown) lists the prompt's sections, its `#` and `##` headings: Potentially Relevant Memories, What You Currently See Around You, Background, Speech Profile… A message with no headings, such as OmniSight's, is split at its lines that start in **bold** (STYLE, HARD RULES…). Recalled memories are listed whatever their heading level (other NPCs' come as `###`). Tick some to show only those; *whole prompt* shows everything again. The button is lit and counts them (3/30) while some are picked. Sections leave out the NPC's name, so a pick stays on from one line's popup to the next and on reload, and a prompt that has none of the picked sections says so (pick Potentially Relevant Memories and a line that recalled nothing says that), with a link to show that prompt whole. A picked section missing from the prompt stays in the list, ticked, so you can untick it there.
- `*` marks the part of the prompt marked for prompt caching (`cache_control`, up to its last mark): a `*` after its role and after its sections in 🏷️ (the list says so at its foot), a green bar on its left, and the request's header says how much of the prompt it is (66% cached \*). That's what the request asked to cache; the logs don't say whether the cache was actually hit.
- 🧾 (after the kind, in a card's top line) opens the card in the same popup, with the prompt that wrote it (found the same way): a diary entry or a picture on the right, its prompt on the left beside it; a memory, another mod's event, or a 📷 or 👁️ card with no picture has its text above the prompt instead, as a chat line does. It is boxed in white when there is a prompt to show, and in grey with a ❌ over it when none can be found for that card: hover it for why, and clicking opens the popup without a prompt column. × or Esc closes the popup.
- 🔍 *Find* (in the popup's top line, before 🧾 and ×: just 🔍 until you click it, then a box like the top bar's filter, with ×, the count and ▲ ▼ once you type) marks words, or a name from the filter's list, in everything the popup shows: the line or card and its prompt. ▲ ▼ (or Enter and Shift+Enter) step through the matches, and the count says which one you're on. Text inside a collapsed block isn't searched. It starts at the second letter: one letter would match nearly everything.
- ◢ The popup's lower-right corner resizes it: drag it, and the next popup opens at that size. A popup with its prompt shown and one without (a memory on its own, or no prompt found) each keep their own size, so making a memory small doesn't shrink the next prompt. Double-click it for the usual size.
- ⛶ (beside 🧾 and ×) fills the window with the popup, and ⛶ again takes it back to its size. The next popup opens the same way. A popup filling the window closes only with × or Esc, as there's no outside to click.
- In that popup, 🧾 (next to ×) shows or hides the prompt, or, greyed, says why there is none. Clicking a memory's or another mod's event's text opens it as a chat line does, with its prompt shown below it. Opening a diary entry or OmniSight picture by clicking its text or picture starts with the prompt hidden.
- Prompts come from SkyrimNet's request log (since the game started) and its prompt log files on disk.

**When there's no prompt to show** (the popup says which case it is):

- **The line never had one, or its text isn't in a reply.** The page finds a line's prompt by looking for its text in a model's reply, so only text a model wrote can be matched: NPC dialogue and thoughts, game master and narrator lines, memories, diaries and OmniSight descriptions. Lines you typed, game events such as books, sleep and deaths, and actions (🤝, even when a model chose them) can't be. The popup says no request's reply contains the text and lists the requests made around that moment.
- **The prompt log has been deleted.** SkyrimNet keeps only its last few prompt log files (`openrouter_input*.log`), rotating them by size, so how far back prompts go depends on how much you've played since: often only the last day or so. Older lines say they're older than the oldest prompt log on disk. Where the logs begin, a green double line splits the chat: ▲ *prompts unavailable* above it, ▼ *prompts available from* that time below (just ▲ when no line has its prompt). Every line above it has a grey-and-black strip down the chat's left edge, and the timeline has one along its top, up to that point. The model's replies (`openrouter_output*.log`) are kept longer, but without the prompt they can't be shown.
- **The page was opened from disk** (no `serve.py`): only SkyrimNet's request log is searched, which holds requests since the game was launched. Start `loreview.bat` (it runs `serve.py`) to search the log files too.
- **A mod wrote the memory, not a model.** A memory tied to no chat event and held by no reply was put there by a mod's code, such as Immersive Diseases' illness memories or PoliticalEngine's letter notes. Its 🧾 is greyed, and the tooltip says so and lists the memory's tags.

Narrative Engine plot memories ("Nenya asked me to keep watch on Narri…", "I sent Helvard to…") are filled in by that mod from its director's plan, so their sentence is in no reply either. Their 🧾 opens that plan instead: the Narrative Engine request answered in the 15 seconds before the memory that names someone the memory names.

IntelEngine's social events ("Fridrika met with Katla", "Domba told Assur a rumor: …") are written by that mod from its story request's answer (the two people, a narration, the gossip), so their 🧾 opens that request: the latest IntelEngine story request in the 10 minutes before the event that names both people (the NPCs walk over to each other first). Other mods' events, such as IntelEngine's task events, are written by the mod's code; their 🧾 is greyed and says so.

**☰ menu:**
- modlist
- Show event ids: event ids on lines, request ids on prompts
- Show empty responses: dialogue lines SkyrimNet stored with no text ("Lucia said nothing")
- Show real-world time: the real date and time on every chat line, marker and card, beside the game time (on at first)
- Show locations on lines: where the speaker was, after the times on each line's header, *(The Bannered Mare, near the Door to Bannered Mare Cellar)* (on at first)
- Show line bubbles: a filled, rounded box around each spoken line (on at first; off: the text alone, inside its speaker's box, which then takes the line bubbles' fill while its 💭 thoughts go dark)
- Use emoji: the page's icons as the coloured emoji this README uses (off at first: plain line icons in the text colour, from [Lucide](https://lucide.dev))
- Short game dates: *8/18/201 12:40 AM, Mor.* instead of *12:40 AM, Morndas, 18th of Last Seed, 4E 201*, wherever the game time shows (off at first)
- Text size − / +: make all the page's text smaller or larger, 70% to 160%
- Column width − / +: the context column's share of the window, 25% to 60% (40% at first)
- Sky wave − / +: how strongly the timeline's day and night wave shows, 0% (hidden) to 100%
- Live history − / +: how many of the newest events Live loads when it opens: 100, 300, 1,000, 3,000 or all. 100 in game, where Magelight's browser is slow with many, and all in your browser (each keeps its own). A note above the first line says how many earlier ones weren't loaded; History has the whole playthrough. Changed while Live shows, it loads again.
- About 📜 Loreview: the version and author (linked to GitHub), what the page is, whether the helper is serving it (or it was opened from disk, live only), where its data comes from, and a link to this README

Toggles are remembered by the browser. Every toggle's tooltip ends with its default, such as *(default: off)*.

## config.yaml

Yours is `SKSE/Plugins/Loreview/config.yaml` beside SkyrimNet's own folder (in MO2: overwrite; serve.py's window names it). serve.py copies the default there on its first run and reads that copy from then on, so updating the mod leaves your changes alone, as with SkyrimNet's own settings. Reload the page after editing (`serve.py` tells the browser to check for a newer page and config.yaml on every load; only OmniSight pictures are cached). Only read when the page comes from `serve.py`. `skyrimnet:` is read from the default next to serve.py as well, for a SkyrimNet folder it doesn't find by itself.

```yaml
skyrimnet:                  # SkyrimNet folders the helper doesn't find by itself (restart the helper)
  - 'E:\MO2\overwrite\SKSE\Plugins\SkyrimNet'
lan: no                     # other devices can open http://<this PC's IP>:8791/ (restart the helper): yes = on every network this PC is on,
                            # tailscale = your Tailscale devices only (its 100.x address), or one address: lan: 192.168.1.20

hide:                       # lines to leave out: regular expressions, case-insensitive
  - 'continues the conversation\.?$'

memories: yes               # no = no 🧠 cards, markers or toggle
diary: yes                  # no = no 📔 cards, markers or toggle
omnisight: yes              # no = no 📷 cards, markers or toggle

column:                     # event groups shown as cards in the right column instead of the chat
  - label: IntelEngine      # toggle text (an emoji works)
    hue: 190                # card colour, 0-360
    types: '^(intel_.*|follower_recruited)$'   # event types (see serve.py --types)
  - label: PoliticalEngine
    hue: 42
    types: '^political_'
    # shown: no            # the toggle starts off
```

Keep patterns in single quotes. The reader understands this subset of YAML: `key: value`, lists of values and lists of maps, with `# comments` on their own lines or after a value.

## Where the data comes from

All paths are inside the picked SkyrimNet folder (for MO2, `overwrite/SKSE/Plugins/SkyrimNet`).

| Source | Used for |
|---|---|
| SkyrimNet's web API, `http://127.0.0.1:8080` (or `http://[::1]:8080`, on PCs where SkyrimNet listens on IPv6 only; in game, through loreview.bat) | live events, the request log since launch |
| `data/SkyrimNet-*.db` (opened read-only) | playthroughs: events, memories, diary entries, names, OmniSight records |
| `logs/conversation_log*.log`, `logs/_archive/` | history by real day |
| `logs/openrouter_input*.log`, `logs/openrouter_output*.log` | prompts for older lines |
| `screenshots/omnisight/*.png` | OmniSight pictures |
| `<MO2 instance>/profiles/*/saves/*.ess`, `Documents/My Games/Skyrim…/Saves/*.ess` (outside the SkyrimNet folder; the header and its screenshot only) | 💾 saves |

Things SkyrimNet doesn't keep, so the page can't show them:

- **Spoken audio:** TTS plays from memory and is never saved.
- **Older prompts:** the playthrough database keeps only the events, never the prompts behind them. Those live only in SkyrimNet's request log (in memory, while the game runs) and its `openrouter_input` log files, of which it keeps the last few (about five) and deletes the oldest as it starts a new one. A day or two of heavy play can push a playthrough's prompts out, and from then on its lines show no prompt for good (see *When there's no prompt to show*). The reply logs (`openrouter_output`) last longer, but a prompt can't be rebuilt from them. (See *Backlog*.)
- **Older OmniSight pictures:** OmniSight keeps one picture per name (a person, or a place such as *Wilderness*, which is many places) for all playthroughs, and replaces it whenever it takes that name again. So a place's 📷 card whose picture was taken again later shows no picture and says when it was retaken, rather than a picture of somewhere else. A person's or an item's still looks like itself, so theirs shows the newer picture, with its date.
- **Pictures of what was visible (👁️):** SkyrimNet keeps only the latest one, in memory, and the prompt log drops the image. The page keeps the ones it sees while the live view is open.

## Backlog

Not built yet:

- **Keep the prompt logs:** serve.py keeps its own compressed copy of each `openrouter_input` log, in this folder, before SkyrimNet deletes it, so older lines keep their prompts.
- **🧾 for any mod's requests:** a general match from a mod's events to the requests that mod made, like the ones Narrative Engine and IntelEngine already have.
- **📱 Phone screens:** a layout for a narrow window (opened over `lan`): the context column at full width instead of beside the chat, with 🗂️ switching between the two, and popups that fit. Untested on phones so far; on a tablet it works as on a PC.
- **🎮 A present-focused in-game view:** an easy mode for Magelight where the chat history swaps for the same prompt view a line opens (what drove the reply just now), with the 🏷️ sections picked for you and still changeable. Suggested by Gon on Discord.
- **Live through loreview.bat:** with `loreview.bat` running, Live's first load read from SkyrimNet's database in one request instead of 100 events at a time over its API, for a whole long playthrough in the browser.

What changed so far: [CHANGELOG.md](CHANGELOG.md).

## Files

| File | |
|---|---|
| `index.html` | the page: markup, style and script in one file, built with DOM nodes only (no `innerHTML`) |
| `serve.py` | the helper, read-only but for your settings copy: static files plus `/local/*` JSON routes, bound to 127.0.0.1 only (all addresses with `lan: yes`; 127.0.0.1 and that one address with `lan: tailscale` or an IP); answers only requests addressed to localhost, or to an IP address with `lan` on |
| `loreview.bat` | double-click launcher |
| `config.yaml` | the default settings (`config.default.yaml` in the mod): LAN access, hide list and right-column groups (yours is the copy beside SkyrimNet's folder) |
| `CHANGELOG.md` | what changed, by version |
| `LICENSE` | MIT (the line icons are Lucide's, ISC licence) |

With `lan` on, a page opened from another device reaches SkyrimNet through the helper (`/sn/…`, only the read-only calls the page makes: the event feed, the request log, and OmniSight's current scene and its picture), since SkyrimNet itself answers only on this PC. Anyone who can reach that address can then read your dialogue, memories and diaries. `lan: yes` takes in your whole home network as well as Tailscale; `lan: tailscale` only your own Tailscale devices (it finds this PC's 100.x address when the helper starts: started before Tailscale connects, say just after a reboot, it stays on this PC and says so until restarted). Open it by the address, not by the PC's Tailscale name: names other than localhost are refused, so a website can't reach the helper by pointing its own name at your PC.
