# Gotchas

Things about Loreview, Magelight and SkyrimNet that aren't obvious from the code, found while testing.

## In game (Magelight)

- **A page-only fix doesn't need a rebuild during a live test.** With Magelight's dev mode on, it watches the installed view folder and reloads the view when a file there changes (`Magelight[dev]: watching …\Magelight\Loreview\views\viewer for view N (hot reload)` in `Magelight.log`). Copy the fixed `index.html` into the installed mod's `Magelight/Loreview/views/viewer/` and look again; build the zip with `--package` only for the release. A change to `serve.py` still needs Loreview's window restarted.
- **Magelight's browser (Ultralight) draws no `<datalist>` list.** The 🔍 names show in a list of the page's own there (`ownList()`, on when the user agent says `Ultralight/`; `?ownlist` turns it on in another browser).
- **SkyrimNet's live feed and its database name actors differently.** The feed sends an id as 16 hex digits (`"5ABA8458A177CFFE"`), the database as the number (`6537683325282668542`). `actorKey()` turns both into one key; `--check`'s browser step asserts it, because the headless check only ever sees the database.

## Live tests

- **Name the NPC in a step, don't describe them.** "Pick someone who never spoke" left the tester guessing: look them up in the playthrough's database first (present in `actor_UUIDs`, never `originating_actor_UUID` or `target_actor_UUID` of a dialogue or thoughts event) and write the name into the step.
