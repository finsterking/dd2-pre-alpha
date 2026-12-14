#pragma once

// Card ability text markup -> Dear Days 2 text codes.
//
// Mod card texts are written in the donor's readable markup:
//   "{AUTO}{{RC}}:When this unit attacks, {COST}[{CB:1}], ... gets {POWER}10000."
// The game's card text renderer only understands private-use codes: U+E06E + icon code,
// U+E070 = '+', U+E079/E07A/E07B/E07D + count for cost amounts, U+E07E + N = vintage
// Limit Break badge, U+E001 = line break. This is a line-for-line port of the donor's
// abilities.markup() (package DZ-BT10.1.1, source/abilities.py), including its word
// wrap, so the text matches what the donor's installer wrote into the game.

#include <cstddef>
#include <string>
#include <vector>

namespace dd2_card_text {

constexpr char16_t kIcon = u'\ue06e';
constexpr char16_t kPlus = u'\ue070';
constexpr char16_t kBreak = u'\ue001';
constexpr std::size_t kLine = 50;     // characters per line in the card text box
constexpr std::size_t kLineCjk = 30;  // Japanese/Chinese lines

inline bool tag_char(char16_t c) {
    return (c >= u'A' && c <= u'Z') || (c >= u'a' && c <= u'z') || (c >= u'0' && c <= u'9') || c == u'/' ||
           c == u':';
}

inline bool all_digits(const std::u16string &s) {
    if (s.empty())
        return false;
    for (char16_t c : s)
        if (c < u'0' || c > u'9')
            return false;
    return true;
}

inline bool to_code(const std::u16string &digits, char16_t &out) {
    unsigned long value = 0;
    for (char16_t c : digits) {
        value = value * 10 + static_cast<unsigned long>(c - u'0');
        if (value > 0xFFFF)
            return false;
    }
    out = static_cast<char16_t>(value);
    return true;
}

// One {TAG}; false = not a known tag, printed as written ({Drop}, {Soul}, ...).
inline bool icon(const std::u16string &tag, std::u16string &out) {
    struct Named { const char16_t *name; char16_t code; };
    static constexpr Named kIcons[] = {{u"AUTO", 1}, {u"CONT", 2}, {u"ACT", 3},  {u"VC", 5},      {u"RC", 6},
                                       {u"GC", 7},   {u"COST", 10}, {u"REST", 15}, {u"1/TURN", 16}, {u"STAND", 17}};
    struct Counted { const char16_t *name; char16_t code; char16_t style; };
    static constexpr Counted kCounted[] = {{u"CB", 8, u'\ue079'},  {u"SB", 9, u'\ue07a'},  {u"CC", 18, u'\ue079'},
                                           {u"SC", 13, u'\ue07b'}, {u"EB", 32, u'\ue07d'}, {u"EC", 33, u'\ue07d'}};
    static constexpr Named kPlusIcons[] = {{u"POWER", 11}, {u"CRIT", 12}, {u"SHIELD", 19}};
    for (const auto &i : kIcons)
        if (tag == i.name) {
            out = {kIcon, i.code};
            return true;
        }
    const auto colon = tag.find(u':');
    const std::u16string name = tag.substr(0, colon);
    const std::u16string arg = colon == std::u16string::npos ? std::u16string() : tag.substr(colon + 1);
    char16_t n = 0;
    for (const auto &c : kCounted)
        if (name == c.name && all_digits(arg) && to_code(arg, n)) {
            out = {kIcon, c.code, c.style, n};
            return true;
        }
    for (const auto &p : kPlusIcons)
        if (tag == p.name) {
            out = {kIcon, p.code, kPlus};
            return true;
        }
    if (name == u"i" && all_digits(arg) && to_code(arg, n)) {
        out = {kIcon, n};
        return true;
    }
    // Generation Break N badge: U+E07C + N with no icon prefix (the game's D-SS03/001). Until 2026-11-12 this was icon 16 +
    // U+E07C + N, read off DZ-BT06/005, whose icon 16 is its own {1/TURN}.
    if (name == u"GB" && all_digits(arg) && to_code(arg, n)) {
        out = {u'\ue07c', n};
        return true;
    }
    if (name == u"LB" && all_digits(arg) && to_code(arg, n)) {
        out = {u'\ue07e', n};
        return true;
    }
    return false;
}

inline std::u16string replace_tags(const std::u16string &p) {
    std::u16string out;
    std::size_t i = 0;
    while (i < p.size()) {
        if (p[i] == u'{') {
            std::size_t j = i + 1;
            while (j < p.size() && tag_char(p[j]))
                ++j;
            std::u16string code;
            if (j > i + 1 && j < p.size() && p[j] == u'}') {
                if (icon(p.substr(i + 1, j - i - 1), code))
                    out += code;
                else
                    out.append(p, i, j + 1 - i);
                i = j + 1;
                continue;
            }
        }
        out += p[i++];
    }
    return out;
}

// Python's str.isspace() for the code units that can occur here.
inline bool py_space(char16_t c) {
    return (c >= 0x09 && c <= 0x0D) || (c >= 0x1C && c <= 0x20) || c == 0x85 || c == 0xA0 || c == 0x1680 ||
           (c >= 0x2000 && c <= 0x200A) || c == 0x2028 || c == 0x2029 || c == 0x202F || c == 0x205F ||
           c == 0x3000;
}

// _visible_len: [U+E070-U+E07F]+char counts 1, U+E06E+char counts 2 ('.' never matches '\n').
inline std::size_t visible_len(const std::u16string &s) {
    std::u16string first;
    for (std::size_t i = 0; i < s.size(); ++i) {
        if (s[i] >= 0xE070 && s[i] <= 0xE07F && i + 1 < s.size() && s[i + 1] != u'\n') {
            first += u'X';
            ++i;
        } else {
            first += s[i];
        }
    }
    std::size_t n = 0;
    for (std::size_t i = 0; i < first.size(); ++i) {
        if (first[i] == kIcon && i + 1 < first.size() && first[i + 1] != u'\n') {
            n += 2;
            ++i;
        } else {
            ++n;
        }
    }
    return n;
}

inline std::u16string join_breaks(const std::vector<std::u16string> &lines) {
    std::u16string out;
    for (std::size_t k = 0; k < lines.size(); ++k) {
        if (k)
            out += kBreak;
        out += lines[k];
    }
    return out;
}

inline std::u16string wrap_cjk(const std::u16string &p) {
    // tokens: an icon with its '+' or count marker kept whole, a run of Latin letters/digits, else one unit
    std::vector<std::u16string> tokens;
    std::size_t i = 0;
    auto latin = [](char16_t c) {
        return (c >= u'A' && c <= u'Z') || (c >= u'a' && c <= u'z') || (c >= u'0' && c <= u'9') ||
               (c >= 0xFF10 && c <= 0xFF19);
    };
    while (i < p.size()) {
        std::size_t j = i + 1;
        if (p[i] == kIcon && i + 1 < p.size()) {
            j = i + 2;
            if (j < p.size() && p[j] == kPlus) {
                ++j;
                while (j < p.size() && p[j] >= u'0' && p[j] <= u'9')
                    ++j;
            } else if (j + 1 < p.size() && p[j] >= 0xE079 && p[j] <= 0xE07F) {
                j += 2;
            }
        } else if (latin(p[i])) {
            while (j < p.size() && latin(p[j]))
                ++j;
        }
        tokens.push_back(p.substr(i, j - i));
        i = j;
    }
    std::vector<std::u16string> lines;
    std::u16string cur;
    for (const auto &t : tokens) {
        if (!cur.empty() && visible_len(cur + t) > kLineCjk) {
            lines.push_back(cur);
            cur.clear();
        }
        cur += t;
    }
    lines.push_back(cur);
    return join_breaks(lines);
}

inline std::u16string wrap(const std::u16string &p) {
    std::size_t b = 0, e = p.size();
    while (b < e && py_space(p[b]))
        ++b;
    while (e > b && py_space(p[e - 1]))
        --e;
    if (p.find(u' ', b) >= e)
        return wrap_cjk(p);
    std::vector<std::u16string> words;
    std::size_t start = 0;
    for (std::size_t k = 0; k <= p.size(); ++k)
        if (k == p.size() || p[k] == u' ') {
            words.push_back(p.substr(start, k - start));
            start = k + 1;
        }
    std::vector<std::u16string> lines;
    std::u16string cur;
    for (const auto &w : words) {
        std::u16string trial = cur.empty() ? w : cur + u' ' + w;
        if (!cur.empty() && visible_len(trial) > kLine) {
            lines.push_back(cur + u' ');
            cur = w;
        } else {
            cur = std::move(trial);
        }
    }
    lines.push_back(cur);
    return join_breaks(lines);
}

// abilities.markup(text): paragraphs split on '\n' first (the COST icon's own code is 10,
// so a '\n' right after U+E06E is that icon, not a paragraph end).
inline std::u16string markup(const std::u16string &text) {
    std::vector<std::u16string> paragraphs;
    std::size_t start = 0;
    for (std::size_t k = 0; k <= text.size(); ++k)
        if (k == text.size() || (text[k] == u'\n' && !(k > 0 && text[k - 1] == kIcon))) {
            paragraphs.push_back(wrap(replace_tags(text.substr(start, k - start))));
            start = k + 1;
        }
    return join_breaks(paragraphs);
}

// The preset builder wrapped the markup (U+E001 after a space = word wrap, any other U+E001 =
// paragraph end) without converting it. Undo the wrap so markup() can wrap the converted text.
inline std::u16string unwrap(const std::u16string &text) {
    std::u16string out;
    for (std::size_t k = 0; k < text.size(); ++k) {
        if (text[k] != kBreak)
            out += text[k];
        else if (!(k > 0 && text[k - 1] == u' '))
            out += u'\n';
    }
    return out;
}

// Registry ability text as the builder wrote it -> what the donor's installer wrote into the game.
inline std::u16string registry_ability(const std::u16string &text) { return markup(unwrap(text)); }

}  // namespace dd2_card_text
