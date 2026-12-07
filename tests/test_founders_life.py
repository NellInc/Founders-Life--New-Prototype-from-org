import ast
import json
import re
import textwrap
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "game"


def extract_init_python_blocks(rpy_path: Path) -> list[tuple[int, str]]:
    """Extract indented Python blocks under `init ... python...:` headers in a .rpy file."""
    lines = rpy_path.read_text(encoding="utf-8").splitlines()
    blocks: list[tuple[int, str]] = []
    i = 0
    header_re = re.compile(r"^init(?:\s+[-+]?\d+)?(?:\s+python(?:\s+early)?(?:\s+in\s+\w+)?|\s+early\s+python)\s*:$")
    while i < len(lines):
        if header_re.match(lines[i].strip()):
            start_line = i + 2
            body_lines: list[str] = []
            i += 1
            while i < len(lines):
                raw = lines[i]
                if not raw.strip():
                    body_lines.append("")
                    i += 1
                    continue
                if raw.startswith(("    ", "\t")):
                    body_lines.append(raw)
                    i += 1
                else:
                    break
            code = textwrap.dedent("\n".join(body_lines))
            if code.strip():
                blocks.append((start_line, code))
        else:
            i += 1
    return blocks


def _srgb_channel(c: int) -> float:
    v = c / 255.0
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4


def contrast_ratio(fg: str, bg: str) -> float:
    def lum(h: str) -> float:
        s = h.lstrip("#")
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        return 0.2126 * _srgb_channel(r) + 0.7152 * _srgb_channel(g) + 0.0722 * _srgb_channel(b)

    l1, l2 = lum(fg), lum(bg)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


class FoundersLifeAuditTests(unittest.TestCase):
    def test_all_init_python_blocks_compile_on_python3_without_py2_relics(self):
        rpy_files = sorted(GAME.glob("*.rpy"))
        self.assertGreaterEqual(len(rpy_files), 15)
        for rpy in rpy_files:
            src = rpy.read_text(encoding="utf-8")
            self.assertNotIn(".has_key(", src, f"Python 2 has_key in {rpy.name}")
            self.assertNotIn(".iteritems(", src, f"Python 2 iteritems in {rpy.name}")
            self.assertIsNone(re.search(r"\bisinstance\([^)]*,\s*unicode\b", src), f"Python 2 unicode in {rpy.name}")
            for line_no, code in extract_init_python_blocks(rpy):
                try:
                    ast.parse(code, filename=f"{rpy.name}:{line_no}")
                except SyntaxError as exc:
                    self.fail(f"Python 3 syntax error in {rpy.name}:{line_no}: {exc}")

    def test_data_op_decode_converts_config_and_nested_containers(self):
        blocks = extract_init_python_blocks(GAME / "data_op.rpy")
        ns: dict = {}
        ns["renpy"] = types.SimpleNamespace(
            file=lambda rel: open(GAME / rel, "r", encoding="utf-8")
        )
        exec(blocks[0][1], ns)
        cfg = ns["load_config"]()
        self.assertIs(cfg["enable_hints"], True)
        self.assertIs(cfg["default_hints_show"], False)
        self.assertIs(cfg["enable_class_room"], True)
        self.assertEqual(cfg["daily_money_use"], 50)
        self.assertEqual(cfg["starting_money"], 5000)

        nested = ns["decode"]({"a": ["True", "False", "None", "42", "-7", "3.5", "hello"]})
        self.assertEqual(nested["a"], [True, False, None, 42, -7, 3.5, "hello"])

    def test_money_manager_tracks_multi_week_deltas_accurately(self):
        blocks = extract_init_python_blocks(GAME / "init.rpy")
        tree = ast.parse(blocks[0][1])
        mm_node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "MoneyManager")
        mod = ast.Module(body=[mm_node], type_ignores=[])
        ns = {"store": types.SimpleNamespace(month=0, money=5000)}
        exec(compile(mod, "init.rpy", "exec"), ns)
        mm = ns["MoneyManager"](5000)
        mm.add_weekly_earning(amount=5400, month=1)
        mm.add_weekly_earning(amount=5100, month=1)
        self.assertEqual(mm.get_monthly_earning(1), "100")

    def test_all_chapter_events_have_unique_ids_valid_refs_and_assets(self):
        valid_chars = {"none", "eileen", "skylar", "takashi", "roger", "dominique", "nell"}
        valid_bgs = {
            "bedroom", "cubicle", "desk", "meeting", "stickies",
            "upgrade office", "major office", "googleplex", "boardroom", "spaceship", "review",
        }
        valid_kpis = {"productivity", "energy", "morale", "mindfulness", "money"}
        chapters = ["chapter_01", "chapter_02", "chapter_03", "chapter_04", "chapter_05"]
        ch_map = {f"ch_0{i}": f"chapter_0{i}" for i in range(1, 6)}
        ids_by_chapter: dict[str, set[str]] = {}

        for ch in chapters:
            index_data = json.loads((GAME / "data" / ch / "index.json").read_text(encoding="utf-8"))
            seen_ids: set[str] = set()
            for filename, _ver in index_data:
                ev_path = GAME / "data" / ch / f"{filename}.json"
                self.assertTrue(ev_path.exists(), f"Missing indexed event file {ev_path}")
                ev = json.loads(ev_path.read_text(encoding="utf-8"))
                eid = ev["id"]
                self.assertNotIn(eid, seen_ids, f"Duplicate event ID {eid} in {ch}/{filename}.json")
                seen_ids.add(eid)
                self.assertIn(ev["character"].lower(), valid_chars, f"Invalid character in {ev_path}")
                if ev.get("bg"):
                    self.assertEqual(ev["bg"], ev["bg"].strip(), f"Untrimmed bg in {ev_path}")
                    self.assertIn(ev["bg"], valid_bgs, f"Unknown bg {ev['bg']} in {ev_path}")
                for action_key in ("yes_action", "no_action"):
                    for k in ev.get(action_key, {}):
                        if "affection" in k:
                            if ":" in k:
                                self.assertIn(k.split(":")[0].lower(), valid_chars)
                        else:
                            self.assertIn(k, valid_kpis, f"Unknown KPI {k} in {ev_path}")
            self.assertIn("chapter_default", seen_ids, f"Missing chapter_default in {ch}")
            ids_by_chapter[ch] = seen_ids

        for ch in chapters:
            index_data = json.loads((GAME / "data" / ch / "index.json").read_text(encoding="utf-8"))
            for filename, _ver in index_data:
                ev = json.loads((GAME / "data" / ch / f"{filename}.json").read_text(encoding="utf-8"))
                if ev.get("play_after"):
                    self.assertIn(ev["play_after"], ids_by_chapter[ch])
                for var, val, _op in ev.get("condition", []):
                    if ":chapter" in var:
                        target_ch = ch_map[var.split(":")[0]]
                        self.assertIn(val, ids_by_chapter[target_ch])

    def test_founder_levels_and_asset_references_exist(self):
        constants_src = (GAME / "0constants.rpy").read_text(encoding="utf-8")
        bg_match = re.search(r"define BACKGROUNDS\s*=\s*(\[[\s\S]*?\])", constants_src)
        self.assertIsNotNone(bg_match)
        bgs = ast.literal_eval(bg_match.group(1))
        self.assertEqual(len(bgs), 10, "BACKGROUNDS must cover all 10 FOUNDER_INDEX levels")

        images_src = (GAME / "0images.rpy").read_text(encoding="utf-8")
        for bg in bgs:
            self.assertIn(f"image bg {bg} =", images_src, f"Missing image bg {bg}")

        for rpy in sorted(GAME.glob("*.rpy")):
            lines = [
                ln for ln in rpy.read_text(encoding="utf-8").splitlines()
                if not ln.lstrip().startswith("#")
            ]
            active_src = "\n".join(lines)
            for asset in re.findall(r'"((?:gui|images|music|sfx|fonts)/[^"\[\]]+)"', active_src):
                if asset.endswith("/") or asset == "gui/confirm_frame.png":
                    continue
                self.assertTrue((GAME / asset).exists(), f"Missing asset {asset} referenced in {rpy.name}")

    def test_telemetry_thread_safety_no_spinlock_and_opt_in_gating(self):
        blocks = extract_init_python_blocks(GAME / "telemetry.rpy")
        self.assertEqual(len(blocks), 2)
        tel_src = (GAME / "telemetry.rpy").read_text(encoding="utf-8")
        self.assertNotIn("while status:", tel_src, "Main-thread spinlock must not exist in telemetry.rpy")

        store_stub = types.SimpleNamespace(
            is_telemetry_allowed=False,
            week=1,
            energy=70,
            productivity=80,
            morale=75,
            money=4800,
            founder_score=5000,
            total_founder_score=5000,
            total_days=7,
            feedback={"overall": 2},
            persistent=types.SimpleNamespace(multiple_id=False),
        )
        invoked: list[tuple] = []
        renpy_stub = types.SimpleNamespace(
            store=store_stub,
            invoke_in_thread=lambda fn, **kw: invoked.append((fn, kw)),
            get_game_runtime=lambda: 120.0,
        )
        ns = {"renpy": renpy_stub}
        exec(blocks[1][1], ns)

        # When is_telemetry_allowed is False, nothing collects or invokes network threads
        ns["init"]()
        ns["collect"]()
        ns["sync"]()
        ns["submit_form"]()
        self.assertEqual(invoked, [])
        self.assertEqual(ns["collected_data"], {})

        # When enabled and offline, _sync resets status in finally so subsequent collect/sync never hang
        store_stub.is_telemetry_allowed = True
        ns["init"]()
        ns["game_id"] = "test-game-123"
        ns["check_internet"] = lambda: False
        ns["collect"]()
        self.assertIn(1, ns["collected_data"])
        res = ns["_sync"](dict(ns["collected_data"]), "http://localhost:3000/v1/FoundersLifeAlpha/test-game-123/")
        self.assertEqual(res, "No Internet Connection")
        self.assertEqual(ns["status"], "", "status must be cleared in finally block after failed sync")

    def test_wcag_accessibility_contrasts_links_and_alt_labels(self):
        self.assertGreaterEqual(contrast_ratio("#1b5fa7", "#ffffff"), 4.5)
        self.assertGreaterEqual(contrast_ratio("#8c2d63", "#ffffff"), 4.5)

        screens_src = (GAME / "screens.rpy").read_text(encoding="utf-8")
        self.assertIn(
            "{a=https://www.patreon.com/Cheratomo}https://www.patreon.com/Cheratomo{/a}",
            screens_src,
        )
        for fname in ("screens.rpy", "startup.rpy"):
            src = (GAME / fname).read_text(encoding="utf-8")
            for match in re.finditer(r"(?m)^(\s*)imagebutton:\s*\n((?:\1\s+.*\n|\s*\n)+)", src):
                body = match.group(2)
                self.assertIn("alt ", body, f"Missing alt attribute on imagebutton in {fname}:\n{body}")


if __name__ == "__main__":
    unittest.main()
