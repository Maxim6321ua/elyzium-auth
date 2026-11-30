# Auth — Elyzium

Password registration and login, like on Java servers.

> 🇺🇦 Реєстрація та вхід за паролем, як на Java-серверах

Part of the **Elyzium Network** plugin set by Timoxa Craft Studio (Minecraft Bedrock, [Endstone](https://github.com/EndstoneMC/endstone)).

## Features
- /register, /login, /changepassword
- Forms or commands
- Attempt limits

## Install
1. Download `endstone_auth-1.0.0-py3-none-any.whl` from the latest **Release** of this repo.
2. Put the `.whl` file into the `plugins/` folder of your Endstone server.
3. Restart the server. The config appears in `plugins/auth/config.toml` (the plugin data folder) on first start.

Requirements: Endstone 0.11+, Bedrock Dedicated Server 1.26.60+, Python 3.10+.

### Works with
- none

## Commands
- `/login`
- `/login <password: str>`
- `/register`
- `/register <password: str> <confirm: str>`
- `/changepassword <old: str> <new: str>`
- `/auth reset <player: str>`

## Permissions
| Permission | Description | Default |
|---|---|---|
| `auth.login` | Реєстрація і вхід | True |
| `auth.admin` | Скидання пароля гравця | False |

## Languages
Ukrainian/English texts are built in.
## Notes
Disabled on Elyzium (Xbox login is enough), kept for other setups.

## Build from source
```bash
pip install build
python -m build --wheel
```
The wheel is written to `dist/`.

---
Private repository of Timoxa Craft Studio. Version 1.0.0.
