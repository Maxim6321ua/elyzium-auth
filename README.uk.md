# Авторизація — Elyzium

[English](README.md) · **Українська**

Реєстрація і вхід за паролем, як на Java-серверах.

## Можливості
- /register, /login, /changepassword
- Форми або команди
- Ліміт спроб

## Встановлення
1. Відкрийте **Releases** праворуч і завантажте **`endstone_auth-1.0.0-py3-none-any.whl`** з останнього релізу.
2. Скопіюйте файл `.whl` у папку `plugins/` вашого сервера [Endstone](https://github.com/EndstoneMC/endstone).
3. Перезапустіть сервер. У консолі має з’явитися `Enabling auth`.

**Вимоги:** Endstone 0.11 або новіший, Bedrock Dedicated Server 1.26.60+, Python 3.10+.

### Інші плагіни Elyzium
- Інші плагіни не потрібні.

## Команди
| Команда | Що робить | Використання |
|---|---|---|
| `/login` | Увійти на сервер (скорочення: /l) | `/login`<br>`/login <password: str>` |
| `/register` | Зареєструвати пароль (скорочення: /reg) | `/register`<br>`/register <password: str> <confirm: str>` |
| `/changepassword` | Змінити пароль | `/changepassword <old: str> <new: str>` |
| `/auth` | Скинути пароль гравця | `/auth reset <player: str>` |

## Дозволи
| Дозвіл | Що дає | За замовчуванням |
|---|---|---|
| `auth.login` | Реєстрація і вхід | усі |
| `auth.admin` | Скидання пароля гравця | ніхто (видати окремо) |

Дозволи видаються будь-яким плагіном дозволів (на Elyzium — [elyzium-ranks](https://github.com/Maxim6321ua/elyzium-ranks), `/rank`).

## Налаштування
Стандартний конфіг — `src/endstone_auth/config.toml`; під час першого запуску він копіюється в `plugins/auth/config.toml` у папці сервера (правити там, потім перезапуск). Розділи/опції верхнього рівня: `timeout_seconds`, `min_password`, `max_password`, `max_attempts`, `session_minutes`, `remind_seconds`, `messages`.

## Мови
Тексти вбудовані в плагін (українська / англійська).

## Примітки
На Elyzium вимкнено (досить входу Xbox), лишено для інших серверів.

## Збірка з вихідників
```bash
pip install build
python -m build --wheel   # wheel з’явиться в dist/
```

## Автор і ліцензія
Автор — **[Maxim6321ua](https://github.com/Maxim6321ua)**, **[Timoxa Craft Studio (TCS)](https://timoxacraft.com)**.

Ліцензія [MIT](LICENSE): плагін можна використовувати, змінювати й поширювати, зокрема на серверах з донатом, якщо зберігати повідомлення про авторські права з іменем автора. Якщо робите форк чи свій плагін на основі цього — вкажіть Timoxa Craft Studio і дайте посилання на цей репозиторій.

---

## 💬 Спільнота

Бета-збірки, баг-репорти та голосування за нові функції:

[![Discord](https://discord.com/api/guilds/1461404933600444530/widget.png?style=banner2)](https://discord.gg/xTBa3JYG8n) [![Telegram](https://timoxacraft.com/live/telegram.png)](https://t.me/addonsmaxim)

[![YouTube](https://timoxacraft.com/live/youtube.png)](https://www.youtube.com/@TimoxaCraftStudio) [![TikTok](https://timoxacraft.com/live/tiktok.png)](https://www.tiktok.com/@timoxacraftstudio)

[![Website](https://timoxacraft.com/live/site.png)](https://timoxacraft.com)

Знайшли баг або маєте ідею? Напишіть нам — оновлення виходять завдяки вашим відгукам.

Створено **Timoxa Craft Studio (TCS)** · частина набору плагінів Elyzium Network.
