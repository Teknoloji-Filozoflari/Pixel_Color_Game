# İstem Düzeltmesi Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Planlanan 18 kategorinin istemlerini oyundaki kategorilerin iki ucuna eşitlemek: 7. kademede 1920x1080'e varan duvar kâğıdı kalitesinde tek konulu sahneler, 1–2. kademede küçük ızgarada bile okunan büyük simgeler.

**Architecture:** Kural `tools/content/content_prompts.py` içinde yaşar: kademe başına zorluk metni (`COMPOSITION`), iki konu denetimi (`subject_scope_problems`, `subject_legibility_problems`) ve ızgaranın oranından türeyen görsel boyutu (`output_size`). `pipeline.py check` iki denetimi hata sayar. Veri `packaging/sources/<klasör>/content.json` içinde kalır; spec'teki JSON bir kez uygulanır (konu, başlık, 7. kademe `grid`/`colors`), istemler `pipeline.py prompts` ile yeniden yazılır, kullanıcıya giden md dosyaları bir dışa aktarma betiğiyle üretilir.

**Tech Stack:** Python 3.13, pytest, mevcut `tools/content` hattı.

**Spec:** `docs/superpowers/specs/2026-12-06-istem-sadelestirme.md` ve verisi `docs/superpowers/specs/2026-12-06-istem-sadelestirme.json`: `subjects` (175 kimlik → yeni konu), `titles` (6 kimlik → beş dilde başlık), `t7_ladder` (13 × `[genişlik, yükseklik, renk]`, 079…091 sırasıyla).

## Global Constraints

- Kimlikler, `file`, `tier`, `tags`, `note` değişmez. 1–6. kademenin `grid`/`colors` alanı yoktur ve eklenmez.
- `content.json` yazımı: `json.dumps(data, ensure_ascii=False, indent=2) + "\n"`, UTF-8.
- Başlıklar beş dilde zorunlu (`tr`, `en`, `az`, `es`, `ru`); yeni TR/EN başlık oyundaki ve planlanan başlıklarla çakışmaz.
- 1–6. kademe istemlerinin son satırı bugünküyle aynı kalır: `landscape 4:3, about 1448x1086 pixels`. Denenmiş Su Altı 001–013 istemlerinin metni değişirse yalnız `COMPOSITION[1]` yüzünden değişir; konuları değişmez.
- Görsel üretilmez. Windows CI: test yollarında `?` yok. CI tüm depoyu `ruff check` ile tarar.
- `/mnt/project-files/` ağ bağlamasıdır: yazdıktan ~10 sn sonra yeniden okuyarak doğrula.

## Review Focus

1. **Yanlış oran:** 7. kademe görseli 4:3 istenirse 16:9 ızgaraya kenar yansıtmayla sığdırılır ve resim bozulur → Görev 1'de `test_rich_tier_prompt_asks_for_the_grid_aspect`.
2. **Yanlış alarm:** "grandparents", "a mandala in four quarters", "a dense ball of thousands of stars", 3. kademedeki "tiny" gibi meşru konular denetime takılmamalı → Görev 1'de `test_scope_rules_allow_ordinary_subjects`, `test_legibility_applies_only_to_low_tiers`.
3. **Merdivenin yanlış öğeye gitmesi:** `t7_ladder` sırası kimlik sırasıyla (079→500x400 … 091→1920x1080) eşleşmeli → Görev 2'de `test_rich_tier_follows_the_shipped_ladder`.
4. **Eski istem dosyası kalması:** mevcut `test_prompts_are_committed_and_safe` ve `tests/test_sualti.py` Görev 2'de çalışır.
5. **md ile depo ayrışması:** kullanıcı `faz4/*.md`'den kopyalıyor → Görev 3'te `test_export_matches_committed_prompts`.

---

### Task 1: Zorluk metni, iki denetim ve orana göre görsel boyutu

**Files:**
- Modify: `tools/content/content_prompts.py`
- Modify: `tools/content/templates/base-prompt.txt` (son satır)
- Modify: `tools/content/pipeline.py:69-74` (`check`)
- Modify: `docs/STIL-REHBERI.md` §4 (spec'in "Kurallar" bölümünün 4–6 cümlelik özeti)
- Test: `tests/test_content_pipeline.py`

**Interfaces:**
- Produces: `subject_scope_problems(subject: str) -> list[str]`; `subject_legibility_problems(subject: str, tier: int) -> list[str]` (tier > 2 için her zaman `[]`); `output_size(width: int, height: int) -> tuple[str, int, int]` → `(oran_adı, piksel_genişlik, piksel_yükseklik)`.

- [ ] **Step 1: Failing tests yaz** (`tests/test_content_pipeline.py`; `item()` yardımcısı `subject`, `tier`, `grid`, `colors` alanlarını `overrides` ile zaten alır)

```python
@pytest.mark.parametrize("subject", [
    "grand underwater scene combining reef, kelp, wreck, whales and divers",
    "a grand finale scene with every friend character together",
    "a collage of world, island, city, star and sea maps, no text",
    "one garden in four panels from spring to winter",
    "musicians and instruments from everywhere",
    "dozens of instruments arranged by family on a big table",
])
def test_crowded_subjects_are_refused(subject):
    assert content_prompts.subject_scope_problems(subject)


@pytest.mark.parametrize("subject", [
    "grandparents, parents and children together around a festive table",
    "a mandala in four quarters: blossoms, sun, leaves and snow",
    "a dense ball of thousands of stars",
    "one tree split into four quarters: spring, summer, autumn and winter",
    "cumulus, stratus and cirrus at different heights in one sky",
])
def test_scope_rules_allow_ordinary_subjects(subject):
    assert content_prompts.subject_scope_problems(subject) == []


@pytest.mark.parametrize("subject", [
    "one quipu: a main cord with many hanging knotted colored strings",
    "a thin lightning bolt far over the sea at night",
    "a plate of tiny mantı with yogurt",
    "one bright star above a dark horizon with faint stars around it",
])
def test_illegible_small_subjects_are_refused(subject):
    assert content_prompts.subject_legibility_problems(subject, 1)


def test_legibility_applies_only_to_low_tiers():
    assert content_prompts.subject_legibility_problems("a plate of tiny mantı", 3) == []


@pytest.mark.parametrize("grid, expected", [
    ((1920, 1080), ("landscape 16:9", 1920, 1080)),
    ((1600, 1000), ("landscape 16:10", 1600, 1000)),
    ((1440, 960), ("landscape 3:2", 1448, 965)),
    ((500, 400), ("landscape 5:4", 1448, 1158)),
    ((73, 55), ("landscape 4:3", 1448, 1086)),
])
def test_output_size_follows_the_grid(grid, expected):
    assert content_prompts.output_size(*grid) == expected


def test_rich_tier_prompt_asks_for_the_grid_aspect(tmp_path):
    loaded = content_meta.load_package(package(tmp_path, [item(tier=7, grid=[1920, 1080], colors=60)]))
    text = content_prompts.render(loaded, loaded.items[0])
    assert "1920x1080 cells and 60 colors" in text and "landscape 16:9, about 1920x1080 pixels" in text
    assert "wallpaper" in text and "one main subject" in text


def test_check_reports_crowded_and_illegible_subjects(tmp_path):
    loaded = content_meta.load_package(package(tmp_path, [
        item(subject="a grand finale scene of kites"),
        item(id="sample-deneme-002", file="002.png", subject="many tiny kites far away"),
    ]))
    errors, _ = pipeline.check(loaded, tmp_path, require_files=False)
    assert any("sample-deneme-001" in e and "kalabalık" in e for e in errors)
    assert any("sample-deneme-002" in e and "küçük boyutta" in e for e in errors)
```

- [ ] **Step 2: Çalıştır, düşsün**

Run: `QT_QPA_PLATFORM=offscreen pytest tests/test_content_pipeline.py -k "crowded or scope or illegible or legibility or output_size or rich_tier or check_reports" -v`
Expected: FAIL, `AttributeError` (yeni işlevler yok).

- [ ] **Step 3: Uygula**

`COMPOSITION` 3 ve 4 aynı kalır; diğerleri tam olarak:

```python
1: "one big object filling most of the frame on a plain single-color background that contrasts strongly with it; bold shapes, no thin lines, no tiny dots or marks, no small parts at all. It must read clearly as a small icon.",
2: "one main subject filling most of the frame with two or three large supporting shapes and a simple two-tone background; bold shapes, no thin lines or tiny details.",
5: "a scene around one main subject with a few supporting elements, a layered background and some medium-sized details.",
6: "a detailed full-frame scene around one main subject or one place, with a clear foreground, middle ground and background; the detail belongs to that subject and its own setting, not to extra separate subjects.",
7: "a wallpaper-quality, full-frame scene built around one main subject or one single place, rich in detail across the whole frame from its own setting: sky, landscape, architecture, textures and patterns. At most two or three kinds of supporting elements, one moment and one season. No collage, panels, split views, timelines or everything-at-once scenes; still built from flat color areas.",
```

Desenler (`re.IGNORECASE`, `re.search`):

```python
SCOPE_PATTERNS = (
    r"\bfinale\b", r"\bgrand (scene|panorama|finale)\b", r"\bcombining\b", r"\bcollage\b",
    r"\bof every kind\b", r"\bfrom everywhere\b",
    r"\bevery (friend|character|region|level|kind|color|flower)\b", r"\ball the friends\b",
    r"\bdozens of\b", r"\bfour (panels|parts|skies)\b", r"\bfour seasons\b", r"\bfrom spring to winter\b",
    r"\bin one (landscape|scene|mountain panorama)\b", r"\bfrom many (lands|countries|cultures)\b",
)
LEGIBILITY_PATTERNS = (  # tiers 1-2 only
    r"\bmany\b", r"\bthin\b", r"\bfaint\b", r"\btiny\b", r"\bdozens\b",
    r"\bfar (away|over)\b", r"\bdistant\b", r"\bmist rising\b", r"\btexture\b",
)
```

`output_size(w, h)`: oran adı, `w/h`'ye 0,02 içinde en yakın olandır: `{"4:3": 4/3, "5:4": 5/4, "3:2": 3/2, "16:10": 16/10, "16:9": 16/9}`, metin `f"landscape {ad}"` (h > w ise `portrait`). Piksel: `w >= 1448` ise `(w, h)`, değilse `(1448, round(1448 * h / w))`.

`base-prompt.txt` son satırı: `Fully opaque finished colored artwork, {aspect}, about {px_width}x{px_height} pixels.`; `render` bu üç alanı `output_size(width, height)`'tan doldurur.

`pipeline.check` iki hata metni: `f"{item.id}: subject kalabalık, tek konuya indir ({...})"` ve `f"{item.id}: subject küçük boyutta okunmaz ({...})"`.

- [ ] **Step 4: Testler geçsin**

Run: `QT_QPA_PLATFORM=offscreen pytest tests/test_content_pipeline.py -v`
Expected: PASS (`test_prompt_has_fixed_rules_and_difficulty` dahil).

- [ ] **Step 5: Commit**

```bash
git add tools/content docs/STIL-REHBERI.md tests/test_content_pipeline.py
git commit -m "feat(content): wallpaper-rich top tier, legible bottom tier, prompt size from grid"
```

---

### Task 2: Spec verisini uygula, istemleri yeniden yaz

**Files:**
- Create: `tools/content/apply_subject_edits.py` (idempotent)
- Modify: `packaging/sources/{antik,astronomi,bilim,dinozor,dostlar,dunyamasal,harita,hava,kus,mandala,meslek,mevsim,mimari,mutfak,muzik,ortacag,oyuncak,sualti}/content.json` ve `prompts/*.txt`
- Test: `tests/test_category_plans.py`

**Interfaces:**
- Consumes: Görev 1'deki iki denetim ve `output_size`.
- Produces: `apply(edits_path: Path, sources: Path) -> int` (değişen öğe sayısı). CLI: `python tools/content/apply_subject_edits.py docs/superpowers/specs/2026-12-06-istem-sadelestirme.json`.

- [ ] **Step 1: Failing tests yaz** (`tests/test_category_plans.py`)

```python
LADDER = [(500, 400, 44), (800, 640, 52), (1080, 864, 60), (1280, 800, 60), (1280, 800, 60),
          (1440, 960, 60), *[(1600, 1000, 60)] * 4, *[(1920, 1080, 60)] * 3]


@pytest.mark.parametrize("slug", PLANNED)
def test_subjects_pass_both_checks(slug):
    for item in package(slug).items:
        assert content_prompts.subject_scope_problems(item.subject) == [], item.id
        assert content_prompts.subject_legibility_problems(item.subject, item.tier) == [], item.id


@pytest.mark.parametrize("slug", PLANNED)
def test_subjects_are_unique_within_the_plan(slug):
    assert len({item.subject.casefold() for item in package(slug).items}) == 91


@pytest.mark.parametrize("slug", PLANNED)
def test_rich_tier_follows_the_shipped_ladder(slug):
    rich = [item for item in package(slug).items if item.tier == 7]
    assert [(*item.grid, item.colors) for item in rich] == LADDER
    assert all(item.grid is None and item.colors is None for item in package(slug).items if item.tier < 7)


def test_spec_examples_are_applied():
    assert package("sualti").items[90].subject.startswith("a manta ray gliding along a coral reef wall")
    assert package("hava").items[71].titles["tr"] == "Sonbahar Gökyüzü"
    assert package("astronomi").items[86].titles["en"] == "Butterfly Nebula"
    assert package("antik").items[4].subject.startswith("one quipu: a thick main cord")
```

- [ ] **Step 2: Çalıştır, düşsün** — `QT_QPA_PLATFORM=offscreen pytest tests/test_category_plans.py -k "both_checks or unique_within or ladder or spec_examples" -v` → FAIL.

- [ ] **Step 3: Betiği yaz ve çalıştır.** Anahtar `"<klasör>-<nnn>"` → öğe `"sample-<klasör>-<nnn>"`. `subjects[k]` → `subject`; `titles[k]` → `titles` (tümden). Her klasörde 7. kademe öğeleri kimlik sırasıyla `t7_ladder[i]` alır: `grid = [w, h]`, `colors = c`. JSON'daki bir anahtar content.json'da yoksa hatayla dur. Sonra:

Run: `for s in antik astronomi bilim dinozor dostlar dunyamasal harita hava kus mandala meslek mevsim mimari mutfak muzik ortacag oyuncak sualti; do python tools/content/pipeline.py prompts packaging/sources/$s --without-images --out packaging/sources/$s || break; done`
Expected: her biri `91 istem yazıldı: packaging/sources/<s>/prompts`. Ardından `python tools/content/pipeline.py check packaging/sources/<s> --without-images` her klasörde hatasız.

- [ ] **Step 4: Testler geçsin**

Run: `QT_QPA_PLATFORM=offscreen pytest tests/test_category_plans.py tests/test_sualti.py tests/test_masal_replacements.py tests/test_content_pipeline.py -v` ve `ruff check .`
Expected: PASS, temiz. `grep -h "about 1920x1080" packaging/sources/*/prompts/*.txt | wc -l` → 54 (18 × 3).

- [ ] **Step 5: Commit**

```bash
git add tools/content/apply_subject_edits.py packaging/sources tests/test_category_plans.py
git commit -m "content: one-subject wallpaper top tier, legible icons at the bottom, shipped Uzman grid ladder"
```

---

### Task 3: Kullanıcının istem dosyalarını yeniden üret

**Files:**
- Create: `tools/content/export_prompts_md.py`
- Test: `tests/test_content_pipeline.py`
- Output (depoya girmez): `/mnt/project-files/faz4/<ad>-istemleri.md` (18 dosya, adlar `faz4/README.md` tablosundaki gibi) ve README'ye "6 Aralık: düzeltildi" notu.

**Interfaces:**
- Produces: `export(source: Path) -> str`. CLI: `python tools/content/export_prompts_md.py packaging/sources/<s> > out.md`.

- [ ] **Step 1: Failing test**

```python
def test_export_matches_committed_prompts():
    text = export_prompts_md.export(ROOT / "packaging/sources/sualti")
    assert text.startswith("# Su Altı: 91 görsel istemi\n")
    assert "## sample-sualti-091 · Su Altı Dünyası · kademe 7 · `091-" in text
    committed = (ROOT / "packaging/sources/sualti/prompts/sample-sualti-091.txt").read_text("utf-8")
    assert "```\n" + committed + "```\n" in text
```

- [ ] **Step 2: Çalıştır, düşsün** — `pytest tests/test_content_pipeline.py -k export -v` → FAIL.

- [ ] **Step 3: Uygula.** Biçim bugünkü `faz4/su-alti-istemleri.md` ile aynı: `# <kategori>: 91 görsel istemi`, ikinci satır ``Her istem `packaging/sources/<s>/prompts/<id>.txt` dosyasının aynısıdır. PNG adı `file` alanındadır.``, her öğe için `## <id> · <tr başlık> · kademe <n> · \`<file>\`` ve kod bloğunda istem.

- [ ] **Step 4: Geçir ve yaz.** Test PASS. 18 dosyayı yaz; 10 sn sonra her dosyada `grep -c "^## sample-"` → 91, `grep -c "grand finale"` → 0. `faz3/su-alti-istemleri.md` eski kopyadır, dokunma; README notu "güncel olan faz4" desin.

- [ ] **Step 5: Commit**

```bash
git add tools/content/export_prompts_md.py tests/test_content_pipeline.py
git commit -m "tools: export a category's prompts as one markdown file"
```

---

## Bitiş

Tam paket bir kez (`QT_QPA_PLATFORM=offscreen pytest -q`) ve `ruff check .`; PR açılır, CI yeşilse squash ile birleştirilir.
