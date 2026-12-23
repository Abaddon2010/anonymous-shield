# 🛡️ Anonymous Shield — Tor client for Windows and Linux

Anonymous Shield connects your computer to the **Tor** network, so websites see
Tor's IP address instead of yours. It can protect a single browser or the whole
computer. Built with Python, PyQt6 and the official Tor; inspired by Orbot.
The Linux version is in beta.

> **Use version 1.9.0 or later.** Earlier versions could show the kill-switch as
> on when it wasn't blocking anything (see the
> [changelog](anonymous-shield/CHANGELOG.md)).
>
> **For anonymous browsing, prefer
> [Tor Browser](https://www.torproject.org/download/).** This app hides your IP,
> but sites can still recognize an ordinary browser by its settings
> (fingerprinting) and by the accounts you log in to.

🌍 **Languages:** Portuguese (Brazil), English and Spanish are complete. Arabic,
Chinese, Dutch, French, German, Hindi, Italian, Japanese, Russian and Turkish
are mostly translated. Another 37 can be selected, but still show English.

> **Tor™** is a trademark of The Tor Project, Inc. — this product is **not**
> affiliated with or endorsed by them. Official site: https://www.torproject.org/

## 📥 Download

Get the latest version from [**Releases**](../../releases/latest):

| System | File |
|---|---|
| Windows, installer | `AnonymousShield-Setup-<version>.exe` |
| Windows, portable (no install) | `AnonymousShield.exe` |
| Debian/Ubuntu (beta) | `anonymous-shield_<version>_amd64.deb` ([how to install](#-linux-debianubuntu--beta)) |

- On Windows, Python and Tor are already included.
- To use the kill-switch on Windows, right-click the app and choose **Run as
  administrator**.
- The Windows files aren't digitally signed, so Windows may show an "unknown
  publisher" warning. To check a download, compare its SHA-256 with
  `SHA256SUMS.txt` on the release page.

## 🎭 How it works

Normally, every site you open sees your IP address, which points to your
internet provider and approximate location. Tor passes your traffic through
three computers around the world, so the site sees the last one's address
instead of yours.

<picture>
  <source media="(max-width: 600px)" srcset="docs/images/how-it-works-mobile.svg">
  <img src="docs/images/how-it-works.svg" width="100%" alt="Your browser and apps go through Anonymous Shield and three Tor relays, so websites see Tor's IP instead of yours. When the kill-switch is on, programs that try to skip Tor are blocked.">
</picture>

### Getting started

1. Click the onion 🧅 and wait for **100%**. Tor is now ready, but your
   programs are **not using it yet**.
2. Choose what goes through Tor:

   | You want to protect | What to do | What happens to everything else |
   |---|---|---|
   | **Just one browser** | **Apps** page → **Open with Tor** | Keeps using your normal connection and **real IP** |
   | **The whole computer** | **Total** page → **Protect the whole computer** (needs admin/root) | Programs that can't use Tor are **blocked** |

3. When you're done, click the onion again. The app restores your previous
   proxy and firewall settings.

### Good to know

- **Kill-switch** 🧱 is the firewall block that stops programs from going
  around Tor. **Protect the whole computer** turns it on for you.
- **Internet stopped working?** If Tor drops while the kill-switch is on, your
  internet stays blocked on purpose, so your real IP doesn't leak. Wait for Tor
  to come back, or click **Restore internet** on the **Diagnostics** page.
- **Tor blocked on your network?** Use a **bridge** 🌉, which disguises your Tor
  connection. Get one at [bridges.torproject.org](https://bridges.torproject.org/)
  and paste it on the **Bridges** page. With the kill-switch on, use **obfs4**:
  snowflake and webtunnel don't work with it.
- **Apps like Discord and Telegram** may ignore Tor and show your real IP
  unless the kill-switch is on.
- **On Windows, the kill-switch has a gap:** programs that already have their
  own firewall permission can still get out. See
  [Leak protection](#-leak-protection).

## 🧪 Experimental — help wanted

- **VPN (your own OpenVPN, with Tor running through it):** ⚠️ **not yet tested
  in real use**. If you try it, [open an issue](../../issues) with the result
  (provider, mode, worked or not). Testers welcome!
- Like the project and want this and other features to evolve?
  ☕ **[Donate via PayPal](https://www.paypal.com/donate/?hosted_button_id=U9K49V44Q7PAE)** — any
  amount helps pay for development and testing time.

## ✨ What each page does

- **Dashboard** — overview: Tor status, exit IP and quick actions.
- **Tor** — connect, disconnect, follow the progress and pick a ready-made mode.
- **Total** — protect the whole computer: system proxy + kill-switch.
- **Apps** — open programs through Tor and run the leak test.
- **Bridges** — get around networks that block Tor (obfs4, snowflake, webtunnel).
- **Upstream** — connect to Tor through another proxy.
- **DNSCrypt** — encrypted DNS; needs `dnscrypt-proxy`, downloaded separately
  (🧪 experimental).
- **VPN** — run Tor through your own OpenVPN; needs OpenVPN installed and your
  provider's `.ovpn` file (🧪 experimental, untested in real use).
- **Scanner** — network/port scan, with nmap or built-in (🧪 experimental).
- **Logs** — app and Tor events, with a **never-store-logs** mode.
- **Diagnostics** — connection tests and **Restore internet**.
- **Update** — check for new versions and download them.
- **About** — version, credits and license texts.

(Hover any sidebar item in the app for a hint.)

### Local accounts (optional)

- Each account has its own saved preferences, encrypted vault and Tor data. You
  can also use the app without an account or password.
- Three wrong passwords in a row lock the account for 5 minutes.
- **Duress password:** a second password for when someone forces you to log in.
  It **permanently erases** the account and opens an empty guest session.

## 🐧 Linux (Debian/Ubuntu — beta)

**With the .deb (recommended):** download `anonymous-shield_<version>_amd64.deb`
from [**Releases**](../../releases/latest), then run this in the download folder:

```bash
sudo apt install ./anonymous-shield_*_amd64.deb
```

It installs what it needs, adds a menu shortcut and uses your **system's Tor**.

**From source:**

```bash
sudo apt install -y tor obfs4proxy nftables python3-pip python3-venv \
  libgl1 libegl1 libxkbcommon0 libdbus-1-3 libfontconfig1 fonts-dejavu-core
git clone https://github.com/Abaddon2010/anonymous-shield.git
cd anonymous-shield/anonymous-shield
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

(If you see `ImportError: libGL.so`, one of the `lib…` packages above is missing.)

**Limits on Linux:**

- **Protect the whole computer** sets the proxy through **GNOME** settings. On
  other desktops, connect first, turn on **Total block (kill-switch)** on the
  **Total** page and open your browser with **Open with Tor**.
- The kill-switch uses **nftables** and asks for the administrator password.
- `obfs4proxy` only handles obfs4 bridges. Snowflake and webtunnel need
  `lyrebird`, installed separately.
- The leak test button only works on Windows for now.

## 🛡 Leak protection

Your real IP can escape Tor in three ways: **WebRTC** (video-call technology
built into browsers), **DNS** (the lookup of site names) and **programs that
ignore the proxy**. The app reduces all three:

- **Separate browser profiles** — **Open with Tor** starts Chrome, Edge, Brave,
  Firefox and similar browsers with their own Tor profile, WebRTC restricted
  and DNS sent through Tor. Your normal profile isn't touched.
- **Other programs** — only browsers can be *forced* through Tor. Others
  (Discord, Telegram…) may ignore it, so the app asks before opening them
  unless the kill-switch is on.
- **🧱 Kill-switch** — the firewall blocks what isn't Tor. If Tor drops, the
  internet **stays blocked** until Tor is back. Disconnecting, closing the app
  or clicking **Restore internet** removes the block.
- **Leak test** (**Apps** page, Windows) — opens `ipleak.net` in the Tor browser
  profile, so you can check which IP and DNS servers sites see.
- **🥷 Stealth mode** (**Tor** page) — combines VPN, obfs4 and never-store-logs to
  hide Tor use from your internet provider. Set up your VPN and add obfs4
  bridges first; the VPN part is still experimental.

**What can still get through:**

- On Windows, programs that already have their own outbound *allow* rule in the
  firewall (e.g. some Microsoft Store apps).
- VPN programs the app detects on Windows, which are allowed so that Tor can run
  through them.
- Anything you reveal yourself, such as logging in to an account.

## 🔄 Tor refresh policy

An outdated Tor is a security risk. Linux uses the system's `tor`, updated by
apt. The Windows version includes Tor from the official **Tor Expert Bundle**:

- A [monthly check](.github/workflows/tor-check.yml) on GitHub Actions compares
  it with the latest stable Tor and fails when it is outdated.
- To update it: download the
  [Expert Bundle](https://www.torproject.org/download/tor/), check its signature
  (key `EF6E286DDA85EA2A4BA7DE684E2C6E8793298290`), replace `tor/`, `data/` and
  `docs/` in `anonymous-shield/vendor/`, update `TOR_VERSION` and `TOR_SHA256`
  (hash of `tor.exe`), then publish a new version.
- The app's **Update** page shows the Tor version in use.

## 📁 Layout

```
anonymous-shield/     app (main.py, anonshield/, assets/, vendor/, tests/)
  vendor/             official Tor for Windows, lyrebird/conjure, GeoIP, licenses
packaging/            .deb build script and release notes
docs/images/          README images
.github/workflows/    tests, builds, releases and the monthly Tor check
LICENSE, LICENSE-APACHE   own code: Apache-2.0 or GPL-3.0, your choice
```

## 🔨 Run from source / build (Windows)

```bash
cd anonymous-shield
pip install -r requirements.txt
python main.py                       # run

pip install pytest
python -m pytest tests -q            # test

pip install pyinstaller
python -m PyInstaller --noconfirm AnonymousShield.spec   # build the exe
```

## ⚠️ Legal disclaimer

- This software is provided **"as is", without warranties** of any kind.
  The authors are **not liable** for damages, data loss, identity exposure
  or misuse.
- **No tool guarantees absolute anonymity.** Real protection also depends on
  your behavior (logins, torrents, plugins, WebRTC, etc.). Study opsec before
  trusting any software with your safety.
- Independent project, **not affiliated with or endorsed by** The Tor Project.
  **Tor™** is a trademark of The Tor Project, Inc. — https://www.torproject.org/
- Use in compliance with **your local laws**. Illegal activity stays illegal
  behind any tool.

## 📄 License

Own code under **dual license Apache-2.0 / GPL-3.0** (see `LICENSE-APACHE`
and `LICENSE`). Bundles third-party software: Tor (BSD-3-clause),
OpenSSL (Apache-2.0), libevent, zlib, lyrebird and conjure — full texts on the app's **About**
page and under `anonymous-shield/vendor/docs/`.
