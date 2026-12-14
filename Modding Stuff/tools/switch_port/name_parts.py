"""Our name parts (ids 184+) with the Japanese text the stock game matches against Japanese card names.
On PC the loader (184-203) and name_parts.tsv (204+) hold English needles and the engine maps them to
Japanese (name_part_mod_jp.h); the stock Switch game only has card_text column 12, so it gets the Japanese."""
import re
from pathlib import Path

GAME = Path(__file__).resolve().parents[3]


def _unescape(s):
    return re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), s).replace('\\"', '"')


def english_parts():
    src = (GAME / 'Modding Stuff/engine/loader_ref/dd2_modloader.cpp').read_text(encoding='utf-8')
    block = re.search(r'kDonorNameFragments\[\] = \{(.*?)\};', src, re.S).group(1)
    parts = {int(k): v for k, v in re.findall(r'\{(\d+), u"([^"]+)"\}', block)}
    for line in (GAME / 'Modding Stuff/source/loader_cache_frozen/runtime/name_parts.tsv').read_text(encoding='utf-8').splitlines():
        k, v = line.split('\t', 1)
        if int(k) >= 204:
            parts[int(k)] = v
    return parts


def japanese_map():
    h = (GAME / 'Modding Stuff/engine/src/name_part_mod_jp.h').read_text(encoding='utf-8')
    return {_unescape(en): _unescape(jp) for en, jp in re.findall(r'\{L"((?:[^"\\]|\\.)*)", L"((?:[^"\\]|\\.)*)"\}', h)}


# the donor's parts the engine's name_part_mod_jp.h lacks, read off the cards' Japanese names (2026-11-10;
# __main__ checks each matches the same cards in English and Japanese). 200 Baphormedes: read off the retail card 12322 /
# 13071 "Demonic Lord of Hades Blaze, Baphormedes" = 冥焔の魔王 バフォルメデス (2026-11-12).
JAPANESE_EXTRA = {
    'Nebula Knight': '星霧騎士', 'Skyruler': 'スカイルーラー', 'Daikaiser': 'ダイカイザー', 'Sybilt': 'シヴィルト',
    'Heartluru': 'ハートルールー', 'Corleanis': 'コーレアニス', 'Sperod': 'スペロド', 'Serius': 'セリウス',
    'Blastina': 'ブラスティナ', 'Venatiol': '荒牙之衆', 'One Who Arrived at Paradise': '楽園を訪れし者',
    'Nannaclir': 'ナナクリル', 'Juicy-Fruity': 'Juicy-Fruity', 'Demonic Jewel Dragon': '魔宝竜',
    'Noblesserose': 'ノブレスローズ', 'Paradise': '楽園', 'SweetLinker': 'SweetLinker', 'RaiZ:BlaZ': 'RaiZ:BlaZ',
    'Baphormedes': 'バフォルメデス',
}


def japanese_parts():
    """{id: Japanese text} for ids 184+, None where no Japanese spelling is known."""
    jp = {**JAPANESE_EXTRA, **japanese_map()}
    return {k: jp.get(v) for k, v in sorted(english_parts().items())}


if __name__ == '__main__':
    p = japanese_parts()
    print('parts', len(p), 'max id', max(p), 'with Japanese', sum(v is not None for v in p.values()))
    print('no Japanese:', [(k, english_parts()[k]) for k, v in p.items() if v is None])
