#!/usr/bin/env python3
"""
Patches OrangeFox R12.0 (fox_12.1) pages/settings.xml:
1. Makes the 3 info lines under "OrangeFox Recovery" (Version / Build type / Device)
   follow the user's dynamic font settings (body2 instead of hardcoded orangefont).
2. Keeps ONLY the maintainer card (Prime ~ @Hyper_lx1 + custom avatar) on <page name="about">
   in the top card slot (card1_y), with clean "Team" and "More..." buttons below it.
3. Adds a dedicated <page name="about_team"> showing the exact original MrYacha,
   fordownloads, and DarthJabba9 graphical cards with their original avatars.
4. Leaves <page name="about_credits"> (Credits / Translators / Changelog) 100% untouched.
"""
import re
import sys
import xml.etree.ElementTree as ET

def main():
    if len(sys.argv) != 2:
        print("Usage: patch_about_xml.py <path/to/pages/settings.xml>", file=sys.stderr)
        sys.exit(1)

    path = sys.argv[1]
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    # Validate we have the expected pages
    m_about = re.search(r'(<page name="about">)(.*?)(</page>)', text, flags=re.S)
    if not m_about:
        print("ERROR: <page name=\"about\"> not found!", file=sys.stderr)
        sys.exit(1)

    about_body = m_about.group(2)

    # 1. Replace hardcoded orangefont with dynamic body2 on the 3 info lines
    count_font = about_body.count('<font resource="orangefont" color="%text%"/>')
    if count_font != 3:
        print(f"ERROR: expected 3 orangefont lines in about page, found {count_font}", file=sys.stderr)
        sys.exit(1)
    about_body = about_body.replace(
        '<font resource="orangefont" color="%text%"/>',
        '<font resource="body2" color="%text%"/>',
    )

    # 2. Extract the original 3 core dev cards verbatim so we preserve them on about_team
    m_cards = re.search(
        r"(<!-- Yan's Card -->.*?<!-- Card -->\s*<!-- fd's Card -->.*?<!-- Card -->\s*<!-- Bim's Card -->.*?<!-- Card -->)",
        about_body,
        flags=re.S,
    )
    if not m_cards:
        print("ERROR: Could not find core dev cards (Yan/fd/Bim) in about page!", file=sys.stderr)
        sys.exit(1)
    orig_dev_cards = m_cards.group(1)

    # 3. Replace from Yan's Card through the end of the Credit button block on <page name="about">
    m_replace = re.search(
        r"<!-- Yan's Card -->.*?(?=<template name=\"gestures\"/>)",
        about_body,
        flags=re.S,
    )
    if not m_replace:
        print("ERROR: Could not find card+button block before gestures template!", file=sys.stderr)
        sys.exit(1)

    clean_about_block = """<!-- Maintainer (Prime) in top card slot -->
\t\t\t<image>
\t\t\t\t<image resource="maintainer_img"/>
\t\t\t\t<placement x="%card_img_x%" y="%card_img1_y%"/>
\t\t\t</image>

\t\t\t<image>
\t\t\t\t<image resource="card"/>
\t\t\t\t<placement x="0" y="%card1_y%"/>
\t\t\t</image>

\t\t\t<text style="about_name">
\t\t\t\t<placement x="%card_txt_x%" y="%card_img1_y%"/>
\t\t\t\t<text>%of_maintainer%</text>
\t\t\t</text>

\t\t\t<text style="about_info">
\t\t\t\t<placement x="%card_txt_x%" y="%cardtxt_1%"/>
\t\t\t\t<text>{@abt_maintainer}</text>
\t\t\t</text>

\t\t\t<!-- Dedicated Team button (keeps More... / Changelog 100% untouched) -->
\t\t\t<button style="btn_about_credits">
\t\t\t\t<placement x="180" y="%card2_y%"/>
\t\t\t\t<text>Team</text>
\t\t\t\t<action function="page">about_team</action>
\t\t\t</button>

\t\t\t<!-- Original More... button -->
\t\t\t<button style="btn_about_credits">
\t\t\t\t<condition var1="disable_extra_about" op="!=" var2="1"/>
\t\t\t\t<placement x="596" y="%card2_y%"/>
\t\t\t\t<text>{@more}</text>
\t\t\t\t<action function="set">credits_page=0</action>
\t\t\t\t<action function="page">about_credits</action>
\t\t\t</button>

\t\t\t"""

    new_about_body = about_body[: m_replace.start()] + clean_about_block + about_body[m_replace.end() :]

    # 4. Build the new <page name="about_team"> page using the exact original 3 dev cards
    about_team_page = f"""

\t\t<!-- OrangeFox Team -->
\t\t<page name="about_team">
\t\t\t<template name="body"/>
\t\t\t<template name="status_bg"/>
\t\t\t<template name="actionbar_back"/>
\t\t\t<template name="statusbarinfo"/>

\t\t\t<text style="text_ab_title">
\t\t\t\t<placement x="%col1_x_indent%" y="%ab_bc_y%"/>
\t\t\t\t<text>OrangeFox Team</text>
\t\t\t</text>

\t\t\t{orig_dev_cards}

\t\t\t<template name="gestures"/>

\t\t\t<action>
\t\t\t\t<touch key="home"/>
\t\t\t\t<action function="page">main</action>
\t\t\t</action>

\t\t\t<action>
\t\t\t\t<touch key="back"/>
\t\t\t\t<action function="page">about</action>
\t\t\t</action>
\t\t</page>"""

    new_text = (
        text[: m_about.start()]
        + m_about.group(1)
        + new_about_body
        + m_about.group(3)
        + about_team_page
        + text[m_about.end() :]
    )

    # Validate well-formed XML before saving
    ET.fromstring(new_text)

    with open(path, "w", encoding="utf-8") as f:
        f.write(new_text)

    print("SUCCESS: Patched and XML-validated", path)

if __name__ == "__main__":
    main()
