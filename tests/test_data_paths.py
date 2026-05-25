from pathlib import Path

from prediction.data.paths import iter_date_dirs, iter_bar_files, ticker_from_file


def test_iter_date_dirs(tmp_path: Path):
    (tmp_path / "2025-01-02").mkdir()
    (tmp_path / "2025-01-03").mkdir()
    (tmp_path / "not-a-date").mkdir()
    (tmp_path / "2025-01-04.txt").write_text("x")
    found = [p.name for p in iter_date_dirs(tmp_path)]
    assert found == ["2025-01-02", "2025-01-03"]


def test_iter_bar_files(tmp_path: Path):
    d = tmp_path / "2025-01-02"
    d.mkdir()
    (d / "AAPL.parquet").write_text("")
    (d / "MSFT.csv").write_text("")
    (d / "notes.md").write_text("")
    files = iter_bar_files(d)
    assert [f.name for f in files] == ["AAPL.parquet", "MSFT.csv"]


def test_ticker_from_file():
    assert ticker_from_file(Path("/x/2025-01-02/AAPL.parquet")) == "AAPL"
    assert ticker_from_file(Path("/x/aapl.test.parquet")) == "AAPL"


def test_iter_date_dirs_missing_root(tmp_path: Path):
    missing = tmp_path / "nope"
    assert list(iter_date_dirs(missing)) == []
