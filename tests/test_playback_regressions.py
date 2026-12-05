"""Run from the repository root with `python -m unittest discover -s tests`.

On a Windows desktop, set SUITE_WINDOW_TEST=1 to include the real-window check.
It uses a temporary test window and records intended clicks in memory.
"""
import json
import os
import queue
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import growtopia_music_suite as suite


class Window:
    left, top, width, height = 100, 200, 1024, 768
    isMinimized, visible, _hWnd = False, True, 17

    @property
    def box(self):
        return (self.left, self.top, self.width, self.height)


def wait_for(predicate):
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.005)
    return False


class Playback(unittest.TestCase):
    def setUp(self):
        self.window = Window()
        self.engine = suite.Engine()
        self.track = suite.Track(0)
        self.track.notemap = suite.NoteMap({"c": (8, 12)}, relative=True)
        self.engine.tracks = [self.track]
        self.click = self.enterContext(patch.object(suite, "do_click"))
        self.enterContext(patch.object(suite, "list_game_windows", return_value=[self.window]))
        self.enterContext(patch.object(suite, "focus_window"))
        self.addCleanup(self.engine.stop)

    def start_song(self, times):
        self.track.song = suite.parse_song([{"time": t, "note": "c"} for t in times])
        self.assertTrue(self.engine.start())

    def test_move_pauses_before_next_note_and_resume_rebases(self):
        self.click.side_effect = lambda x, y: setattr(self.window, "left", 300)
        self.start_song([0, 0, 0.02])
        self.assertTrue(wait_for(lambda: self.engine.state == self.engine.PAUSED))
        self.click.assert_called_once_with(108, 212)
        self.engine.toggle_pause()
        self.assertTrue(wait_for(lambda: self.engine.state == self.engine.IDLE))
        self.assertEqual(self.click.call_args_list[-1].args, (308, 212))
        self.assertEqual(self.click.call_count, 3)

    def test_one_note_emits_one_completion_without_a_ui_tick(self):
        self.start_song([0])
        self.assertTrue(wait_for(lambda: self.engine.state == self.engine.IDLE))
        self.assertEqual(self.engine.completions.get(timeout=1), (self.engine.generation, "finished"))
        with self.assertRaises(queue.Empty):
            self.engine.completions.get_nowait()

    def test_missing_window_pauses_during_rest_and_blocks_resume(self):
        self.start_song([0, 10])
        self.assertTrue(wait_for(lambda: self.click.called))
        self.window.visible = False
        self.assertTrue(wait_for(lambda: self.engine.state == self.engine.PAUSED))
        self.assertFalse(self.engine.start())
        self.assertIn("unavailable", self.engine.pause_reason)
        self.assertEqual(self.click.call_count, 1)

    def test_quiet_second_player_moving_pauses_both_players(self):
        second = Window()
        second._hWnd, second.left = 18, 1300
        track = suite.Track(1)
        track.song = suite.parse_song([{"time": 8, "note": "c"}])
        track.notemap = suite.NoteMap({"c": (8, 12)}, relative=True)
        self.engine.tracks.append(track)
        with patch.object(suite, "list_game_windows", return_value=[self.window, second]):
            self.start_song([0, 5])
            self.assertTrue(wait_for(lambda: self.click.called))
            second.left += 100
            self.assertTrue(wait_for(lambda: self.engine.state == self.engine.PAUSED))
            self.assertIn("Player 2", self.engine.pause_reason)
            self.engine.stop()
            self.click.assert_called_once()

    def test_minimized_window_then_wrong_size_blocks_resume(self):
        self.start_song([0, 10])
        self.assertTrue(wait_for(lambda: self.click.called))
        self.window.isMinimized = True
        self.assertTrue(wait_for(lambda: self.engine.state == self.engine.PAUSED))
        self.window.isMinimized = False
        self.window.width += 20
        self.assertFalse(self.engine.start())
        self.window.width -= 20
        self.assertTrue(self.engine.start())

    def test_absolute_recording_requires_original_position(self):
        self.track.song = suite.parse_song([{"time": t, "position": [108, 212]} for t in (0, 0)])
        self.click.side_effect = lambda x, y: setattr(self.window, "top", 400)
        self.engine.start()
        self.assertTrue(wait_for(lambda: self.engine.state == self.engine.PAUSED))
        self.assertFalse(self.engine.start())
        self.click.assert_called_once()
        self.window.top = 200
        self.assertTrue(self.engine.start())
        self.assertTrue(wait_for(lambda: self.engine.state == self.engine.IDLE))
        self.assertEqual(self.click.call_count, 2)

    def queue_app(self):
        app = suite.App.__new__(suite.App)
        app.engine = self.engine
        app.root, app.status, app.progress_var, app.lbl_time = Mock(), Mock(), Mock(), Mock()
        app.song_queue = ["another song"]
        app._last_state = suite.Engine.IDLE
        app._queue_after = None
        app._update_controls = Mock()
        app.play_next_queued = Mock()
        return app

    def test_ui_advances_short_run_only_once(self):
        app = self.queue_app()
        self.start_song([0])
        self.assertTrue(wait_for(lambda: self.engine.state == self.engine.IDLE))
        app._drain_completions()
        app._drain_completions()
        app.root.after.assert_called_once()
        app.root.after.call_args.args[1]()
        app.play_next_queued.assert_called_once()

    def test_stop_after_completion_cancels_pending_advance(self):
        app = self.queue_app()
        self.start_song([0])
        self.assertTrue(wait_for(lambda: self.engine.state == self.engine.IDLE))
        app._drain_completions()
        scheduled = app._queue_after
        app.cmd_stop()
        app.root.after_cancel.assert_called_once_with(scheduled)
        app.root.after.call_args.args[1]()
        app.play_next_queued.assert_not_called()

    def test_stale_and_failsafe_events_do_not_advance(self):
        app = self.queue_app()
        self.engine.completions.put((self.engine.generation, "finished"))
        self.engine.stop()
        self.engine.completions.put((self.engine.generation, "failsafe"))
        app._drain_completions()
        app.root.after.assert_not_called()
        self.assertIn("Emergency", app.status.call_args.args[0])


    def test_two_consecutive_one_note_queue_entries_play_in_order(self):
        app = self.queue_app()
        del app.play_next_queued
        app.loop_var, app._refresh_queue_button = Mock(), Mock()
        app.loop_var.get.return_value = False
        app.song_queue = ["first", "second"]
        played = []

        def open_entry(name):
            app.engine.stop()
            self.track.song = suite.parse_song([{"time": 0, "note": "c"}])
            played.append(name)
            return True

        app.open_entry = open_entry
        app.play_next_queued()
        self.assertTrue(wait_for(lambda: not self.engine.completions.empty()))
        app._drain_completions()
        app.root.after.call_args.args[1]()
        self.assertTrue(wait_for(lambda: not self.engine.completions.empty()))
        app._drain_completions()
        self.assertEqual((played, app.song_queue, self.click.call_count), (["first", "second"], [], 2))
        app.root.after.assert_called_once()


class Library(unittest.TestCase):
    def test_file_picker_opens_sparse_arrangement_with_all_requested_slots(self):
        app = suite.App.__new__(suite.App)
        app._load_parts = Mock()
        with tempfile.TemporaryDirectory() as folder:
            parts = [[], ["c"], [], []]
            paths = suite.variant_paths(folder, "Short [4P] - balanced", parts)
            for path, notes in zip(paths, parts):
                path.write_text(json.dumps(notes), encoding="utf-8")
            for selection in (paths, [paths[1]]):
                app.smart_load(selection)
                count, playable = app._load_parts.call_args.args
                self.assertEqual((count, list(playable), playable[1][0]), (4, [1], paths[1]))

    def test_sparse_import_keeps_four_player_slots(self):
        with tempfile.TemporaryDirectory() as folder:
            parts = [[{"time": 0, "note": "c"}], [], [], []]
            paths = suite.variant_paths(folder, "Solo [4P] - balanced", parts)
            for path, part in zip(paths, parts):
                path.write_text(json.dumps(part), encoding="utf-8")
            songs, _ = suite.scan_library([Path(folder)])
            entry, = suite.group_songs(songs)
            self.assertEqual(entry.count, 4)
            self.assertEqual(entry.files(), {1: paths[0]})
            self.assertEqual(list(entry.files(include_silent=True).values()), paths)
            renamed = suite.retag_song(entry, "stacked")
            self.assertEqual(len(renamed), 4)
            self.assertTrue(all(path.exists() for path in renamed))
            self.assertFalse(any(path.exists() for path in paths))

    @unittest.skipIf(suite.mido is None, "Install mido to exercise MIDI import")
    def test_one_note_midi_round_trip_for_every_count_and_style(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "short.mid"
            midi = suite.mido.MidiFile()
            midi.add_track().append(suite.mido.Message("note_on", note=60, velocity=100))
            midi.save(path)
            for style in suite.MIDI_STYLES:
                for count in range(1, 5):
                    result = suite.convert_midi(path, players=count, style=style)
                    files = suite.variant_paths(folder, f"short [{count}P] - {suite.STYLE_LABELS[style]}", result.parts)
                    for target, part in zip(files, result.parts):
                        target.write_text(json.dumps(part), encoding="utf-8")
            entries = suite.group_songs(suite.scan_library([folder])[0])
            self.assertEqual(len(entries), 12)
            panel = Mock(_placeholder=True, songs=entries, items={})
            panel.tree.selection.return_value = panel.tree.get_children.return_value = ()
            panel.style_var.get.return_value = ""
            panel.sort_var.get.return_value = "name"
            panel.favorites_only.get.return_value = False
            panel.filter_var.get.return_value = 4
            suite.LibraryPanel._fill(panel, force=True)
            self.assertEqual(len(panel.items), 3)
            for entry in panel.items.values():
                self.assertEqual((entry.count, entry.notes), (4, 1))
                app = suite.App.__new__(suite.App)
                app.engine = suite.Engine()
                app.tracks = [suite.Track(i) for i in range(4)]
                for track in app.tracks:
                    track.song = suite.parse_song(["old"])
                app.n_tracks = lambda: 4
                app.settings = suite.Settings(path=Path(folder) / "session.json")
                app.after_tracks_changed, app.fit_height, app.status = Mock(), Mock(), Mock()
                self.assertTrue(app.open_entry(entry))
                self.assertEqual(sum(bool(t.song) for t in app.tracks), 1)
                self.assertEqual(app.settings["players"], 4)
                self.assertEqual(sum(bool(p) for p in app.settings["last_song"]), 1)
                app.after_tracks_changed.assert_called_once()

    def test_old_untagged_song_and_tagged_song_without_empty_files(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("Old_player2", "Sparse [4P]_player2", "Solo", "Empty [4P]_player3", "Empty"):
                notes = [] if name.startswith("Empty") else ["c"]
                (Path(folder) / f"{name}.json").write_text(json.dumps(notes), encoding="utf-8")
            entries = suite.group_songs(suite.scan_library([folder])[0])
            self.assertEqual({e.name: e.count for e in entries}, {"Old": 2, "Sparse": 4, "Solo": 1})


class Controls(unittest.TestCase):
    def test_narrow_window_restores_on_a_second_monitor(self):
        app = suite.App.__new__(suite.App)
        app.root = Mock()
        app.root.winfo_screenwidth.return_value = 1920
        app.root.winfo_screenheight.return_value = 1080
        app.root.winfo_reqwidth.return_value = 1080
        app.root.winfo_reqheight.return_value = 450
        for position in ("+-850+24", "-25+24", "+130+45"):
            with self.subTest(position=position):
                app.settings = {"geometry": "560x720" + position}
                app._apply_geometry()
                app.fit_height(initial=True)
                app.root.geometry.assert_called_with("560x720" + position)

    def test_custom_red_and_white_keep_neutral_text(self):
        with patch.dict(suite.THEME):
            for name in ("Red", "White", "Classic Purple"):
                suite.apply_theme_preset(name)
                self.assertEqual(suite.THEME["TEXT"], suite.DARK_BASE_THEME["TEXT"])
            suite.apply_custom_palette({"TEXT": "#ff0000", "MUTED": "#ff3333"})
            suite.apply_accent("#ff0000")
            self.assertEqual(suite.THEME["TEXT"], suite.DARK_BASE_THEME["TEXT"])
            self.assertEqual(suite.THEME["MUTED"], suite.DARK_BASE_THEME["MUTED"])

    def test_settings_menu_commands_are_bound_to_their_own_theme(self):
        app = Mock()
        app.midi_generate_vars = {count: Mock() for count in range(1, 5)}
        created = []

        def menu(*args, **kwargs):
            instance = Mock()
            instance.index.return_value = None
            created.append(instance)
            return instance

        with patch.object(suite.tk, "Menu", side_effect=menu):
            suite.App._build_menu(app, Mock())
        commands = {call.kwargs["label"]: call.kwargs.get("command") for m in created
                    for call in m.add_command.call_args_list}
        commands["●   Classic Purple"]()
        commands["●   White"]()
        self.assertEqual([call.kwargs["preset"] for call in app.apply_theme.call_args_list],
                         ["Classic Purple", "White"])
        commands["Open playlist queue"]()
        app.show_queue.assert_called_once()

    def test_tooltip_stays_inside_its_window_on_the_left_monitor(self):
        owner, host, tip = Mock(), Mock(), Mock()
        owner.winfo_toplevel.return_value = host
        host.winfo_rootx.return_value, host.winfo_rooty.return_value = -1200, 100
        host.winfo_width.return_value, host.winfo_height.return_value = 800, 600
        tip.winfo_reqwidth.return_value, tip.winfo_reqheight.return_value = 180, 60
        with patch.object(suite.tk, "Frame", return_value=tip), patch.object(suite.tk, "Label"):
            result = suite._tip_window(owner, "Test", -420, 685)
        self.assertIs(result, tip)
        tip.place.assert_called_once_with(x=616, y=515)

    def test_queue_buttons_follow_selection_and_player_state(self):
        app = suite.App.__new__(suite.App)
        app._queue_listbox = Mock()
        app._queue_buttons = {label: Mock() for label in ("Play selected", "↑", "↓", "Remove", "Clear")}
        app.engine = suite.Engine()
        for size, index, state, expected in (
                (0, None, "idle", (False, False, False, False, False)),
                (2, 0, "playing", (False, False, True, True, True)),
                (2, 1, "idle", (True, True, False, True, True))):
            app.song_queue = ["song"] * size
            app._queue_listbox.curselection.return_value = () if index is None else (index,)
            app.engine.state = state
            app._update_queue_controls()
            self.assertEqual(tuple(b.set_enabled.call_args.args[0] for b in app._queue_buttons.values()), expected)

    def test_closed_calibrator_releases_playback_shortcuts(self):
        app = suite.App.__new__(suite.App)
        app.engine, app.cmd_q, app.hotkeys_on = suite.Engine(), queue.Queue(), True
        dialog = Mock(page="review", app=app, overlay=None, _listener=None)
        app.calibrator = dialog
        app.cmd_start, app.cmd_stop = Mock(), Mock()
        keys = {}
        with patch.object(suite, "keyboard") as keyboard:
            keyboard.add_hotkey.side_effect = lambda key, fn, **kw: keys.update({key: fn})
            app.setup_hotkeys()
            generation = app.engine.generation
            keys["0"]()
            app._drain_commands()
            self.assertEqual(app.engine.generation, generation)
            dialog._stop_test.assert_called()
            app.cmd_stop.assert_not_called()
            keys["9"]()
            suite.Calibrator.close(dialog)
            app._drain_commands()
            dialog._test_play.assert_not_called()
            keys["9"]()
            keys["0"]()
            app._drain_commands()
            app.cmd_start.assert_called_once()
            app.cmd_stop.assert_called_once()
            app.hotkeys_on = False
            keys["f10"]()
            app._drain_commands()
            self.assertEqual(app.cmd_stop.call_count, 2)

    def test_ui_keeps_ticking_after_a_widget_is_destroyed(self):
        app = suite.App.__new__(suite.App)
        app.root, app._closing, app._rebuilding = Mock(), False, False
        app._drain_commands = Mock(side_effect=suite.tk.TclError("widget destroyed"))
        app._tick()
        app.root.after.assert_called_once_with(33, app._tick)

    def test_idle_frames_do_not_repaint_the_transport(self):
        app = suite.App.__new__(suite.App)
        app.root, app.progress_var, app.lbl_time, app.piano = Mock(), Mock(), Mock(), Mock()
        app.n_tracks = Mock(return_value=1)
        app.engine, app.boxes = suite.Engine(), []
        app._drain_commands, app._drain_completions = Mock(), Mock()
        app._rebuilding = app._closing = app._seeking = False
        app._last_piano, app._last_state = None, suite.Engine.IDLE
        app._next_layout_check = app._last_window_check = float("inf")
        app.settings = {"theme_preset": "Classic Purple"}
        app._tick()
        app._tick()
        app.progress_var.set.assert_called_once_with(0.0)
        app.piano.render.assert_called_once_with(0.0)
        app.lbl_time.config.assert_called_once_with(text="00:00")


@unittest.skipUnless(suite.IS_WINDOWS and os.environ.get("SUITE_WINDOW_TEST") == "1",
                     "Opt in to the Windows fixture with SUITE_WINDOW_TEST=1")
class WindowsIntegration(unittest.TestCase):
    def test_real_window_move_resume_close_and_queue(self):
        # All windows and files belong to this fixture. Never hook keys, focus the game or send clicks.
        with tempfile.TemporaryDirectory() as folder:
            root = suite.tk.Tk()
            self.addCleanup(root.destroy)
            root.withdraw()
            game = suite.tk.Toplevel(root)
            game.overrideredirect(True)
            game.attributes("-alpha", 0.0)
            game.geometry("240x180+50+60")
            root.update()
            handle = int(game.wm_frame(), 0)
            window = suite.gw.Win32Window(handle)
            self.assertTrue(window.visible)
            settings = suite.Settings(path=Path(folder) / "settings.json")
            settings["library_dir"] = folder
            self.enterContext(patch.object(suite.App, "setup_hotkeys"))
            self.enterContext(patch.object(suite, "focus_window"))
            self.enterContext(patch.object(suite, "list_game_windows", return_value=[window]))
            click = self.enterContext(patch.object(suite, "do_click"))
            app = suite.App(root, settings)
            self.addCleanup(app.engine.stop)
            def pump(predicate):
                def step():
                    root.update()
                    return predicate()
                return wait_for(step)

            paths = [Path(folder) / name for name in ("Two notes.json", "One note.json")]
            for path, times in zip(paths, ([0, 0.45], [0])):
                path.write_text(json.dumps([{"time": t, "note": "c"} for t in times]), encoding="utf-8")
            app.refresh_library()
            entries = {entry.name: entry for entry in app.library.songs}
            app.tracks[0].notemap = suite.NoteMap({"c": (8, 12)}, relative=True)
            app.open_entry(entries["Two notes"])
            app.queue_song(entries["One note"])
            app.queue_song(entries["One note"])
            app.show_queue()
            self.assertEqual(app._queue_listbox.curselection(), (0,))
            app.btn_start.invoke()
            self.assertTrue(pump(lambda: click.call_count == 1))
            game.geometry("240x180+250+70")
            self.assertTrue(pump(lambda: app._last_state == suite.Engine.PAUSED))
            self.assertEqual(app.btn_pause.cget("text"), "Resume")
            app.btn_pause.invoke()
            self.assertTrue(pump(lambda: not app.song_queue and click.call_count == 4))
            self.assertEqual(click.call_args.args, (258, 82))
            app.open_entry(entries["Two notes"])
            app.btn_start.invoke()
            self.assertTrue(pump(lambda: click.call_count == 5))
            game.destroy()
            self.assertTrue(pump(lambda: app._last_state == suite.Engine.PAUSED))
            app.btn_stop.invoke()
            self.assertEqual((app.engine.state, app.engine.pos), (suite.Engine.IDLE, 0))
            self.assertEqual(click.call_count, 5)


if __name__ == "__main__":
    unittest.main()
