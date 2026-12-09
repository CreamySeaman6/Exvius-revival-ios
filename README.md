# Exvius Revival for iOS

Play **Final Fantasy Brave Exvius** (Global) on an iPhone again, with the **unmodified App Store app**, against a game server you run yourself.

This project runs the [Exvius Offline](https://github.com/Elvlin/exvius-offline) game engine as a server in Docker. The iPhone app thinks it's talking to the original servers. Nothing on the phone is modified apart from trusting one private certificate.

It also adds a **historical replay**: summons, Vortex events and shops follow Global's own release history, starting at Noctis's December 2016 banner and moving three historical weeks per real week (two per week from the first Neo Vision banner in August 2020). The permanent summons only draw units that had come out by then, holiday banners arrive the week before each real holiday, and a "This week" notice on the News board lists what just arrived, and the home screen banners show that week's events. The week changes on Sunday at 10 PM US Eastern by default. With the replay off, banners rotate randomly every week instead.

> Tested with the Global app at build 1167 (`ver.9100`) on an iPhone 17 Pro running iOS 27, with the server on an Unraid NAS. The same Docker setup is meant to run on any computer that runs Docker.

---

## What you need

- **The app on your iPhone.** FFBE is no longer in the App Store, but if your Apple account ever downloaded it, it's under **App Store → your account → Purchased**.
- **A computer to run the server**, on whenever you want to play. The default below is a Windows, Mac or Linux PC with **Docker Desktop**. A NAS or home server works the same way (see [Other hosts](#other-hosts)).
- **About 17 GB of free disk space** during setup, 15 GB afterwards.
- **A free [Tailscale](https://tailscale.com) account.** Tailscale connects the phone to the server, at home or away, without opening anything on your router. You install the Tailscale app **on your iPhone only**; the server brings its own copy.

## Quick start

The whole setup in order, one action per step. Each part links to the full instructions in [Setup](#setup) if you get stuck.

**On the computer that will run the server**

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/), open it, and leave it running.
2. Make a folder called `exvius` and put this repository in it as `exvius/repo` ([details](#1-install-docker-and-get-the-files)).
3. Open a terminal in `exvius/repo/ios-server`.
   - **Windows:** open that folder in File Explorer, click the address bar, type `powershell` and press Enter.
   - **macOS:** open **Terminal**, type `cd ` (with a space), drag the `ios-server` folder into the window, and press Enter.
   - **Linux:** `cd` into the folder.

**In Tailscale (on the website)**

4. Create a free account at [tailscale.com](https://tailscale.com).
5. In the [admin console](https://login.tailscale.com/admin), go to **Settings → Keys → Generate auth key** and copy the key ([details](#2-tailscale)).
6. In the terminal, run `cp .env.example .env`, open `.env` in a text editor, paste the key after `TS_AUTHKEY=` and save.

> **You don't install Tailscale on the computer.** The server's container runs its own copy and joins your Tailscale account by itself as a machine called `ffbe`. If the computer already has Tailscale, that's fine; the container shows up as a separate machine.

**Back in the terminal**

7. Run these one at a time, waiting for each to finish:

   ```bash
   docker compose build
   ```

   ```bash
   docker compose run --rm server fetch-data
   ```

   ```bash
   docker compose up -d
   ```

   The second one downloads about 14.9 GB and takes a while. If it stops, run it again; it picks up where it left off.
8. Run `docker compose logs -f server` and wait for a line ending in `http://100.x.y.z/ca.mobileconfig`. Write down that `100.x.y.z` address, then press Ctrl+C. The server keeps running.

**In the Tailscale admin console**

9. **Machines → ffbe → ⋯ → Disable key expiry.**
10. **DNS → Nameservers → Add nameserver → Custom.** Enter the `100.x.y.z` address, turn on **Restrict to domain**, enter `gumi.sg`, and save.
11. Add one more nameserver the same way, with the same address, restricted to `exvius.com` ([details](#5-tailscale-admin-console)).

**On your iPhone**

12. Install **Tailscale** from the App Store, sign in with the same account, and turn it on.
13. Install **FFBE** from **App Store → your account → Purchased**.
14. In **Safari**, open `http://100.x.y.z/ca.mobileconfig` (your address) and tap **Allow**.
15. **Settings → Profile Downloaded → Install.**
16. **Settings → General → About → Certificate Trust Settings** → turn on **Exvius Offline Root**. The game won't connect without this ([details](#6-iphone-trust-the-certificate)).
17. Open the game and let it download. After you've logged in once, close the game fully (swipe it away) and open it again ([why](#7-play)).

**Every time you play:** the computer is on with Docker running, and Tailscale is turned on on the phone.

## How it works

```
iPhone (stock FFBE app, Tailscale on)
   │  "where is v900-lapis.gumi.sg?"
   ▼
Tailscale split DNS ── only gumi.sg / exvius.com questions ──▶  ffbe (your server's own Tailscale address)
   │                                                               ├─ DNS: answers gumi.sg / exvius.com with its own address
   │  HTTPS to v900-lapis.gumi.sg                                  ├─ HTTPS 443: game API and game file downloads
   └──────────────────────────────────────────────────────────▶  └─ HTTP 80: the certificate profile for the phone
```

- **Its own Tailscale address.** One container, `ffbe`, runs Tailscale (joining your tailnet as a machine called `ffbe`) and the game server together. If either stops, both restart together. Nothing listens on your computer's own ports, so it can't clash with anything else you run.
- **A tiny DNS responder.** It answers only `gumi.sg` and `exvius.com` names. A Tailscale split-DNS rule sends the phone's lookups for those names to it. Nothing else about your phone's or tailnet's DNS changes.
- **A private certificate** that can only vouch for `gumi.sg` and `exvius.com` (an X.509 name constraint). You install it on the phone once, and it can't be used for any other site.
- **The game data** (about 14.9 GB) is downloaded during setup from a copy of Exvius Offline's data hosted with this project.

Everything the stack creates lives in one folder (`FFBE_DIR`). [Removing everything](#removing-everything) is at the end.

---

## Setup

The commands are the same on Windows (PowerShell), macOS (Terminal) and Linux unless noted.

### 1. Install Docker and get the files

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and start it. It includes `docker compose`. On Windows, if Docker Desktop won't start, hardware virtualization is probably turned off in your PC's BIOS/UEFI settings: turn it on and restart. On Linux, Docker Engine with the Compose plugin also works.
2. Make a folder for everything, for example `exvius` in your home folder, and download this repository into it as `repo`:

   ```bash
   mkdir exvius
   cd exvius
   git clone https://github.com/CreamySeaman6/Exvius-revival-ios.git repo
   cd repo/ios-server
   ```

   **Git is optional.** If you don't have `git`, download the repository from GitHub (**Code → Download ZIP**) and unzip it so that the files are in `exvius/repo`. To install git instead:
   - **Windows:** run the installer from [git-scm.com/download/win](https://git-scm.com/download/win) with the default options, then open a new PowerShell window.
   - **macOS:** type `git --version` in Terminal and click **Install** when macOS offers the developer tools.
   - **Linux:** install `git` with your package manager.

All the remaining commands run from `exvius/repo/ios-server`.

### 2. Tailscale

1. Create a Tailscale account, then install the **Tailscale** app on your iPhone and sign in with the same account.
2. In the [Tailscale admin console](https://login.tailscale.com/admin), go to **Settings → Keys → Generate auth key**. Leave it **not** reusable and **not** ephemeral. Copy the key.
3. Create the settings file (this works on Windows, macOS and Linux):

   ```bash
   cp .env.example .env
   ```

4. Open `.env` in a text editor with the command for your system, paste the key after `TS_AUTHKEY=`, and save:
   - Windows: `notepad .env`
   - macOS: `open -e .env`
   - Linux: `nano .env`

   Leave `FFBE_DIR=../..` as it is to keep the data in your `exvius` folder, or set any other path.

The key is only used on the first start. It stays on your computer in `.env`, which git ignores, so it's never uploaded anywhere.

You don't install Tailscale on the computer itself. The container runs its own copy and uses this key to join your Tailscale account as a machine called `ffbe`. If the computer already runs Tailscale, that's fine; the two don't interfere.

### 3. Build and download the game data

```bash
docker compose build
docker compose run --rm server fetch-data
```

`fetch-data` downloads about **14.9 GB**, checks every pack, unpacks it and deletes the download. If it stops for any reason, run it again; it picks up where it left off.

This also starts Tailscale for the first time, so a machine called `ffbe` appears in your Tailscale admin console.

### 4. Start the server

```bash
docker compose up -d
docker compose logs -f server
```

Wait for a line like:

```
[ios-server] ready. Certificate profile for the phone: http://100.x.y.z/ca.mobileconfig
```

Note that `100.x.y.z` address, then press Ctrl+C to stop watching the logs. The server keeps running in the background.

### 5. Tailscale admin console

1. **Machines → ffbe → ⋯ → Disable key expiry.** Otherwise the server drops off your tailnet after about six months.
2. **DNS → Nameservers → Add nameserver → Custom.**
   - Nameserver: the `100.x.y.z` address from step 4.
   - Turn on **Restrict to domain** and enter `gumi.sg`.
   - Save.
3. Add a second nameserver entry the same way, with the same address, restricted to `exvius.com`. It covers the game's notice pages: optional, but it makes those requests fail fast instead of hanging.

If you use custom Tailscale access rules, the phone must be allowed to reach `ffbe` on TCP 80 and 443 and UDP 53. The default policy already allows that.

### 6. iPhone: trust the certificate

1. In the Tailscale app, make sure you're connected and **Use Tailscale DNS settings** is on (it is by default).
2. In **Safari**, open `http://100.x.y.z/ca.mobileconfig` and tap **Allow**.
3. Open **Settings → Profile Downloaded → Install.** It's listed as "Exvius Offline server" and says "Not Verified". That's normal for a private certificate.
4. Open **Settings → General → About → Certificate Trust Settings** and turn on **Exvius Offline Root**. This step is easy to miss, and the game won't connect without it.
5. Test it in Safari: open `https://v900-lapis.gumi.sg/__exvius/hello`. A page saying **"Reachable. You can open the game."**, with no warning, means DNS and the certificate both work.

### 7. Play

1. Open the game. The first launch downloads the game's data from your server; keep the app open until it finishes.
2. After you've logged in once, **close the game fully and open it again** (swipe it away in the app switcher). The server's patched download lists only reach the phone during login, after the game has already decided what to fetch up front, so the second launch is the one that gets them. Without it, the first battle can crash.
3. Music downloads in the background. Until a track has arrived, that scene plays without music; sound effects still work. Leaving the game open on a menu for 10–15 minutes lets it catch up.

---

## Other hosts

The stack is plain Docker Compose, so it runs anywhere Docker does. A machine that's always on (a NAS or home server) means you can play any time without your PC being on.

- **Linux server:** same steps. Install Docker Engine and the Compose plugin.
- **Unraid:** follow the same steps in the Unraid terminal (Compose comes with the **Docker Compose Manager** plugin from the Apps tab), with `FFBE_DIR` set to `/mnt/user/appdata/ffbe` and the repo cloned to `/mnt/user/appdata/ffbe/repo`. Then move the container into the Docker tab ([below](#unraid-run-it-from-the-docker-tab)).
- **Synology and other NAS systems:** need Docker (Container Manager) and SSH access to run `docker compose`. The container needs `/dev/net/tun` for Tailscale, which some NAS systems only provide after enabling it.

### Unraid: run it from the Docker tab

Started with `docker compose up`, the container shows in the Docker tab but Unraid doesn't manage it: no Autostart switch, no Edit, and backup plugins don't know how to bring it back. `unraid/my-ffbe.xml` is an Unraid template for the same container (same image, folders, Tailscale sign-in and settings), so Unraid manages it like any other app.

1. In the Unraid terminal, build the image and remove the Compose-run container (your save, the data and the Tailscale sign-in stay in `FFBE_DIR`):

   ```bash
   cd /mnt/user/appdata/ffbe/repo/ios-server
   grep FFBE_DIR .env
   docker compose build
   docker compose down
   cp unraid/my-ffbe.xml /boot/config/plugins/dockerMan/templates-user/my-ffbe.xml
   ```

   The template assumes `FFBE_DIR` is `/mnt/user/appdata/ffbe` (the `grep` line shows yours). If `FFBE_DIR` is something else, change the three folder paths in step 2.
2. **Docker** tab → **Add Container** → **Template** → under *User templates*, pick **ffbe**. Leave `TS_AUTHKEY` empty (the Tailscale folder is already signed in) and select **Apply**.
3. Turn on **Autostart** for `ffbe`. It now starts after a reboot, and backup plugins stop and start it like any other container.
4. Check it: the `ffbe` icon → **Logs** should show `Tailscale state: Running`, then the server starting.

From then on, don't run `docker compose up` (it would make a second container with the same name). `docker compose build` and `docker compose run --rm server fetch-data` are still fine. Settings are in the container's **Edit** page instead of `docker-compose.yml`.

**Updating** on Unraid:

```bash
cd /mnt/user/appdata/ffbe/repo && git pull
cd ios-server && docker compose build
```

Then **Docker** tab → `ffbe` → **Edit** → **Apply**: that recreates the container from the new image with your settings. (**Restart** keeps the old image.) Unraid shows the image's update status as "not available" because it's built locally; that's expected.

When a new version adds settings, the notes will say so: add them on the Edit page with **Add another Path, Port, Variable, Label or Device**. Copying the template file again would reset your own changes.

---

## If it doesn't work

Watch the server while you open the game:

```bash
docker compose logs -f server
```

| What you see | What it means |
| --- | --- |
| Docker Desktop won't start (Windows) | Hardware virtualization is probably off in your PC's BIOS/UEFI settings. Turn it on and restart. |
| Nothing at all when the game starts | The phone isn't reaching the server. Re-check step 5, and that the hello page in step 6 loads. |
| `TLS handshake failed from 100.…` | The phone doesn't trust the certificate. Check **Certificate Trust Settings** (step 6.4). |
| `OK POST …` lines | The game is talking to the server. |
| `CDN GET … -> 404` | The game asked for a file the server doesn't have. A few of these are normal; a long run of them during the first download is worth reporting. |
| The game crashes when the first battle starts | Close it fully and open it again (step 7.2). |
| A scene has no music | That track hasn't downloaded yet (step 7.3). |

**Logs from the game itself.** iOS hides apps' logs, but the game can upload its own error log to the server. This is off by default, since each upload is tens of MB. While it's on, the game uploads its log once each time you open it. Turn it on when you need a log: set `EXVIUS_CLIENT_REPORTS: "1"` in `docker-compose.yml` (on Unraid, the `EXVIUS_CLIENT_REPORTS` variable in the template), run `docker compose up -d`, open the game and repeat what went wrong, then open the game once more. The phone shows no prompt and no sign that it is sending: the only sign is the server log, which shows a `CLIENT REPORT` line when a log arrives. The game sends every log it still holds at each launch; one that was already saved is not saved again. Each new upload is saved in `FFBE_DIR/server/client-reports/`. Set it back to `"0"` afterwards. To read one:

```bash
pip install cryptography
python3 devtools/decode_reports.py FFBE_DIR/server/client-reports/<file>.txt
```

The server also keeps a record of each request it received, for three days and at most 300 MB, in `FFBE_DIR/server/requests/` (see [Disk use](#settings)).

---

## Known issues

- **Memories from the Aquapolis** (a 2017 exploration event) is hidden from the Vortex. Its stage files (each stage's boundaries, boss and ending, and its treasure chests) were lost from the game data, so every stage was the whole map with no chests and no proper ending. `EXVIUS_HIDDEN_EVENTS: "0"` shows it again (see [Settings](#settings)).

- **Convert to Prism and Convert to Fragments list no units in the first session** after installing the game, starting a new game, or an update that changes the game's function table. The game only takes the Convert table into its list of tables when another table is already loaded as the title screen opens, and the server can only arrange that once your phone has reached the home screen once. From the next time you open the game the lists work. To get them at once, without closing the game: **Menu → return to the title screen → start again**. The lists then work until the app is fully closed. (`EXVIUS_CONVERT_EARLY_TABLE`, see [Settings](#settings).)

## Everyday use

| Task | Command |
| --- | --- |
| See this week's banners | `docker compose exec server python3 /app/ffbe.py rotation` |
| See the next four weeks | `docker compose exec server python3 /app/ffbe.py rotation 4` |
| Restart the replay from its start date | delete `FFBE_DIR/server/state/replay.json`, then `docker compose restart server` |
| Show the save's status | `docker compose exec server python3 /app/ffbe.py status` |
| Restart | `docker compose restart server` |
| Logs | `docker compose logs -f server` |
| Stop | `docker compose down` |
| Unraid | After [moving it to the Docker tab](#unraid-run-it-from-the-docker-tab): start, stop, restart, logs and settings are all on the `ffbe` icon. Commands run inside it with `docker exec ffbe python3 /app/ffbe.py …` (for example `rotation` or `status`) instead of `docker compose exec server …`. |
| Test the Convert screens | `docker exec ffbe python3 /app/ffbe.py convert-test` (Unraid; with Compose: `docker compose exec server python3 /app/ffbe.py convert-test`). Adds ten units, one of each kind the Convert lists treat differently, and says which list each should be in. A copy of the save from just before is kept in `server/state/backups/`; `convert-test --undo` puts it back (the ten units go, and anything else done since). If you ran `convert-test` more than once, each `--undo` goes back one run. |
| Start the game over | `docker compose exec server python3 /app/ffbe.py new-game --yes` (the old save is backed up to `server/state/backups/`) |
| Give yourself items (upgrade materials, etc.) | `docker compose exec server python3 /app/ffbe.py grant-items 20:20100
0700:50 20:203000400:20` (each entry is `itemType:itemId:count`; type 20 = regular item, 21 = equipment id, 22 = materi
a, 23 = important item/ticket. `201000700`/`203000400` are common ore/cryst exploration-drop ids, from `source/server/c
ontent/collection_points.json`) |
| Give yourself summon tickets | `docker compose exec server python3 /app/ffbe.py grant-tickets 10010 5` (the ticket gr
oup id from the banner you want to pull on a Ticket Summon button; `F_TICKET_MST.zF6QIY2r`. `10010` is the standard Rar
e Summon ticket group (`source/server/gacha_standard.json`), accepted by most PAY-tab banners) |
| Give yourself Gil | `docker compose exec server python3 /app/ffbe.py grant-gil 10000000` (credited directly; not affect
ed by `EXVIUS_GIL_MULTIPLIER`) |
| Give yourself a unit directly | `docker compose exec server python3 /app/ffbe.py grant-units 900020401 3` (`MASTER_ID
 COUNT`; `900020401` is King Metal Minituar, normally bought with Lapis -- see `EXVIUS_LAPIS_SHOP_EXCLUDE` below) |
| Give yourself a Vision Card | `docker compose exec server python3 /app/ffbe.py grant-vision-card 215000401 1 1` (`VC_
ID COUNT LEVEL`; a card's id and max level are only in the shipped game data, not this repo -- look it up on the server
: `grep` its name in `FFBE_DIR/data/static/text_decoded/F_TEXT_VISION_CARD_NAME.ndjson`, then its `aU3o2D4t` max-level
field in `.../mst_decoded/F_VISION_CARD_MST.ndjson`) |
| Deliver every dated replay mail right now | `docker compose exec server python3 /app/ffbe.py flush-mail` (ignores the replay's calendar; mails whatever `content/replay_mails.json` has that this save hasn't received yet) |

**Your save** is in `FFBE_DIR/server/state/`. Back up that folder.

**Certificates** are in `FFBE_DIR/server/certs/`. They're made on your computer the first time the server starts and never leave it.

- The root certificate on your phone lasts ten years.
- The server certificate lasts about 13 months and renews itself; the container restarts once to do it.
- If you delete the `certs` folder, install the phone profile again (step 6).

**Updating** to a newer version (`fetch-data` only downloads data packs that changed):

```bash
git pull
docker compose build
docker compose run --rm server fetch-data
docker compose up -d
```

Then close the game fully and open it twice.

**If you downloaded the ZIP instead of using git**, `git pull` won't work. On GitHub, use **Code → Download ZIP**, replace your `exvius/repo` folder with the new files, and copy your old `ios-server/.env` (and `ios-server/docker-compose.override.yml`, if you made one) into the new `ios-server` folder. Your save and the game data are in `exvius/server` and `exvius/data`, outside `repo`, so they're kept. Then run the last three commands above.

## Settings

Settings are environment variables in `docker-compose.yml`. After changing one, run `docker compose up -d`.

**Disk use**

The server keeps its own records for troubleshooting and trims them every hour, so its folder stays small. Your save, the certificates and the downloaded game data are never touched.

| Setting | What it controls |
| --- | --- |
| `FFBE_REQUEST_LOG_DAYS` | Request records (`server/requests/`, one per game request) older than this many days are deleted. Default `3`. |
| `FFBE_REQUEST_LOG_MB` | Request records are also trimmed, oldest first, to stay under this many MB in total. Default `300`. |
| `EXVIUS_CLIENT_REPORTS` | `0` (default) doesn't ask the game for its error log; a log the game already has queued is answered but not saved (the server log shows its size). `1` asks the game to upload its log and saves each upload in `server/client-reports/`, for troubleshooting: while it's on, the game uploads its log (tens of MB) once each time you open it. See "Logs from the game itself" in [If it doesn't work](#if-it-doesnt-work). With `1` the server log also gets `CONVERT-TABLE phone log` lines: what the uploaded log says about the unit conversion table (`F_SACRIFICE_MST`) and which tables the game failed to load. The upload is silent: the phone asks nothing and shows nothing, so look for the `CLIENT REPORT` line in the server log. A log the game sends again is saved once. |
| `FFBE_CLIENT_REPORTS_KEEP` | How many of the game's uploaded logs (`server/client-reports/`, up to tens of MB each, only while `EXVIUS_CLIENT_REPORTS` is `1`) to keep, newest first. Default `30`. |

The container's own log (`docker logs ffbe`) is capped at 60 MB by Docker (3 files of 20 MB).

**Historical replay**

| Setting | What it controls |
| --- | --- |
| `EXVIUS_REPLAY` | `1` (default) follows Global's history: each week shows the summon sets released in that week's slice of history, the Vortex events that launched with them, and permanent summons and exchange shops limited to units released by then (NV EXVIUS appears with the NV era). `0` uses the random weekly rotation below. Only works with `EXVIUS_SUMMON_ROTATION` at `1`: setting the rotation to `0` turns the replay off too, whatever this says. Change it in `docker-compose.yml` (on Unraid, the template's variable), then run `docker compose up -d`. |
| `EXVIUS_REPLAY_FULL_RUNS` | `1` (default): with the replay on, a banner or event is up in every week whose slice of history overlaps its whole Global run, so long banners (weekly free summons, anniversary campaigns) and events stay for several weeks, and some weeks are busier than others. `0`: each banner shows only in the week its start date falls in, and events open beside the banners released with them. Change it in `docker-compose.yml`, then run `docker compose up -d`. |
| `EXVIUS_LATE_BANNERS` | `1` (default) adds Global's banners from September 2023 to the end of service (rebuilt from the wiki and Global's news), puts the cached Global banners of that period on their real dates and hides the placeholder records. `0` goes back to the old placeholder dates. |
| `EXVIUS_LATE_UNCONFIRMED` | `0` (default) leaves out 26 rebuilt 2024 NV Premium Step-Up summons whose existence is only inferred from the 2023 pattern (nothing from Global confirms them). `1` adds them. |
| `EXVIUS_REPLAY_START` | Where history starts in your first replay week. Default `2016-12-16` (Noctis). |
| `EXVIUS_REPLAY_PACE` | Historical weeks per real week, with optional changes by date. Default `3,2@2020-08-20`: three, then two from Global's first Neo Vision banner. |
| `EXVIUS_REPLAY_NV_ERA` | When NV EXVIUS appears among the permanent summons. Default `2020-08-20`. |
| `EXVIUS_REPLAY_NOTICES` | `1` (default) adds a "This week" notice to the News board for each replay week, listing its summons, its deal summons (with what each deal offers), Shop bundles that go on sale that week, mails sent that week, and its Vortex events. `EXVIUS_REPLAY_NOTICE_WEEKS` (default `8`) is how many weeks stay listed. |
| `EXVIUS_NOTICE_ART` | `1` (default) shows each unit's picture on the News notices and the summon Drop Rates pages, taken from the game's own unit files (nothing is downloaded): when the server starts it copies the pictures out of `FFBE_DIR/data/native/common_lang/sd/unit/` into `FFBE_DIR/server/ios-cache/notice-art/` in the background (about 3,700 pictures, under 20 MB; it takes a second or two, and pages opened before that read the picture straight from the game files). Delete that folder to have them copied again. A unit with no picture in the game data gets a blank space. Summon and event banners come from your own data, except the banners of the events added in `source/server/event_history.json`: the server downloads those from the wiki once at startup into `FFBE_DIR/data/native/en/sd/area/` (until then their Vortex tiles show the default picture). `0` shows unit names without pictures. |
| `EXVIUS_REPLAY_FULL_POOL` | Summons paid only with a ticket you can't buy over and over (the Early Bird's Guaranteed NV Summon Ticket, the once-only SP NV tickets, event and login tickets) ignore the replay's unit limit, so a held ticket is a real one-off chance at any unit, NV included. Tickets the Shop sells without limit keep the limit. This setting names more banners by id (default `9200107,9200108`). Ticket-paid banners appear on the summon screen whenever you hold the ticket. |
| `EXVIUS_REPLAY_MARQUEE` | `1` (default) fills the home screen's banner strip with the original banners of this week's Vortex events (the same art as the Vortex tiles, at most `EXVIUS_REPLAY_MARQUEE_MAX`, default `6`). Needs `MARQUEE_FLAG=1`, which turns the strip on; set `MARQUEE_FLAG` to `0` if the home screen misbehaves. Weeks with no dated events show no banners. Tapping a banner opens that event's stages; if the game doesn't find the event it opens the Vortex instead. |
| `EXVIUS_REPLAY_MARQUEE_TAP` | `1` (default) makes a home banner open its event's stages when tapped. `0` makes every banner open the Vortex, as before. Clash of Wills and Dark Visions banners always open the Vortex. |

Your first replay week is recorded in `FFBE_DIR/server/state/replay.json`. Changing the pace later re-times the whole replay from that week. Units you already own stay in your save. Holiday sets come out of the timeline and appear in the week before each real holiday and the holiday's own week. Each holiday brings the next original year that hasn't been shown (if it's less than a year ahead of history), plus any years the replay went past, older ones first. When history runs out, the random rotation takes over with every unit.

**Earned Lapis**

The original game's Lapis income assumed you'd buy Lapis. These settings raise what you earn by playing (Shop purchases are never touched). With the defaults, a story mission's challenges pay about 250 Lapis, a full day of daily quests pays 3,250 Lapis, and every week brings a 10+1's worth of summon tickets.

| Setting | What it controls |
| --- | --- |
| `EXVIUS_GIL_MULTIPLIER` | Multiplies Gil earned by playing: a battle's clear Gil and a quest's own fixed clear-Gil bo
nus (the Chamber of Riches pays almost all its Gil this way, up to 85,000 per run). Default `1` (stock game, off); sell
ing items, units or equipment is never multiplied. |
| `EXVIUS_LAPIS_MULTIPLIER` | Multiplies every Lapis amount earned by playing: mission challenges, event repeats, rank-ups, login and catch-up mails, quests, daily quests. Default `5` (a story mission's challenges, 50 Lapis in the original, pay 250); `1` is the stock game. The challenge screen still shows the original amounts. |
| `EXVIUS_DAILY_QUEST_LAPIS` | Lapis paid by each daily quest (before the multiplier). Default `150`. `0` keeps the old gil/Lapis mix. |
| `EXVIUS_DAILY_ALL_BONUS` | Extra Lapis for finishing all of a day's daily quests (before the multiplier). Default `200`. |
| `EXVIUS_DAILY_CUSTOM` | `1` (default) adds custom daily quests to the original ones: story and Vortex clears, Limit Bursts, spells, Espers, clears with no KOs, trust gains, unit levels, fusions, expeditions, Arena wins, summons and Gil. Each day draws a different mix, never two of the same kind. Their rewards change from day to day: Lapis (up to 2,500), Gil, Rare Summon Tickets, NRG Restores, Metal Cactuars and Gigantuars, Trust Moogles (5% or 10%), and now and then a Guaranteed Ticket. The quests and reward lists are in `source/server/daily_quests_custom.json`. `0` serves only the original daily quests. Lapis rewards now show the amount actually paid (after the multiplier). |
| `EXVIUS_DAILY_QUEST_COUNT` | Daily quests per day while the custom ones are on. Default `5`. |
| `EXVIUS_CALAMITY_WRIT_DROP` | Percent chance that an enemy also drops a Calamity Writ (an awakening material no enemy drops in the original game; it came only from events). Every enemy in a battle and every exploration battle rolls once. Default `0.5`, about one Writ per 20 story missions. `0` turns it off. |
| `EXVIUS_BATTLE_LOTTERY` | `1` (default) rolls each battle wave's enemies every time you start a quest, from the groups the game's tables list for that wave and at their odds, so repeat runs meet different enemies and get those enemies' drops (e.g. Chamber of Awakening's waves pick from 7 groups). `0` always serves the most likely group, as before 2026-11-10. |
| `EXVIUS_GLOBAL_DROPS` | `1` (default) uses enemy drop lists checked against Global's record (the FFBE wiki): story quests keep Japan's drops and add the items the wiki lists that Japan's don't; quests that dropped nothing now drop what the wiki lists for their monsters; event quests that had drops keep them. Event currencies are handled separately (see `EXVIUS_EVENT_CURRENCY_RUNS`). Details: `ios-server/research/DROP_CHECK.md`. `0` serves the old lists. |
| `EXVIUS_CURRENCY_BACKSTOP` | `1` (default): when a cleared battle's enemies dropped event currency (such as Candy) that the game didn't report at the end, the server pays the missing amount itself and adds it to the result, so it always arrives. The server log shows `bundle dropped ... phone reported ...` for each such clear. `0` pays only what the game reports. |
| `EXVIUS_WIKI_DROP_RATE` | Percent chance for each of those wiki-only drops (the wiki records no rates). Default `30`, Japan's most common rate. `0` leaves them out. In `docker-compose.yml`. |
| `EXVIUS_WIKI_REWARDS` | `1` (default) pays the FFBE wiki's first-clear and challenge rewards where they differ from Global's final data and nothing else settles it (37 events, e.g. Esper of Destruction's 100 Lapis first clears; events Global ran twice use them in their first run's week), and brings back 64 challenges Global's final data dropped (Chamber of Supercite's esper trials, Sprouts of Devouring, Esper of Destruction, The Fighting Pits). The challenge list and first-clear rewards the game shows match. List: `ios-server/research/REWARD_OVERRIDES.md`. `0` turns it off. |
| `GACHA_DEALS` | The deal summons Global ran from 2018 on (step-ups with items and discounts, once-per-player free 10+1s, free daily summons, rate-ups and the rest), each on its real date in the replay. Default `1`; `0` leaves them out. |
| `EXVIUS_STORY_UNITS` | `1` (default) has the story characters join when the story reaches them, as in Global: Fina after Lechios Hills (at level 20), Lid after Galebreak, Nichol after the Water Shrine, Jake after Invincible Interior, Sakura after Magic Library – Showdown of Destiny, Blue Mage Fina at the start of Season 3, Runda in Season 4 (Trail to Yorte – Underground Nest). Each joins once per save; if you're already past that point, they join at your next login. `0` turns it off. |
| `EXVIUS_SUMMON_EXCLUSIONS` | `1` (default) keeps units Global never handed out from normal summons out of them: the story cast (Rain, Lasswell, Fina, Nichol, Lid, Sakura, Jake, Blue Mage Fina), story NPCs, and reward, Star Quartz and Raid Summon units, 78 in all, checked against the FFBE wiki. A summon that features one of them still has it. Units you already own stay. List: `ios-server/research/SUMMON_EXCLUSIONS.md`. `0` puts them back. |
| `EXVIUS_LIMITED_FEATURED_ONLY` | `1` (default) keeps limited-time, collaboration and seasonal units (Santa Roselia, the Kingdom Hearts, FFXIV, Dai and NieR units, and so on) out of regular summons: as in Global, they only come from a summon that features them. Which units count follows the FFBE wiki's mark for each unit; units the wiki lists as regular Rare Summon units, such as Gilgamesh (FFV), the summer units from 2019 on and the FFVII REMAKE units, stay in regular summons. `0` lets regular summons draw them again. |
| `EXVIUS_SELECT_LIMITED` | `1` (default) adds the limited and collaboration 5★ units Global had (80) to the 5★ Select Summon's list, at the usual 10 tickets. Story, reward and Japan-only units stay out. `0` shows the game's own list (234 regular units). |
| `EXVIUS_SELL_STORY_UNITS` | `1` (default) gives the story units above the usual sell price for their rarity, so extra copies can be sold to free up space. This also applies to the copy the story gave you, so mark it as a favourite if you want to keep it safe from selling. `0` makes them unsellable again (a phone that already has the change may keep it until the game is reinstalled). |
| `EXVIUS_COLLECTION_POINTS` | `1` (default) shows the collection points in explorations (the sparkling spots; Dalnakya Cavern has three) and gives what they gave in Global, from the FFBE wiki's lists: one item per point each run, such as ore, Lumber, a cryst or magicite, at the wiki's odds where it lists them, otherwise ores 40%, crysts 40%, magicite 20%. Event explorations give their own list or event certificates. Quests that reuse an exploration's map (the Aquapolis knight quests, character episodes) give that exploration's list. A few have no record of what their points gave and show none: Japan-only quests, Castle Exdeath, Doga's Grotto and the Water God trials. `0` hides all collection points, as before. |
| `EXVIUS_SCENARIO_STAND_INS` | `1` (default) gives a fixed fight that has no enemy data in any record a stand-in from the same quest, so the game has something to load: The Enchanted Maze - ADV's "EXP Lv4" and "GIL Lv4" fights use its Lv5 fights (listed in `source/server/content/scenario_fights.json`). `0` names the fights as recorded. |
| `EXVIUS_EXCHANGE_SCHEDULE` | `1` (default) has King Mog and the Mog Minister in the Vortex town run the exchange of the event that is on this week, as in Global (Mana Mystery's week: King Mog trades for Candy). Between events, each keeps the exchange of an event currency you still hold, or has nothing. The exchange shows the name of the merchant who opened it. The exchanges on the Shop's summon coin screen open while an event that pays their currency is on, or while you hold the currency; the Star Quartz unit exchanges open once the replay reaches January 2023, when Global added them. `0` brings back the old fixed shops (King Mog always Star Quartz, the Minister always Auracite Shards, every exchange always open). |
| `EXVIUS_CAPTAIN_MENU` | `1` (default) makes the Moogle Guard Captain in the Vortex town the place for leftover event currency: his menu lists every exchange whose currency you hold that King Mog and the Mog Minister aren't showing this week (events that are over, and events that lost the counter to another event in a busy week), plus his own Super Trust Moogle and Dark Visions exchanges from the dates Global added them. Events the replay hasn't reached never show. With nothing to list he says so. The exchanges he opens carry his name. The list is worked out when the game starts, so currency you get or spend shows up in his menu at the next launch (an option whose currency you spent tells you so). Each change downloads the Vortex town again (about 6.6 MB). `0` brings back the shipped menu. |
| `EXVIUS_EVENT_RUN_QUESTS` | `1` (default) has each Vortex event show only the quests it had in the run of Global's history the replay is in. Trials and stages a later run added (Chamber of the Vengeful's trials, Chamber of Arms', Twelve Types Takedown's, the later Short Stories, and so on) appear when the replay reaches the run that added them, with their currencies and exchanges. Trial chambers that started later (Chamber of the Vengeful in 2019, Chamber of Arms in 2017) appear from then. The dates come from the Brave Exvius wiki's update history. `0` shows every quest of an open event, as before. |
| `EXVIUS_EVENT_RUN_QUESTS_TABLE` | `0` (default). `1` also marks the held-back quests in the quest table the game downloads. Without it the game may still list some later trials of Chamber of the Fallen, Chamber of Arms and Chamber of the Vengeful from its own table, before the replay reaches them. Off by default because it hasn't been checked on a phone yet. After changing it, open the game twice. |
| `EXVIUS_HIDE_CLONE_QUESTS` | `1` (default) hides quests that are exact copies of another quest in the same event (same battle, missions and rewards), so each is listed once: Chamber of Challenges, Elemental Turn Challenge and Producer of the Crystal; also, by choice, Mana Mystery's second quest set (double mission Lapis) and Producer of the Crystal's copies with other mission rewards. List: `ios-server/research/CLONE_QUESTS.md`. `0` shows every copy again. |
| `EXVIUS_VORTEX_ORDER` | `1` (default) lists the Vortex's events in this order: story events, then the other limited-time events (newest first), then Clash of Wills and Dark Visions, then rotating events like Boss Rush, then the trial chambers (Chamber of the Fallen, of Arms, of the Vengeful), and the farming chambers at the bottom (the ones Global added last at the very bottom). The game sorts the list by a number in its area table; the server sends that table with these numbers. Open the game twice after changing it. `0` keeps the game's own order (since 2026-11-30 the table is still sent, with the game's own numbers and a higher version, so a phone that had the sorted list switches back; this install had it set to `0` for part of 2026-11-30 and has it back at `1`; turning it back on sends the sorted table at a version above 3000, so the phone sorts again). |
| `EXVIUS_HIDDEN_EVENTS` | Vortex events kept out because they can't be played the way Global ran them, as a comma-separated list of event area ids. Default `711` (Memories from the Aquapolis, see [Known issues](#known-issues)): hidden from the Vortex, the News notices and the home banners. `0` shows them all. |
| `GACHA_RAIDS` | `1` (default) adds Global's raid summons: the Box Summons of 47 raids and the Raid Summons of 21 more, each in its raid's replay week, paid with the raid's coins. Box Summons work like Global's: the game's own box screen, up to 50 pulls at once, rewards removed from the box as you draw them, the next box once the featured rewards are drawn, then the raid's standard summon. Contents are from the FFBE wiki; odds are Global's measured ones where players recorded them, otherwise estimates (list in `ios-server/research/RAID_SUMMON_RATES.md`). `0` turns them off. |
| `EXVIUS_SUMMON_ART_PACK` | `1` (default) reads the summon art that comes with the game data (`data/static/summon_art/`, put there by `fetch-data`): the banner images the server used to download or draw, and the list strips and detail images it used to cut and pad, as finished files. With it the server needs no internet for summon art and makes no image. `0` ignores that folder; the server then draws, pads and cuts as before. |
| `EXVIUS_DEAL_ART_FETCH` | `1` downloads the deal summons' banner art from the Internet Archive into `server/deal_art/` on startup (once per image; a lost image gets a plain titled banner). Default `0`: the art is in the game data now (see `EXVIUS_SUMMON_ART_PACK`). Without that data and with this off, those summons show a plain titled banner, and the server log says so (`SUMMON-ART drew a stand-in ...`). |
| `EXVIUS_EVENT_ART_FETCH` | `1` downloads the banners of nine added Vortex events from the Brave Exvius wiki into `data/native/en/sd/area/` on startup. Default `0`: they are in the game data now. Without them those events show the default tile art. |
| `EXVIUS_WEEKLY_GIFT` | Mailed once per summon week, as `kind:id:count` items. Default `23:50:10,23:70:1`: 10 Rare Summon Tickets and a Guaranteed Ticket (4★/5★/NV), usable with any banner's Ticket Summon button. `""` turns it off. |
| `EXVIUS_FIRST_CLEAR` | `1` (default) pays each quest's first-clear reward the first time you clear it, as the original game did: Lapis (multiplied like other earned Lapis), event currency such as Mana Mystery's Candy, tickets, units, equipment and materia. The result screen lists it in its first-clear section. Quests you cleared before this setting existed don't pay when replayed; their rewards come once by mail instead (next setting). `0` turns it off. |
| `EXVIUS_FIRST_CLEAR_MISSED` | First-clear rewards of quests you cleared but were never paid for (any build), by mail at login, once per quest; a unit you already hold or a recipe you already own is left out. `1` (default) mails it; `0` turns it off; `preview` only writes what it would pay to the server log. |
| `EXVIUS_STORY_RECIPES` | `1` (default) pays the recipes the story gave on Global that the game data lost: the crafting tutorial's Bronze Knife recipe (with 3 Copper Ore, after Earth Shrine - Exit, a stand-in point) and the Magic Key recipe (first clear of Grandshelt Castle - Throne Room). Saves already past those points get them by mail once, along with any Farplane Tower of Earth gift (Murasame, Force Armor, Killer Bow, Apollo Harp) whose boss they beat without receiving it. `0` turns both off. List: `ios-server/research/STORY_RECIPES.md`. |
| `EXVIUS_GUIDE` | `1` (default) fills the Guide (Library): units (with the lower forms of awakened units), items, equipment, materia and Vision Cards you hold or have held, and monsters from battles fought from now on. `0` sends nothing (the Guide stays empty except recipes). |
| `EXVIUS_ENGLISH_SEARCH` | `1` (default) gives each Vision Card its English name as its search reading, so the Vision Card search finds cards by English name (the game's data has Japanese readings for 216 cards). `0` serves the card table as shipped. |
| `EXVIUS_FARPLANE_SCENES` | `1` (default) stops the Farplane from replaying its first scene and sending you back to Mitra on every visit: the game is told to skip two Farplane scene files that hold a copy of that first scene (the Crest scene and the end of the Moogle quests; neither survives in English). `0` sends the game's own list again (open the game twice afterwards). |
| `EXVIUS_SUMMON_ART_GUARD` | `1` (default) makes sure the summon screen only asks for banner images the server has, drawing a stand-in with the summon's name where the art isn't there yet. It also sends image names made only of plain characters: the twelve banners whose files are named with a ★ go out under a plain name the server maps back. `0` names the art as before. A missing image is still answered with a drawn picture either way. |
| `EXVIUS_ITEM_SET_BAG` | `1` (default) keeps the battle item set and the bag apart, as the game does: the bag count the game is sent leaves out what is in the set, and the set can't hold more of an item than you own. The game tops the set up from the bag by itself after Vortex battles and on the world map; without this it did so from Potions that weren't there. `0` sends the whole count as the bag and stores any set, as before. |
| `EXVIUS_CLEAR_SWITCHES` | `1` (default) sets the switch a quest opens when it is cleared also for event quests, so the quests that wait on it are offered: Kilika Woods - Exploration's fifteen explorations after its Opening, and 29 quests of three other events. A quest cleared before this update gets its switch at the next login. `0` leaves those switches unset, as before. |
| `EXVIUS_STEP_ART` | `1` (default) shows a step-up summon's art on every step. The game picks the picture by the step's position in the summon's list of detail images, and most step-ups have one picture for all their steps, so it is listed once per step (still one file to download). `0` lists it once, as before: steps 2 and later then show an empty frame. |
| `EXVIUS_SUMMON_SCREEN_BUTTONS` | `1` (default) gives each summon the buttons of the screen it opens. The larger detail screen (step-ups, free and ticket summons, and paid summons whose art is 640x392) draws the price for the game's large buttons, so those are used there; the small gold buttons stay on the paid summons' screen, which is made for them. `0` uses the small gold buttons everywhere, as before: on the larger screen their Lapis bar is then empty and the price sits under the button. |
| `EXVIUS_CONVERT_EARLY_TABLE` | `1` (default) names the game's function table in the answer the game asks for just before the title screen, so the game loads it before it builds its list of tables and the Convert to Prism and Convert to Fragments lists work from a fresh start. It is only named for a phone that has reached the home screen with that same table version, so nothing is downloaded before the title and nothing is downloaded twice; the server log says what it did (`docker compose logs server \| grep CONVERT-TABLE`). `0` never names it: the lists are then empty after every fresh start until you use Menu → return to the title screen → start again. |
| `EXVIUS_NV_AWAKENED_FLAG` | `1` (default) tells the game which NV units you got by NV awakening (Dark Fina NV, Lightning NV and the like), so Convert to Fragments lists them. `0` doesn't, and those units are left out of that list again. |
| `EXVIUS_CHEST_BACKPAY` | `1` (default) mails you, once, the equipment, materia and key items from treasure chests you opened that never arrived (only those the server still has a record of). `0` doesn't send it. |
| `EXVIUS_MISSION_GIL` | `1` (default) pays each quest's own clear Gil on every win (the Chamber of Riches pays almost all its Gil this way: 1,500 to 85,000 per run) and shows it on the result screen. `0` pays only the Gil the monsters drop. |
| `EXVIUS_LB_EXP` | `1` (default) gives every party unit LB EXP when you clear a quest, as on Global: 100 per stamina point the quest costs (also below rank 51, where quests cost no stamina), 250 per raid orb, 100 per weapon-enhancement orb. Losing or retiring gives none. `0` turns it off (LB EXP then only comes from fusion and Burst Pots). |
| `EXVIUS_EVENT_CURRENCY_RUNS` | Event currency (King Mog and similar: Mana Mystery's Candy and the rest) drops from the event's enemies, as it did on Global: Global's per-clear amounts (from the FFBE wiki, or Japan's battle data where its enemies already carry it), multiplied so the event's own gear, materia, units and tickets in its exchange take about this many clears of its top quest (never less than Global's own amount). Easier quests drop less, in Global's proportions. Default `30`; `0` gives Global's own amounts. Events where no source says which quests drop the currency still pay it once at the end of each clear instead (list in `ios-server/research/DROP_CHECK.md`). Each exchange is in the Shop's exchange list while its event is in the Vortex or while you hold its currency, with the stock it had at that event's run. |
| `EXVIUS_FIRST_CLEAR_BACKPAY` | `1` (default) sends one mail, once, with the first-clear rewards of every quest you had already cleared before first-clear rewards were paid (Lapis is multiplied when you receive it). `0` doesn't send it. |
| `EXVIUS_REPLAY_MAILS` | Global's mails to every player (the Guaranteed NV Summon Ticket in Jan 2021, the Player Appreciation tickets in Sep 2021, Feb 2022 and Jun 2022), each sent once when the replay reaches its date. Default `1`; `0` turns them off. |

**Trust from quests**

Each successful clear of any quest (story, exploration, Vortex, events) gives every unit of your own party a chance at more trust (Trust Master %); the friend's unit gains nothing. The result screen counts it up and shows the Trust Master reward when a unit reaches 100%. Each unit rolls on its own. The defaults are Japan's rule (a 30% chance of +1% per unit per clear), plus a small extra: 5% of those hits give +5% instead. That's about 280 clears for 100%. Global's rule was a 10% chance of +0.1%, about 10,000 clears. Trust Moogles, duplicates and expeditions still work as before; a Trust expedition that reaches 100% now also pays the reward.

| Setting | What it controls |
| --- | --- |
| `EXVIUS_QUEST_TRUST` | `1` (default) turns trust from quests on; `0` turns it off. |
| `EXVIUS_QUEST_TRUST_CHANCE` | Percent chance per party unit per clear. Default `30` (Japan); `10` is Global's. |
| `EXVIUS_QUEST_TRUST_POINTS` | Trust added on a hit, in tenths of a percent. Default `10` (1%, Japan); `1` (0.1%) is Global's. |
| `EXVIUS_QUEST_TRUST_BIG_CHANCE` | Percent of hits that are a big hit instead. Default `5` (so 1.5% per unit per clear); `0` turns big hits off. |
| `EXVIUS_QUEST_TRUST_BIG_POINTS` | Trust on a big hit, in tenths of a percent. Default `50` (5%). |

**Explorations**

| Setting | What it controls |
| --- | --- |
| `EXVIUS_FIELD_ENCOUNTERS` | `1` (default) gives explorations their random battles while you walk: the monsters the FFBE wiki lists for each exploration, in about the wiki's number of battles per zone, and then they run out as they did in the original game. 248 story, quest and event explorations are covered (`source/server/content/exploration_encounters.json`); the rest have no random battles. Each battle's drops are rolled from the enemies' own drop lists. `0` turns random battles off. |
| `EXVIUS_ENCOUNTER_MAP_FIELDS` | `1` (default) also sends an exploration's random battles on the encounter zones its own map tiles are marked with (read from the game's map files; The Dreadnought, the Realm of the Dragon King and The Crystal Tower's reruns use zones outside the usual list and had no random battles). `0` sends them on the usual zones only, as before. |

**Other players**

| Setting | What it controls |
| --- | --- |
| `EXVIUS_PLAYERS` | How many made-up players exist (default `200`, gaming and anime handles). Find them under Friend > Suggestions (a new set daily) or search by id (910000001 and up). Friend requests are accepted at once, and Remove works. Each player lends a different unit every week, only from units released by the replay's point in history. `0` turns them off. |
| `EXVIUS_START_FRIENDS` | How many of them are already your friends in a new save (default `15`, enough for the "send gifts to 15 friends" daily quest). |
| `EXVIUS_PLAYER_SUGGESTIONS` | How many suggestions the Friend screen shows each day (default `10`). |
| `EXVIUS_MIRROR_COMPANIONS` | *Local change.* How many of your own units appear as companions when you pick one at the start of a mission (default `5`). They are copies of your highest-level units, with their gear, abilities and stat boosts (not espers or vision cards), listed first as "<your name> (You)" on the Event 1 tab. `0` turns them off. Restart the game after changing it, because the game keeps the companion list for the whole session. See [Your own units as companions](#your-own-units-as-companions--2026-11-24). |
| `EXVIUS_ARENA_TOP` | The Arena's weekly leaderboard: about how many points the best of the other players reaches by the end of the week (default `12000`; 10th place ends near three quarters of it, 50th near half). The other players are the made-up accounts above, each with a five-unit team; the board resets every week (with the summon rotation) and your final rank pays that week's ranking reward. Needs `EXVIUS_PLAYERS` above 0. |
| `EXVIUS_ARENA_RIVALS` | How many Arena opponents the list shows (default `5`). The list changes every 10 minutes, from weaker (ratio 0.50) to stronger (1.50) teams; a win pays the ratio x 100 points. |

Your own hand-picked companions still come from `source/server/friends.yaml`.

**Summon rotation**

| Setting | What it controls |
| --- | --- |
| `EXVIUS_SUMMON_ROTATION` | `1` (default) rotates banners weekly. `0` shows every banner at once, about 850 of them (the permanent summons first, then collaborations, the story seasons and Standard; summons for tickets you hold too), and turns the historic replay off as well: no summon pool, shop or Vortex event is held back by date, and NV EXVIUS is open. To change it, edit `EXVIUS_SUMMON_ROTATION` in `docker-compose.yml` (on Unraid, the template's variable), then run `docker compose up -d`; no rebuild is needed. Open the game twice afterwards. **Two other filters narrow the served set independently of this setting, and can leave only a handful of banners even with rotation off:** `GACHA_CAMPAIGN` defaults (when unset) to the data file's own `default` campaign (a small single-month slice, not "everything"); set it to `all` to disable. `GACHA_ONLY` (or `server/gacha_only.txt`, one id per line) restricts the server to only the listed banner ids, for focused testing; set `GACHA_ONLY=all` (or empty the file) to disable. With both cleared, `EXVIUS_SUMMON_ROTATION=0` serves all ~1,317 banners across every source file. |
| `EXVIUS_SUMMON_ORDER` | Only with `EXVIUS_SUMMON_ROTATION` at `0`. `oldest` (default) is the order before this setting: the permanent summons, then Standard, Season 1 to 4 and Collab, each oldest first. `newest` lists the banners of units ported from the fork right after the permanent summons, then Season 4 down to Season 1, Collab (by series name) and Standard, each newest first. The game's Standard and Limited Time tabs still split the list. It's sent with the summon list, so no download is needed; open the summon screen again. *(Local, 2026-11-30.)* |
| `EXVIUS_ROTATION_HOLIDAYS` | `1` (default) keeps holiday summon sets (Christmas, Halloween, Valentine's Day, Easter) for the week before that holiday and the holiday's own week. Holiday events (the Christmas, Halloween, Easter and Valentine's King Mog events and the Halloween Castle; the list is `HOLIDAY_EVENTS` in `source/server/event_archive.py`) follow the same weeks and never open on their history dates. Without the replay, it's one original year at a time, oldest first, so the newest and strongest holiday units come later. `0` mixes them into the normal pool. |
| `EXVIUS_VORTEX_ROTATION` | `1` (default) makes the Vortex follow the summon rotation: the permanent dungeons are always open, plus the events that originally ran alongside this week's summon sets, so an event's featured units, coins and tickets line up with the banners you can pull. An event opens at each of its Global runs, first runs and reruns alike (`source/server/event_history.json`). Clash of Wills and Dark Visions open only during the periods Global ran them. The Vortex never shows two tiles that look the same: the Chamber of Challenges and Chamber of Crysts areas take turns a week each (Chamber of Challenges' Halloween and Christmas battles only in those holidays' weeks), and later copies of an event show only the first. Events are listed first (holiday events, then newest first), then Clash of Wills and Dark Visions, then the permanent dungeons. `0` opens all 764 archived events at once. |
| `EXVIUS_VORTEX_EXTRA` | How many undated recurring Vortex events (Boss Rush, Cactuar Dunes, Challenge of the Brave, …) open each week. Default `2`. |
| `EXVIUS_ROTATION_TZ` | Time zone of the weekly change. Default `America/New_York`. |
| `EXVIUS_ROTATION_DAY` | Day of the change. 0 is Monday, 6 is Sunday. |
| `EXVIUS_ROTATION_HOUR` | Hour of the change, in 24-hour time. |
| `EXVIUS_ROTATION_SPECIAL` | How many sets with step-up, ticket or select banners appear each week. |
| `EXVIUS_ROTATION_FEATURED` | How many other featured sets appear each week. |
| `EXVIUS_ROTATION_FIRST_WEEK` | Without the replay: release sets for the first week, by release date. Default `2016-12-16` (Noctis). Later weeks are random, and nothing repeats until the whole pool has cycled. |
| `EXVIUS_FEATURED_RATE_BOOST` | Multiplies a banner's rate-up/featured units' share of their own rarity tier (`featured_share` in the authored pool data). Default `1` (the stock game's printed rates). `2` doubles a featured unit's own chance (taken out of the OTHER units of the same tier, e.g. the rest of that banner's 5★/NV pool, never out of a different rarity), `3` and above pushes toward the tier's full share going to the featured unit(s) alone. The tier's own total odds (its share of the whole pool) are never changed, only how that slice splits between the featured and non-featured units in it. Operator's request, 2026-11-16. |

**Downloads and sound**

| Setting | What it controls |
| --- | --- |
| `EXVIUS_EARLY_RESOURCES` | Resource packs downloaded up front instead of in the background. The default, `resources_common.cpk,resources.cpk`, is what the first battle needs (about 50 MB). `all` downloads everything up front in one long download; `0` turns it off. |
| `EXVIUS_IOS_DROP_UNVERSIONED` | `1` (default) leaves out of the resource list the seven entries that have no file to download (`character.cpk` and six movies). Without this the phone asks "Download while playing tutorial?" with 0 KB on every start. `0` serves the list as shipped. |
| `EXVIUS_IOS_QUEST_REWARDS` | `1` (default) lists each town quest's rewards when you take it on, instead of "???" until it's done. On the iPhone, the "???" version of the quest screen freezes or closes the game (Port City Lodin's side quests, 2026-11-07). `0` keeps the "???" (the phone keeps the patched list until the table changes again). |
| `EXVIUS_IOS_HCA_PLAIN` | `1` (default) removes the sound banks' HCA cipher, which is what makes the music play cleanly on the iPhone. |
| `EXVIUS_IOS_SOUND_REFETCH` | Set it to any new value to make the phone download every sound bank again. |
| `EXVIUS_IOS_TEXT` | `1` (default) adds the English names the stock app is missing, such as the Shop's local bundles and the special summon tickets. `0` turns it off. |
| `EXVIUS_STORY_TEXT_FIX` | `0` (default) serves the story scenes as shipped. `1` fills in the story lines three scenes are missing in the English data (chapter 1 leaving with Fina, Lid's Mechabo at Ballen Passage, and one event scene), but the iPhone can't load the rebuilt scenes yet: entering Port City Lodin gives "A loading error has occurred". Leave it at `0`. |
| `ANNIVERSARY_TICKET` | `0` (default here) stops the free 8th-Anniversary 10+1 ticket the engine otherwise mails every day. `1` turns it back on. Tickets you already received stay. |
| `EXVIUS_LAPIS_SHOP_EXCLUDE` | Products left out of the exchange shops that sell for Lapis, as `kind:id` pairs. The default, `10:900020401`, removes King Metal Minituars, which otherwise cost 3 Lapis each. Empty puts them back. |
| `EXVIUS_IOS_BANNER_FIT` | `1` (default) pads summon detail art to the shape of the frame the iPhone draws it in, so taller or wider images aren't squashed (the Android build does this with a hook). Paid summons draw it in a wide frame; the Standard (friend point) and free summons in a 640x392 one, so their art is fitted to that instead. The sides are filled with a blurred, darkened copy of the art. Summon art larger than the phone can use (a padded detail image over 2,798 pixels wide, a list image over 2,798 on either side) is scaled down to that first; a picture too large to open is replaced by a drawn banner with the summon's name, and one the server can't read is sent as it is. `0` sends every summon image exactly as the file is. Needs Pillow, which the image installs. Cached in `FFBE_DIR/server/ios-cache/banner-fit/`. |
| `EXVIUS_SUMMON_NO_SHIFT_FORMS` | `1` (default) keeps Brave Shift forms out of every summon: a unit's other form (the one it shifts into in battle, or the Neo Vision form of an awakened 5★ unit) is never drawn as a unit of its own, and the Drop Rates pages list each unit once (a unit two rarity tiers hold is one line with both chances added; the draw is the same). A form a banner names is replaced by the unit it belongs to. Forms summoned before this update are swapped for their unit at the next login, once per save: the unit keeps its place, equipment, materia and Vision Card, and its level up to the new unit's maximum; each swap is written to the server log (`shift forms: ...`). `0` checks no pool and swaps nothing. |
| `EXVIUS_SUMMON_SCREENS` | `1` (default) shows summon art on the screen its summon really opens. Detail art of the 640x392 screens (step-ups, free, ticket and 10+1 summons) is sent whole instead of padded for the paid summons' strip; a paid summon whose art is 640x392 opens the 640x392 screen; and a news or Japanese picture used as a list image that isn't a strip is sent as a strip cut from it, so the summon list has no giant tiles. The game's own list banners are always sent whole, whatever their shape. `0` goes back to the old behaviour (small art between blurred sides on those screens, tall tiles in the list). |
| `EXVIUS_IOS_BANNER_FIT_NAMES` | `1` (iPhone default) names each summon detail image `<name>-fit1.png` (`<name>-full1.png` for the Standard and free summons) in the summon tables. The phone keeps every banner image it has downloaded and never asks again, so without a new name it keeps the squashed copy. The server maps the name back to the real file. |
| `EXVIUS_BANNER_DEALS` | `1` (default) pays the extras printed on summon banner art that the banner data left out: free Trust Moogles with every 10+1, bonus coins and tickets, and from October 2020 a guaranteed 5★/NV unit plus a Summon Coin with every 11 summon. 107 banners, listed in `source/server/banner_deals.json`. `0` turns it off. |
| `EXVIUS_IOS_VORTEX_ART` | `1` (default) builds the Vortex banner pack the iPhone needs, so event tiles show their art (and the Enhance tab doesn't crash). It's built when the server starts and cached in `FFBE_DIR/server/ios-cache/` (about 240 MB). |

If you have original **iOS** sound banks, put them in `FFBE_DIR/data/native/common_lang/sound/<bgm or se>/ios/`, keeping their `Ver<N>_` file names. The server sends those as they are, ahead of the Android ones.

---

## How it was made to work

The preserved game data comes from the Android version, and the iPhone app was never meant to talk to anything but the real servers. These are the problems that came up, and what the server does about each. The details are in the code comments in [`source/server/`](source/server/).

1. **Reaching the server.** The app has its server addresses built in, so the server has to be found under those names. A DNS responder answers only the game's domains, and Tailscale split DNS sends only those questions to it. The app accepts the private certificate once it's trusted in **Certificate Trust Settings**. Installing the profile alone isn't enough.
2. **Data tables failing to load (`MST_LOAD_FAILURE`).** The stock app ships with data tables of its own, and mixing them with the server's fails. The server advertises every table at its real version plus 200000 (`EXVIUS_TABLE_VERSION_OFFSET`), so the app replaces all of its own. Then the iPhone's decoder rejected tables that had been rebuilt with Windows (CRLF) line endings, which Android tolerates; the server converts them to LF as it sends them.
3. **Missing sound files.** The app asks for `…/sound/…/ios/…`, but the preserved data only has `…/android/…`. The bank format is the same on both, so the server answers iOS sound requests from the Android folder.
4. **Crash entering the first battle.** The opening battle loads two layout files from two resource packs that the game normally leaves near the end of its background download, so the battle started before they arrived. The server marks those packs for the up-front download (`ios_tables.py`). The phone only gets the changed list at login, which is why the second launch matters.
5. **Garbled music and sound effects.** Every Android sound bank uses CRI HCA cipher type 1, a fixed keyless scrambling table. The iPhone played the banks as loud noise, the same noise a decoder makes when it skips that table. The server removes the cipher as it sends each bank (`sound_compat.py`): it decrypts every audio frame, marks the file unencrypted and rewrites the checksums. The audio and the file size stay exactly the same. Because the phone never re-downloads a file it already has, the server also gives every sound file a new version number whenever these settings change.
6. **Names showing as codes.** The Android build fills in some names itself, with code hooks inside the app (for example the Shop's local bundles, `MST_BUNDLE_NAME_990000108`). The stock iPhone app has no hooks, so it showed the raw keys. The server adds those names to the game's own text tables instead, and gives the changed tables new versions so the phone downloads them (`ios_texts.py`). The same goes for everything else the Android hooks fill in (reconstructed abilities, monster names, event mode names) and for obtainable items that never had English text, such as the SP Summon Tickets' descriptions (`ios_text_items.json`).
7. **Blank Vortex tiles, and a crash on the Enhance tab.** Each Vortex tile's picture is loaded by name from the game's mounted data packs, and the archive's event banners only existed as loose PNG files, which the Android version hands to the game with in-app code. The server now rebuilds the game's own Vortex banner pack with those pictures added, gives it a new version, and puts it in the up-front download (`ios_art.py`).
8. **Seeing what the phone is doing.** iOS hides apps' logs, so the server can turn on the game's own crash-report upload and save what it sends (`client_reports.py`, `EXVIUS_CLIENT_REPORTS=1`; off by default since 2026-11-10, and when on it asks once per launch). Every step above was diagnosed from those reports.

The weekly summon rotation is in `source/server/gacha_rotation.py`, the historical replay in `source/server/replay.py` (unit release dates in `unit_release.json`), and the News board notices in `source/server/replay_notices.py`. The notice rows use the layout the app's own notice reader expects, read from the Android build of the game.

---

## Removing everything

1. On the computer running the server, from `exvius/repo/ios-server`:

   ```bash
   docker compose down --rmi local
   ```

   Then, unless something else on this computer uses the official Tailscale image:

   ```bash
   docker image rm tailscale/tailscale:stable
   ```

   On Unraid with the template: remove `ffbe` in the Docker tab (icon → **Remove**), run `docker image rm ffbe-ios-server:local`, and delete `/boot/config/plugins/dockerMan/templates-user/my-ffbe.xml`.

   Then delete the whole `exvius` folder (or your `FFBE_DIR`). That removes the game data (including the summon art in `data/static/summon_art/`, and anything an older version or the two fetch settings downloaded into `data/native/en/sd/area/` and `server/deal_art/`), your save, the certificates, the Tailscale state and this copy of the repo.
2. In the Tailscale admin console:
   - **Machines → ffbe → ⋯ → Remove.**
   - **DNS:** delete the nameserver entries for `gumi.sg` and `exvius.com`.
   - **Settings → Keys:** revoke the auth key if it's still listed.
3. On the iPhone: **Settings → General → VPN & Device Management → Exvius Offline server → Remove Profile.** This also removes the trusted certificate.

Nothing else on your computer, network or tailnet is changed.

## Local changes (this install)

Changes made on this install that are not in upstream. Each entry names the files, so a later `git pull` that touches them can be checked against it.

**Fallback reference:** [exviusoffline.wiki/troubleshooting](https://exviusoffline.wiki/troubleshooting/) collects known issues and fixes from both trackers: this project ([CreamySeaman6/Exvius-revival-ios](https://github.com/CreamySeaman6/Exvius-revival-ios/issues)) and the Android fork ([Elvlin/exvius-offline](https://github.com/Elvlin/exvius-offline/issues)). Check it first when something breaks. Fork fixes made in its patched Android app can't be brought over to the iPhone, so check whether a fix is server-side before porting it. It's an independent community site.

### Real icons for the other ported units — 2026-12-04

- `data/fork-units/item2_common.cpk` (served as version 1029; previous kept as `item2_common.pre-icons2-2026-12-03.cpk`) adds 10 JP icons from the DaddyRaegen dump, and the items point at their own icon rows again instead of borrowed ones: Chosen Future King Noctis's True Ring of Radiant Light (884000807 → `item_2250345.png`) and fragment (884000461 → `item_1040916.png`); Onyx Wings Sephiroth's True Masamune (FFVII REBIRTH) (884000670 → `item_2040052.png`) and fragment (884000492 → `item_1040956.png`); Origin of Awakening Taivas's True Raging Tempest (884000664 → `item_2030058.png`) and fragment (884000522 → `item_1041001.png`); Destined Bloodline Lasswell's True Lasswell's Clothes (884000760 → `item_2170190.png`) and fragment (884000517 → `item_1040991.png`); Blades of Revolution Rhus's Caledfwlch Medal of Valor (884000826 → `item_2250374.png`) and fragment (884000523 → `item_1040995.png`).
- How they were matched: the beta's icon ids and the JP file numbers rise in the same release order (beta 662–665 = `item_2030056`–`059`: True Buster Sword, Ragnarok, True Raging Tempest, Crimson Saber & Purple Lightning), the beta names a few rows with real JP files (e.g. 758 True Rain's Garb = `item_2170189`, 824 Warrior's Red Scarf = `item_2250376`), and each pick was checked by eye against the unit's portrait or its older gear's icon. Least certain: the REBIRTH Masamune (`item_2040050` is the other candidate).
- Served as version 1031 (2026-12-04). The phone crashed once right after its first download of 1029 and loaded fine after downloading it again; I briefly rolled back (1030) before seeing that, then restored the same contents as 1031.
- Still borrowing: the art of Vision Cards 883000028 and 883000043.

### Real icons for Rain & Lasswell and the Boost Skill — 2026-12-03

- The DaddyRaegen dump names JP icons by their JP file numbers (`equip/item_<n>.png`, `items/item_<n>.png`, `abilities/ability_<n>.png`), not by the beta's ids (`item_884000665.png`), so earlier "not in the dump" checks missed them. Found by listing the dump's files that no served pack has: Crimson Saber & Purple Lightning = `item_2030059.png` (great swords are `item_2030xxx`), Rain & Lasswell Fragment = `item_1041002.png`, Boost Skill = `ability_6000500.png`.
- `data/fork-units/item2_common.cpk` (served as version 1028) and `item1_common.cpk` (1170) were rebuilt with `ios_art.build` (the Vortex banner pack builder): same files byte for byte, plus the new icons. The previous packs are kept as `*.pre-icons-2026-12-03.cpk`; `_packs.json` records the versions.
- Crash fix (same day): the first build (1027/1169) crashed the app on load (EXC_BAD_ACCESS at 0x0, FF EXVIUS+0x25da50 <- 0xce26b8 <- 0xd8dbd8). The fork's packs keep their `@UTF` header and TOC plain (0xFF in the chunk header), and `ios_art.build` always masked them while copying the plain flag. It now writes each table in the original's form, keeps the TOC chunk flag, and fills `EnabledPackedSize`/`EnabledDataSize`/`TocSize` the way the original packer did (the shipped Vortex pack's output is unchanged).
- Download error fix (same day): the phone had queued `Ver1027_item2_common.cpk` before the crash and asked for it again after the server moved to 1028, got a 404 and showed "An error occurred during download". `fork_units._pack_for` now answers any earlier served version (1000 and up, at most the current one) with the current pack; shipped versions (below 1000) are untouched.
- `rain_lasswell.json`: icon rows 884000665 and 884000525 name the new files, and the STMR (880000029) and fragment (882000358) point at them again instead of Crimson Saber Provectus's and Rain's icons. Icon 884009000 (Boost Skill) names `ability_6000500.png` in all five files that carry it, and Rain & Lasswell's (1800030069) and Onyx Wings Sephiroth's (1800016587) Boost Skill passives use it.

### English text for Onion gear and I Wanted to Go with You — 2026-12-03

- `source/server/content/fork_units/onion_gear_texts.json` (text only). Vision Card I Wanted to Go with You (209000301, FFIX): its abilities had no English and are now [VC] An Adventurer's Tale (ATK/DEF +80%), [VC] Ipsen and Collyn (LB damage +100%) and [VC] Why Did You Come? (static ATK/DEF +500). The beta's versions were rough, so these are written from the Japanese names.
- Onion Sword, Onion Sword II, Onion Helm II, Onion Boots II and Onion Gauntlets II (244703/244704/244706/244712/244714) said "Refer to long description for full details", but the game has no ability long descriptions. Their descriptions now give the effect. All five only work for units in the FFIII category (rule 7903), which includes Light of Hope Onion Knight.
- The card itself had no served English either (name, shop, summon, short and long descriptions, dictionary, level-up line, music name): only the beta has it, so it showed with no name. Added in the same file; the name stays Global's materia name for the same scene (504240422), the description is reworded from the beta's. GENERATION 41. The app crashed (EXC_BAD_ACCESS in the render loop) 3 s after a gear change while this nameless card was owned; not proven to be the cause.
- `2@N` in an ability's unit limit (`6p90IFnC`) names an F_RULE_MST rule (7903 = FFIII category, 7112 = physical-defense type), not a unit index.
- Text cache: `ios_texts.py` GENERATION 40.

### Origin of Awakening Taivas, Destined Bloodline Lasswell, Blades of Revolution Rhus — 2026-12-03

- Added from the Exvius Offline fork's beta data with `ios-server/devtools/fork_units_build.py`: **Origin of Awakening Taivas** (810004807; NV+ 810004827), **Destined Bloodline Lasswell** (810004307; NV+ 810004327) and **Blades of Revolution Rhus** (810004907; NV+ 810004927). Files: `source/server/content/fork_units/{origin_taivas,destined_lasswell,revolution_rhus}.json`. Their sprites (`unit6_common.cpk`) and Vision Cards (`visioncard3_common.cpk`) are already in the served packs.
- Leader skills: Hero Who Defied Elmont (Taivas) +2000% ATK/MAG to Elite Soldiers; Azure Knight Who Believes in Love (Lasswell) +2000% to The Rebellion and +1700% to Lightning; Twin Swordsman Who Ends the Legend (Rhus) +2000% to The Guardians. All +200% HP.
- Hand fixes (each file's `_note`): the STMR abilities Taivas's Beloved Sword (1800016173), One Who Pursues Rain (1800016161) and Swordsman of Great Renown (1800016176) were limited to the base form only; now both forms. Six icons are in no pack and borrow shipped ones: True Raging Tempest → Raging Tempest, True Lasswell's Clothes → Lasswell's Clothes, Caledfwlch Medal of Valor → Caledfwlch Enlistment Seal, and the three fragments → the Hero Resurrected Taivas, Azure Knight Lasswell and Azure and Crimson Blades Rhus fragments. The shared Boost Skill icon row (884009000) now names `ability_6000400.png` in all five files that carry it (also `onyx_wings_sephiroth.json`, `rain_lasswell.json`).
- Their Boost Skill (1800015526, JP effect 109) is the same unconverted one Rain & Lasswell had, so it likely does nothing in the iPhone app.
- Text cache: `ios_texts.py` GENERATION 39.

### Careena — 2026-12-03

- Added Careena (810000607 and 810000617; NV+ 810000627 and 810000637) from the Exvius Offline fork's data, built with `ios-server/devtools/fork_units_build.py` into `source/server/content/fork_units/careena.json`. Her sprites, item icons and both reward Vision Cards are already in the served packs (`unit6_common.cpk`, `item2_common.cpk`, `visioncard3_common.cpk`), so no new pack.
- Fixes by hand (noted in the file's `_note`): three ability chains (Wind Oracle's Prayer, Aid of the Great Spirit, Don't Hold It Against Me!) named JP base ids 1509101/1509201/1509391, now pointed at their own base rows 1800004126/1800004142/1800004169. Her STMR ability Wind-Dancing Alm (1800004278) was limited to the JP unit ids 352000207/217, and the NV EX materia A New Dream (1800004281) to `2@8028`, which is Yun's index here; both are now limited to Careena's four forms.
- The shared recipes 208880001/2 add Careena (and 810005207) to their unit lists; nothing was removed.
- Text cache: `ios_texts.py` GENERATION 38.
- Fix (2026-12-03): Squall's Pride of SeeD battle-start effect (1800004268) named itself as its own base tier, a mistake in the 2026-12-01 crown fix. The app froze (watchdog kill) shortly after loading a party with Squall. It is now 0, like every other base row. No other served ability is new and self-referencing.

### Season 5 units from the fork's beta — 2026-12-02

- The fork's Season 5 shipped in a separate repo, **github.com/Elvlin/exvius-offline-beta** (app v0.2.0, data r40 `exvius-season5-data-r40.zip` and r41 `exvius-reference-recovery-r41.zip`, manifest `data/latest.json` rev 41). It has 176 unit forms (about 75 units) that r39 doesn't; the list is at the end of `docs/fork-unit-survey.md`.
- Ported: **Rain & Lasswell** (810005107/810005127), **Onyx Wings Sephiroth** (810002007/810002027), **Chosen Future King Noctis** (891000054/891000055), and the NV forms of **Eternal Radiance Elena** (401014827/37), **Richt** (401014927/37) and **Hyoh & Panthera Ultimus** (401015627/37). Files: `source/server/content/fork_units/{rain_lasswell,onyx_wings_sephiroth,chosen_king_noctis,nv_eternal_radiance_elena,nv_richt,nv_hyoh_panthera}.json`. Built with `fork_units_build.py --fork <r39 fork tables with r40 and r41's decoded tables copied over>`. Granted, no banner; grants in the runlog (2026-12-02 block).
- Hand fixes (each file's `_note`): Rain & Lasswell's TMR set to 881000161 in the source rows (the beta named Necron's 881000140, in the unit rows and in combo ability 1800030175), STMR ability 1800030008 limited to their ids (was JP 100047707), eight crown tiers' `iUIxB65H` pointed from JP ids (1561070, 1561120, 1561121) at the fork rows with that index. Onyx Wings Sephiroth's 1800015033 and Noctis's 1800021064 now list both forms. Shared recipe rows 207410001/207410002 carry the union of `squall.json`'s and `rain_lasswell.json`'s unit lists.
- Packs (`content/fork_units/_packs.json`): `unit6_common.cpk` (now the beta's, 91.6 MB, version 1021), `item1_common.cpk` (beta's, 1168), and new `unit3_sg_common.cpk` (9000526, version 1051) and `visioncard3_common.cpk` (128003, version 1006). Each holds every file of the pack it replaces. The r36 copies are kept as `data/fork-units/*.r36.cpk`.
- Vision Card art: 883000020 (`kog_revenge.json`) and 883000058 (`lunafreya_guide.json`, also Noctis's) use their own art again from the beta's visioncard3. 883000028 and 883000043 still borrow (no art anywhere).
- Icons (fixed 2026-12-02): eight icons these units use are in no pack (ours, the beta's, or the DaddyRaegen dump), so they showed a white square. Each now borrows a shipped icon (`0HUPxDf1`, noted in the file's `_note`): True Ring of Radiant Light (Noctis TMR) uses Ring of the Lucii, the same ring (JP 光耀の指輪); True Masamune (FFVII REBIRTH) (Sephiroth TMR) uses Masamune (FFVII REMAKE); Crimson Saber & Purple Lightning (R&L STMR) uses Crimson Saber Provectus; the three fragments use Rain Fragment, Legendary Hero Sephiroth Fragment and True King Noctis Fragment; the two "Boost Skill" abilities use ability_6000400.
- Sephiroth's Longcoat (FFVII REMAKE)'s Hero's Spirit (ability 241341, +500 ATK) now also covers Onyx Wings Sephiroth (810002007/810002027), via an override row in `onyx_wings_sephiroth.json`. Neither data set has a REBIRTH coat.
- NV EX reward names (fixed 2026-12-02): 17 shipped Vision Cards and 17 shipped materia that NV EX levels reward had no English text (the phone showed e.g. `MST_VISION_CARD_NAME_207001401` for Onyx Wings Sephiroth's Bougenhagen's Observatory). `content/fork_units/nv_reward_texts.json` adds their names, descriptions and their abilities' names from the beta's text, leaving out its "Test Data" placeholders. Text GENERATION 33.
- Onyx Wings Sephiroth's Boost Skill (1800016587, rebuilt 2026-12-03). JP's version (effect type 112: fixed 10% HP damage to all enemies at the end of each turn for 3 turns, from battle start) does nothing in the iPhone app, and Global has no end-of-turn damage. It now casts **Boost Skill: Darkness** (1899000007, hand-built in `onyx_wings_sephiroth.json`) at the start of battle (type 103, as A Hero Arrives! 243194 does): Global's gradual-damage area effect (type 139 `1,2500,0,0,3,1,…`, from Malboro Support 913930) = dark physical damage 25x (raised to 250x later that day) to all enemies every turn for 3 turns, scaling with his ATK. Dark matches his default LB. Dark icon (ability_26); the real "BOOST" icon is only a loose image in the DaddyRaegen dump. Not yet tested in battle. Text GENERATION 35.
- Rain & Lasswell's Boost Skill (1800030069, rebuilt 2026-12-03). JP's (effect 109 = fill LB at the start of the first 5 turns, 111 = 10,000,000 HP barrier for 5 turns) did nothing in the iPhone app: Global has no 109, and its 111 removes stat reductions. It now casts **Boost Skill: Knights' Guard** (1899000008) at the start of battle (type 103): barrier 127 `10000000,5,1`, LB fill to max 125 `6000,6000`, and four delayed casts 132 (as "Why, you little..." 510853 does) of **Boost Skill: Limit Charge** (1899000009-12, fill to max) 1-4 turns later. All hand-built in `rain_lasswell.json`. Not yet tested in battle. Text GENERATION 36.
- Boost Skill fix (2026-12-03, later): Sephiroth's rebuilt Boost Skill did no damage in battle. Both Boost Skill passives (1800016587, 1800030069) still had JP-only columns (`c8UAx3HX`, which no other ability has; `yjY4GK3X` 4; no `oL6zdpD0`), so the app likely never fired them. Each is now a copy of A Hero Arrives! (243194, a Global battle-start passive), with only the id, name, unit list, element, icon and cast id changed; Boost Skill: Darkness (1899000007) is a copy of the ability that passive casts (515794) with the gradual-damage effect in place of its hit.
- Onyx Wings Sephiroth renames (2026-12-03), agreed with the user after comparing the beta's text with a second JP translation; old text kept in the file's `_renamed`. Names: Impulse from Purgatory (was Purgatorial Wave), Child of Jenova (Jenova's Chosen), Counterattack Stance (Retaliation Stance), Simply Returning to the Planet (You'll just return to the planet.), Soon to Become Ruler of the Planet, One Who Seeks to Rule the Planet (leader skill), Essence of Annihilation - Human (ability and EX materia), Dark Battle Spirit [Katana], The Hero Transformed, Element [Dark]/[Fire]/[Ice]/[Wind]. Descriptions fixed: Dark Elemental Burst placeholder, machina/fairies race names, Hell's Gate's 2-turn cooldown, Hero's Ultimate Technique, Thrusting Blade (dispel), leader skill quotes. Global's official terms kept (Octaslash, Hell's Gate, Surpassing Limits, Warring Spirit, Omni-Killer, Katana Mastery). His card is Bugenhagen's Observatory (FFVII spelling) with [VC] Basics of Planetology / Where the Spirit Returns (was "[VC] SPR Return") / Surge Coursing Through the Planet (`nv_reward_texts.json`). Boost Skill: Darkness raised to 250x a turn. Text GENERATION 37.
- Text GENERATION 32.

### Gear changes across parties — 2026-12-01

- **Multi-party gear saves.** A gear change made in two parties before leaving the unit screen arrives as one `UnitEquipRequest` with units separated by ";" (`93Y6evuT`, `80NUYFMJ`, `nQ1iAGf3`, `2c8nqLrM`, `w1JG7i9j`). `unit_equip` now reads ";" like ","; before, the request failed to decode and was dropped. File: `source/server/exvius_actions.py`.
- **Equip list after a party switch.** The phone's "worn by" marks come from its per-party gear cache (`TJ9eL80N` rows by `r21y0YzS`). `_equip_rows` now gives every saved party a row for every unit that wears something, not only the party's members (about 3,700 → 7,000 rows on this save). File: `source/server/player_state.py`.
- **No extra copies.** The phone keeps gear edits on the device until it leaves the unit screen, so an item equipped in one party still looks free in another party's list until then. `_drop_extra_copies` takes the extra copy off the unit that newly took it (last in the request first) when an update would leave more copies worn than owned (owned = the larger of the inventory count and the copies worn before), noted as `unit-equip: <item> taken off <unit>`; the rest of the update is kept.

### Crown upgrades on ported units — 2026-12-01

- Awakening Light of Hope Onion Knight's crown ability crashed the iPhone app, and the next tier then disappeared. An upgraded tier names its base ability in `F_ABILITY_MST.iUIxB65H` (SeeD Elite Squall's Pride of SeeD tiers name 1800004216). The fork left JP base ids in 12 of them (1465280 for Onion Swordsmanship = fork 1840010064); the crash log held that id (x2).
- Repointed 49 ability rows: main tiers to their recipe chain's root (`F_SUBLIMATION_RECIPE_MST`), unlocked sub-abilities to the base tier's sub-ability. Onion Knight (3 ids), KOG (2), Lunafreya (5), SeeD Elite Squall (2).
- The builder (`ios-server/devtools/fork_units_build.py`) now warns when a ported ability names a base ability that doesn't exist.
- Files: `source/server/content/fork_units/{onion_knight_hope,kog_revenge,lunafreya_guide,squall}.json`, `ios-server/devtools/fork_units_build.py`. Deployed with docker cp and a restart.

### Reconstructed ability names checked against the fork — 2026-12-01

`source/server/content/exbonus_text.json` holds reconstructed English for abilities Global never named (536 ids). Compared with the fork's English (Elvlin/exvius-offline data r39):

- **60 names changed**, where the fork's is clearly better or matches Global's own style, judged against Global's shipped ability names: "Elemental Burst - Ice" style instead of "I. Elemental Burst" (Global's own format, 88 abilities); unit names fixed to the right units (Kall not Karl, White Dragon Ling, Hell Ice Emperor Vlad, Black Flame Hyoh); "ATK +1000" instead of "Fixed ATK Up: 1000"; Maneater+ III, Spirit Killer+ I, Manawall, Mirage+, Magic Supply Expansion, Dragoon Liberation. "TA. Elemental Burst" became "Elemental Burst - Lightning & Water" (the fork's name says Wind, its own description says water). 36 of the 60 show in game; for the rest the game's own Global text already wins.
- **Kept 109** where the fork's name is wrong, garbled or only worded differently (Aquan/Machina/Avian, "Bane of…", Crush, Weakness, Braver (FFVII REMAKE), "ATK, MAG and SPR +1000").
- **185 descriptions** replaced where ours was a placeholder ("Use T. Elemental Burst (516256) once", "Unlock … on turn 1", a missing name); the 149 detailed ones with numbers were kept, and the fork's "Test data" / "Refer to long description" ones were never used. 49 remaining "Use/Unlock …" placeholders now name the renamed ability without its id.
- The old text stays in each entry as `name_was` / `description_was`. Text GENERATION 22.
- Legendary Hero Sephiroth's NV bonus 155260 uses the fork's name, "Force of Annihilation·Human", from `content/fork_units/sephiroth_nv.json` (this file's "Bane of Humans" is overridden there).

### Summon list order, and the Vortex order back on — 2026-11-30

- New setting `EXVIUS_SUMMON_ORDER` (see Settings). This install uses `newest`, so ported fork units' banners (SeeD Elite Squall) come right after the permanent summons, then the newest summons first.
- A banner is pinned by `"fork_unit": true` on its row (`source/server/content/late_banners.json`, banner 9700226). Add it to the banner of each unit ported later.
- `EXVIUS_VORTEX_ORDER` set back to `1` in `ios-server/docker-compose.yml`: story and limited-time events at the top, farming chambers at the bottom.
- Files: `source/server/gacha_archive.py` (`order_mode`, `catalogue`), `source/server/content/late_banners.json`, `ios-server/docker-compose.yml`.

### SeeD Elite Squall, ported from the Exvius Offline fork — 2026-11-30

The fork (github.com/Elvlin/exvius-offline, v0.1.92+) added JP units this install's data never had. SeeD Elite Squall (810001007, NV form 810001027) is the first one ported here, with a **SeeD Elite Squall Featured Summon** (9700226) on the Limited Time tab.

How it works (`source/server/fork_units.py`):

- **Rows and text.** `content/fork_units/squall.json` holds the 265 table rows he needs (unit, abilities, limit burst and its levels, Overdrive, NV EX, awakening, fusion, class-up, TMR, fragment and pearl items, chain families) and his English text, taken from the fork's decoded tables. Seven shared awakening rows are replaced by the fork's versions, which add him to their unit lists and give English text in place of "???".
- **Server.** At startup `ios-server/serve.py` writes merged copies of the changed tables to `server/fork-units/` (the others are links to the shipped files) and points the server at them.
- **Phone.** Each changed table is served with his rows, encrypted like the shipped rows (keys from libgame), and advertised 10000+ higher so the phone downloads it once. His English text goes into the text tables (`ios_texts`, generation 15).
- **Sprites.** The fork rebuilt `unit6_common.cpk` (all 2,153 shipped files unchanged, plus the new units). It is kept at `data/fork-units/unit6_common.cpk` and served as version 1020 (`content/fork_units/_packs.json`), so the phone downloads it again in the background (42 MB).
- **Item icons.** The fork's newer `item2_common.cpk` (his ring, fragment and pearl icons, 74 new) and `item1_common.cpk` (21 newer ability and item icons) are served the same way, as versions 1026 and 1167; both hold every shipped file unchanged.
- **Versions only go up.** The bumps are kept in `server/fork-units/versions.json`; when a unit or pack is added, each changed table gets one more than it had, since a phone never fetches a table at a lower version than it holds.
- **NV awakening Vision Cards.** His NV+3 awakening rewards the fork's Vision Card "Acting Debut!" (883000043: [VC] A Gunblade After All This Time / A Real Dragon / A Sorceress's Knight's Hidden Strength, FFVIII units only). Without it the server refused the awakening ("unknown reward vision card"). The builder now follows kind-27 rewards into the Vision Card tables (card, level abilities, activation rule, explain, English text). The card has no art of its own in any pack, so its art id (`efb6J8AZ`) points at the shipped "Acting Debut!" (208000201), which has the same picture but older abilities; the builder does that match itself (`--art-dir`, by Japanese name, then by stats). It is renamed **Acting Debut! (FFVIII)** by hand in `squall.json` (name and search name), so it can be told apart from the shipped card; re-running the builder for Squall undoes that. Text generation 17.
- **Banner art.** The fork's `ffbe-20241130-ffviii-squall-pickup-english.png` is in `data/native/en/sd/static_banner/gacha/main` and `sub`.
- **Rinoa's Knight (fixed 2026-12-01).** This ability (1800004213) turns on when he has his TMR or STMR equipped, but the fork's row named their JP ids (409099100, 504245918), which exist in no data, so it never turned on. It now names Squall's Ring (FFVIII) 880000174 and Young Mercenary's Combat Arts 881000109, the TMR and STMR in his unit row. Re-running the builder brings back the JP ids, but it now warns about them.
- **Legendary Lion Emblem (fixed 2026-12-01).** His ring's second ability (1800004282, +500 flat ATK and DEF) was limited to unit 208002907, his JP id before the fork renumbered him, so on him the game showed it as "for exclusive unit(s) only". It's now limited to 810001007/810001027. The builder warns about unit lists that name missing units.
- **Revolver (FFVIII) (added 2026-12-01).** His JP exclusive weapon (303099900): great sword, ATK 241, two-handed, accuracy +50%, variance 1.25–1.75, with Revolver-type Gunblade (1899000001, ATK +50%) and Reliable Weapon (1899000002, +500 ATK for 810001007/810001027 only, via F_ABILITY_MST `6p90IFnC`). Neither Global's nor the fork's data has it, so `content/fork_units/revolver_ffviii.json` is built by hand from the JP stats (the builder doesn't touch it). It uses Global Revolver's icon, and it's granted, not sold or dropped.

Crowns: his crown awakenings take the plain Master's Crown (235037700). His own crown item (882000380) exists, and the 2026-11-24 crown change uses it first if you hold it. His other awakenings use Brave Insignia (FFVIII), which the FFVIII event's exchange and map treasure give.

**Legendary Hero Sephiroth's NV forms (2026-11-30)**, the first of the "new NV forms of units this install has" from `docs/fork-unit-survey.md`: `content/fork_units/sephiroth_nv.json` adds the unit rows for 207002427 (NV) and 207002437 (One-Winged Angel, its Brave Shift), the awakening row 207002407 → 207002427 (300 Dark Force Crystal I 360000500 and 3,000,000 gil), his NV awakening bonus (Bane of Humans and ATK +1000: learning rows keyed by the 7★ family 207002407/207002417 with the NV flags, which the builder now picks up), and their English text. His NV EX rows, abilities and sprites (`unit27_common.cpk`) were already in the shipped data. **LB levels 41–50 (fixed 2026-12-01):** the NV forms keep their 7★ forms' LBs (207002407, 207002417) but raise the cap from 40 to 50; our LB level table stopped at 40, so the LB Level Up button showed EXP 0 and levels past 40 never saved. The fork's rows 41–50 for both LBs are now included (levels 1–40 are identical to ours), and the builder takes the extra level rows of a ported form's LB. The builder now skips the event bonus tables (`F_SEASON_EVENT_GROUP_*`), which pulled in 598 unrelated rows; they were removed from this file by hand. Ability 155260 had no English text here; it's named **Bane of Humans** (the fork calls it "Force of Annihilation·Human"), noted in the file's `_renamed`, so re-running the builder undoes it. The builder now also brings text for abilities its learning rows name. Text GENERATION 20.

**Young Hero Zack's NV forms (2026-12-01)**, the second of group B: `content/fork_units/zack_nv.json` adds 207002627 (NV) and 207002637 (its Brave Shift), the awakening 207002607 → 207002627 (300 Thunder Clap Power Azure Pearl 360001300 and 3,000,000 gil), his NV EX level rows (EX1–3: Zack fragments and Transcension Pearls; rewards a Super Trust Moogle and the "Zack" vision card 207000701), and his NV bonus (Force of Annihilation·Human, Lightning Field, ATK +1000). His LB already had levels 41–50 in the shipped data. Text GENERATION 24. Save backup: `server/state/campaign.before-zack-nv.2026-12-01.json`.

**27 more NV forms (2026-12-01):** every owned unit in the survey's group B except the five without sprites; one file each in `content/fork_units/nv_*.json`, list and new skills in `docs/nv-batch-2026-12-01.md`. Trance Kuja's NV form uses the fire LB 209003210 by hand (the fork lists three). All 58 new forms checked on the server (unit row, English name, LB levels to the cap). Text GENERATION 25. Fixed the same day: 16 awakening items (the ten NV fragments, e.g. Rain Fragment 250026500, the story units' 7★ items like Rain's Luminaire, and Snovlinka's and Sophie's NV crystals) are in the shipped data but had no English text, so the phone showed MST_ITEM_NAME_…; their names and descriptions now come from the fork, and the builder brings the text of every item an awakening or NV EX level costs. Text GENERATION 26. Also fixed: tapping Rain's NV form in the unit list crashed the app (EXC_BAD_ACCESS at 0; the phone's crash log held 3000184). Rain's, Lasswell's and Fina's NV leader skills (10000188, 10000198, 10000192) use abilities 3000184, 3000194 and 3000188, which are in the shipped F_ABILITY_MST but have no F_ABILITY_EXPLAIN_MST row; the unit screen reads that row and gets null. The fork's explain rows now come over, with the fork's names (Bold Knight, Honest Knight, Crystal Maiden) and rewritten descriptions, and the builder follows every taken unit's leader skill to its explain row and text. Text GENERATION 27. (Two guesses tried first and removed: an empty conversion row for the story families and stand-in TMR/STMR.) Also fixed: using Sephiroth's LB in battle crashed the app (crash log held LB 900000432). His crown enhancement Memory of Despair swaps his LB to True Octaslash, and that LB, like the other crown-swapped LBs of the ported NV units, has only 40 levels in both games' data while his LB is at 50. Levels 41-50 are now written by hand for Sephiroth's 900000431-434 and Knights of Grandshelt's 900000446-449, on the pattern of Global's own 50-level change LBs (900000456-459): level 40's row, EXP +500 a level, damage +500 a level (True Octaslash+ reaches 35000 at 50). The builder now warns when a unit's LB-swapping ability points to an LB with fewer levels than the unit's cap.

**Spirit Imparted to Blade (2026-12-01):** materia 504244262 (ability 244262), +50% physical and magic damage against all 12 races while holding a katana, any unit. It was already in the shipped data, identical to the fork's, but had no English text, so `content/fork_units/spirit_blade.json` adds only its name and descriptions (built with `--by-id`; the ability's text added by hand). Text GENERATION 23.

**Three Light NV+ units for an all-NV+ Light team (2026-12-01):** **Light of Hope Onion Knight** (891000016-19), **KOG -Revenge of the Lost Nation-** (891000008-11) and **Chosen King's Guide Lunafreya** (892000030-33). Files are `content/fork_units/onion_knight_hope.json`, `kog_revenge.json` and `lunafreya_guide.json`. They are granted, with no banner: see the runlog. Each is granted as NV and awakens to NV+ with 300 pearls/sapphires plus 3,000,000 gil. All four forms of each have 50 LB levels, leader-skill explain rows and English text for every ability. The fork had renumbered these JP units and left JP ids behind, so these were fixed by hand:

- Each unit's TMR/STMR-conditional ability (Limitless Potential and Swordsman of the Light; Fully Awakened Supreme Knight; Love for Noctis) now names its ported TMR and STMR.
- Each TMR's unit-only ability (Stalwart Knight, Fused Swordsman Who Saved the World, Oracle Beloved by the People) now lists the port ids.
- Each file's `_note` lists the fixes.
- KOG's crown LB swaps use 900000446/447, already extended to 50 levels.
- **Phantom Crystal of Sorrow (added 2026-12-01).** KOG -Revenge of the Lost Nation-'s JP exclusive accessory (409099900): ATK +89, with Servitude Beyond Limits (1899000003, survive fatal damage once above 30% HP) and Thoughts of an Esper Bound by an Ancient Covenant (1899000004, +500 ATK for KOG's forms 891000008-11 only, via F_ABILITY_MST `6p90IFnC`). Neither Global's nor the fork's data, nor the DaddyRaegen dump, has it, so `content/fork_units/kog_phantom_crystal.json` is built by hand from the JP stats, borrowing Gold Crystal Shard's icon. Granted, not sold or dropped. Text generation 30.
- **Mythril Ore (FFXV) (added 2026-12-01).** Chosen King's Guide Lunafreya's JP exclusive accessory (409099901): Ore Sleeping in Ancient Ruins (1899000005, MAG and MP +30%) and Rare Ore (1899000006, +500 MAG for her forms 892000030-33 only). MAG +94. Built by hand in `content/fork_units/luna_mythril_ore.json` (nothing in Global, the fork or the DaddyRaegen dump), with Mythril Armlet (FFVII REMAKE)'s icon. Text generation 31.
- Their NV+ reward Vision Cards have no art of their own (not in our packs, the fork's, or the DaddyRaegen dump), so their art id (`efb6J8AZ`) borrows a shipped card's art (2026-12-01): Crystal's Revelation 883000028 uses the shipped Crystal's Revelation 203000101 (same card); Onward to the Floating City 883000020 uses Knights who Soar the Skies 100000201 and Farewell to Lunafreya 883000058 uses Duty as the Oracle 215000301 (stand-ins). Re-running the builder undoes this. Their level-up line shows `MST_VISION_CARD_MIX_<id>` because `F_TEXT_VISION_CARD_MIX` isn't patched.
- Crystal's Revelation's Lv10 ability [VC] Last Hope (237892) gets the +500 ATK the JP card has (type 89 effect added in `onion_knight_hope.json`; missing in both Global and fork data). The shipped card 203000101 shares that ability.
- The fork has no exclusive weapons for them beyond their TMRs.

Text GENERATION 29.

Not ported: the fork's Change Limit Burst feature and its FFVIII raid summon box. Other new fork units (Laguna, Rinoa, Val, Careena, the Lost Nation units, Star Ocean) can be added the same way: run `ios-server/devtools/fork_units_build.py` for their ids, add a banner (with `"fork_unit": true` so `EXVIUS_SUMMON_ORDER=newest` lists it near the top), deploy. Their sprites are already in the same pack. Pass `--art-dir data/native/common_lang/sd/visioncard` so the NV reward cards get art, and look for "WARNING" lines: a card with no match shows without a picture. Only two of the fork's new cards have art packs (873000001, 873100001, in its rebuilt `visioncard1/2_common.cpk`, not served).

**Single items.** `--by-id` ports one item or materia without the units that name it: United Souls (881000097, KOG's TMR, in `content/fork_units/united_souls.json`), text generation 18. Its icon wasn't checked.

`EXVIUS_FORK_UNITS=0` turns it off; the phone then gets the shipped tables back.

### Event Points for Land Swarming with Omega Spawn, and a Blade Breaker Esther banner — 2026-11-28

Series Events never gave event points: the Event Point Rewards button sends nothing (tabled 2026-11-22), so the point ladder, including the Bunny Battle Cloak at 600,000, couldn't be earned.

- **`source/server/event_points.py`** (new), pipeline step `pay_event_points` in **`source/server/ffbe_pipeline.py`**: each successful clear of a listed quest adds its points × the party's unit bonus. Every target reached is credited straight to your inventory, and a "Point Rewards" mail lists the targets and your total. The ladder is the game's own `F_SEASON_EVENT_REWARD_MST`. Same approach as the Dark Visions point rewards.
- **`source/server/content/event_points.json`** (new): per event, the points per quest and bonus units. Only Land Swarming with Omega Spawn (event `11030`, quests `45400101`–`45400105`) is listed. Lvl 1 = 100 points (wiki). **Guessed:** Lvl 2–5 = 140/200/260/300, scaled by energy. Bonus (wiki): +80% for each of Hero Resurrected Taivas, Crimson Knight Rain, Azure Knight Lasswell, Azure and Crimson Blades Rhus and Blade Breaker Esther; +30% for every other unit; companion included. To add another event, add an entry from its wiki page.
- **Settings:** `EXVIUS_EVENT_POINTS=0` turns it off. `EXVIUS_EVENT_POINTS_MULTIPLIER` (default 1) scales the points of each clear.
- **Not retroactive:** earlier clears weren't counted. The in-game points screen still doesn't open; the mail is the only display.
- **`source/server/content/late_banners.json`**: new banner `9700225` "Blade Breaker Esther Featured Summon" (Limited Time tab, titled stand-in art), a copy of the Imperial Shield Wilhelm Featured Summon. No Global banner of hers was recovered, because the wiki's update history has no line for her.
- **Checked** on a throwaway copy of the save: a Lvl 5 clear with the current party gave 1,050 points; all 142 targets credit; the same clear isn't paid twice. Not yet confirmed on the phone.

### Turn-limit challenges on rebuilt quests — 2026-11-27

"Defeat … within N turns" challenges never gave credit on quests whose battles the server rebuilt from the wiki, however fast the clear. Reported on Safer-Sephiroth - EXT and The Empress's Vengeance - PRO.

- **Cause:** those quests' battles are in `event_encounters.json` under the server's own battle ids (`1700000xxx`). The challenge (condition `77` or `76` in `F_CHALLENGE_MST`) names the original battle id (e.g. `994601011` for Safer-Sephiroth), which never appears in the clear log, so the turn count was never found.
- **`source/server/exvius_challenges.py`** (`_evaluate`, codes 76/77): when the named battle isn't in the clear log and the clear log has exactly one battle, that battle's turn count is used. An exact id match still takes priority.
- **Scope:** 44 rebuilt quests have these challenges. 35 are single-battle and are fixed. The other 9 have several battles and still won't credit, because it isn't known which battle the challenge means.
- **Not retroactive:** earlier clears aren't re-scored, so clear the quest again within the limit.
- **Checked** against the recorded clears: Safer-Sephiroth in 3 turns passes the 30/20/15-turn goals; Empress PRO in 7 turns passes 10 and 15 and correctly misses 5. Not yet confirmed on the phone.

### Unit-specific Master's Crowns work for ability awakening — 2026-11-24

Awakening an ability with a unit's own Master's Crown, such as "Master's Crown (Legendary Hero Sephiroth)", played the animation but didn't stick: the crowns weren't spent and the ability stayed at its old level. The generic Master's Crown worked.

- **Cause:** the ability recipes (`F_SUBLIMATION_RECIPE_MST`) list only the generic crown (`20:235037700:1`). The request names only the recipe, not which crown you picked, so the server checked for a generic crown, found none and refused (`sublimation_skill: refused: insufficient unequipped materials` in the server log).
- **`source/server/exvius_actions_shops.py`** (`sublimation_skill`): when a recipe costs the generic crown and the unit has its own crown (`Ew8e6BAc` in `F_UNIT_MST`, e.g. `350000500` for Legendary Hero Sephiroth), that crown is spent instead if you have enough. Otherwise the generic crown is spent as before. New constant `GENERIC_MASTER_CROWN`.
- **Which crown gets spent:** the unit's own crown always goes first. To spend generic crowns on a unit that has its own, you'd have to have none of the unit crowns left.
- **Checked offline** against a copy of the save: Memories of Despair +1 → +2 spent one Sephiroth crown and 1,000,000 gil. Not yet confirmed on the phone.

### Your own units as companions — 2026-11-24

The Companion list (the party's 6th slot at mission start) now also offers copies of your own strongest units, listed first as "<your name> (You)". The fork doesn't do this; it's new on this install.

- **`source/server/mirror_companions.py`** (new): picks your top units by level, then Over-Level, NV+ and LB level, skipping guests and keeping one copy per unit. Each becomes a stand-in friend (ids 920000001 and up, instance id friend_id×10+1) with the unit's level, LB, NV+, Over-Level, stat pots/doors, gear and abilities read live from the save. Espers and vision cards are not copied. `EXVIUS_MIRROR_COMPANIONS` sets how many (default 5, 0 turns it off).
- **`source/server/ffbe_friends.py`**: `all_friends` puts them in front of the other friends, `_anyone` finds them by id, and `_reinforce_row` sends pots/doors/EX bonus and Over-Level (`P8S2IV7C`) when a unit has them. friends.yaml units are unchanged (all zeros, as before).
- **`source/server/exvius_actions_arena.py`**: they're skipped as arena opponents.
- **Tested** in game on 2026-11-24: the copies show in the Companion list and can be taken into battle. The game caches the companion list for the session, so restart the game after changing the setting.
- **Setting:** `EXVIUS_MIRROR_COMPANIONS` in `ios-server/docker-compose.yml` (listed under **Other players** in [Settings](#settings)).

### Over-Level (Emperor Gigantuar) — 2026-11-22

Fusing an Emperor Gigantuar into a unit (Enhance → Awaken Unit/Obtain → Over-Level) used to be treated as an ordinary fusion: the Gigantuar was consumed for about 1,500 exp and the unit's **EX Lvl.** never moved. It now raises EX Lvl. (0–10) and the unit's stats update.

- **`source/server/player_state.py`**
  - `mix_units`: a fusion material whose unit role (`27GkYdEu` in `F_UNIT_MST`) is `14` counts as an Over-Level material. It adds 1 to the base unit's `ex_lv` (capped at 10) and gives no exp. Ordinary fodder is unchanged. The count is saved on the unit's roster record as `ex_lv`.
  - `groups()`: when any unit has `ex_lv` above 0, the server sends the client's `UserUnitAddLvInfoResponse` group (tags `4ixEZ1Pt` and `IJwN0yW3`), one row per over-leveled unit: unit id `og2GHy49`, `P8S2IV7C` (the EX level) and the user id `9Tbns0eI`. **This group is what made the game show EX Lvl. and apply the stat bonuses.**
  - `_unit_rows`: also sends `P8S2IV7C` in the unit row. Adding this alone did nothing, and I did not test whether it is still needed now that the group exists.
- **`source/server/ffbe_battle.py`** (`_lv_half`) and **`source/server/ffbe_player.py`** (the fusion reply): the second field of the `Qic38SuC` before/after strings now carries `ex_lv` instead of a fixed 0.
- **Tested:** Gabranth -Neo Version- (EX Lvl. 4) and Young Hero Zack (two Gigantuars, stat bonuses applied), including after a full restart of the game.
- **Not covered:** the unit-sell, exchange and "Over-Lvl Reset" paths (the game's Remove Over-Level units, which should refund the used Gigantuars by mail). Selling or fusing an over-leveled unit just drops its `ex_lv`, with no refund. The field names inside the group (`og2GHy49`, `P8S2IV7C`, `9Tbns0eI`) were a guess that happened to work. The client's real field list is not documented.
- **Applying it:** the three files were copied into the running container with `docker cp` and the container restarted. That copy is lost if the container is recreated, so run `docker compose build` then `docker compose up -d` from `ios-server` to bake the repo files in.
- **Friend entries:** `P8S2IV7C` is documented for the friend-unit reply, so a `friends.yaml` entry may be able to show an EX level too. This is untested.

### Raid Rewards page and web links — 2026-11-22

The Rewards button inside a raid showed "Network Error … unable to load the page", and after that was fixed it showed the wrong raid's page.

- **`source/server/ios_tables.py`**
  - `fix_web_urls`: every `<WEB>` placeholder in the URL table is replaced with the server's web host (`https://v910-lapis.gumi.sg`). Table bump 1002.
  - New `BANNER` table spec (`F_BANNER_MST`, file `oB0YVw67`, key `C6ci5pfG`). `fix_banner_urls` rewrites `http://127.0.0.1/...` links to the web host. Every raid Rewards link points to one shared page, `/exvius/raid-rewards/current.html`. Raids in `raid_rewards.json` or `raid_archive.json` that had no banner row get a "Personal Rewards" row added. Table bump 1002.
- **`source/server/exvius_raid_progress.py`**
  - The server remembers the raid you're in (`last_event`). It is set when the raid's quest list polls (`RoutineRaidMenuUpdateRequest`, about once a minute) and when a raid battle is recorded.
  - `current_raid_id`: the remembered raid, otherwise the raid with the most points.
  - `personal_rewards_page`: shows the milestone table. For the 16 raids with no milestones, it shows a box-summon note instead: the raid coin, your balance, the cost per draw and which box you're on (from `gacha_raids.json`).
- **`source/server/capture_server.py`**: the `/exvius/raid-rewards/current.html` route. `WEB-PAGE` log lines also show the form fields the game posted.
- **Why one shared page:** the game's Rewards button opens a single banner link, not one per raid, so the page works out which raid you're in from the server side.
- **Tested:** Imperial Infiltration, A Fog-Laden Foray and Glittering raids show their own name, points and reward table.

### Merged raids from the fork — 2026-11-22

- **`source/server/raid_archive.json`**: added 14 raids from Elvlin's exvius-offline (738, 742, 771, 4082, 6210, 6410, 4480, 4500, 3148, 3175, 747, 797, 940, 958). Only 3148, 3175, 747 and 797 have a Vortex tile on this install.

### One Clash of Wills and one Dark Visions tile — 2026-11-22

- **`source/server/event_archive.py`**: new setting `EXVIUS_VORTEX_RANKED_ROTATION` (default off). With `EXVIUS_VORTEX_ROTATION` set to `"0"`, turning it on shows one Clash of Wills and one Dark Visions tile instead of all 35 and 32. The tile moves to the next run each week, in Global's order. Every other event stays open. It has no effect when the rotation is on.
- **`ios-server/docker-compose.yml`**: sets `EXVIUS_VORTEX_RANKED_ROTATION: "1"`.
- **Still broken:** the tiles still don't open. Clash of Wills, Dark Visions, World of Visions and every Event Point Rewards button light up when tapped, but the game never sends a request. The likely cause is game tables the server never sends (season-event tables), or fixes the fork made to its own Android app that the iPhone app can't get. Tabled for now. The setting is kept because it removes the duplicate tiles.

### Friend units at NV+1 to +3 — 2026-11-22

- **`source/server/ffbe_friends.py`**: a `friends.yaml` unit can set `nv_ex_level: 1-3`. The friend row then sends `f8vk4JrD` (the same field the roster uses) and adds the `F_NV_EX_CLASS_UP_MST` bonuses to the stats' EX part. Only NV units have these rows.
- **`source/server/friends.yaml`**: CloudMain is now Cloud Strife NV (`207003107`) at NV+3, with his gear, abilities and Bahamut. The vision card line is unchanged.

### Party gear shows after switching parties or restarting — 2026-11-22

- **`source/server/player_state.py`** (`_equip_rows`): the equipment reply (`TJ9eL80N`, and the special-party equivalents) now sends each unit's gear for party 0 and the active party. It also sends each other saved party's members under that party's id. Before, it sent only the active party, so the phone's per-party cache was empty for the others. Gear looked missing after switching parties or restarting even though the save still had it. This follows the fix described in [issue #15](https://github.com/CreamySeaman6/Exvius-revival-ios/issues/15#issuecomment-6924358473). Arena replies are unchanged. Set `EXVIUS_EQUIP_ALL_PARTIES=0` to go back to the old reply.

### Ramuh and Carbuncle story missions give the right esper — 2026-11-23

- **`source/server/player_state.py`** (`story_beast_for_mission`): the server picks a story mission's esper from the number in its switch (`820<id>100`). Ramuh and Carbuncle are the only pair where that number doesn't match the esper's id. As a result, Thunder Summit gave Carbuncle and Carbuncle Forest gave Ramuh, and the same swap happened on their trials. The server now corrects the esper id for that pair only. The switches and game data are unchanged, so the trials still unlock and count as cleared. See [issue #28](https://github.com/CreamySeaman6/Exvius-revival-ios/issues/28).

## Credits

The game engine, the preserved game data and the original Android app are [Exvius Offline](https://github.com/Elvlin/exvius-offline) by Elvlin. This project adds the iPhone server around it.

Final Fantasy Brave Exvius belongs to Square Enix and gumi. This is an unofficial fan project, not affiliated with either.
