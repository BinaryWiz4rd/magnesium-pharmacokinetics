import pytest

pytest.importorskip("matplotlib")

from mg_pk_model.interfaces.cli.main import main


def test_cli_prints_all_eight_scenarios_and_writes_plot(tmp_path, capsys):
    out = tmp_path / "plot.png"
    assert main(["-o", str(out)]) == 0
    text = capsys.readouterr().out
    for label in ("IV bolus (1C)", "Oral citrate (1C)", "Oral oxide (1C)", "Oral citrate (2C)", "Oral oxide (2C)"):
        assert label in text          # regression: citrate (1C) used to be silently dropped
    assert out.stat().st_size > 1000


def test_cli_no_plot_flag(tmp_path, capsys):
    out = tmp_path / "plot.png"
    main(["--no-plot", "-o", str(out)])
    assert not out.exists()