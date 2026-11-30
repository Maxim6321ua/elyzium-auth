import json
import time
from pathlib import Path

from endstone import Player
from endstone.command import Command, CommandSender
from endstone.event import (
    ActorDamageEvent,
    BlockBreakEvent,
    BlockPlaceEvent,
    EventPriority,
    PlayerChatEvent,
    PlayerCommandEvent,
    PlayerDropItemEvent,
    PlayerGameModeChangeEvent,
    PlayerInteractActorEvent,
    PlayerInteractEvent,
    PlayerItemConsumeEvent,
    PlayerJoinEvent,
    PlayerMoveEvent,
    PlayerPickupItemEvent,
    PlayerQuitEvent,
    PlayerTeleportEvent,
    event_handler,
)
from endstone.form import ModalForm, TextInput
from endstone.plugin import Plugin

from .db import Storage

__all__ = ["AuthPlugin"]

AUTH_COMMANDS = {"login", "l", "register", "reg"}


def pid(player: Player) -> str:
    return player.xuid or str(player.unique_id)


def client_ip(player: Player) -> str:
    try:
        return player.address.hostname or ""
    except Exception:
        return ""


class AuthPlugin(Plugin):
    prefix = "Auth"
    api_version = "0.11"

    commands = {
        "login": {
            "description": "Увійти на сервер",
            "usages": ["/login", "/login <password: str>"],
            "aliases": ["l"],
            "permissions": ["auth.login"],
        },
        "register": {
            "description": "Зареєструвати пароль",
            "usages": ["/register", "/register <password: str> <confirm: str>"],
            "aliases": ["reg"],
            "permissions": ["auth.login"],
        },
        "changepassword": {
            "description": "Змінити пароль",
            "usages": ["/changepassword <old: str> <new: str>"],
            "permissions": ["auth.login"],
        },
        "auth": {
            "description": "Скинути пароль гравця",
            "usages": ["/auth reset <player: str>"],
            "permissions": ["auth.admin"],
        },
    }

    permissions = {
        "auth.login": {
            "description": "Реєстрація і вхід",
            "default": True,
        },
        "auth.admin": {
            "description": "Скидання пароля гравця",
            "default": False,
        },
    }

    def on_enable(self) -> None:
        self.save_default_config()
        config = self.config
        self.timeout = max(15, int(config.get("timeout_seconds", 60)))
        self.min_password = max(4, int(config.get("min_password", 6)))
        self.max_password = max(self.min_password, int(config.get("max_password", 32)))
        self.max_attempts = max(1, int(config.get("max_attempts", 5)))
        self.session_seconds = max(0, int(config.get("session_minutes", 30))) * 60
        self.remind_seconds = max(3, int(config.get("remind_seconds", 8)))
        messages = dict(config.get("messages") or {})
        self.prefix_text = str(messages.get("prefix", "§e[Вхід] §f"))
        self.messages = messages
        self.storage = Storage(Path(self.data_folder) / "auth.db")
        self.authed: set[str] = set()
        self.joined_at: dict[str, float] = {}
        self.reminded_at: dict[str, float] = {}
        self.attempts: dict[str, int] = {}
        self.register_events(self)
        for name in ("login", "register", "changepassword", "auth"):
            self.get_command(name).executor = self
        self.server.scheduler.run_task(self, self._tick, delay=20, period=20)
        self.logger.info("Авторизація увімкнена.")

    def on_disable(self) -> None:
        self.server.scheduler.cancel_tasks(self)
        storage = getattr(self, "storage", None)
        if storage is not None:
            storage.close()

    def on_command(self, sender: CommandSender, command: Command, args: list[str]) -> bool:
        name = command.name.lower()
        if name == "auth":
            return self._cmd_reset(sender, args)
        if not isinstance(sender, Player):
            sender.send_message("Ця команда лише для гравців.")
            return True
        if name in ("login", "l"):
            if not args:
                self._open_auth(sender)
            else:
                self._login(sender, args[0])
            return True
        if name in ("register", "reg"):
            if len(args) < 2:
                self._open_auth(sender)
            else:
                self._register(sender, args[0], args[1])
            return True
        if name == "changepassword":
            if len(args) < 2:
                sender.send_message(self.prefix_text + "Використання: §e/changepassword старий_пароль новий_пароль")
            else:
                self._change_password(sender, args[0], args[1])
            return True
        return False

    # ---- session and prompts ----

    def _is_authed(self, player: Player) -> bool:
        return pid(player) in self.authed

    def _try_session(self, player: Player) -> bool:
        if self.session_seconds <= 0:
            return False
        account = self.storage.get(pid(player))
        if account is None or not account.last_login or not account.last_ip:
            return False
        if account.last_ip != client_ip(player):
            return False
        if int(time.time()) - account.last_login > self.session_seconds:
            return False
        self._mark_authed(player)
        player.send_message(self.prefix_text + str(self.messages.get("ok_session", "§aВхід відновлено.")))
        return True

    def _mark_authed(self, player: Player) -> None:
        xuid = pid(player)
        self.authed.add(xuid)
        self.attempts.pop(xuid, None)
        self.storage.touch(xuid, player.name, client_ip(player))
        player.reset_title()

    def _prompt(self, player: Player, title: bool) -> None:
        registered = self.storage.get(pid(player)) is not None
        key = "login" if registered else "registered"
        player.send_message(self.prefix_text + str(self.messages.get(key, "")))
        if not title:
            return
        if registered:
            player.send_title(
                str(self.messages.get("title_login", "§eВхід")),
                str(self.messages.get("subtitle_login", "§f/login пароль")),
                5,
                60,
                10,
            )
        else:
            player.send_title(
                str(self.messages.get("title_register", "§eРеєстрація")),
                str(self.messages.get("subtitle_register", "§f/register пароль пароль")),
                5,
                60,
                10,
            )

    def _closed_form(self, player: Player, hint: str) -> None:
        if pid(player) not in self.authed:
            player.send_message(self.prefix_text + hint)

    def _open_auth(self, player: Player) -> None:
        xuid = pid(player)
        if xuid in self.authed:
            return
        if not any(pid(item) == xuid for item in self.server.online_players):
            return
        if self.storage.get(xuid) is None:
            self._open_register_form(player)
        else:
            self._open_login_form(player)

    def _open_register_form(self, player: Player) -> None:
        def submit(target: Player, data: str) -> None:
            values = self._form_values(data)
            if values is None or len(values) < 2:
                return
            self._register(target, str(values[0]), str(values[1]))

        player.send_form(
            ModalForm(
                title="Реєстрація",
                controls=[
                    TextInput("Пароль", "Придумайте пароль"),
                    TextInput("Підтвердження", "Повторіть пароль"),
                ],
                submit_button="Зареєструватися",
                on_submit=submit,
                on_close=lambda target: self._closed_form(target, "Форму закрито. Команда: §e/register пароль пароль"),
            )
        )

    def _open_login_form(self, player: Player) -> None:
        def submit(target: Player, data: str) -> None:
            values = self._form_values(data)
            if values is None or not values:
                return
            self._login(target, str(values[0]))

        player.send_form(
            ModalForm(
                title="Вхід",
                controls=[TextInput("Пароль", "Ваш пароль")],
                submit_button="Увійти",
                on_submit=submit,
                on_close=lambda target: self._closed_form(target, "Форму закрито. Команда: §e/login пароль"),
            )
        )

    @staticmethod
    def _form_values(data: str) -> list | None:
        if not data:
            return None
        try:
            values = json.loads(data)
        except (TypeError, ValueError):
            return None
        if not isinstance(values, list):
            return None
        return values

    # ---- password checks ----

    def _password_problem(self, player: Player, password: str, confirm: str | None = None) -> str | None:
        if " " in password or not self.min_password <= len(password) <= self.max_password:
            return str(self.messages.get("password_short", "Пароль не підходить.")).format(
                min=self.min_password, max=self.max_password
            )
        if password.lower() == player.name.lower():
            return str(self.messages.get("password_nick", "Пароль не може збігатися з ніком."))
        if confirm is not None and password != confirm:
            return str(self.messages.get("password_mismatch", "Паролі не збігаються."))
        return None

    def _register(self, player: Player, password: str, confirm: str) -> None:
        if self._is_authed(player):
            player.send_message(self.prefix_text + str(self.messages.get("already", "Ви вже увійшли.")))
            return
        if self.storage.get(pid(player)) is not None:
            player.send_message(self.prefix_text + str(self.messages.get("already_registered", "")))
            return
        problem = self._password_problem(player, password, confirm)
        if problem:
            player.send_message(self.prefix_text + "§c" + problem)
            return
        self.storage.register(pid(player), player.name, password, client_ip(player))
        self._mark_authed(player)
        player.send_message(self.prefix_text + str(self.messages.get("ok_register", "§aРеєстрацію завершено.")))

    def _login(self, player: Player, password: str) -> None:
        if self._is_authed(player):
            player.send_message(self.prefix_text + str(self.messages.get("already", "Ви вже увійшли.")))
            return
        account = self.storage.get(pid(player))
        if account is None:
            player.send_message(self.prefix_text + str(self.messages.get("need_register", "")))
            return
        if not self.storage.check(account, password):
            self._fail(player)
            return
        self._mark_authed(player)
        player.send_message(self.prefix_text + str(self.messages.get("ok_login", "§aВи увійшли.")))

    def _change_password(self, player: Player, old: str, new: str) -> None:
        if not self._is_authed(player):
            player.send_message(self.prefix_text + str(self.messages.get("need_login", "")))
            return
        account = self.storage.get(pid(player))
        if account is None or not self.storage.check(account, old):
            player.send_message(self.prefix_text + "§cСтарий пароль неправильний.")
            return
        problem = self._password_problem(player, new)
        if problem:
            player.send_message(self.prefix_text + "§c" + problem)
            return
        self.storage.set_password(pid(player), new)
        player.send_message(self.prefix_text + str(self.messages.get("ok_password", "§aПароль змінено.")))

    def _fail(self, player: Player) -> None:
        xuid = pid(player)
        count = self.attempts.get(xuid, 0) + 1
        self.attempts[xuid] = count
        if count >= self.max_attempts:
            player.kick(str(self.messages.get("attempts", "§cЗабагато неправильних паролів.")))
            return
        text = str(self.messages.get("wrong_password", "Невірний пароль.")).format(attempt=count, max=self.max_attempts)
        player.send_message(self.prefix_text + "§c" + text)

    def _cmd_reset(self, sender: CommandSender, args: list[str]) -> bool:
        if isinstance(sender, Player) and not sender.has_permission("auth.admin"):
            sender.send_message("§cУ вас немає на це прав.")
            return True
        if len(args) < 2 or args[0].lower() != "reset":
            sender.send_message("§e/auth reset <нік>")
            return True
        if self.storage.delete_name(args[1]):
            sender.send_message(f"§aПароль гравця {args[1]} скинуто. Наступного разу він реєструється знову.")
        else:
            sender.send_message("§cТакого акаунта немає.")
        return True

    def _tick(self) -> None:
        now = time.time()
        for player in list(self.server.online_players):
            xuid = pid(player)
            if xuid in self.authed:
                continue
            started = self.joined_at.setdefault(xuid, now)
            if now - started >= self.timeout:
                player.kick(str(self.messages.get("timeout", "§cЧас на вхід вийшов.")))
                continue
            if now - self.reminded_at.get(xuid, 0) >= self.remind_seconds:
                self.reminded_at[xuid] = now
                self._prompt(player, title=True)

    def _deny(self, player: Player) -> bool:
        if self._is_authed(player):
            return False
        return True

    def _player_of(self, actor) -> Player | None:
        if isinstance(actor, Player):
            return actor
        xuid = getattr(actor, "xuid", None)
        if not xuid:
            return None
        for player in self.server.online_players:
            if player.xuid == xuid:
                return player
        return None

    # ---- events ----

    @event_handler
    def on_join(self, event: PlayerJoinEvent) -> None:
        player = event.player
        xuid = pid(player)
        self.joined_at[xuid] = time.time()
        self.reminded_at[xuid] = time.time()
        self.attempts.pop(xuid, None)
        if self._try_session(player):
            return
        self._prompt(player, title=True)
        self.server.scheduler.run_task(self, lambda target=player: self._open_auth(target), delay=60)

    @event_handler
    def on_quit(self, event: PlayerQuitEvent) -> None:
        xuid = pid(event.player)
        self.authed.discard(xuid)
        self.joined_at.pop(xuid, None)
        self.reminded_at.pop(xuid, None)
        self.attempts.pop(xuid, None)

    @event_handler(priority=EventPriority.LOWEST)
    def on_chat(self, event: PlayerChatEvent) -> None:
        if self._deny(event.player):
            event.cancel()
            event.player.send_message(self.prefix_text + "Чат доступний після входу.")

    @event_handler(priority=EventPriority.LOWEST)
    def on_player_command(self, event: PlayerCommandEvent) -> None:
        if self._is_authed(event.player):
            return
        raw = event.command.strip().lstrip("/")
        name = raw.split(" ", 1)[0].lower()
        if name in AUTH_COMMANDS:
            return
        event.cancel()
        event.player.send_message(self.prefix_text + "Спочатку увійдіть або зареєструйтесь.")

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_move(self, event: PlayerMoveEvent) -> None:
        if not self._deny(event.player):
            return
        start, end = event.from_location, event.to_location
        if abs(start.x - end.x) > 0.01 or abs(start.z - end.z) > 0.01 or abs(start.y - end.y) > 0.5:
            event.cancel()

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_teleport(self, event: PlayerTeleportEvent) -> None:
        if self._deny(event.player):
            event.cancel()

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_break(self, event: BlockBreakEvent) -> None:
        if self._deny(event.player):
            event.cancel()

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_place(self, event: BlockPlaceEvent) -> None:
        if self._deny(event.player):
            event.cancel()

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_interact(self, event: PlayerInteractEvent) -> None:
        if self._deny(event.player):
            event.cancel()
            self._open_auth(event.player)

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_interact_actor(self, event: PlayerInteractActorEvent) -> None:
        if self._deny(event.player):
            event.cancel()

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_drop(self, event: PlayerDropItemEvent) -> None:
        if self._deny(event.player):
            event.cancel()

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_pickup(self, event: PlayerPickupItemEvent) -> None:
        if self._deny(event.player):
            event.cancel()

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_consume(self, event: PlayerItemConsumeEvent) -> None:
        if self._deny(event.player):
            event.cancel()

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_gamemode(self, event: PlayerGameModeChangeEvent) -> None:
        if self._deny(event.player):
            event.cancel()

    @event_handler(priority=EventPriority.HIGH, ignore_cancelled=True)
    def on_damage(self, event: ActorDamageEvent) -> None:
        victim = self._player_of(event.actor)
        if victim is not None and self._deny(victim):
            event.cancel()
            return
        source = event.damage_source
        for attr in ("actor", "damaging_actor"):
            try:
                attacker = self._player_of(getattr(source, attr))
            except Exception:
                continue
            if attacker is not None and self._deny(attacker):
                event.cancel()
                return
