# İstem Sadeleştirme Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Planlanan 18 kategorinin görsel istemlerini, oyundaki kategoriler gibi "tek görselde tek konu" kuralına çekmek ve bu kuralı `pipeline.py check` ile korumak.

**Architecture:** Kural iki yerde yaşar: `tools/content/content_prompts.py` içindeki zorluk metni (`COMPOSITION`) ve yeni `subject_scope_problems()` denetimi. Konu metinleri `packaging/sources/<klasör>/content.json` içinde kalır; değişiklikler spec'teki JSON'dan tek seferlik bir betikle uygulanır, istem dosyaları `pipeline.py prompts` ile yeniden yazılır, kullanıcıya giden `faz4/*-istemleri.md` dosyaları yeni küçük bir dışa aktarma betiğiyle üretilir.

**Tech Stack:** Python 3.13, pytest, mevcut `tools/content` hattı.

**Spec:** `docs/superpowers/specs/2026-12-06-istem-sadelestirme.md` ve verisi `docs/superpowers/specs/2026-12-06-istem-sadelestirme.json` (`subjects`: 126 kimlik → yeni konu; `titles`: 6 kimlik → beş dilde başlık).

## Global Constraints

- Kimlikler, dosya adları (`file`), kademeler, `grid`/`colors`, `tags`, `note` değişmez. Yalnız `subject` ve spec'teki 6 öğenin `titles` alanı değişir.
- `content.json` yazımı: `json.dumps(data, ensure_ascii=False, indent=2) + "\n"`, UTF-8 (mevcut biçim; diff yalnız değişen satırları göstermeli).
- Başlıklar beş dilde zorunlu: `tr`, `en`, `az`, `es`, `ru`. Yeni TR/EN başlıklar oyundaki ve planlanan başka hiçbir başlıkla çakışmamalı (mevcut `test_titles_do_not_repeat_other_categories_or_plans`).
- Görsel üretilmez, görsel servisi çağrılmaz.
- Windows CI: test yollarında `?` vb. karakter yok. CI tüm depoyu `ruff check` ile tarar.
- Proje dosyaları `/mnt/project-files/faz4/` ağ bağlamasıdır: yazdıktan sonra ~10 sn bekleyip yeniden okuyarak doğrula.

## Review Focus

1. **Yanlış alarm:** "grandparents", "grandmother", "a mandala in four quarters", "a dense ball of thousands of stars" gibi meşru alt kademe konular denetime takılmamalı → Görev 1'de `test_scope_rules_allow_ordinary_subjects`.
2. **Konu tekrarı:** Yeni konu aynı kategorideki başka bir konunun kopyası olmamalı → Görev 2'de `test_subjects_are_unique_within_the_plan` (tam metin eşitliği; anlamca benzerlik spec'te elle kontrol edildi).
3. **Başlık çakışması:** 6 yeni başlık oyundaki ya da planlanan bir başlıkla çakışırsa → mevcut `test_titles_do_not_repeat_other_categories_or_plans` ve `test_titles_are_unique_within_the_plan` yakalar; Görev 2'de çalıştırılır.
4. **Eski istem dosyası kalması:** `content.json` değişip `prompts/*.txt` yeniden yazılmazsa kullanıcı eski istemle görsel üretir → mevcut `test_prompts_are_committed_and_safe` (18 kategori) ve `tests/test_sualti.py`.
5. **Dışa aktarılan md ile depo ayrışması:** Kullanıcı `faz4/*.md`'den kopyalıyor; md, depodaki `.txt` ile birebir aynı olmalı → Görev 3'te `test_export_matches_committed_prompts`.

---

### Task 1: Zorluk metni ve kalabalık konu denetimi

**Files:**
- Modify: `tools/content/content_prompts.py` (`COMPOSITION[5..7]`, yeni `SCOPE_PATTERNS`, `subject_scope_problems`)
- Modify: `tools/content/pipeline.py:69-74` (`check` yeni denetimi de hata sayar)
- Modify: `docs/STIL-REHBERI.md` §4 (kuralın bir paragrafı)
- Test: `tests/test_content_pipeline.py`

**Interfaces:**
- Produces: `subject_scope_problems(subject: str) -> list[str]` — eşleşen desenlerin listesini döner, temizse `[]`. `SCOPE_PATTERNS: tuple[str, ...]` (regex, `re.IGNORECASE`).

- [ ] **Step 1: Failing tests yaz** (`tests/test_content_pipeline.py`, prompts bölümüne)

```python
@pytest.mark.parametrize("subject", [
    "grand underwater scene combining reef, kelp, wreck, whales and divers",
    "a grand finale scene with every friend character together",
    "a collage of world, island, city, star and sea maps, no text",
    "one garden in four panels from spring to winter",
    "musicians and instruments from everywhere",
    "dozens of instruments arranged by family on a big table",
    "a grand finale scene with clouds, rainbow, snow, sun and aurora in one sky",
])
def test_crowded_subjects_are_refused(subject):
    assert content_prompts.subject_scope_problems(subject)


@pytest.mark.parametrize("subject", [
    "grandparents, parents and children together around a festive table",
    "a grandmother, a parent and a child cooking together, child seen from behind",
    "a mandala in four quarters: blossoms, sun, leaves and snow",
    "a dense ball of thousands of stars",
    "one tree split into four quarters: spring, summer, autumn and winter",
    "a manta ray gliding along a coral reef wall",
])
def test_scope_rules_allow_ordinary_subjects(subject):
    assert content_prompts.subject_scope_problems(subject) == []


def test_rich_tier_asks_for_one_subject():
    assert "one main subject" in content_prompts.COMPOSITION[7]
    assert "collage" in content_prompts.COMPOSITION[7]


def test_check_reports_crowded_subject(tmp_path):
    loaded = content_meta.load_package(package(tmp_path, [item(subject="a grand finale scene of kites")]))
    errors, _ = pipeline.check(loaded, tmp_path, require_files=False)
    assert any("sample-deneme-001" in error and "kalabalık" in error for error in errors)
```

`item(subject=...)` mevcut yardımcıya bir `subject` parametresi ekler (yoksa ekle); `pipeline` modülü testte zaten nasıl içe aktarılıyorsa öyle kullan.

- [ ] **Step 2: Çalıştır, düşsün**

Run: `QT_QPA_PLATFORM=offscreen pytest tests/test_content_pipeline.py -k "crowded or scope or rich_tier or check_reports" -v`
Expected: FAIL, `AttributeError: ... subject_scope_problems`.

- [ ] **Step 3: Uygula**

`COMPOSITION` 5–7 tam olarak şu metinler olur (1–4 aynı kalır):

```python
5: "a scene around one main subject with a few supporting elements, a layered background and some medium-sized details.",
6: "one main subject or one place with a clear foreground, middle ground and background; the detail belongs to that subject and its own setting, not to extra separate subjects.",
7: "one main subject or one single place shown large and rich in its own detail, with at most two or three kinds of supporting elements, one moment and one season; detail comes from texture, pattern and setting, never from adding more separate subjects. No collage, panels, split views, timelines or everything-at-once scenes.",
```

`SCOPE_PATTERNS` tam olarak:

```python
SCOPE_PATTERNS = (
    r"\bfinale\b", r"\bgrand (scene|panorama|finale)\b", r"\bcombining\b", r"\bcollage\b",
    r"\bof every kind\b", r"\bfrom everywhere\b",
    r"\bevery (friend|character|region|level|kind|color|flower)\b", r"\ball the friends\b",
    r"\bdozens of\b", r"\bfour (panels|parts|skies)\b", r"\bfour seasons\b", r"\bfrom spring to winter\b",
    r"\bin one (landscape|scene|sky|mountain panorama)\b", r"\bfrom many (lands|countries|cultures)\b",
)
```

`"thousands of"` bilerek listede yok (Review Focus 1). `pipeline.check` her öğe için `subject_scope_problems` boş değilse şu hatayı ekler: `f"{item.id}: subject kalabalık, tek konuya indir ({', '.join(bad)})"`.

`docs/STIL-REHBERI.md` §4'e, `check` paragrafından sonra: tek ana konu / tek mekân kuralı, oyundaki 7. kademe örnekleri (Kar Kaplanı, Lokomotif Deposu) ve `subject_scope_problems` denetimi — 3–4 cümle, spec'in "Oyundaki kategorilerden çıkan kural" bölümünden.

- [ ] **Step 4: Testler geçsin**

Run: `QT_QPA_PLATFORM=offscreen pytest tests/test_content_pipeline.py -v`
Expected: PASS (yeni testler dahil; `test_prompt_has_fixed_rules_and_difficulty` da geçer).

- [ ] **Step 5: Commit**

```bash
git add tools/content/content_prompts.py tools/content/pipeline.py docs/STIL-REHBERI.md tests/test_content_pipeline.py
git commit -m "feat(content): one-subject composition text and crowded-subject check"
```

---

### Task 2: 126 konuyu ve 6 başlığı uygula, istemleri yeniden yaz

**Files:**
- Create: `tools/content/apply_subject_edits.py` (tek seferlik ama yeniden çalıştırılabilir; idempotent)
- Modify: `packaging/sources/{antik,astronomi,bilim,dinozor,dostlar,dunyamasal,harita,hava,kus,mandala,meslek,mevsim,mimari,mutfak,muzik,ortacag,oyuncak,sualti}/content.json`
- Modify: aynı klasörlerin `prompts/*.txt` dosyaları (tüm 91'i yeniden yazılır; zorluk metni 5–7. kademede değiştiği için)
- Test: `tests/test_category_plans.py`, `tests/test_sualti.py`

**Interfaces:**
- Consumes: Task 1'deki `subject_scope_problems`, yeni `COMPOSITION`.
- Produces: `apply(edits_path: Path, sources: Path) -> int` (değişen öğe sayısı). CLI: `python tools/content/apply_subject_edits.py docs/superpowers/specs/2026-12-06-istem-sadelestirme.json`.

- [ ] **Step 1: Failing tests yaz** (`tests/test_category_plans.py`)

```python
@pytest.mark.parametrize("slug", PLANNED)
def test_subjects_keep_one_subject_per_picture(slug):
    for item in package(slug).items:
        assert content_prompts.subject_scope_problems(item.subject) == [], item.id


@pytest.mark.parametrize("slug", PLANNED)
def test_subjects_are_unique_within_the_plan(slug):
    subjects = [item.subject.casefold() for item in package(slug).items]
    assert len(set(subjects)) == 91


def test_finales_follow_the_spec():
    assert package("sualti").items[90].subject == "a manta ray gliding along a coral reef wall"
    assert package("hava").items[71].titles["tr"] == "Sonbahar Gökyüzü"
    assert package("astronomi").items[86].titles["en"] == "Butterfly Nebula"
```

- [ ] **Step 2: Çalıştır, düşsün**

Run: `QT_QPA_PLATFORM=offscreen pytest tests/test_category_plans.py -k "one_subject or unique_within or finales" -v`
Expected: FAIL; en az 18 kategoride "finale"/"grand" eşleşmesi, `test_finales_follow_the_spec` eski metinde.

- [ ] **Step 3: `apply_subject_edits.py` yaz ve çalıştır**

Anahtar `"<klasör>-<nnn>"` → öğe kimliği `"sample-<klasör>-<nnn>"`; klasör `packaging/sources/<klasör>/content.json`. `subjects[k]` öğenin `subject`'ini, `titles[k]` öğenin `titles` sözlüğünü tümden değiştirir. JSON'da olup content.json'da bulunmayan anahtar → hata ile dur. Yazım Global Constraints'teki biçimle. Ardından her klasör için:

Run: `for s in antik astronomi bilim dinozor dostlar dunyamasal harita hava kus mandala meslek mevsim mimari mutfak muzik ortacag oyuncak sualti; do python tools/content/pipeline.py prompts packaging/sources/$s --without-images --out packaging/sources/$s || break; done`
Expected: her kategori için `91 istem yazıldı: packaging/sources/<s>/prompts`.

`git diff --stat packaging/sources` içinde yalnız bu 18 klasör olmalı; `content.json` diff'i 126 `subject` + 6 `titles` bloğu.

- [ ] **Step 4: Testler geçsin**

Run: `QT_QPA_PLATFORM=offscreen pytest tests/test_category_plans.py tests/test_sualti.py tests/test_masal_replacements.py tests/test_content_pipeline.py -v`
Expected: PASS. Ardından `ruff check .` temiz.

- [ ] **Step 5: Commit**

```bash
git add tools/content/apply_subject_edits.py packaging/sources tests/test_category_plans.py
git commit -m "content: one subject per picture in 126 planned prompts, six titles follow"
```

---

### Task 3: Kullanıcının istem dosyalarını yeniden üret

**Files:**
- Create: `tools/content/export_prompts_md.py`
- Test: `tests/test_content_pipeline.py` (`test_export_matches_committed_prompts`)
- Output (depoya girmez): `/mnt/project-files/faz4/<ad>-istemleri.md` (18 dosya, adlar `faz4/README.md` tablosundaki gibi), `/mnt/project-files/faz4/README.md`'ye bir "6 Aralık: sadeleştirildi" notu.

**Interfaces:**
- Consumes: `content_meta.load_package`, `packaging/sources/<s>/prompts/<id>.txt`.
- Produces: `export(source: Path) -> str` (md metni). CLI: `python tools/content/export_prompts_md.py packaging/sources/<s> > out.md`.

- [ ] **Step 1: Failing test**

```python
def test_export_matches_committed_prompts():
    text = export_prompts_md.export(ROOT / "packaging/sources/sualti")
    assert text.startswith("# Su Altı: 91 görsel istemi\n")
    assert "## sample-sualti-091 · Su Altı Dünyası · kademe 7 · `091-" in text
    committed = (ROOT / "packaging/sources/sualti/prompts/sample-sualti-091.txt").read_text("utf-8")
    assert "```\n" + committed + "```\n" in text
```

- [ ] **Step 2: Çalıştır, düşsün** — `pytest tests/test_content_pipeline.py -k export -v` → FAIL (modül yok).

- [ ] **Step 3: Uygula.** Biçim mevcut `faz4/su-alti-istemleri.md` ile aynı: başlık `# <kategori>: 91 görsel istemi`, ikinci satır ``Her istem `packaging/sources/<s>/prompts/<id>.txt` dosyasının aynısıdır. PNG adı `file` alanındadır.``, sonra her öğe için `## <id> · <tr başlık> · kademe <n> · \`<file>\`` ve dosya içeriği kod bloğunda.

- [ ] **Step 4: Testi geçir, 18 dosyayı yaz.** `pytest ... -k export` → PASS. Sonra her kategori için `/mnt/project-files/faz4/` altındaki adla yaz, 10 sn sonra `grep -c "^## sample-" <dosya>` → 91 ve `grep -c "grand finale" /mnt/project-files/faz4/*.md` → hepsi 0. `faz3/su-alti-istemleri.md` eski kopyadır; dokunma, README notunda "güncel olan faz4" de.

- [ ] **Step 5: Commit**

```bash
git add tools/content/export_prompts_md.py tests/test_content_pipeline.py
git commit -m "tools: export a category's prompts as one markdown file"
```

---

## Bitiş

Tüm test paketi bir kez (`QT_QPA_PLATFORM=offscreen pytest -q`, ~440 test) ve `ruff check .`; PR açılır, CI yeşilse kullanıcının kalıcı kuralı gereği squash ile birleştirilir.
