"""Open Slate apps updated in use are closed and opened again; apps where a
person writes are never touched."""
import os

import slate_update as ru


def fake_proc(tmp_path, procs):
    """procs: {pid: (uid, exe)}; a /proc with exe links and owners."""
    root = tmp_path / "proc"
    root.mkdir()
    for pid, (uid, exe) in procs.items():
        d = root / str(pid)
        d.mkdir()
        os.symlink(exe, d / "exe")
        os.chown(d, uid, -1) if os.geteuid() == 0 else None
    return str(root)


def test_updated_app_is_closed_and_opened_again(tmp_path):
    proc = fake_proc(tmp_path, {
        101: (1000, "/usr/bin/dolphin (deleted)"),
        102: (1000, "/usr/bin/kate"),
        103: (0, "/usr/bin/dolphin"),
    })
    if os.geteuid() != 0:
        return  # owners can only be set as root (the build runs as root)
    killed, ran = [], []
    done = ru.relaunch_updated_apps(
        {"slate-files", "slate-notepad"}, proc=proc,
        kill=lambda pid, sig: killed.append((pid, sig)),
        runner=lambda cmd, timeout=0: (ran.append(cmd), (0, "", ""))[1],
        alive=lambda pid: False, sleep=lambda s: None,
        user_of=lambda uid: "anna")
    assert killed == [(101, 15)]
    assert done == [("anna", "dolphin")]
    assert ran[0][:4] == ["systemd-run", "--machine=anna@.host", "--user", "--collect"]
    assert ran[0][-1] == "/usr/bin/dolphin"


def test_nothing_updated_from_the_list_touches_nothing(tmp_path):
    proc = fake_proc(tmp_path, {201: (1000, "/usr/bin/kate")})
    assert ru.running_apps({"slate-notepad", "linux-firmware"}, proc=proc) == {}


def test_a_missing_proc_does_not_fail(tmp_path):
    assert ru.running_apps({"slate-files"}, proc=str(tmp_path / "nothing")) == {}


def test_settings_reopens_on_the_update_page(tmp_path):
    # closed for its own update, Settings comes back where the person was
    # watching it: on Slate Update, not on the home page (looks like a bug)
    proc = fake_proc(tmp_path, {301: (1000, "/usr/bin/slate-settings")})
    if os.geteuid() != 0:
        return  # owners can only be set as root (the build runs as root)
    ran = []
    ru.relaunch_updated_apps(
        {"slate-settings"}, proc=proc, kill=lambda pid, sig: None,
        runner=lambda cmd, timeout=0: (ran.append(cmd), (0, "", ""))[1],
        alive=lambda pid: False, sleep=lambda s: None,
        user_of=lambda uid: "anna")
    assert ran[0][-3:] == ["/usr/bin/slate-settings", "--page", "update"]


def test_only_slate_settings_gets_a_page():
    assert ru.relaunch_command("slate-settings") == ["/usr/bin/slate-settings", "--page", "update"]
    assert ru.relaunch_command("dolphin") == ["/usr/bin/dolphin"]
    assert ru.relaunch_command("systemsettings") == ["/usr/bin/systemsettings"]
