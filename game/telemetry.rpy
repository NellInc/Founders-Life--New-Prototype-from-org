init python:

    import uuid
    import requests

    CLASSROOM_ENDPOINT = "https://script.google.com/macros/s/AKfycbzLqfoUlNvdOvw3nW-jOxY95a-76zexvTFXOYw_kq0FfCXSE3MV5ibOiNUcSObgymyETQ/exec"

    def _notify_screen(screen_name, message, show_button="Okay"):
        def _show():
            renpy.show_screen(screen_name, message, show_button=show_button)
        invoke_main = getattr(renpy, "invoke_in_main_thread", None)
        if callable(invoke_main):
            invoke_main(_show)
        else:
            _show()

    def set_game_id():
        store.gid = uuid.uuid4().hex

    def send_end_game_data():
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        persistent.game_data[store.gid] = [persistent.room_id, datetime.date.today(), store.founder_name, store.total_days, store.founder_score]
        renpy.invoke_in_thread(_send_data)

    def delete_data(room_id, game_id):
        if not getattr(renpy.store, "is_telemetry_allowed", False) or store.gid == "":
            return

        renpy.invoke_in_thread(_delete_data, room_id=room_id, game_id=game_id)

    def delete_room(room_id, password):
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return
        renpy.invoke_in_thread(_delete_room, room_id=room_id, password=password)

    def create_game_room_id(last_room_id):
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        try:
            r = requests.get(
                CLASSROOM_ENDPOINT,
                params={"sheet": persistent.room_id, "password": persistent.room_password},
                timeout=15,
            )
            body = r.text.strip()
            if body == "Sheet created.":
                _notify_screen("success_msg", "Room Created")
            elif body == "Sheet exists.":
                _notify_screen("success_msg", "Room Already Exists")
            else:
                persistent.room_id = last_room_id
        except Exception:
            persistent.room_id = last_room_id
            _notify_screen("err_msg", "No internet.")

    def set_room_id(last_room_id):
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        try:
            r = requests.get(
                CLASSROOM_ENDPOINT,
                params={"sheet": persistent.room_id},
                timeout=15,
            )
            body = r.text.strip()
            if body == "Sheet does not exist.":
                persistent.room_id = last_room_id
                _notify_screen("warn_msg", "Room does not exist.")
            elif body == "Sheet exists.":
                _notify_screen("success_msg", "Room Joined.")
        except Exception:
            persistent.room_id = last_room_id
            _notify_screen("err_msg", "No internet.")

    def _send_data():
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        params = {"sheet": persistent.room_id} if persistent.room_id else None
        try:
            requests.post(
                CLASSROOM_ENDPOINT,
                params=params,
                json={
                    "ID": store.gid,
                    "Days": store.total_days,
                    "Founder Name": store.founder_name,
                    "Startup Name": store.startup_name,
                    "Score": store.total_founder_score,
                },
                timeout=15,
            )
        except Exception:
            _notify_screen("err_msg", "No internet.")

    def _delete_data(room_id, game_id):
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        params = {"delete": ""}
        if persistent.room_id:
            params["sheet"] = persistent.room_id

        try:
            r = requests.post(
                CLASSROOM_ENDPOINT,
                params=params,
                json={"sheet": room_id, "ID": game_id},
                timeout=15,
            )
            body = r.text.strip()
            if body in ("Deleted Okay", "Not found."):
                persistent.game_data.pop(game_id, None)
                store.gid = ""
        except Exception:
            _notify_screen("err_msg", "No internet.")

    def _delete_room(room_id, password):
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        try:
            r = requests.get(
                CLASSROOM_ENDPOINT,
                params={"sheet": room_id, "password": password, "remove": ""},
                timeout=15,
            )
            body = r.text.strip()
            if body == "Sheet deleted.":
                _notify_screen("success_msg", "Room Deleted.")
            elif body == "Sheet does not exist.":
                _notify_screen("warn_msg", "Room does not exist.")
            elif body == "Wrong password.":
                _notify_screen("err_msg", "Wrong password.")
        except Exception:
            _notify_screen("err_msg", "No internet.")

init python in telemetry:

    import json
    import threading
    import urllib.error
    import urllib.parse
    import urllib.request as urllib2

    host = "http://localhost:3000/v1/"
    project_id = "FoundersLifeAlpha"
    game_id = ""
    collected_data = {}
    sessions = 1
    last_session_length = 0
    session_blocks = []
    status = ""
    _lock = threading.Lock()

    def _post_json(url, payload, timeout=10):
        raw = json.dumps(payload).encode("utf-8")
        req = urllib2.Request(url, data=raw, headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib2.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", "replace")

    def init():
        global host, project_id, game_id, collected_data, sessions, last_session_length, session_blocks, status

        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        with _lock:
            host = "http://localhost:3000/v1/"
            project_id = "FoundersLifeAlpha"
            game_id = ""
            collected_data = {}
            sessions = 1
            last_session_length = 0
            session_blocks = []
            status = ""

    def setup():
        """Start the syncing setup in a background thread without blocking the UI."""
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return
        renpy.invoke_in_thread(_setup)

    def _setup():
        global game_id, status

        with _lock:
            status = "setup"
        try:
            if not check_internet():
                with _lock:
                    game_id = "placeholder"
                return "No Internet connection."

            payload = {
                "project_id": project_id,
                "platform": "placeholder",
                "display_render": "placeholder",
                "display_size": "0, 0",
                "multiple_ids": "False",
            }
            body = _post_json(host + urllib.parse.quote(project_id, safe=""), payload)
            parsed_id = body.strip().strip('"')
            with _lock:
                game_id = parsed_id or "placeholder"
            renpy.store.persistent.multiple_id = True
        except Exception:
            with _lock:
                if not game_id:
                    game_id = "placeholder"
            return "No Internet connection."
        finally:
            with _lock:
                status = ""

    def collect():
        global collected_data, status

        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        week = renpy.store.week
        entry = {
            "week": week,
            "energy": renpy.store.energy,
            "productivity": renpy.store.productivity,
            "mindfulness": renpy.store.morale,
            "cashflow": renpy.store.money,
            "points_earned": renpy.store.founder_score,
        }
        need_setup = False
        with _lock:
            collected_data[week] = entry
            need_setup = (game_id == "placeholder" and not status)
        if need_setup:
            setup()

    def sync():
        """Dispatch buffered weekly telemetry in a background thread without spin-waiting."""
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        with _lock:
            if status:
                return
            if not game_id or game_id == "placeholder":
                need_setup = True
            else:
                need_setup = False
                snapshot = dict(collected_data)
                safe_gid = urllib.parse.quote(str(game_id), safe="")
                url = "{}{}/{}/".format(host, urllib.parse.quote(project_id, safe=""), safe_gid)

        if need_setup:
            setup()
            return
        if snapshot:
            renpy.invoke_in_thread(_sync, available_data=snapshot, url=url)

    def _sync(available_data, url):
        global status
        with _lock:
            status = "syncing"
        try:
            if not check_internet():
                return "No Internet Connection"

            for entry_key, data in list(available_data.items()):
                try:
                    _post_json(url, data)
                except Exception:
                    return "No Internet Connection"
                with _lock:
                    collected_data.pop(entry_key, None)
        finally:
            with _lock:
                status = ""

    def check_internet():
        try:
            with urllib2.urlopen(host, timeout=5):
                return True
        except Exception:
            return False

    def resume():
        global sessions, last_session_length, session_blocks

        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        with _lock:
            sessions += 1
            last_session_length = renpy.get_game_runtime() - last_session_length
            session_blocks.append(last_session_length)

    def end(name):
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        with _lock:
            current_gid = game_id
        if not current_gid or current_gid == "placeholder":
            setup()
            return

        safe_gid = urllib.parse.quote(str(current_gid), safe="")
        url = "{}{}/{}/end/".format(host, urllib.parse.quote(project_id, safe=""), safe_gid)
        play_time = renpy.get_game_runtime()
        with _lock:
            session = sessions
            session_blocks.append(play_time - last_session_length)
            blocks_copy = list(session_blocks)

        renpy.invoke_in_thread(_end, name=name, play_time=play_time, session=session, blocks=blocks_copy, url=url)

    def _end(name, play_time, session, blocks, url):
        global status
        data = {
            "ending": name,
            "total_points": renpy.store.total_founder_score,
            "play_time": play_time,
            "sessions": session,
            "sessions_length": blocks,
            "days": renpy.store.total_days,
        }
        try:
            _post_json(url, data)
        except Exception:
            return "No Internet Connection"
        finally:
            with _lock:
                status = ""

    def submit_form():
        """Submit optional feedback form in a background thread without spin-waiting."""
        if not getattr(renpy.store, "is_telemetry_allowed", False):
            return

        with _lock:
            if status:
                return
            current_gid = game_id
        if not current_gid or current_gid == "placeholder":
            setup()
            return

        safe_gid = urllib.parse.quote(str(current_gid), safe="")
        url = "{}{}/{}/form".format(host, urllib.parse.quote(project_id, safe=""), safe_gid)
        feedback_copy = dict(renpy.store.feedback)
        renpy.invoke_in_thread(_submit_form, available_data=feedback_copy, url=url)

    def _submit_form(available_data, url):
        global status
        with _lock:
            status = "syncing"
        try:
            if not check_internet():
                return "No Internet Connection"
            _post_json(url, available_data)
        except Exception:
            return "No Internet Connection"
        finally:
            with _lock:
                status = ""
