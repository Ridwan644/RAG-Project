"""
STRUCTURE-AWARE CHUNKER: cut documents at their natural edges.

What it does:
  Instead of cutting every 250 words blindly (like chunk_fixed.py), this cuts
  where the document itself has edges:
    1. Decks: one slide = one chunk (a slide is already one topic)
    2. Everything else: blocks under the same heading stay together
    3. Tables are never cut mid-row; a too-big table is split by rows and
       its header row is repeated in every piece

Built in steps:
  Step 1 (done): group the blocks into slides / sections
  Step 2 (this version): turn each group into text, print one example
  Step 3: split groups that are too big
  Step 4: label each chunk and save to data/chunks/structure.jsonl

Usage:
  python src/chunk_structure.py
"""

import json
from pathlib import Path

PARSED_DIR = Path("data/parsed")


def group_blocks(doc):
    """Sort a document's blocks into groups (piles):
    - decks: one group per slide (page)
    - everything else: a new group starts at every heading
    """
    groups = [] #groups is the shelf where finished piles go 
    current = [] #current is the pile in your hands right now 
    
    #a document is a dictionary 
    #its "blocks" is a list of blocks, in order top to bottom 
    #this takes the blocks one at a time, in order. 
    #each time around, block is the next: block 0, then block 1 and so on 
    for block in doc["blocks"]:
        if doc["doc_type"] == "earnings_deck":
            new_group = bool(current) and block.get("page") != current[-1].get("page")
        else:
            new_group = bool(current) and block["type"] == "heading"

        if new_group:
            groups.append(current)
            current = []
        current.append(block)

    if current:
        groups.append(current)
    return groups


def block_text(block):
    """One block -> text. A table keeps one row per line."""
    if block["type"] == "table":
        return "\n".join(block["rows"])
    return block["text"]


def group_text(group):
    """A group of blocks -> one text, each block on its own line."""
    return "\n".join(block_text(block) for block in group)


def main():
    # Step 2 check: print the text of one real group (Q3 2025 deck, slide 9)
    doc = json.loads((PARSED_DIR / "CVS_deck_2025Q3.json").read_text())
    groups = group_blocks(doc)
    slide_9 = [g for g in groups if g[0].get("page") == 9][0]
    text = group_text(slide_9)
    print(text)
    print(f"\n--- {len(slide_9)} blocks, {len(text.split())} words ---")


if __name__ == "__main__":
    main()
