# Site, Build Lab, Public Builds (moved from the main doc 2026-12-01)

## Site structure
- Home tabs: beginner | intermediate | advanced | public | feedback. Tab list in build.py (`LEVELS + ["public","feedback"]`,
  `TAB_NAME`), panels `lv-<tab>`. site.js `okLv` must list every tab; it dispatches the `msg-home` event on render.
  `#public-ID` maps to the public tab. The class bar is hidden on public and feedback via `.homebar[data-lv=...]` CSS.
- Site font (user, 2026-12-01; pushed ee70331, it went live with 402215c from the importer session; live checked):
  gear menu in the header (build.py settings_menu, `.set-dd`), clean (Inter) is the DEFAULT, pixel = `html.fpx`, localStorage `font` (boot script in layout + site.js
  paintFont). theme.css: write pixel text as `font: var(--pw) calc(Npx * var(--ps)) var(--font-pixel)`, h1 sizes x `var(--hs)`, small labels as
  `font: var(--uw) Npx var(--font-ui)`, so both fonts work. The exported image (canvas) stays pixel. Phone: home tabs in 3 + 2 rows in the clean font.
  Checked in the local preview: home, guide, Build Lab (6MT7KSVF at 1520x760) and 375 px.
- Header: Builds dropdown (click, not hover, Esc closes) and "Build Lab" (`UI["planner"]`, short `planner_short` = "Lab").
- Videos: beginner_video.py, chapter buttons `.vjump`; HOWTO video wm-57jIaiJU in Public Builds and the Import box.
- Admin page at `/admin/` (noindex): queue of reported/hidden builds AND feedback (kind "f"), restore/delete/ban.

## Build Lab (planner.js)
- State in URL: `#z` payload, short links `#s=` (SHORT/readShort), public build `#p=ID`.
- Simulate dropdown in the top bar (`.pl-simwrap .pl-simdd` — keep it scoped, Import also uses `.pl-simdd`).
- Simulator target: Emperium Festival only. The MVP targets were taken out of the selector on 2026-11-30 (user); web.mvp_fight still works but no page uses it, and MVP fights are not a goal now.
- Meter (`mt*`) like the in-game DPS meter, run up to 40 min.
- `noEvo`: skills are not auto-evolved (Signum Crucis evolution is a level-up choice in game).
- Import: game export code, PDF (text joined with spaces), short link.
- Publish dropdown (`pubToggle`, `drawPub`): name, author, goal, Oath select (Hell 15 only, 1-40), description,
  optional game code, Turnstile. Body `{payload,name,author,goal,oath,descr,game_code,turnstile}`. Link after publish: `../?pb=ID#public`.
- Turnstile site key `0x4AAAAAAGRmAtBmn1kf1k5s` (public; in planner.js `TS_SITEKEY` and public.js). Hostnames: github.io site + localhost.

- Engine preload (user, 2026-12-01; pushed f16cc0a): boot calls loadEngine() 0.3 s after the first render (not with saveData or ?test=); no "Loading the engine" text any more. SIMASK = Simulate
  was pressed: only then results are drawn and render() runs the engine again. Pressed early: the button is disabled ("Simulate...") until the result. A failed silent preload shows nothing; the next
  press tries again. The simulation itself still blocks the page (E45SDPPZ ~6 s in the preview): a Web Worker would fix it, not done.

## Public Builds / Feedback (public.js + Worker)
- Worker URL `https://msg-builds.YOUR-SUBDOMAIN.workers.dev`. Bindings: KV `BUILDS`, D1 `msg-public` as `DB`.
  Secrets: ADMIN_KEY, IP_SALT, TURNSTILE_SECRET. Allowed origins: the github.io site and http://localhost:8765.
- IDs: 8 chars, regex `/^[2-9A-HJ-NP-Z]{8}$/`.
- Endpoints:
  - `POST /p` publish, `GET /p?cls&goal&oath&sort=top|new&page` list (default: verified first, then newest), `GET /p/ID`, `DELETE /p/ID` (X-Edit-Key or admin), `POST /p/ID/report`.
  - `POST /v {kind:"b"|"f", id, value:1|-1|0}` → `{likes, dislikes, value}`; one vote per IP hash per item, 300 votes/day.
  - `POST /f {author, cat:idea|bug|other, body(10-500), turnstile}` → `{id,key}`; `GET /f?cat&sort=new|top&page` (24/page);
    `DELETE /f/ID`; `POST /f/ID/report` (stored in reports as `build_id = "f:"+id`).
  - Admin: `/admin/queue`, `/admin/restore/(f/)ID`, `/admin/ban/(f/)ID` (ban hides the author's builds and feedback).
  - Short links `/b`. Verified builds: the game export code is checked against the official relay; a verified Hell 15 run overrides the typed Oath.
- Class bar in the Public Builds tab (2026-12-01, user; pushed b15270c, without planner.js, planner/ and calc.json, which hold unfinished engine work): public.js `.pubcls` clones the home `.clschip` buttons between Watch how and the grid; a click clicks the original chip (one state, #public/<class>). load() also drops replies of an older filter. Checked locally, desktop and phone.
- Anti-spam: IP hash = sha256(IP_SALT+ip); builds: no daily cap since 2026-11-25, only the 120 s gap (KV pt:); feedback: 5/day + 120 s gap (fd:/ft:);
  20 reports/day per IP, 5 reports from different IPs hide the item; offensive-word filter; at most 1 link; Turnstile.
- Browser storage: `msg-votes` (own votes, `kind:id` → ±1), `msg-fb-keys` (edit keys of own feedback), `msg-pub-author`.
- DB tables (schema.sql + migrate_votes.sql): builds (+oath, likes, dislikes), reports, bans, feedback, votes(kind,item_id,ip_hash).

## Fixed bugs worth remembering
- DPS meter (2026-11-30): commit 9d4eb82 put caster rows in the timeline but planner.js mtName threw on unknown keys, so the meter showed
  no rows for any build with skills. Fixed in mtName/mtIcon (data.json meterNames). Rule: check UI changes in the browser before pushing.
- Simulate dropdown opened Import (shared class) → scoped selector.
- PDF import glued the code to the page number → join with spaces + regex.
- "See it in Public Builds" link used `#public-ID` → `?pb=ID#public` (old format still accepted).
- Gallery not loading when tab opened before public.js → self-check of the selected tab on load.

## 2026-12-01: review of explicacao.mp4 (Build Lab, Upgrade priority tab) - nothing changed yet
- Frames only; the user's narration was NOT heard (no Portuguese speech-to-text installed), so the requested change is unconfirmed.
- Seen at the user's window (~1900px, `.pl-stage` left column): the priority table is wider than the column, `.tw` clips it and the delete (x) button is cut off.
- Title bar folds the whole box; state is kept in localStorage `msg-planner-folded` per box, so the tab can open empty after a reload or tab change.
- "+ Add to priority" opens the list (#pl-edit) below Favourites, off screen, and the page scrolls away from the table.

### Same day: user explained it by text and approved; PUSHED 2026-12-01 (717b842)
- Wish: the Upgrade priority tab should use the whole screen and avoid page scroll.
- `TAB === "sk"` adds `.pl-full` to `.pl-stage`: Character, My builds and Build totals are hidden (CSS) only there. `fitFull()` sets `--sktop`, so above 1100px the panel ends at the window bottom.
- skHtml: 3 columns (`.pl-sk3`): priority | banish + favourites | always-open list with search (`upPickHtml`, UPKIND prio/ban/fav, UPQ, `wireUp`). No data-box, so it never folds. Old drawUpPick removed.
- Inner lists are `.pl-skscroll[data-keep=...]`; render() restores their scroll. Tablet: priority on top; phone: one column, two-line rows.

### 2026-12-01 (later): same full-screen scheme on EVERY Build Lab tab; PUSHED (af52a27)
- `.pl-stage.pl-fit.pl-t-<tab>`: Character + My builds on the LEFT (user wish), the tab in the middle (`.pl-list` + `#pl-edit` side by side), Build totals on the right (hidden on sk). Replaces `.pl-full`.
- Above 1100px the stage ends at the window bottom (`fitFull`, `--sktop`), panels scroll inside. `isFit()` / `defSlot()`: the editor is always open (weapon, first slot with sockets, pact, album); no x/Done there, Esc does nothing. Below 1101px it opens and closes as before.
- Cards tab (desktop) shows only the card sockets of the item. Pickers (pact, dish, album, plagiarism) block and say `listFull` when full, and stay open after a pick.
- Page width on the Lab: up to 1840px from 1600px. Phone order: Character, tab, My builds, totals.
- Fixed: 717b842 reused the text key `upFull` (account option), so a full Banish/Favourite list showed the wrong note. Now `listFull`. Check for duplicate keys in T before adding one.
- PUSHED after (e99f1b2), without planner/calc.json and its data-v: another chat was editing calc/engine (12:30), not published. Slots keep grade and cards on one line so 12 full slots fit at 1520x700; saved build names get an ellipsis.

- 2026-12-02 (local, NOT pushed): Import picked the wrong MVP pet: 7 pets share egg_shadow (and other eggs are shared too), gameIcons.pets kept the last one
  (4CC4NF3H Fallen Bishop -> Fallen Randgris). planner.js impFromDoc: pet by English name, then by description in any language, icon only as a fallback. Checked in the
  local Lab (port 8767): pet fallen_bishop, simulate 121,3.
