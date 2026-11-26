# Vanguard EX → Dear Days 2 fighter packages

Each character has a separate named folder. Packages use custom DD2 slot 57, so install one fighter package at a time.

## Included per character

- `main.png`: 2048×2048 RGBA full-body art with transparent background.
- Five native DD2 texture pages: story portrait, status face, cut-in face, and cut-in body (`8888` + `4444`).
- Six editable `.ora` files: one layered source for each atlas PNG plus `main_source.ora`.
- `fighter.json`, `dd2_import.json`, per-folder `README.txt`, `voices/voice_map.json`, and 167 DD2 WAV slots.
- Per-folder `Import to DD2.cmd` launcher; shared importer converts source PNGs into native `.cmp`/`.tpc` assets and builds active preset.
- Original generated art sources under each `artist/` folder.

Native box counts: story 89; status 34; cut-in face 12; cut-in body 15. The extra `4444` cut-in page is one white silhouette texture. CPU-list portrait comes from the VS art and is inserted into DD2's shared fight-menu atlas. Source layers preserve box separation; face pages isolate eyes, mouths, face base, and hair parts. Body sprites clear head area for face overlays.

## Voice mapping

EX voice sources are mapped by matching numbered BTL→FIGHT and COM→COM keys. Cross-game semantic line equivalence is unavailable, so unmapped DD2 slots contain silence. Exact mapping and source paths live in each `voices/voice_map.json`. Coverage below counts non-silent DD2 voice slots out of 167.

| Character | Japanese | Package folder | Main eye anchor (px) | Voice slots |
|---|---|---|---:|---:|
| Aichi Sendou | 先導アイチ | [`aichi_sendou/`](aichi_sendou/) | 1000, 282 | 107/167 |
| Asaka Narumi | 鳴海アサカ | [`asaka_narumi/`](asaka_narumi/) | 1033, 282 | 109/167 |
| Berno Fahrenheit | ベルノ | [`berno_fahrenheit/`](berno_fahrenheit/) | 1028, 282 | 106/167 |
| Emi Sendou | 先導エミ | [`emi_sendou/`](emi_sendou/) | 1008, 282 | 106/167 |
| Eru Nakagami | 那嘉神エル | [`eru_nakagami/`](eru_nakagami/) | 1044, 282 | 106/167 |
| Gouki Daimonji | 大文字ゴウキ | [`gouki_daimonji/`](gouki_daimonji/) | 1048, 282 | 109/167 |
| Itsuki Suwabe | 諏訪部イツキ | [`itsuki_suwabe/`](itsuki_suwabe/) | 978, 282 | 106/167 |
| Izuru Shido | 士導イズル | [`izuru_shido/`](izuru_shido/) | 1012, 289 | 107/167 |
| Kamui Katsuragi | 葛木カムイ | [`kamui_katsuragi/`](kamui_katsuragi/) | 1010, 282 | 106/167 |
| Katsumi Morikawa | 森川カツミ | [`katsumi_morikawa/`](katsumi_morikawa/) | 1034, 288 | 106/167 |
| Kazumi Onimaru | 鬼丸カズミ | [`kazumi_onimaru/`](kazumi_onimaru/) | 1010, 280 | 107/167 |
| Kenji Mitsusada | 光定ケンジ | [`kenji_mitsusada/`](kenji_mitsusada/) | 1020, 282 | 106/167 |
| Kouji Ibuki | 伊吹コウジ | [`kouji_ibuki/`](kouji_ibuki/) | 1016, 282 | 106/167 |
| Kourin Tatsunagi | 立凪コーリン | [`kourin_tatsunagi/`](kourin_tatsunagi/) | 1062, 282 | 106/167 |
| Kyou Yahagi | 矢作キョウ | [`kyou_yahagi/`](kyou_yahagi/) | 1040, 282 | 106/167 |
| Leon Soryu | 蒼龍レオン | [`leon_soryu/`](leon_soryu/) | 1040, 282 | 106/167 |
| Maki Nagashiro | 長代マキ | [`maki_nagashiro/`](maki_nagashiro/) | 1059, 282 | 106/167 |
| Mamoru Anjou | 安城マモル | [`mamoru_anjou/`](mamoru_anjou/) | 997, 282 | 106/167 |
| Minami Kawanami | 川並ミナミ | [`minami_kawanami/`](minami_kawanami/) | 985, 282 | 0/167 |
| Misaki Tokura | 戸倉ミサキ | [`misaki_tokura/`](misaki_tokura/) | 1025, 300 | 110/167 |
| Nagisa Daimonji | 大文字ナギサ | [`nagisa_daimonji/`](nagisa_daimonji/) | 1020, 278 | 109/167 |
| Naoki Ishida | 石田ナオキ | [`naoki_ishida/`](naoki_ishida/) | 1023, 282 | 106/167 |
| Nayuta and Shigi Otonashi | ナユタ・シギ | [`nayuta_and_shigi_otonashi/`](nayuta_and_shigi_otonashi/) | 770, 305 | 106/167 |
| Nayuta Otonashi | ナユタ | [`nayuta_otonashi/`](nayuta_otonashi/) | 1018, 287 | 106/167 |
| Rekka Tatsunagi | 立凪レッカ | [`rekka_tatsunagi/`](rekka_tatsunagi/) | 1006, 282 | 106/167 |
| Ren Suzugamori | 雀ヶ森レン | [`ren_suzugamori/`](ren_suzugamori/) | 1072, 282 | 107/167 |
| Shigi Otonashi | シギ | [`shigi_otonashi/`](shigi_otonashi/) | 1042, 282 | 106/167 |
| Shin Nitta | 新田シン | [`shin_nitta/`](shin_nitta/) | 1031, 282 | 13/167 |
| Shin Nitta (young) | 新田シン_若いとき | [`shin_nitta_young/`](shin_nitta_young/) | 1010, 290 | 13/167 |
| Shingo Komoi | 小茂井シンゴ | [`shingo_komoi/`](shingo_komoi/) | 1026, 282 | 106/167 |
| Shiyuri Aisen | 藍千シユリ | [`shiyuri_aisen/`](shiyuri_aisen/) | 1006, 282 | 109/167 |
| Souma Aisen | 藍千ソウマ | [`souma_aisen/`](souma_aisen/) | 1028, 282 | 109/167 |
| Suiko Tatsunagi | 立凪スイコ | [`suiko_tatsunagi/`](suiko_tatsunagi/) | 983, 282 | 106/167 |
| Taishi Miwa | 三和タイシ | [`taishi_miwa/`](taishi_miwa/) | 1025, 278 | 106/167 |
| Tatewaki Naito | 内藤タテワキ | [`tatewaki_naito/`](tatewaki_naito/) | 1026, 282 | 106/167 |
| Tetsu Shinjou | 新城テツ | [`tetsu_shinjou/`](tetsu_shinjou/) | 1032, 291 | 106/167 |
| Toshiki Kai | 櫂トシキ | [`toshiki_kai/`](toshiki_kai/) | 1033, 282 | 107/167 |

All PNG dimensions, RGBA mode, transparent canvas corners, per-page box counts, layered-source counts, and 167-slot WAV counts checked across all 37 folders.

Each package uses native custom slot 57 and DD2 layout 1. Run that character folder's `Import to DD2.cmd` with DD2 closed. Importer uses game's texture geometry/animation metadata, converts each PNG to game-native resource bundles, installs voice paths/tables, updates CPU portrait, and rebuilds currently selected `fighters` preset. Importing another character replaces slot 57; only one can be active at a time.

## DD2-native import

Each character folder contains the same source contract: `main.png`, five atlas pages named exactly like DD2's character textures, layered `.ora` files, `fighter.json`, `dd2_import.json`, and 167 voice slots. Atlas dimensions and slot layout follow DD2's native layout source. `Import to DD2.cmd` builds `.cmp`/`.tpc` resources and voice-table entries, updates CPU-list portrait, and rebuilds the currently selected `fighters` preset.

DD2 reserves one custom fighter slot here: **57**. These folders are alternatives; importing another replaces slot 57. Keep game closed. Enable `fighters` in `modloader/set_mods.json`.

Native outputs include `ui/adv/chf/57/ch_57_pk.cmp`, status-face, cut-in-face, cut-in-body bundles, VS/supply/intro portraits, `sound/vo/vo_057_fight/`, and `sound/vo/common/`. Importer reuses DD2's layout/animation metadata and fills matching texture pages from the PNG sources.
