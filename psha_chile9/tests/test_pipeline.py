"""The chain: no run id is written by two steps, every command finds its config keys, the tag enters run.yaml once."""
import psha9.pipeline as P


def test_no_run_id_is_written_twice_and_every_command_formats():
    ids = [P.get(P.config(c, a), k) for _, c, a, keys, _ in P.STEPS for k in keys]
    assert len(ids) == len(set(ids))
    for _, c, a, _, cmds in P.STEPS:
        assert all(x.format(**P.config(c, a)) for x in cmds)


def test_tag_goes_into_run_yaml_once_and_a_failed_command_stops(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "ROOT", tmp_path)
    monkeypatch.setattr(P, "LOG", tmp_path)
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "data.yaml").write_text("run: data-01\n")
    f = tmp_path / "runs" / "data" / "data-01" / "run.yaml"
    f.parent.mkdir(parents=True)
    f.write_text("date: '2026-12-11'\n")
    for _ in range(2):
        P.run(0, "data", "data", None, ["run"], ["!true"], "final-x")
    assert f.read_text().count("tag: final-x") == 1
    try:
        P.run(0, "data", "data", None, ["run"], ["!false", "!touch never"], "final-x")
    except SystemExit:
        pass
    assert not (tmp_path / "never").exists()
