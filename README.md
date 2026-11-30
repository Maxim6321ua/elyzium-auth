# Auth — Elyzium

**English** · [Українська](README.uk.md)

Password registration and login, like on Java servers.

## Features
- /register, /login, /changepassword
- Forms or commands
- Attempt limits

## Installation
1. Open **Releases** on the right and download **`endstone_auth-1.0.0-py3-none-any.whl`** from the latest release.
2. Copy the `.whl` file into the `plugins/` folder of your [Endstone](https://github.com/EndstoneMC/endstone) server.
3. Restart the server. In the console you should see `Enabling auth`.

**Requirements:** Endstone 0.11 or newer, Bedrock Dedicated Server 1.26.60+, Python 3.10+.

### Other Elyzium plugins
- No other plugins needed.

## Commands
| Command | What it does | Usage |
|---|---|---|
| `/login` | Log in to the server (aliases: /l) | `/login`<br>`/login <password: str>` |
| `/register` | Register a password (aliases: /reg) | `/register`<br>`/register <password: str> <confirm: str>` |
| `/changepassword` | Change your password | `/changepassword <old: str> <new: str>` |
| `/auth` | Reset a player's password | `/auth reset <player: str>` |

## Permissions
| Permission | Gives | Default |
|---|---|---|
| `auth.login` | Register and log in | everyone |
| `auth.admin` | Reset a player's password | nobody (grant it) |

Grant permissions with any permission plugin (on Elyzium: [elyzium-ranks](https://github.com/Maxim6321ua/elyzium-ranks), `/rank`).

## Configuration
The default config is `src/endstone_auth/config.toml`; on first start it is copied to `plugins/auth/config.toml` in the server folder (edit it there, then restart). Comments in the file are in Ukrainian. Top-level sections/options: `timeout_seconds`, `min_password`, `max_password`, `max_attempts`, `session_minutes`, `remind_seconds`, `messages`.

## Languages
Texts are built into the plugin (Ukrainian / English).

## Notes
Disabled on Elyzium (Xbox login is enough), kept for other setups.

## Building from source
```bash
pip install build
python -m build --wheel   # the wheel appears in dist/
```

---
Private repository of Timoxa Craft Studio (TCS). Part of the Elyzium Network plugin set.
