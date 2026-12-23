**Security update recommended for everyone.** In 1.8.5 and earlier, the screen could show protection that wasn't active.

## Protection
- The kill-switch now really blocks traffic at the firewall.
- If Tor drops while protection is on, the internet **stays blocked** until Tor comes back or you click "Restore internet".
- The screen shows only what the system confirms and warns you if something changes.
- Invalid bridges or proxies stop the connection instead of connecting directly.
- Avoiding the "Eyes" countries (5/9/14) works again.

## Accounts
- Changing the password no longer locks you out of the profile. If yours got locked, sign in with the **new** password.
- The duress password can be configured, and deleting a profile erases its vault.

## Tor
- Windows: Tor 0.4.9.12 → **0.4.9.18**, with the official signature verified. On Linux, the app uses the system's Tor.

## Interface
- New side menu, with its own icons, aligned items and clearer reordering.

## Known limitations
- Windows: programs that already have their own outbound permission in the firewall can still escape the block.
- snowflake and webtunnel bridges don't work with the firewall on.
- Discord, Telegram and other apps may ignore Tor; the app asks for confirmation before opening them without the firewall.
- For anonymous browsing, prefer [Tor Browser](https://www.torproject.org/download/).

## Files
- Windows: `AnonymousShield-Setup-1.9.0.exe` (installer) or `AnonymousShield.exe` (portable).
- Linux (Debian/Ubuntu): `anonymous-shield_1.9.0_amd64.deb`.
- `SHA256SUMS.txt` verifies the downloads.

Full list in the [changelog](https://github.com/Abaddon2010/anonymous-shield/blob/master/anonymous-shield/CHANGELOG.md). Dual-licensed under Apache-2.0 / GPL-3.0.
