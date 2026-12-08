# Loreview guide

Every button, menu and setting. New here? Start with the [README](../README.md).

Hover any button on the page for what it does. Every toggle's tooltip ends with its default, such as *(default: off)*. Your toggles are remembered by your browser.

- [The top bar](#the-top-bar)
- [Picking what to read](#picking-what-to-read)
- [The chat](#the-chat)
- [Filter and find](#filter-and-find)
- [The context column](#the-context-column)
- [The timeline](#the-timeline)
- [Long playthroughs](#long-playthroughs)
- [The prompt popup](#the-prompt-popup)
- [When there's no prompt](#when-theres-no-prompt)
- [The ☰ menu](#the--menu)
- [In game](#in-game)

## The top bar

| Button | What it does |
|---|---|
| *(place and time)* | Where you are in the chat. Follows your scrolling. |
| 🔍 | The filter. See [Filter and find](#filter-and-find). |
| 📌 | Where each kind of card shows. See [The context column](#where-each-kind-shows). |
| 🔝 🔚 | Both columns to the start or the end. |
| 📡 | Follow live (Live only). See below. |
| 🎨 | Coloured names, in the chat and in cards. |
| 🌓 | Space the timeline by game time instead of by event, so a sleep or a long journey takes room. Off at first. |
| **History** | What you're reading. See [Picking what to read](#picking-what-to-read). |
| 🗂️ | Show or hide the context column. |
| ☰ | The menu. See [The ☰ menu](#the--menu). |

**📡 Follow live** keeps the newest line in view as new lines arrive, while you're at the end. Scroll up to read and it waits: its button turns dashed and faded. It follows again once you're back at the end, or when you press 🔚 or the dashed 📡. Switching it on jumps to the end. Off, new lines are added below without scrolling. It shows only in Live, since nothing new arrives in History.

**A refresh (F5) keeps your place:** the same line at the same height, in that tab and that view. If you were at the end, it opens at the end again. Another tab, or another day or playthrough, opens at the end.

## Picking what to read

### History

The **History** picker lists:

- **Live (current save):** the running game. Its box is green.
- **Playthroughs:** newest first, named after your character.
- **The conversation log,** by real day. It keeps every line ever said, but has no places or game time.

With Live picked and no game running, the page shows your newest playthrough instead, in an amber box (*⚠ No game · newest: Omicron 11/28*). It switches to the live game by itself when you start playing. If the game closes while you watch, its lines stay, with *⚠ Live: no game running*.

Click the word *History* to go back to Live.

### Modlists

If Loreview finds more than one SkyrimNet install, ☰ shows a modlist picker. ● marks the one being played, or played last: the page starts there, and *Live* always reads it. Picking another modlist opens its newest playthrough.

Each modlist is named after its MO2 instance, mod or game folder. When two share a name, their parent folder is added, such as *ADT (Modlists)*. How they're found: [How it works](HOW_IT_WORKS.md#finding-skyrimnet).

The address keeps the modlist and view (`#ml=…&view=…`), so a bookmark opens them again.

### When you load an older save

Loading an older save cuts the playthrough's events back to that save. The memories, pictures, saves and mod events from the play you undid have no chat line left. So they fold into one **⏪ N from play a loaded save took back** card, at the last line before them, with a ⏪ *N from undone play* marker. Click it to unfold them, and again to fold them.

The fold card hides when all its kinds have their cards switched off in 📌. Its marker hides when all of them have their markers off.

## The chat

### Speaker boxes

Each turn, an NPC's or yours, is one box outlined in the speaker's colour, with their thoughts and lines together. Yours are player blue, shifted right, with thick sides and a striped backing. The header shows the name, the game date and time, and where in the cell they were.

Inside a box:

- 💭 **Thoughts** sit in a paler bubble, a little narrower than spoken lines.
- **Spoken lines** start with **To *listener*:**, the listener's name in their own colour.
- 🗣️ marks background chatter.
- 🎮 marks the game's own dialogue: a line you picked in the game's dialogue menu, or an NPC's recorded reply. It has a dashed outline and no fill. SkyrimNet didn't write these, so their 🧾 lists the AI requests made around them instead (reactions, actions they set off).

### Other lines

- **Narration** is in gold italics, with 📖 for books and 💤 for going to sleep and waking up.
- **Your own lines** are blue.
- **Actions** get their own line, behind their kind's icon (see the 🤝 menu below).
- **Arrivals:** a band with › chevrons marks each change of cell, in the colour of that cell's block on the timeline: "📍 Arrived at **Whiterun** from Drunken Huntsman". Where you came from is greyed, so a door and a jump across the map (fast travel, `coc`) read differently. Under it: the game date and time, and *Here for*, the real time spent there (gaps over 20 minutes left out; shown once it reaches a minute).
- **The end:** **● Now** and the game time of the latest line (Live), or *End of this playthrough* / *End of this day* (History).

### Notes under replies

These come from SkyrimNet's prompt logs, so they need `loreview.bat` or the live game, and only show while those logs still exist.

- 🎯 **An action the AI picked** in that reply (`ACTION: drink_alcohol PARAMS: …`). SkyrimNet removes it from the saved line, but the logs keep it. It's what the NPC tried: SkyrimNet drops an action that isn't allowed at that moment, so it may not have happened. Stubs (`speak`, `None`) and the game master's directions are left out.
- 🧠 ***recalled 2 memories***, when the prompt recalled memories. Hover to read them. Click to open the line with only its memories, each as a small card (when, emotion, ★ importance, text, tags).
- 🏞️ ***saw a new scene***, when the prompt had a new OmniSight scene for that NPC. Each NPC is compared with their own last reply, so NPCs standing apart don't set it off every line. The same room reworded counts as new. Hover for the whole scene and who was in view. Click for the scene with the vision request that described it, and its picture if the page kept one (see 👁️ under [The context column](#the-context-column)).

### Markers

📌 markers sit after the line each context-column card belongs to: *🧠 Hadvar memory created*, *📔 Camilla Valerius diary written*, *📷 Embershard Mine captured*, *🧩 IntelEngine · follower recruited*.

- **Click** a marker to bring its card into view. With the context column hidden, it opens the card instead.
- **Double-click** to open it, like clicking the card's text.
- A *📔 diary written* line in the chat is its diary's marker and works the same way.

### The chat bar

| Button | What it shows |
|---|---|
| 📖 | Narration |
| 💬 | Dialogue |
| 💭 | Thoughts |
| 🧾 | Notes under replies: 🧠 recalled memories, 🏞️ new scenes, or all |
| 🤝 | Actions, by kind (below) |
| 🗣️ | Background chatter |
| 🎮 | The game's own dialogue |
| ⏫ ⏬ | Previous / next arrival in a cell. Before the first: the top of the chat. After the last: its end. |

Each has a count beside it.

**The 🤝 actions menu** switches each kind of action, or all at once: 🎬 custom actions, 🪙 trades and purchases, 💰 gold and debts, 🎁 items given and taken, 🗝️ looting, 🍖 consumed (food, drink, potions), 👊 brawls and fights, 🫳 pickpocketing, 🧭 followers (joining, leaving, waiting), 🪑 furniture, 🎯 actions a reply picked. Off at first: ⚠️ failed actions and 📊 relationship checks.

## Filter and find

### 🔍 Filter

Click 🔍 or press `/`. Type a name or any words, and the chat keeps only the lines holding them:

- in what was said, thought or narrated, or
- as who said it, or to whom.

"Hadvar" keeps his lines, lines to him, and lines that mention him. "dragon" keeps every line about dragons. The context column keeps only the cards holding them. Places, speaker boxes and markers with no match hide too.

The list offers everyone who spoke or was spoken to. Beside the box: × clears it, then the number of matching lines · cards, and ▲ ▼ for the previous or next run of matches. A new run starts in a new place, or after 5 real minutes without a match.

On the timeline, a bar in the name's colour runs under each stretch of matching lines (with 👥, where that NPC was present).

### 🔦 Find

Beside the filter, off at first. On, nothing is hidden: matches are outlined in amber, the rest is greyed in place, and ▲ ▼ step through matching lines one by one.

### 👥 Present

Beside 🔦, off at first. The filter's name stands for a person, and the page shows what they were around for, using SkyrimNet's record of who was nearby for each event. That's every line said or thought near them, by anyone, whether it names them or not.

- With 🔦 off, you see only what they were around for.
- With 🔦 on, the rest stays in place, greyed: what they took in, and what passed them by.
- In the context column, their own memories and diaries and the mod events they were at stay bright. Picture cards still go by their text.
- 👥 decides what matches; 🔦 decides whether the rest is hidden or greyed.

Names come from SkyrimNet's list of the NPCs it has met (with `loreview.bat` running), so someone who only ever stood by counts too. Words that aren't someone's name here (*dragon*, *ale*) go by the text. The conversation log records nobody nearby, so there it also goes by the text.

## The context column

The column on the right. 🗂️ in the top bar shows or hides it.

### Kinds of card

| Kind | What it is |
|---|---|
| 🧠 Memories | NPC memories: owner, emotion, importance, kind. Background knowledge is left out, and so is SkyrimNet's memory copy of a diary entry while 📔 cards are loaded. |
| 📔 Diaries | NPC diary entries, as formatted text. Each sits at its *diary written* line, or after the last event it covers. |
| 📷 OmniSight | OmniSight pictures with their descriptions. Click the picture or text to see both large. Middle-click the picture for a new tab. |
| 👁️ Views | What OmniSight saw just before NPCs spoke, with the place and game time. Off at first. More below. |
| 🪪 Bio updates | Dynamic bio updates: the AI's note on what it changed, then the bio's sections that really changed, were added or dropped. Click the text for the whole new bio. |
| 💾 Saves | Saves you made: name, screenshot, time, character, level, race, play time and place. Off at first. More below. |
| 🧩 Mod events | Other mods' events, taken out of the chat: the groups in your `config.yaml` (IntelEngine, PoliticalEngine…), plus a group of its own for any event type the page has no style for. |

Each kind also has 📌 markers in the chat.

**👁️ Views:** SkyrimNet keeps only the latest view's picture, in memory. So while the live page is open, it saves each new one in your browser (the newest 400, about 1–2 MB each). A view from before, or one made with no page open, has no picture. Views from play that loading an older save undid are left out. A view more than a few seconds after the last line counts as undone play too, until your next line arrives.

**🪪 Bio updates** come from the prompt logs (SkyrimNet records no event for them), so they show only while those logs last. A reply saying *No significant updates warranted* often changed several sections anyway, which is why the card checks.

**💾 Saves** are read from the save files' headers: each MO2 profile's `saves` folder, or `Documents/My Games/Skyrim…/Saves`. Only saves still on disk can show.

- **Left out:** autosaves, quicksaves, and saves made without SkyrimNet.
- **Names:** a save from the game's menu shows as *Save 12*. One made from the console (`save name`) has a black screenshot, so its card has no picture.
- **Which playthrough:** SkyrimNet writes its playthrough into each save's SKSE cosave (the `.skse` file beside it), so a playthrough lists exactly its own saves. A conversation-log day lists that day's saves from any playthrough. A save copied into several MO2 profiles shows once.

**🧩 Mod events:** an unknown event type gets its own group (`dragonsense_event` → *dragonsense*). Give it a `column:` group in your settings to rename or recolour it.

### Where each kind shows

📌 in the top bar has a row per kind of card in this view, with two ticks:

- **📌 chat:** its markers after the lines.
- **▤ column:** its cards in the column.

They're separate, so a kind can show in both, either, or neither. *all* ticks or unticks a whole column (half-ticked when mixed). Clicking the marker of a hidden card opens it in a popup.

### In Live

Cards are read from SkyrimNet's database at most every 30 seconds, so a new memory or diary can take that long to show. 🔃 at the top of the column reloads them now. (SkyrimNet can't save while its database is being read; reading it after every line made its saves fail with "database is locked".)

### Column buttons

| Button | What it does |
|---|---|
| 🤏 | Compact: OmniSight pictures small (16:9) with the first four lines of their description, and the start of each diary. A picture's popup still has the whole description. |
| 🔄️ | Line up: each card sits beside its chat line (below). |
| ⏫ ⏬ | Previous / next card (only with 🔄️ on): scrolls the chat to that card's marker, a third of the way down, with the card beside it. Press again while it glides to step on. |
| ⤓ | Keeps the outlined card in view (with 🔄️ off). |
| 🔃 | Reload the cards now (Live). |

### Following you

With 🔄️ off, the column follows what you read:

- Cards whose marker is still below the chat are dimmed. Cards whose marker you can see are lit.
- The **outlined** card is the one whose marker is nearest the middle of the chat (near the top or bottom at the very start or end). Its marker and connector are brighter. ⤓ keeps it in view, gliding to each new one.
- It works the other way too: scroll the column and the chat follows.

### 🔄️ Line up

Each card sits beside its chat line, and the column scrolls with the chat (the mouse wheel over the column scrolls the chat).

- Where cards crowd, the column moves faster than the chat, at most 2.5 times as fast. It starts early and catches up after, so cards sit a little ahead or behind their markers instead of flying past.
- Near the end it runs a little ahead, so the last cards come fully into view.
- Faint hour marks on the left (*8/18/201 4:00 AM, Mor.*) show each new game hour behind the cards, so empty stretches still tell the time.

### Connectors

Each marker on screen runs a line to its card, circuit style, in its own lane so no two cross.

- A marker whose card is scrolled off ends with a ▸. One whose card is hidden has no ▸.
- A card whose marker is scrolled off gets its line from the chat's top or bottom edge.
- **Click a card** (its header or footer) to light up its marker and the line between them. The chat scrolls only if the marker is off screen.

## The timeline

At the bottom, spanning the whole playthrough.

- **One block per stay in a cell,** as wide as its share of the events. With 🌓 on, its share of the time, and an hour or more with nothing happening (sleep, waiting, travel) is greyed. Hover a block for its times.
- **The sky wave** follows the sun: gold at noon, orange at sunrise and sunset, flat at night. ☰ *Sky wave* sets how strongly it shows. The conversation log has only real time, so it has no wave.
- **The cursor** shows the date and time of what you're reading. Coloured ticks mark memories.
- **Click or drag** to jump.

## Long playthroughs

Only the latest 2,000 lines are drawn when a view opens, so a 15,000-line playthrough opens in about 2 seconds.

- A *▲ N earlier lines* bar sits at the top. Scroll near it, or click it, to draw 2,000 more above. The line you're reading stays put.
- At most 5,000 lines stay drawn. Past that, the far end is let go and gets a *▼ N later lines* bar.
- 🔝 and 🔚 draw the start or the end.
- On the timeline, the drawn stretch keeps its colour and the rest is greyed. Click a grey stretch to draw it.
- The context column and the bars' counts cover the drawn lines. The filter's count covers the whole playthrough.

**In game,** the page draws 300 lines at a time and keeps at most 1,000, because Magelight's browser is much slower at laying out a page. Live in game loads only the newest 100 events at first (☰ *Live history*). A note at the top says how many earlier ones there are; History has the whole playthrough.

**When a view opens,** the chat and cards come first and the prompt log (tens of MB) a few seconds later. Until then, 🧾 buttons aren't greyed yet, and 🎯 notes and 👁️ cards are still to come. Opening a 🧾 loads it at once.

## The prompt popup

Click any line. A popup shows the line at the top, and below it the AI request that produced it: model, tokens, time, then each message as formatted text, and the event's raw data at the end.

- **One reply often holds a thought and a line.** The popup shows every line from the same reply, and they stay highlighted in the chat.
- **Consecutive messages from one role** share one box and label, such as *USER · 15 messages*.
- **source** (above the prompt) shows the exact text.
- **The dropdown** lists the messages and headings, follows your scrolling, and jumps to the one you pick.

### Popup buttons

| Button | What it does |
|---|---|
| 🏷️ | Pick the prompt's sections to show (below). |
| 🔍 | Find words or a name in the popup (below). |
| 🧾 | Show or hide the prompt. Greyed with ❌ when none was found: hover it for why. |
| ⛶ | Fill the window; again to go back. The next popup opens the same way. |
| × / Esc | Close. |
| ◢ | Drag the corner to resize; the next popup opens at that size. Double-click it for the usual size. |

A popup with its prompt and one without (a memory on its own) each keep their own size.

### 🏷️ Sections

🏷️ lists the prompt's headings: *Potentially Relevant Memories*, *What You Currently See Around You*, *Background*, *Speech Profile*… A message with no headings is split at its **bold** lines (STYLE, HARD RULES…).

- Tick some to show only those. *whole prompt* shows everything again.
- While some are picked, the button is lit and counts them (3/30).
- Picks stay on from one popup to the next, and on reload. A prompt with none of the picked sections says so, with a link to show it whole.

**`*` marks the cached part** of the prompt (`cache_control`): after its role and its sections, with a green bar on its left. The header says how much was marked (66% cached \*). That's what the request asked to cache; the logs don't say whether it was used.

### 🔍 Find in the popup

Marks words, or a name from the filter's list, in the line or card and its prompt. ▲ ▼ (or Enter and Shift+Enter) step through the matches. It starts at the second letter. Collapsed blocks aren't searched.

### Cards' 🧾

🧾 in a card's top line opens the card in the same popup, with the prompt that wrote it. Diaries and pictures sit beside their prompt; memories and mod events sit above it, like a chat line. 🧾 is boxed in white when there's a prompt, and greyed with ❌ when there isn't.

Clicking a memory's or mod event's text opens it with its prompt. Clicking a diary or picture opens it with the prompt hidden.

Prompts come from SkyrimNet's request log (since the game started) and its prompt log files.

## When there's no prompt

The popup says which case it is.

- **The text wasn't written by the AI.** The page finds a prompt by looking for the line's text in an AI reply. Only AI-written text can match: NPC lines and thoughts, game master and narrator lines, memories, diaries, OmniSight descriptions. Your own lines, game events (books, sleep, deaths) and actions can't. The popup lists the requests made around that moment instead.
- **The prompt log was deleted.** SkyrimNet keeps only its last few prompt logs (`openrouter_input*.log`) and deletes the oldest as you play, often after a day or so. A green double line in the chat marks where the logs begin: ▲ *prompts unavailable* above, ▼ *prompts available from* below. Lines above it have a grey-and-black strip on the left, and so does the timeline.
- **The page was opened from disk** (no `loreview.bat`): only SkyrimNet's request log since launch is searched. Start `loreview.bat` to search the log files too.
- **A mod wrote the memory.** A memory with no chat event and no matching reply was written by a mod's code, such as Immersive Diseases' illness memories. Its 🧾 is greyed and its tooltip lists the memory's tags.

**Two mods get a match anyway:**

- **Narrative Engine** fills in its plot memories from its director's plan. Their 🧾 opens that plan: the Narrative Engine request answered in the 15 seconds before the memory, naming someone the memory names.
- **IntelEngine** writes its social events ("Fridrika met with Katla") from its story request. Their 🧾 opens the latest story request in the 10 minutes before, naming both people. Its other events, such as tasks, are written by code; their 🧾 is greyed.

## The ☰ menu

| Item | What it does | At first |
|---|---|---|
| Modlist | Pick a SkyrimNet install (when there's more than one). | |
| Show event ids | Event ids on lines, request ids on prompts. | off |
| Show empty responses | Lines SkyrimNet stored with no text ("Lucia said nothing"). | on |
| Show real-world time | The real date and time beside the game time, everywhere. | on |
| Show locations on lines | Where the speaker was, in each line's header. | on |
| Show line bubbles | A rounded box around each spoken line. Off: the text alone in its speaker's box. | on |
| Use emoji | Coloured emoji instead of plain line icons. | off |
| Short game dates | *8/18/201 12:40 AM, Mor.* instead of *12:40 AM, Morndas, 18th of Last Seed, 4E 201*. | off |
| Text size − / + | All text, 70% to 160%. | 100% |
| Column width − / + | The context column's share of the window, 25% to 60%. | 40% |
| Sky wave − / + | How strongly the timeline's day and night wave shows, 0% (hidden) to 100%. | 70% |
| Live history − / + | How many of the newest events Live loads: 100, 300, 1,000, 3,000 or all. Each browser keeps its own. Changing it reloads Live. | 100 in game, all in a browser |
| 🎮 In game | The in-game key (see [In game](#in-game)). | |
| About 📜 Loreview | Version, author, whether `loreview.bat` is serving the page, where the data comes from. | |

## In game

You need [Magelight UI](https://github.com/Severause/MagelightUI) 1.9.0 or newer.

- **F7** opens the page over the game, which pauses while it's open. F7 or Esc closes it.
- With Magelight **1.11.0** or newer, Loreview is also in Magelight's mod list: press its toggle key (Page Up) and pick it.
- When the in-game page first connects, the `loreview.bat` window says *In-game view connected*.

### Without loreview.bat

The in-game page shows only the live game, and History's box says so. The context column shows where `loreview.bat` is, with 📋 to copy the path: press Win+R, paste, Enter. The page checks every few seconds and reloads once it's running, and again if it stops.

Under MO2, the game sees the mod inside `Data`, so that path is right only once Loreview has been opened in game while `loreview.bat` ran; it remembers the real path then. Until then, find it in the Loreview mod's folder (MO2: right-click the mod, *Open in Explorer*).

### Changing the key

☰ shows the current key (🎮 *In game*): *no key set* when there's none, *not set up* when the in-game view isn't installed. Without `loreview.bat`, it asks you to start it to see the key. Hover it for these steps:

1. Copy `Magelight/Loreview/manifest.json` from the mod to the same place in MO2's overwrite folder (or a mod that loads after Loreview).
2. In the copy, change `"hotkey"`. `"hotkeyPause": false` keeps the game running while the page is open.
3. Restart the game. Magelight reads its mods only at start.

Updating Loreview leaves your copy alone. If you put the copy in another mod, the game follows the load order, but ☰ shows the newest copy in your mods, which may not be that one.
