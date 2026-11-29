"""The leaderboard over benchmark CSVs. Offline: rows are written by the same writer the benchmark uses."""

from frugalai_common.bench import write_csv
from frugalai_common.leaderboard import RESULTS, format_board, leaderboard, main, read_rows


def row(device, model, tps, total, ram="", backend="lmstudio", day="2026-10-19"):
    return {"date": day, "device": device, "backend": backend, "model": model, "quantisation": "Q4_K_M",
            "decode_tokens_per_s": tps, "total_s": total, "ttft_s": 1.0, "timing_source": "stream",
            "peak_runtime_ram_mb": ram}


def test_rows_are_summarised_per_device_and_model_fastest_first(tmp_path):
    write_csv([row("pc", "small", 20, 5, 900), row("pc", "small", 30, 4, 1000), row("pc", "small", 10, 9, 950)],
              tmp_path / "a.csv")
    write_csv([row("pc", "big", 8, 12), row("dell", "small", 4, 30, 800, day="2026-10-20")], tmp_path / "b.csv")
    board = leaderboard(read_rows(sorted(tmp_path.glob("*.csv"))))
    assert [(b["device"], b["model"]) for b in board] == [("pc", "small"), ("pc", "big"), ("dell", "small")]
    top = board[0]
    assert top["n"] == 3 and top["median_decode_tokens_per_s"] == 20 and top["median_total_s"] == 5
    assert top["peak_runtime_ram_mb"] == 1000
    assert board[1]["peak_runtime_ram_mb"] is None          # no RAM figure stays missing, never zero
    assert board[2]["dates"] == "2026-10-20"


def test_a_group_without_speed_goes_last_and_prints_as_a_dash():
    board = leaderboard([row("pc", "nospeed", "", 3), row("pc", "fast", 50, 1)])
    assert [b["model"] for b in board] == ["fast", "nospeed"]
    text = format_board(board)
    assert text.splitlines()[0].startswith("device") and " - " in text.splitlines()[2]
    text.encode("ascii")                                     # safe on any console


def test_command_line_reads_the_published_results(capsys):
    assert main(["--results-dir", str(RESULTS)]) == 0
    assert "tok/s" in capsys.readouterr().out


def test_command_line_with_an_empty_folder(tmp_path, capsys):
    assert main(["--results-dir", str(tmp_path)]) == 1
