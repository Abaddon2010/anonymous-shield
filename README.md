# 🛡️ Anonymous Shield — Tor client for desktop (Windows)

**Tor** client for Windows built with **Python + PyQt6 + official tor**,
inspired by Orbot: onion button with real bootstrap progress, exit IP/country,
bridges (obfs4/snowflake/webtunnel), upstream proxy, local SOCKS, DNSCrypt,
total protection (Windows proxy + firewall kill-switch), and in-app updates.

> **Status:** v1.8.5 and earlier have serious kill-switch and account bugs (see the
> [changelog](anonymous-shield/CHANGELOG.md)). For real anonymity while browsing,
> prefer [Tor Browser](https://www.torproject.org/download/): this app hides your
> IP, but ordinary browsers remain identifiable by fingerprint.

🌍 **50 languages supported** (PT-BR/EN/ES fully translated, the rest via
English fallback) — **more translations rolling out.**

> **Tor™** is a trademark of The Tor Project, Inc. — this product is **not**
> affiliated with or endorsed by them. Official site: https://www.torproject.org/

## 📥 Download

Go to [**Releases**](../../releases) and grab `AnonymousShield.exe` from the
version you want (automatically built by GitHub Actions on every `v*` tag).
No Python install needed: PyQt6, Tor and transports ship embedded.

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
- **Tor blocked on your network?** Turn on a **bridge** 🌉, which disguises
  your Tor connection. With the kill-switch on, use **obfs4**: snowflake and
  webtunnel don't work with it.
- **Apps like Discord and Telegram** may ignore Tor and show your real IP
  unless the kill-switch is on.
- **On Windows, the kill-switch has a gap:** programs that already have their
  own firewall permission can still get out. See
  [Leak protection](#-leak-protection).

## 🧪 Experimental — help wanted

- **VPN (Tor-over-VPN / own OpenVPN):** ⚠️ feature **not yet field-validated**
  — if you test it, [open an issue](../../issues) with the result
  (provider, mode, worked or not). Testers welcome!
- Like the project and want this and other features to evolve?
  ☕ **[Donate via PayPal](https://www.paypal.com/donate/?hosted_button_id=U9K49V44Q7PAE)** — any
  amount helps pay for development and testing time.

## ✨ What each page does

- **Dashboard** — overview: Tor status, exit IP and quick actions.
- **Tor** — connect/disconnect and follow bootstrap progress.
- **Total protection** — Windows proxy + firewall kill-switch (Tor or nothing).
- **Apps** — choose which apps use Tor; open programs through Tor.
- **Bridges** — anti-censorship transports (obfs4, snowflake, webtunnel).
- **Upstream** — provider/VPN proxy before Tor.
- **DNS** — DNS over Tor or local DNSCrypt (🧪 experimental).
- **VPN** — own OpenVPN over Tor (🧪 experimental, unvalidated).
- **Scanner** — network/port scan (nmap or built-in) (🧪 experimental).
- **Logs** — app events + Tor log, with **never-store-logs** mode.
- **Diagnostics** — tests, leak check and internet restore.
- **Update** — update the app via GitHub release or URL.
- **About** — version, attribution and full license texts.
- **Local accounts** — optional profiles with saved preferences, per-user
  encrypted vault and separate Tor data (or guest mode, no password).
- **Duress password** — fake password that wipes the profile and opens an
  empty guest session (against coercion).

(Hover any sidebar item in the app for the same hint in your language.)

## 🐧 Linux (Debian/Ubuntu — beta)

**Via .deb (recommended):** grab `anonymous-shield_*_amd64.deb` from
[**Releases**](../../releases) and `sudo apt install ./*.deb` (resolves
deps automatically). Installs to `/opt`, adds a menu shortcut, and uses
the **system Tor** — no embedded binary on Linux.

**From source (minimal/server installs also need Qt system libs):**

```bash
sudo apt install -y tor obfs4proxy python3-pyqt6 python3-pip python3-venv \
  libgl1 libegl1 libxkbcommon0 libdbus-1-3 libfontconfig1 fonts-dejavu-core
git clone https://github.com/Abaddon2010/anonymous-shield.git
cd anonymous-shield/anonymous-shield
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```
(`libgl1…` = system Qt libs that pip's PyQt6 needs; without them you get
`ImportError: libGL.so`. Prefer the `.deb` — apt resolves it all.)

Linux firewall kill-switch uses **nftables** (root via pkexec) with an
allowlist of Tor's guards; system proxy via GNOME. Snowflake and webtunnel are
incompatible with the kill-switch (dynamic addresses / DNS).

## 🛡 Leak protection

Real IP can escape Tor three ways — **WebRTC** (browser leaks IP via STUN),
**DNS** (queries outside the tunnel, incl. browser DoH bypassing proxy) and
**unproxied apps** (Chrome ignores env vars). This app reduces all three:

- **Dedicated profiles** — Chromium forced via `--proxy-server` + Tor profile;
  Firefox via `user.js` (WebRTC off, DoH off, remote DNS over SOCKS).
- **Per-app** — each program gets its own SOCKS port + switch. Only browsers can
  be *forced* through Tor; others (Discord, Telegram…) may ignore it, so the app
  asks before opening them unless the firewall is on.
- **🧱 Kill-switch** — firewall drops everything that isn't Tor
  (Windows: default outbound action set to block + allow Tor, DNS blocked;
  Linux: nftables guard allowlist). **Fails closed:** if Tor dies, internet stays
  blocked until Tor is back or you press *Restore internet*.
  *Limits on Windows:* programs that already have their own outbound *allow*
  rule (e.g. some Microsoft Store apps) can still get out; snowflake and
  webtunnel bridges need DNS, so they don't work with the firewall on.
- **Leak test button** — opens `ipleak.net` in the locked-down browser so
  you can *see* nothing leaks (IP, DNS, WebRTC).
- **🥷 Stealth mode** (Tor page, 1 click) — VPN + obfs4 + never-store-logs
  against ISP snooping.

## 🔄 Tor refresh policy

Bundled Tor comes from the official **Tor Expert Bundle** (Windows) and
system packages (Linux). Because an outdated Tor is a real security risk:

- Check for Tor security releases **every ~2 months** at
  https://www.torproject.org/download/tor/ and
  https://blog.torproject.org/.
- Windows refresh: check the Expert Bundle's signature (key
  `EF6E286DDA85EA2A4BA7DE684E2C6E8793298290`), replace `tor/`, `data/` and
  `docs/` in `anonymous-shield/vendor/`, update `TOR_VERSION` and `TOR_SHA256`
  (hash of `tor.exe`), rebuild, tag a release.
- Linux needs nothing (uses distro `tor` via apt).
- The Update page shows the bundled Tor version (`Tor x.y.z`).

## 📁 Layout

```
anonymous-shield/   app (main.py, anonshield/, assets/, vendor/, tests/)
  vendor/           official tor.exe + lyrebird/conjure + GeoIP + licenses
.github/workflows/ exe build + automatic Release
LICENSE / LICENSE-APACHE   dual-licensed code: Apache-2.0 OR GPL-3.0
```

## 🔨 Run from source / build

```bash
cd anonymous-shield
pip install -r requirements.txt
python main.py            # run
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
OpenSSL (Apache-2.0), libevent, zlib — full texts on the app's **About**
page and under `anonymous-shield/vendor/docs/`.
