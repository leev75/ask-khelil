import zipfile

from ingestion.download_data import EXPECTED_FILES, count_rows, extract_zip, main, missing_files


def make_fake_csvs(folder, rows=3):
    folder.mkdir(parents=True, exist_ok=True)
    for name in EXPECTED_FILES:
        lines = ["id,value"] + [f"{i},x" for i in range(rows)]
        (folder / name).write_text("\n".join(lines) + "\n")


def test_missing_files_lists_everything_for_empty_folder(tmp_path):
    assert missing_files(tmp_path) == EXPECTED_FILES


def test_count_rows_skips_header(tmp_path):
    make_fake_csvs(tmp_path, rows=5)
    assert count_rows(tmp_path / EXPECTED_FILES[0]) == 5


def test_extract_zip_keeps_only_expected_files(tmp_path):
    src = tmp_path / "src"
    make_fake_csvs(src)
    (src / "unrelated.txt").write_text("ignore me")
    zip_path = tmp_path / "archive.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        for f in src.iterdir():
            zf.write(f, arcname=f"nested/{f.name}")

    target = tmp_path / "out"
    extract_zip(zip_path, target)
    assert missing_files(target) == []
    assert not (target / "unrelated.txt").exists()


def test_main_is_a_no_op_when_files_exist(tmp_path, capsys):
    make_fake_csvs(tmp_path)
    assert main(["--target", str(tmp_path)]) == 0
    assert "nothing to do" in capsys.readouterr().out


def test_main_from_zip(tmp_path):
    src = tmp_path / "src"
    make_fake_csvs(src)
    zip_path = tmp_path / "archive.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        for f in src.iterdir():
            zf.write(f, arcname=f.name)
    assert main(["--target", str(tmp_path / "out"), "--from-zip", str(zip_path)]) == 0
