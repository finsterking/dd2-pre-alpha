"""The Legion ACT text pattern shared by vgsim's filter 909 and tools/mod_pipeline/gen_legion_ids.py (engine gc1_legion_ids.h)."""
import re

LEGION_ACT = re.compile(r"\{ACT\}\{\{VC\}\}:(\{i:5[5-9]\}|\[?Legion)")


def has_legion_act(card):
    return bool(card.text and LEGION_ACT.search(card.text))
