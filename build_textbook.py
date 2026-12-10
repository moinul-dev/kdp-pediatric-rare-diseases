import os
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.utils import simpleSplit
from ebooklib import epub

from chapters_part1 import CHAPTERS_PART1
from chapters_part2 import CHAPTERS_PART2

ALL_CHAPTERS = CHAPTERS_PART1 + CHAPTERS_PART2
os.makedirs("output", exist_ok=True)

# Academic Medical Textbook Color Palette
TEAL_BG = colors.Color(18/255, 52/255, 64/255)
TEAL_DARK = colors.Color(11/255, 34/255, 44/255)
CORAL_ACCENT = colors.Color(232/255, 132/255, 108/255)
SHADE_BAR = colors.Color(224/255, 226/255, 228/255)
ROW_ALT = colors.Color(242/255, 243/255, 245/255)
TBL_HEAD = colors.Color(28/255, 30/255, 32/255)
INK = colors.Color(24/255, 26/255, 28/255)
MUTED = colors.Color(85/255, 90/255, 95/255)
LINE_GRAY = colors.Color(150/255, 155/255, 160/255)

W, H = 8.5 * inch, 11.0 * inch
MARGIN = 1.00 * inch
CONTENT_W = W - 2 * MARGIN
TOP_Y = H - 1.15 * inch
BOT_Y = 1.12 * inch


def draw_chrome(c, page_num):
    c.saveState()
    if page_num >= 2:
        c.setFont("Times-Roman", 8.5)
        c.setFillColor(MUTED)
        if page_num % 2 == 1:
            c.drawCentredString(W / 2, H - 0.82 * inch, "Copyrighted Material")
        c.drawCentredString(W / 2, 0.78 * inch, str(page_num))
        if page_num % 2 == 0:
            c.drawCentredString(W / 2, 0.62 * inch, "Copyrighted Material")
    c.restoreState()


def draw_clinical_growth_chart(c, x, y_top, width, height):
    """Crisp clinical percentile growth deceleration chart matching Figure 1.2"""
    c.saveState()
    c.setFillColor(colors.white)
    c.setStrokeColor(LINE_GRAY)
    c.setLineWidth(0.8)
    c.rect(x, y_top - height, width, height, fill=1, stroke=1)

    gx0 = x + 0.55 * inch
    gy0 = y_top - height + 0.42 * inch
    gw = width - 0.90 * inch
    gh = height - 0.62 * inch

    # Grid lines
    c.setStrokeColor(colors.Color(225/255, 228/255, 232/255))
    c.setLineWidth(0.4)
    for i in range(13):
        px = gx0 + (gw / 12.0) * i
        c.line(px, gy0, px, gy0 + gh)
    for j in range(11):
        py = gy0 + (gh / 10.0) * j
        c.line(gx0, py, gx0 + gw, py)

    c.setStrokeColor(INK)
    c.setLineWidth(0.9)
    c.rect(gx0, gy0, gw, gh, fill=0, stroke=1)

    # Percentile reference curves
    curves = [
        (colors.Color(160/255, 95/255, 130/255), [0.18, 0.36, 0.50, 0.61, 0.70, 0.77, 0.83, 0.88, 0.92, 0.95, 0.97, 0.98, 0.99], "95th"),
        (colors.Color(75/255, 135/255, 110/255), [0.14, 0.30, 0.43, 0.53, 0.61, 0.68, 0.74, 0.79, 0.83, 0.86, 0.89, 0.91, 0.93], "75th"),
        (colors.Color(85/255, 120/255, 165/255), [0.10, 0.24, 0.36, 0.45, 0.52, 0.58, 0.63, 0.68, 0.72, 0.75, 0.78, 0.80, 0.82], "50th"),
        (colors.Color(150/255, 125/255, 75/255), [0.06, 0.16, 0.25, 0.32, 0.38, 0.43, 0.47, 0.51, 0.54, 0.57, 0.59, 0.61, 0.63], "10th"),
    ]
    for col, pts, lbl in curves:
        c.setStrokeColor(col)
        c.setLineWidth(0.8)
        p = c.beginPath()
        for idx, val in enumerate(pts):
            px = gx0 + (gw / 12.0) * idx
            py = gy0 + gh * val
            if idx == 0:
                p.moveTo(px, py)
            else:
                p.lineTo(px, py)
        c.drawPath(p)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 6.2)
        c.drawString(gx0 + gw + 3, gy0 + gh * pts[-1] - 2, lbl)

    # Patient trajectory showing deceleration at 9 months
    patient_pts = [0.13, 0.29, 0.42, 0.51, 0.50, 0.44, 0.37, 0.30, 0.24, 0.19, 0.14, 0.10, 0.08]
    c.setStrokeColor(colors.Color(24/255, 58/255, 92/255))
    c.setLineWidth(1.6)
    p2 = c.beginPath()
    for idx, val in enumerate(patient_pts):
        px = gx0 + (gw / 12.0) * idx
        py = gy0 + gh * val
        if idx == 0:
            p2.moveTo(px, py)
        else:
            p2.lineTo(px, py)
    c.drawPath(p2)
    c.setFillColor(colors.Color(24/255, 58/255, 92/255))
    for idx, val in enumerate(patient_pts):
        c.circle(gx0 + (gw / 12.0) * idx, gy0 + gh * val, 2.2, fill=1, stroke=0)

    # Red callout arrow at point of deceleration (month 9 -> idx 3)
    dec_x = gx0 + (gw / 12.0) * 3
    dec_y = gy0 + gh * patient_pts[3]
    c.setStrokeColor(colors.Color(185/255, 42/255, 38/255))
    c.setLineWidth(1.4)
    c.line(dec_x, dec_y - 0.45 * inch, dec_x, dec_y - 0.06 * inch)
    c.setFillColor(colors.Color(185/255, 42/255, 38/255))
    c.setFont("Helvetica-Bold", 7.2)
    c.drawCentredString(dec_x, dec_y - 0.58 * inch, "point of")
    c.drawCentredString(dec_x, dec_y - 0.69 * inch, "deceleration")

    # Axis labels
    c.setFillColor(INK)
    c.setFont("Helvetica", 7.0)
    months = ["0", "3", "6", "9", "12", "15", "18", "21", "24", "27", "30", "33", "36"]
    for idx, m_lbl in enumerate(months):
        c.drawCentredString(gx0 + (gw / 12.0) * idx, gy0 - 0.14 * inch, m_lbl)
    c.setFont("Helvetica-Bold", 7.5)
    c.drawCentredString(gx0 + gw / 2, gy0 - 0.30 * inch, "Age (Months)")
    c.saveState()
    c.translate(x + 0.18 * inch, gy0 + gh / 2)
    c.rotate(90)
    c.drawCentredString(0, 0, "Weight / Length Percentile")
    c.restoreState()
    c.restoreState()


def render_pdf_book(pdf_path, toc_map=None):
    """Two-pass renderer: pass 1 collects exact page numbers for TOC; pass 2 writes final PDF."""
    is_dry = toc_map is None
    if is_dry:
        toc_map = {}

    c = canvas.Canvas(pdf_path, pagesize=(W, H))
    c.setTitle("Pediatric Textbook of Rare Diseases Diagnosis 2026-2027")
    c.setAuthor("Md Moinul Islam")

    # PAGE 1: Academic Title Page
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(MUTED)
    c.drawCentredString(W / 2, H - 1.45 * inch, "2026–2027 CLINICAL REFERENCE EDITION")
    c.setFillColor(INK)
    c.setFont("Times-Bold", 24)
    c.drawCentredString(W / 2, H - 2.35 * inch, "PEDIATRIC TEXTBOOK OF")
    c.drawCentredString(W / 2, H - 2.75 * inch, "RARE DISEASES DIAGNOSIS")
    c.setFont("Times-BoldItalic", 13)
    c.setFillColor(colors.Color(168/255, 72/255, 52/255))
    c.drawCentredString(W / 2, H - 3.25 * inch, "The Phenotype Gateway System")
    c.setStrokeColor(INK)
    c.setLineWidth(1.0)
    c.line(2.0 * inch, H - 3.55 * inch, W - 2.0 * inch, H - 3.55 * inch)
    c.setFillColor(INK)
    c.setFont("Times-Roman", 11.5)
    c.drawCentredString(W / 2, H - 3.95 * inch, "Evidence-Based Approaches to Multisystem Phenotyping, Genomic Testing,")
    c.drawCentredString(W / 2, H - 4.18 * inch, "and Clinical Decision-Making for Child Health Clinicians")

    c.setFont("Times-Bold", 14)
    c.drawCentredString(W / 2, 3.15 * inch, "Md Moinul Islam")
    c.setFont("Times-Roman", 10)
    c.setFillColor(MUTED)
    c.drawCentredString(W / 2, 2.85 * inch, "Department of Clinical & Computational Medicine")
    c.drawCentredString(W / 2, 1.45 * inch, "Academic Medical Press • Printed in the United States of America")
    c.showPage()

    # PAGE 2: Copyright & Medical Disclaimer (Matching reference screenshot)
    page_num = 2
    draw_chrome(c, page_num)
    y = TOP_Y
    c.setFillColor(INK)
    c.setFont("Times-Bold", 12)
    c.drawString(MARGIN, y, "Copyright © 2026 Md Moinul Islam. All rights reserved.")
    y -= 0.30 * inch

    disclaimers = [
        ("Standard Copyright Notice",
         "No part of this publication may be reproduced, distributed, stored in a retrieval system, or transmitted in any form or by any means — including electronic, mechanical, photocopying, recording, scanning, or otherwise — without the prior written permission of the publisher, except for brief quotations embodied in critical reviews and certain other noncommercial uses as expressly permitted by applicable copyright law."),
        ("Trademark Disclaimer",
         "All brand names, product names, drug names, certification names, and registered trademarks mentioned in this textbook are the property of their respective owners. Their use in this publication does not imply endorsement, affiliation, or sponsorship by the trademark owner, nor does it imply that the trademark owner has reviewed, approved, or is in any way associated with this work."),
        ("Medical Disclaimer",
         "This textbook is intended solely for educational and informational purposes and is designed to support the continuing professional development of licensed healthcare providers. The clinical content presented herein reflects information believed to be accurate and current at the time of publication; however, medicine evolves rapidly, and readers are advised that new research findings, updated clinical practice guidelines, and revised regulatory approvals may alter or supersede information contained in this work after its publication date.\n\nNothing in this publication constitutes medical advice, clinical guidance specific to any individual patient, or a substitute for the independent professional judgment of a licensed and qualified healthcare provider. No clinician-patient relationship is established, implied, or intended by the use of this textbook or any portion thereof. All clinical decisions, including but not limited to diagnosis, therapeutic selection, drug dosing, and patient monitoring, must be individualized based on thorough and direct assessment of the patient.")
    ]
    for title_d, body_d in disclaimers:
        if title_d != "Standard Copyright Notice":
            c.setFont("Times-Bold", 10.2)
            c.drawString(MARGIN, y, title_d)
            y -= 0.22 * inch
        for para in body_d.split("\n\n"):
            lines = simpleSplit(para, "Times-Roman", 9.8, CONTENT_W)
            c.setFont("Times-Roman", 9.8)
            for ln in lines:
                c.drawString(MARGIN, y, ln)
                y -= 0.19 * inch
            y -= 0.10 * inch
    c.showPage()
    page_num += 1

    # PAGES 3-6: TABLE OF CONTENTS (4 dedicated pages with dotted leaders)
    toc_pages_count = 4
    toc_entries = [("PREFACE", "preface", True)]
    for ch in ALL_CHAPTERS:
        toc_entries.append((f"CHAPTER {ch['num']}: {ch['title'].upper()}", f"ch_{ch['num']}", True))
        for s_idx, sec in enumerate(ch["sections"]):
            toc_entries.append((sec["heading"], f"ch_{ch['num']}_s_{s_idx}", False))

    entries_per_toc_page = 24
    for tp in range(toc_pages_count):
        draw_chrome(c, page_num)
        y = TOP_Y
        if tp == 0:
            c.setFillColor(INK)
            c.setFont("Times-Bold", 16)
            c.drawCentredString(W / 2, y, "TABLE OF CONTENTS")
            c.setLineWidth(1.0)
            c.line(MARGIN, y - 0.14 * inch, W - MARGIN, y - 0.14 * inch)
            y -= 0.42 * inch

        chunk = toc_entries[tp * entries_per_toc_page : (tp + 1) * entries_per_toc_page]
        for label, key, is_major in chunk:
            pg_str = str(toc_map.get(key, 8))
            if is_major:
                y -= 0.06 * inch
                c.setFont("Times-Bold", 9.6)
                c.setFillColor(INK)
                x_txt = MARGIN
            else:
                c.setFont("Times-Roman", 9.3)
                c.setFillColor(INK)
                x_txt = MARGIN + 0.24 * inch

            max_lbl_w = CONTENT_W - (0.65 * inch if is_major else 0.90 * inch)
            wrapped_lbl = simpleSplit(label, "Times-Bold" if is_major else "Times-Roman", 9.5, max_lbl_w)
            for w_i, w_line in enumerate(wrapped_lbl):
                c.drawString(x_txt, y, w_line)
                if w_i == len(wrapped_lbl) - 1:
                    txt_w = c.stringWidth(w_line, "Times-Bold" if is_major else "Times-Roman", 9.5)
                    pg_w = c.stringWidth(pg_str, "Times-Bold" if is_major else "Times-Roman", 9.5)
                    dots_start = x_txt + txt_w + 4
                    dots_end = W - MARGIN - pg_w - 4
                    if dots_end > dots_start + 8:
                        dot_unit = c.stringWidth(".", "Times-Roman", 9.0)
                        num_dots = int((dots_end - dots_start) / dot_unit)
                        c.setFont("Times-Roman", 9.0)
                        c.drawString(dots_start, y, "." * num_dots)
                    c.setFont("Times-Bold" if is_major else "Times-Roman", 9.5)
                    c.drawRightString(W - MARGIN, y, pg_str)
                y -= 0.24 * inch
        c.showPage()
        page_num += 1

    # PAGE 7: PREFACE
    toc_map["preface"] = page_num
    draw_chrome(c, page_num)
    y = TOP_Y
    c.setFillColor(INK)
    c.setFont("Times-Bold", 18)
    c.drawCentredString(W / 2, y, "PREFACE")
    c.setLineWidth(1.0)
    c.line(MARGIN, y - 0.16 * inch, W - MARGIN, y - 0.16 * inch)
    y -= 0.45 * inch

    preface_paras = [
        "Roughly one child in twenty to thirty carries a rare disease, seventy percent of these conditions begin in childhood, and the median interval to diagnosis still runs four to seven years. This textbook is built for the moment that interval begins: a child with unexplained findings and no name attached to them.",
        "Twelve comprehensive chapters run the clinical field backward from the bedside presentation rather than forward from an alphabetical catalog of obscure syndromes. Covering consensus red-flag gateways, standardized Human Phenotype Ontology (HPO) documentation, three-generation pedigree architecture, newborn screening thresholds, first-tier biochemical workups, chromosomal microarray, and trio genome sequencing, every chapter equips child health clinicians with concrete diagnostic pathways.",
        "Every chapter opens with structured Learning Objectives and concludes with a Clinical Synthesis and Key Concepts summary—bridging bedside observation with modern genomic precision. — Md Moinul Islam"
    ]
    for p_txt in preface_paras:
        lines = simpleSplit(p_txt, "Times-Roman", 10.5, CONTENT_W)
        c.setFont("Times-Roman", 10.5)
        for ln in lines:
            c.drawString(MARGIN, y, ln)
            y -= 0.21 * inch
        y -= 0.16 * inch
    c.showPage()
    page_num += 1

    # CHAPTERS 1 TO 12
    def ensure_space(needed_h, cur_y, cur_pg):
        if cur_y - needed_h < BOT_Y:
            c.showPage()
            cur_pg += 1
            draw_chrome(c, cur_pg)
            return TOP_Y, cur_pg
        return cur_y, cur_pg

    for ch in ALL_CHAPTERS:
        # Always start each chapter on a fresh page
        toc_map[f"ch_{ch['num']}"] = page_num
        draw_chrome(c, page_num)
        y = TOP_Y

        # Centered Bold Chapter Title + Horizontal Rule (Matching Figure 18 screenshot)
        c.setFillColor(INK)
        c.setFont("Times-Bold", 17)
        title_lines = simpleSplit(f"CHAPTER {ch['num']}: {ch['title'].upper()}", "Times-Bold", 17, CONTENT_W)
        for tl in title_lines:
            c.drawCentredString(W / 2, y, tl)
            y -= 0.28 * inch
        c.setLineWidth(1.0)
        c.line(MARGIN, y + 0.06 * inch, W - MARGIN, y + 0.06 * inch)
        y -= 0.22 * inch

        # Learning Objectives Box
        c.setFont("Times-Bold", 10.5)
        c.drawString(MARGIN, y, "Learning Objectives")
        y -= 0.22 * inch
        for idx_o, obj in enumerate(ch["objectives"], 1):
            obj_lines = simpleSplit(f"{idx_o}.  {obj}", "Times-Roman", 10.0, CONTENT_W - 0.25 * inch)
            y, page_num = ensure_space(len(obj_lines) * 0.19 * inch + 0.08 * inch, y, page_num)
            c.setFont("Times-Roman", 10.0)
            for ol in obj_lines:
                c.drawString(MARGIN + 0.20 * inch, y, ol)
                y -= 0.19 * inch
        y -= 0.16 * inch

        # Intro paragraphs
        for ip in ch["intro"]:
            p_lines = simpleSplit(ip, "Times-Roman", 10.2, CONTENT_W)
            y, page_num = ensure_space(len(p_lines) * 0.195 * inch + 0.12 * inch, y, page_num)
            c.setFont("Times-Roman", 10.2)
            for pl in p_lines:
                c.drawString(MARGIN, y, pl)
                y -= 0.195 * inch
            y -= 0.12 * inch

        # Sections
        for s_idx, sec in enumerate(ch["sections"]):
            y, page_num = ensure_space(0.85 * inch, y, page_num)
            toc_map[f"ch_{ch['num']}_s_{s_idx}"] = page_num

            if sec.get("shaded", False):
                c.setFillColor(SHADE_BAR)
                c.rect(MARGIN, y - 0.06 * inch, CONTENT_W, 0.24 * inch, fill=1, stroke=0)
                c.setFillColor(INK)
                c.setFont("Times-Bold", 10.8)
                c.drawString(MARGIN + 0.06 * inch, y, sec["heading"])
                y -= 0.30 * inch
            else:
                y -= 0.06 * inch
                c.setFillColor(INK)
                c.setFont("Times-Bold", 11.2)
                c.drawString(MARGIN, y, sec["heading"])
                y -= 0.24 * inch

            for bp in sec["paragraphs"]:
                if bp.startswith("KEY POINT:"):
                    kp_lines = simpleSplit(bp, "Times-Roman", 10.0, CONTENT_W)
                    y, page_num = ensure_space(len(kp_lines) * 0.195 * inch + 0.14 * inch, y, page_num)
                    c.setFont("Times-Bold", 10.0)
                    c.drawString(MARGIN, y, "KEY POINT:")
                    c.setFont("Times-Roman", 10.0)
                    first_rest = kp_lines[0].replace("KEY POINT:", "").strip()
                    c.drawString(MARGIN + c.stringWidth("KEY POINT: ", "Times-Bold", 10.0), y, first_rest)
                    y -= 0.195 * inch
                    for kl in kp_lines[1:]:
                        c.drawString(MARGIN, y, kl)
                        y -= 0.195 * inch
                    y -= 0.12 * inch
                else:
                    b_lines = simpleSplit(bp, "Times-Roman", 10.2, CONTENT_W)
                    y, page_num = ensure_space(len(b_lines) * 0.195 * inch + 0.12 * inch, y, page_num)
                    c.setFont("Times-Roman", 10.2)
                    for bl in b_lines:
                        c.drawString(MARGIN, y, bl)
                        y -= 0.195 * inch
                    y -= 0.12 * inch

            # Optional Clinical Figure (Realistic image if uploaded, or crisp clinical growth chart)
            if "figure" in sec:
                fig = sec["figure"]
                fig_h = 2.65 * inch
                y, page_num = ensure_space(fig_h + 0.45 * inch, y, page_num)
                img_file = fig.get("file", "")
                if img_file and os.path.exists(img_file):
                    clean_fig = f"output/_clean_{os.path.basename(img_file)}.png"
                    with Image.open(img_file) as im:
                        im.convert("RGB").save(clean_fig, format="PNG")
                    c.drawImage(clean_fig, MARGIN + 0.35 * inch, y - fig_h, width=CONTENT_W - 0.70 * inch, height=fig_h, preserveAspectRatio=True, anchor='c')
                else:
                    draw_clinical_growth_chart(c, MARGIN + 0.35 * inch, y, CONTENT_W - 0.70 * inch, fig_h)
                y -= fig_h + 0.16 * inch
                c.setFont("Times-Bold", 9.0)
                c.setFillColor(INK)
                c.drawCentredString(W / 2, y, fig["caption"])
                y -= 0.26 * inch

            # Optional Structured Clinical Table (Matching reference Figure 1.2 page)
            if "table" in sec:
                tbl = sec["table"]
                headers = tbl["headers"]
                rows = tbl["rows"]
                col_ws = [CONTENT_W * w_ratio for w_ratio in tbl["widths"]]
                y, page_num = ensure_space(0.35 * inch + len(rows) * 0.48 * inch, y, page_num)

                # Table Header
                c.setFillColor(TBL_HEAD)
                c.rect(MARGIN, y - 0.26 * inch, CONTENT_W, 0.26 * inch, fill=1, stroke=0)
                c.setFillColor(colors.white)
                c.setFont("Times-Bold", 9.2)
                cx = MARGIN
                for h_txt, cw in zip(headers, col_ws):
                    c.drawString(cx + 0.08 * inch, y - 0.18 * inch, h_txt)
                    cx += cw
                y -= 0.26 * inch

                for r_i, row in enumerate(rows):
                    # Calculate dynamic row height
                    cell_lines = [simpleSplit(cell, "Times-Roman", 9.2, cw - 0.16 * inch) for cell, cw in zip(row, col_ws)]
                    max_l = max(len(cl) for cl in cell_lines)
                    rh = max(0.30 * inch, max_l * 0.17 * inch + 0.12 * inch)
                    y, page_num = ensure_space(rh + 0.05 * inch, y, page_num)
                    c.setFillColor(ROW_ALT if r_i % 2 == 1 else colors.white)
                    c.setStrokeColor(LINE_GRAY)
                    c.setLineWidth(0.5)
                    c.rect(MARGIN, y - rh, CONTENT_W, rh, fill=1, stroke=1)
                    c.setFillColor(INK)
                    c.setFont("Times-Roman", 9.2)
                    cx = MARGIN
                    for cl, cw in zip(cell_lines, col_ws):
                        ty = y - 0.17 * inch
                        for ln in cl:
                            c.drawString(cx + 0.08 * inch, ty, ln)
                            ty -= 0.17 * inch
                        cx += cw
                    y -= rh
                y -= 0.20 * inch

        c.showPage()
        page_num += 1

    # Ensure even total page count (KDP standard)
    total_pages = page_num - 1
    if total_pages % 2 == 1:
        draw_chrome(c, page_num)
        c.setFont("Times-Italic", 10)
        c.setFillColor(MUTED)
        c.drawCentredString(W / 2, H / 2, "Notes & Clinical Reference Log")
        c.showPage()
        total_pages = page_num

    if not is_dry:
        c.save()
    return total_pages, toc_map


def build_cover(pdf_path, pages):
    trim_w = 8.5 * inch
    trim_h = 11.0 * inch
    bleed = 0.125 * inch
    spine_w = round(pages * 0.002252, 4) * inch
    total_w = round(bleed + trim_w + spine_w + trim_w + bleed, 4)
    total_h = round(bleed + trim_h + bleed, 4)

    c = canvas.Canvas(pdf_path, pagesize=(total_w, total_h))
    c.setTitle("Pediatric Textbook of Rare Diseases Diagnosis — Cover")

    c.setFillColor(TEAL_BG)
    c.rect(0, 0, total_w, total_h, fill=1, stroke=0)

    back_x0 = bleed
    spine_x0 = bleed + trim_w
    front_x0 = spine_x0 + spine_w

    c.setFillColor(TEAL_DARK)
    c.rect(spine_x0, 0, spine_w, total_h, fill=1, stroke=0)

    # Front Cover Image
    for candidate in ("front_cover.jpg", "front_cover.jpeg", "front_cover.png"):
        if os.path.exists(candidate):
            clean_png = "output/_clean_front_cover.png"
            with Image.open(candidate) as im:
                im.convert("RGB").save(clean_png, format="PNG")
            c.drawImage(clean_png, front_x0, 0, width=trim_w + bleed, height=total_h, preserveAspectRatio=False)
            break

    # Back Cover Clinical Synopsis (Safe margins, clean bottom-right for KDP ISBN barcode)
    bx = back_x0 + 0.85 * inch
    bw = trim_w - 1.70 * inch
    by = bleed + trim_h - 1.15 * inch

    c.setFillColor(CORAL_ACCENT)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(bx, by, "THE PHENOTYPE GATEWAY SYSTEM • 2026–2027 EDITION")
    by -= 0.34 * inch

    c.setFillColor(colors.white)
    c.setFont("Times-Bold", 18)
    c.drawString(bx, by, "Reach the Diagnosis Before the Window Closes.")
    by -= 0.34 * inch

    back_paras = [
        "Roughly one child in twenty to thirty carries a rare disease, seventy percent of these conditions begin in childhood, and the median interval to diagnosis still runs four to seven years. This textbook is built for the moment that interval begins: a child with unexplained findings and no name attached to them.",
        "Twelve structured clinical chapters guide child health clinicians backward from bedside presentation to molecular precision—covering consensus red-flag gateways, standardized HPO phenotyping, three-generation pedigree architecture, newborn screening thresholds, biochemical workups, and exome/genome sequencing."
    ]
    for bp in back_paras:
        lines = simpleSplit(bp, "Times-Roman", 10.5, bw)
        c.setFont("Times-Roman", 10.5)
        for ln in lines:
            c.drawString(bx, by, ln)
            by -= 0.21 * inch
        by -= 0.14 * inch

    c.setFillColor(CORAL_ACCENT)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawString(bx, by, "WHAT THIS CLINICAL REFERENCE EQUIPS YOU TO DO:")
    by -= 0.26 * inch
    bullets = [
        "• Apply consensus red-flag gateways to undifferentiated multisystem illness",
        "• Document dysmorphology and growth trajectories in standardized HPO ontology terms",
        "• Interpret first-tier metabolic panels, chromosomal microarrays, and trio genome reports",
        "• Execute actionable bedside steps before treatment when acute decompensation strikes"
    ]
    c.setFillColor(colors.white)
    c.setFont("Times-Roman", 10.2)
    for b in bullets:
        c.drawString(bx + 0.10 * inch, by, b)
        by -= 0.24 * inch

    c.save()


def build_epub(epub_path):
    """Generates clean, Kindle-ready Reflowable EPUB with cover and full TOC"""
    book = epub.EpubBook()
    book.set_identifier("pediatric-rare-diseases-2026-moinul")
    book.set_title("Pediatric Textbook of Rare Diseases Diagnosis 2026-2027")
    book.set_language("en")
    book.add_author("Md Moinul Islam")

    if os.path.exists("output/_clean_front_cover.png"):
        with open("output/_clean_front_cover.png", "rb") as f:
            book.set_cover("cover.png", f.read())

    style = epub.EpubItem(
        uid="style_nav",
        file_name="style/nav.css",
        media_type="text/css",
        content=b"""
        body { font-family: Georgia, serif; line-height: 1.55; margin: 5%; color: #181a1c; }
        h1 { text-align: center; font-size: 1.4em; border-bottom: 1px solid #333; padding-bottom: 6px; }
        h2 { font-size: 1.15em; margin-top: 1.2em; color: #123440; }
        .shaded { background-color: #e4e6e8; padding: 6px 10px; font-weight: bold; }
        .obj-box { background-color: #f4f6f7; padding: 10px 14px; border-left: 3px solid #123440; margin-bottom: 14px; }
        table { width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 0.92em; }
        th { background-color: #1c1e20; color: #fff; text-align: left; padding: 6px; }
        td { border: 1px solid #999; padding: 6px; vertical-align: top; }
        """
    )
    book.add_item(style)

    spine_items = ["nav"]
    toc_links = []

    # Copyright & Preface Chapter
    c_intro = epub.EpubHtml(title="Copyright & Preface", file_name="preface.xhtml", lang="en")
    c_intro.add_item(style)
    c_intro.content = """
    <h1>PEDIATRIC TEXTBOOK OF RARE DISEASES DIAGNOSIS (2026–2027)</h1>
    <p><strong>The Phenotype Gateway System</strong><br/>By Md Moinul Islam</p>
    <p><em>Copyright &copy; 2026 Md Moinul Islam. All rights reserved.</em></p>
    <h2>Medical Disclaimer</h2>
    <p>This textbook is intended solely for educational and informational purposes and is designed to support the continuing professional development of licensed healthcare providers. Nothing in this publication constitutes medical advice or a substitute for independent clinical judgment.</p>
    <h2>Preface</h2>
    <p>Roughly one child in twenty to thirty carries a rare disease, seventy percent of these conditions begin in childhood, and the median interval to diagnosis still runs four to seven years. This textbook equips child health clinicians with structured diagnostic gateways from bedside presentation to genomic confirmation.</p>
    """
    book.add_item(c_intro)
    spine_items.append(c_intro)
    toc_links.append(c_intro)

    for ch in ALL_CHAPTERS:
        ch_html = epub.EpubHtml(
            title=f"Chapter {ch['num']}: {ch['title']}",
            file_name=f"chapter_{ch['num']}.xhtml",
            lang="en"
        )
        ch_html.add_item(style)
        parts = [f"<h1>CHAPTER {ch['num']}: {ch['title'].upper()}</h1>"]
        parts.append("<div class='obj-box'><strong>Learning Objectives</strong><ol>")
        for obj in ch["objectives"]:
            parts.append(f"<li>{obj}</li>")
        parts.append("</ol></div>")

        for ip in ch["intro"]:
            parts.append(f"<p>{ip}</p>")

        for sec in ch["sections"]:
            cls = " class='shaded'" if sec.get("shaded") else ""
            parts.append(f"<h2{cls}>{sec['heading']}</h2>")
            for bp in sec["paragraphs"]:
                if bp.startswith("KEY POINT:"):
                    rest = bp.replace("KEY POINT:", "").strip()
                    parts.append(f"<p><strong>KEY POINT:</strong> {rest}</p>")
                else:
                    parts.append(f"<p>{bp}</p>")
            if "table" in sec:
                tbl = sec["table"]
                parts.append("<table><thead><tr>")
                for h in tbl["headers"]:
                    parts.append(f"<th>{h}</th>")
                parts.append("</tr></thead><tbody>")
                for r in tbl["rows"]:
                    parts.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in r) + "</tr>")
                parts.append("</tbody></table>")

        ch_html.content = "\n".join(parts)
        book.add_item(ch_html)
        spine_items.append(ch_html)
        toc_links.append(ch_html)

    book.toc = tuple(toc_links)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = spine_items
    epub.write_epub(epub_path, book)


if __name__ == "__main__":
    _, exact_toc = render_pdf_book("output/Pediatric_Textbook_Interior.pdf", toc_map=None)
    final_pages, _ = render_pdf_book("output/Pediatric_Textbook_Interior.pdf", toc_map=exact_toc)
    build_cover("output/Pediatric_Textbook_Cover.pdf", pages=final_pages)
    build_epub("output/Pediatric_Textbook_eBook.epub")
    print(f"SUCCESS: Built {final_pages}-page Interior PDF, Wraparound Cover PDF, and Kindle EPUB!")
