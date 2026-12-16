from pixel_coloring.services.packs import embedded_manifest, pack_download_url


def test_store_endpoints_and_offline_core():
    manifest = embedded_manifest()
    base = "https://github.com/Teknoloji-Filozoflari/Pixel_Color_Game_Store/releases/download/"
    assert manifest["index_url"] == base + "content-index/catalog-index.json"
    core = [pack for pack in manifest["packs"] if pack["bundled"]]
    assert len(core) == 5
    assert len({pid for pack in core for pid in pack["painting_ids"]}) == 455
    for pack in manifest["packs"]:
        if not pack["bundled"]:
            assert pack_download_url(pack, manifest) == base + "content-v1/" + pack["file"]


def test_production_catalog_has_a_trust_anchor():
    from pixel_coloring.services import catalog_index

    assert catalog_index.PUBLIC_KEYS
    assert all(len(bytes.fromhex(key)) == 32 for key in catalog_index.PUBLIC_KEYS)
    assert catalog_index.embedded_serial() >= 3
