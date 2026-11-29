#!/usr/bin/env python3
"""Compose entry.png for make.fun news-image-20261128.

A 1024x1024 newspaper front page summing up the world news of
Saturday 28 November 2026. The lead story is the blast beside a school
in Kunar, Afghanistan (AI illustration, no text), with six more stories
from the day in cards below, all text rendered sharply with PIL.

Run: python3 compose.py  -> writes entry.png next to this file.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

NAVY = (20, 32, 58)
RED = (158, 32, 28)
GOLD = (196, 154, 44)
CREAM = (246, 241, 230)
PAPER = (255, 253, 246)
INK = (26, 28, 36)
MUTED = (88, 94, 108)
RULE = (206, 200, 184)

HERO = ("assets/media-generation-news-image-20261128-hero-0-"
        "9f29c3ab-f732-45b8-accb-da6108b2bd1a.png")

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def load(size, path=SANS):
    return ImageFont.truetype(path, size)


def lines_for(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def centred(draw, y, text, fnt, fill):
    draw.text(((W - draw.textlength(text, font=fnt)) / 2, y), text,
              font=fnt, fill=fill)


# tag, accent colour, headline, summary
STORIES = [
    ("TAIWAN · TAIPEI", (31, 93, 140),
     "TAIWAN VOTES UNDER CHINA'S SHADOW",
     "KMT holds Taipei and most local posts; the DPP takes Taichung. "
     "Voters back nuclear power's return."),
    ("WAR · UKRAINE", (122, 63, 84),
     "RECORD DRONE NIGHT OVER UKRAINE",
     "Russia claims it downed 1,246 Ukrainian drones overnight. Kyiv "
     "proposes a Black Sea ceasefire."),
    ("AUSTRALIA · MELBOURNE", (14, 122, 102),
     "VICTORIA SWINGS RIGHT",
     "Conservatives win a landslide in Victoria, ending 12 years of "
     "Labor rule. Jess Wilson is set to become premier."),
    ("EUROPE · BERLIN", (176, 84, 24),
     "GERMANY PASSES RECORD BUDGET",
     "Bundestag approves a \u20ac556bn budget for 2027 \u2014 \u20ac210bn "
     "in new borrowing, \u20ac12bn for Ukraine."),
    ("GAZA · GAZA CITY", (90, 60, 120),
     "TWO MSF STAFF KILLED IN GAZA",
     "An Israeli strike kills two aid workers outside a Gaza City "
     "clinic; 17 of the charity's staff have now died."),
    ("PERU · VRAEM VALLEY", (46, 110, 58),
     "HELICOPTER CRASH KILLS EIGHT",
     "A Peruvian Air Force helicopter crashes on a rescue mission in "
     "the VRAEM valley; the pilot is the sole survivor."),
]


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # --- Masthead -------------------------------------------------------
    d.rectangle([0, 0, W, 92], fill=NAVY)
    d.rectangle([0, 92, W, 96], fill=GOLD)
    centred(d, 8, "THE WORLD TODAY", load(44, SERIF_B), (246, 241, 230))
    centred(d, 58, "SATURDAY \u00b7 28 NOVEMBER 2026", load(23, SANS_B),
            (216, 178, 74))

    # --- Lead illustration ---------------------------------------------
    hero = Image.open(HERO).convert("RGB")
    # 1920x1280 -> crop a band low enough to keep the valley road and the
    # ambulances answering the blast, with the smoke plume above it.
    hero = hero.crop((384, 560, 1408, 860)).resize((W, 300), Image.LANCZOS)
    img.paste(hero, (0, 96))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 396, W, 400], fill=GOLD)

    # --- Lead headline --------------------------------------------------
    ly = 412
    d.text((28, ly), "KUNAR, AFGHANISTAN \u2014 LEAD STORY",
           font=load(16, SANS_B), fill=RED)
    d.text((28, ly + 26), "BLAST BESIDE SCHOOL KILLS 10",
           font=load(42, SERIF_B), fill=INK)
    deck = ("An explosion at a mining explosives depot next to a school in "
            "Asadabad kills 10 people \u2014 most of them children \u2014 "
            "and wounds 110. Officials blame negligence.")
    deck_f = load(19, SANS)
    dy = ly + 84
    for ln in lines_for(d, deck, deck_f, W - 56)[:2]:
        d.text((28, dy), ln, font=deck_f, fill=MUTED)
        dy += 26

    # --- "Also today" divider -------------------------------------------
    d.line([28, 566, W - 28, 566], fill=RULE, width=2)
    d.text((28, 576), "ALSO TODAY", font=load(15, SANS_B), fill=RED)

    # --- Story cards: 2 columns x 3 rows --------------------------------
    margin, gutter = 24, 16
    cw = (W - 2 * margin - gutter) // 2
    ch = 118
    top = 602
    tag_f = load(14, SANS_B)
    head_f = load(19, SANS_B)
    sum_f = load(15, SANS)
    for i, (tag, colour, head, summ) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = margin + col * (cw + gutter)
        y = top + row * (ch + 12)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=8, fill=PAPER,
                            outline=RULE, width=1)
        d.rectangle([x, y + 8, x + 5, y + ch - 8], fill=colour)
        tx = x + 18
        d.text((tx, y + 10), tag, font=tag_f, fill=colour)
        hy = y + 32
        for ln in lines_for(d, head, head_f, cw - 36)[:1]:
            d.text((tx, hy), ln, font=head_f, fill=INK)
            hy += 26
        sy = hy + 2
        for ln in lines_for(d, summ, sum_f, cw - 36)[:2]:
            d.text((tx, sy), ln, font=sum_f, fill=MUTED)
            sy += 20

    # --- Footer -----------------------------------------------------------
    foot_f = load(14, SANS)
    foot = ("Also: Kenya cult leader guilty of 123 deaths \u00b7 Myanmar "
            "wedding strike kills about 20 \u00b7 Spain votes Sunday")
    centred(d, 994, foot, foot_f, MUTED)

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
