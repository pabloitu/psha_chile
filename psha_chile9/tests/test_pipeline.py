"""The chain: no run id is written by two steps, every command finds its config keys, the tag enters run.yaml once."""
import os
import subprocess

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


def test_a_start_ends_after_the_25_sites():
    n = [s[0] for s in P.STEPS]
    stop = n.index(P.STOP)
    assert P.STOP == "haz_sites" and n[stop + 1:] == ["haz_grid_start", "haz_grid", "haz_disagg_start", "haz_grid_tables",
                                                      "haz_disagg", "haz_nofaults_start", "haz_nofaults"]
    assert P.span([]) == (0, stop, 0)
    assert P.span(["--no-tag", "--to", "haz_disagg"])[1] == stop
    assert P.span(["--from", "haz_sites:3"]) == (stop, stop, 2)
    assert P.span(["--to", "crustal"])[1] == n.index("crustal")
    assert P.span(["--from", "haz_grid_start"]) == (stop + 1, len(n) - 1, 0)
    assert P.span(["--dry"]) == (0, len(n) - 1, 0)


def test_the_grid_the_disaggregation_and_the_grid_without_faults_go_one_after_another():
    """Pablo, 16 Dec: no rs80 in step 4. The three runs share rs1 and rs28, so each is sent only when the jobs of the
    one before are in; the grid's tables are made after the disaggregation is sent."""
    n = [s[0] for s in P.STEPS]
    cmds = {s[0]: s[4] for s in P.STEPS}
    for a in ("nofaults", "grid", "disagg"):
        assert cmds[f"haz_{a}_start"][-1] == "hazard.remote start" and cmds[f"haz_{a}"][0] == "hazard.remote wait"
    order = ["haz_grid_start", "haz_grid", "haz_disagg_start", "haz_grid_tables", "haz_disagg", "haz_nofaults_start",
             "haz_nofaults"]
    assert [n.index(s) for s in order] == sorted(n.index(s) for s in order)
    hosts = {a: P.config("hazard", f"hazard_{a}")["hosts"] for a in ("grid", "disagg", "nofaults")}
    assert all(set(h) <= {"rs1", "rs28"} for h in hosts.values()) and set(hosts["grid"]) == set(hosts["disagg"]) == {"rs1", "rs28"}
    assert set(P.config("hazard")["hosts"]) == {"rs1", "rs28", "rs80"}
    assert cmds["haz_grid"] == ["hazard.remote wait"] and cmds["haz_grid_tables"] == ["hazard.grid table check maps"]
    t = P.config("hazard")["disagg"]["targets"]
    assert t["run"] == P.config("hazard")["run"] and t["grid"] == P.config("hazard", "hazard_grid")["run"]


def test_every_step_says_how_long_it_takes_before_it_starts(tmp_path, monkeypatch, capsys):
    assert set(P.CHAIN["minutes"]) == {s[0] for s in P.STEPS} and all(m > 0 for m in P.CHAIN["minutes"].values())
    monkeypatch.setattr(P, "ROOT", tmp_path)
    monkeypatch.setattr(P, "LOG", tmp_path)
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "data.yaml").write_text("run: data-01\n")
    f = tmp_path / "runs" / "data" / "data-01" / "run.yaml"
    f.parent.mkdir(parents=True)
    f.write_text("date: x\n")
    P.run(0, "data", "data", None, ["run"], ["!true"], "final-x")
    a, b = capsys.readouterr().out.splitlines()
    assert a.startswith(f" 1 data: starts, about {P.CHAIN['minutes']['data']:g} min") and b.startswith(" 1 data: done in")


def test_two_queues_on_a_machine_never_run_two_jobs_at_once(tmp_path):
    """Two queues started together in one repo (the grid and the disaggregation), with a stand-in for oq that takes
    0.3 s to show as executing: no job starts while another runs, and every job ends."""
    from psha9.hazard import remote as R
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "openquake_remote.cfg").write_text("")
    oq = tmp_path / "bin" / "oq"
    oq.parent.mkdir()
    oq.write_text(f"""#!/usr/bin/env bash
M={tmp_path}/running
if [ "$2" = --lhc ]; then [ -d $M ] && echo "1 | executing"; exit 0; fi
sleep 0.3
mkdir $M 2>/dev/null || echo overlap >> {tmp_path}/overlap
sleep 0.3
echo "#1 done"
rmdir $M 2>/dev/null
""")
    oq.chmod(0o755)
    env, ps = dict(os.environ, PATH=f"{oq.parent}:{os.environ['PATH']}"), []
    for r in ("haz-a", "haz-b"):
        d = tmp_path / "runs" / "hazard" / r
        for j in ("j1", "j2", "j3"):
            (d / "jobs" / j).mkdir(parents=True)
            (d / "jobs" / j / "gmm_lt.xml").write_text("")
        (d / "queue.sh").write_text(R.QUEUE)
        ps.append(subprocess.Popen(["bash", "queue.sh", "j1", "j2", "j3"], cwd=d, env=env, stdout=subprocess.DEVNULL))
    assert [p.wait(timeout=50) for p in ps] == [0, 0]
    assert not (tmp_path / "overlap").exists()
    assert len(list(tmp_path.glob("runs/hazard/*/jobs/*/calc.txt"))) == 6


def test_the_measurement_job_is_in_the_run_of_the_25_sites_only():
    for s, c, a, _, _ in P.STEPS:
        if c == "hazard":
            assert bool(P.config(c, a)["jobs"].get("mmax")) == (s == "haz_sites")
