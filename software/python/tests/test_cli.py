import json

from hippogripper.cli import main


def run(tmp_path, *args):
    return main(["--config", str(tmp_path / "gripper.json"), "--sim", *args])


def test_commands(tmp_path, capsys):
    for args in (["scan"], ["status"], ["open"], ["move", "--width", "30"], ["grasp"], ["off"],
                 ["protect"], ["tool-length"]):
        assert run(tmp_path, *args) == 0, args
    assert "servos found: [1, 2]" in capsys.readouterr().out


def test_calibrate_saves_the_zero(tmp_path, monkeypatch):
    # The simulated arms start vertical, so tell calibrate the matching gap (50 mm).
    answers = iter(["", "", "y"])
    monkeypatch.setattr("builtins.input", lambda *_: next(answers))
    monkeypatch.setattr("time.sleep", lambda *_: None)
    assert run(tmp_path, "calibrate", "--gap", "50") == 0
    saved = json.loads((tmp_path / "gripper.json").read_text())
    assert abs(saved["zero_left"] - 2048) <= 1 and abs(saved["zero_right"] - 2048) <= 1
