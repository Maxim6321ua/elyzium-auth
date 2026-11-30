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

---
Приватний репозиторій Timoxa Craft Studio (TCS). Частина набору плагінів Elyzium Network.
