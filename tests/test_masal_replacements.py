"""Faz 4: four Masallar pictures that looked like studio characters get new subjects.

The level IDs, tiers, grids and color counts stay, so players keep their place; the new
picture arrives as a revision and only these four entries of the shipped category change.
"""

import json
import sys
from pathlib import Path

from test_sualti import fake_root

ROOT = Path(__file__).parents[1]
SOURCE = ROOT / "packaging/sources/masallar-yenileme"
RES = ROOT / "src/pixel_coloring/resources"
sys.path.insert(0, str(ROOT / "tools/content"))

import content_meta  # noqa: E402
import content_prompts  # noqa: E402
import pipeline as cli  # noqa: E402
from test_content_pipeline import artwork  # noqa: E402

REPLACED = {"sample-masallar-020": "Cin", "sample-masallar-046": "Çizmeli Kedi",
            "sample-masallar-047": "Pamuk Prenses", "sample-masallar-049": "Lambadan Cin"}


def shipped():
    return {entry["id"]: entry for entry in json.loads((RES / "paintings/catalog.json").read_text("utf-8"))}


def test_replacements_keep_the_shipped_levels_shape():
    package = content_meta.load_package(SOURCE)
    assert package.category == "Masallar ve Efsaneler" and package.pack_id == "cat-masallar"
    catalog = shipped()
    assert {item.id for item in package.items} == set(REPLACED)
    for item in package.items:
        old = catalog[item.id]
        assert old["title"] == REPLACED[item.id]  # what is being replaced, until the new picture ships
        assert (item.tier, tuple(item.grid), item.colors) == (old["tier"], (old["width"], old["height"]),
                                                               old["colors"])
    errors, _ = content_meta.check_package(package, require_files=False)
    assert errors == []


def test_new_titles_are_new_and_prompts_are_safe():
    package = content_meta.load_package(SOURCE)
    others = {entry["title"].casefold() for entry in shipped().values() if entry["id"] not in REPLACED}
    for item in package.items:
        assert item.titles["tr"].casefold() not in others
        text = (SOURCE / "prompts" / f"{item.id}.txt").read_text(encoding="utf-8")
        assert text == content_prompts.render(package, item)
        assert content_prompts.subject_problems(item.subject) == []
        assert "not based on any film" in package.prompt_block


def test_partial_update_changes_only_the_four_levels(tmp_path):
    root = fake_root(tmp_path)
    res = root / "src/pixel_coloring/resources"
    category = [entry for entry in shipped().values() if entry["category"] == "Masallar ve Efsaneler"]
    (res / "paintings/catalog.json").write_text(json.dumps(category, ensure_ascii=False), encoding="utf-8")
    previews = res / "packs/previews/cat-masallar"
    previews.mkdir(parents=True)
    (previews / "1.webp").write_bytes(b"shipped preview")

    data = json.loads((SOURCE / "content.json").read_text("utf-8"))
    folder = tmp_path / "yenileme"
    folder.mkdir()
    for index, item in enumerate(data["items"]):
        artwork(index).save(folder / item["file"])
        item["note"]["tool"] = "test"
    (folder / "content.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    code = cli.main(["build", str(folder), "--out", str(tmp_path / "out"), "--root", str(root),
                     "--install", "--replace", "--allow-rejected"])
    assert code in (0, 2)

    after = {entry["id"]: entry for entry in json.loads((res / "paintings/catalog.json").read_text("utf-8"))}
    assert len(after) == 91
    report = json.loads((tmp_path / "out/report.json").read_text("utf-8"))
    passed = {entry["id"] for entry in report["items"] if entry["passed"]}
    before = {entry["id"]: entry for entry in category}
    for pid, entry in after.items():
        if pid in passed:
            assert entry["revision"] == before[pid].get("revision", 1) + 1
            assert entry["order"] == before[pid]["order"]
            assert entry["title"] != REPLACED[pid]
        else:
            assert entry == before[pid]
    assert passed, "at least one synthetic picture should pass the gate"
    assert (previews / "1.webp").read_bytes() == b"shipped preview"
