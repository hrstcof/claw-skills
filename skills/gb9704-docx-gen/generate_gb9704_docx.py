#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_gb9704_docx.py
生成符合 GB/T 9704-2012《党政机关公文格式》的公文 .docx。

用法:
  python generate_gb9704_docx.py --output out.docx \
      --org "XX市人民政府" \
      --title "关于进一步提升政务服务效能的通知" \
      --sendto "各区县人民政府，市政府各部门、各直属机构：" \
      --date "2026年7月24日" \
      --body body.md \
      --docno "〔2026〕12号" \
      --sign "XX市人民政府" \
      --cc "市委各部门，市人大常委会办公室，市政协办公室。" \
      --print-org "XX市人民政府办公室"

参数缺省时给出占位，便于二次编辑。注意：物理印章不会自动生成，
如需盖章请在 Word 中插入电子印章图形（标准 7.3.5：印章端正居中下压署名与日期）。
"""

import argparse
import os
import re

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.parts.hdrftr import FooterPart
from docx.text.paragraph import Paragraph
from docx.opc.constants import RELATIONSHIP_TYPE as RT

# ---------- 字号（GB/T 9704-2012 常用） ----------
SZ_4 = Pt(14)   # 四号：版记、页码
SZ_3 = Pt(16)   # 三号：正文及多数要素
SZ_2 = Pt(22)   # 二号：标题、发文机关标志

F_FANSONG = "仿宋_GB2312"    # 三号仿宋（缺则 Word 换 仿宋）
F_KAITI = "楷体_GB2312"      # 二级标题 / 签发人（缺则换 楷体）
F_HEITI = "黑体"             # 一级标题 / 密级 / 份号
F_XIAOBIAO = "方正小标宋简体"  # 标题、发文机关标志（缺则换 宋体）
F_SONG = "宋体"              # 页码（半角宋体）

RED = 'FF0000'
BLACK = '000000'


def mm(v):
    """毫米转磅(Length)，用于页边/位置微调。"""
    return Pt(v * 2.834645669)


def set_run_font(run, ascii_font, ea_font, size, color=BLACK, bold=False):
    run.font.size = size
    run.font.bold = bold
    run.font.name = ascii_font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    rfonts.set(qn('w:ascii'), ascii_font)
    rfonts.set(qn('w:hAnsi'), ascii_font)
    rfonts.set(qn('w:eastAsia'), ea_font)
    rfonts.set(qn('w:cs'), ascii_font)
    color_el = rpr.find(qn('w:color'))
    if color_el is None:
        color_el = OxmlElement('w:color')
        rpr.append(color_el)
    color_el.set(qn('w:val'), color)


def add_para(doc, text="", align=None, size=SZ_3, ea_font=F_FANSONG,
             ascii_font=F_FANSONG, color=BLACK, bold=False,
             before=0, after=0, first_indent=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.space_before = before if hasattr(before, 'pt') else Pt(before)
    pf.space_after = after if hasattr(after, 'pt') else Pt(after)
    if first_indent is not None:
        pf.first_line_indent = first_indent
    if text:
        run = p.add_run(text)
        set_run_font(run, ascii_font, ea_font, size, color, bold)
    return p


def set_bottom_border(p, color=RED, sz=24, space=0):
    """给段落加底边框（用于红色分隔线 / 版记分隔线）。sz 单位 1/8 pt。"""
    pPr = p._p.get_or_add_pPr()
    pBdr = pPr.find(qn('w:pBdr'))
    if pBdr is None:
        pBdr = OxmlElement('w:pBdr')
        pPr.append(pBdr)
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), str(sz))
    bottom.set(qn('w:space'), str(space))
    bottom.set(qn('w:color'), color)
    pBdr.append(bottom)


def setup_section(doc):
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    # 页边距：上 3.7 / 下 3.5 / 左 2.8 / 右 2.6 cm（标准 37/35/28/26 mm）
    sec.top_margin = Cm(3.7)
    sec.bottom_margin = Cm(3.5)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2.6)
    sec.header_distance = Cm(2.5)
    sec.footer_distance = Cm(2.5)
    # 文档网格：22 行 x 28 字（撑满版心）
    sectPr = sec._sectPr
    docGrid = sectPr.find(qn('w:docGrid'))
    if docGrid is None:
        docGrid = OxmlElement('w:docGrid')
        sectPr.append(docGrid)
    docGrid.set(qn('w:type'), 'line')
    docGrid.set(qn('w:line'), '580')        # ~ 22 行/版心(225mm)
    docGrid.set(qn('w:charSpace'), '316')   # ~ 28 字/行(156mm)
    # 清除由 Normal 样式带入的 linePitch，避免与网格 line 冲突导致行数失控
    if docGrid.get(qn('w:linePitch')) is not None:
        del docGrid.attrib[qn('w:linePitch')]


def setup_normal_style(doc):
    style = doc.styles['Normal']
    style.font.size = SZ_3
    style.font.name = F_FANSONG
    rpr = style.element.rPr
    rfonts = rpr.rFonts
    rfonts.set(qn('w:eastAsia'), F_FANSONG)
    rfonts.set(qn('w:ascii'), F_FANSONG)
    rfonts.set(qn('w:hAnsi'), F_FANSONG)
    pf = style.paragraph_format
    # 用单倍行距，交由文档网格(docGrid)统一约束为 22 行/版心，
    # 避免固定值字号与网格冲突导致行数失控。
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.0
    pf.space_after = Pt(0)


def add_red_header(doc, org, docno):
    # 发文机关标志：红色小标宋，居中；上边缘距版心上边缘 35mm ≈ 前间距 35mm
    add_para(doc, org + "文件", align=WD_ALIGN_PARAGRAPH.CENTER,
             size=SZ_2, ea_font=F_XIAOBIAO, ascii_font=F_XIAOBIAO,
             color=RED, bold=True, before=mm(35))
    # 发文字号：标志下空二行、居中
    p_no = add_para(doc, docno, align=WD_ALIGN_PARAGRAPH.CENTER,
                    size=SZ_3, ea_font=F_FANSONG, ascii_font=F_FANSONG)
    # 红色分隔线：发文字号下 4mm（space≈11/20pt）
    set_bottom_border(p_no, color=RED, sz=24, space=11)


def add_title(doc, title):
    # 标题：红色分隔线下空二行、2 号小标宋、居中
    add_para(doc, title, align=WD_ALIGN_PARAGRAPH.CENTER,
             size=SZ_2, ea_font=F_XIAOBIAO, ascii_font=F_XIAOBIAO,
             bold=True, before=mm(10))


def add_sendto(doc, sendto):
    add_para(doc, sendto, align=WD_ALIGN_PARAGRAPH.LEFT,
             size=SZ_3, ea_font=F_FANSONG, ascii_font=F_FANSONG, before=8)


def add_body(doc, body_text):
    indent = Cm(0.74)  # 左空二字
    for raw in body_text.split('\n'):
        line = raw.rstrip()
        if line.strip() == "":
            add_para(doc, "", after=0)
            continue
        p = add_para(doc, "", after=4)
        p.paragraph_format.first_line_indent = indent
        if re.match(r'^一[、.．]', line):
            run = p.add_run(line)
            set_run_font(run, F_HEITI, F_HEITI, SZ_3, BLACK, bold=True)
        elif re.match(r'^（一）', line):
            run = p.add_run(line)
            set_run_font(run, F_KAITI, F_KAITI, SZ_3)
        else:
            run = p.add_run(line)
            set_run_font(run, F_FANSONG, F_FANSONG, SZ_3)


def add_sign_and_date(doc, sign, date):
    add_para(doc, "", before=mm(18))  # 署名距正文约 3 空行
    add_para(doc, sign, align=WD_ALIGN_PARAGRAPH.CENTER,
             size=SZ_3, ea_font=F_FANSONG, ascii_font=F_FANSONG, after=0)
    p_date = add_para(doc, date, align=WD_ALIGN_PARAGRAPH.RIGHT,
                      size=SZ_3, ea_font=F_FANSONG, ascii_font=F_FANSONG)
    p_date.paragraph_format.right_indent = Cm(1.48)  # 右空四字


def add_version_note(doc, cc, print_org, date):
    add_para(doc, "", before=40)
    p_top = add_para(doc, "")
    set_bottom_border(p_top, BLACK, sz=18, space=1)   # 首条分隔线（粗）
    if cc:
        p_cc = add_para(doc, "抄送：" + cc, size=SZ_4,
                        ea_font=F_FANSONG, ascii_font=F_FANSONG)
        p_cc.paragraph_format.left_indent = Cm(0.74)
        p_cc.paragraph_format.right_indent = Cm(0.74)
    p_mid = add_para(doc, "")
    set_bottom_border(p_mid, BLACK, sz=12, space=1)   # 中间细线
    p_pr = doc.add_paragraph()
    p_pr.paragraph_format.left_indent = Cm(0.74)
    p_pr.paragraph_format.right_indent = Cm(0.74)
    r1 = p_pr.add_run(print_org + "印发")
    set_run_font(r1, F_FANSONG, F_FANSONG, SZ_4)
    p_pr.paragraph_format.tab_stops.add_tab_stop(Cm(15.6), WD_TAB_ALIGNMENT.RIGHT)
    p_pr.add_run("\t")
    r2 = p_pr.add_run(date + "印发")
    set_run_font(r2, F_FANSONG, F_FANSONG, SZ_4)
    set_bottom_border(p_pr, BLACK, sz=18, space=1)    # 末条分隔线（粗）


def _page_field_run(p, size, font):
    """在段落 p 内追加 '— PAGE —' 形式的一字线+页码域。"""
    pre = p.add_run("— ")
    set_run_font(pre, font, font, size)
    fb = OxmlElement('w:r'); fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'begin'); fb.append(fc)
    instr = OxmlElement('w:r'); it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = 'PAGE'; instr.append(it)
    fe = OxmlElement('w:r'); fce = OxmlElement('w:fldChar'); fce.set(qn('w:fldCharType'), 'end'); fe.append(fce)
    p._p.append(fb); p._p.append(instr); p._p.append(fe)
    post = p.add_run(" —")
    set_run_font(post, font, font, size)


def _first_para(part):
    """取 footer part 的首个段落（无则新建），返回 Paragraph 代理。"""
    elems = part.element.findall(qn('w:p'))
    if elems:
        return Paragraph(elems[0], part)
    p_elem = OxmlElement('w:p')
    part.element.append(p_elem)
    return Paragraph(p_elem, part)


def _new_rid(rels):
    import re as _re
    nums = [int(_re.sub(r'\D', '', k)) for k in rels.keys() if _re.sub(r'\D', '', k).isdigit()]
    return "rId%d" % (max(nums) + 1 if nums else 1)


def add_page_number(doc, odd_even=True):
    """页码：-N- 式，四号半角宋体。
    odd_even=True 时启用奇偶页不同：单页右空一字、双页左空一字（标准 7.5）。
    """
    settings = doc.settings.element
    if odd_even:
        even = settings.find(qn('w:evenAndOddHeaders'))
        if even is None:
            even = OxmlElement('w:evenAndOddHeaders')
            even.set(qn('w:val'), 'true')
            settings.append(even)
    # 默认（奇数）页脚
    odd_part = FooterPart.new(doc.part.package)
    rid1 = _new_rid(doc.part.rels)
    doc.part.rels.add_relationship(RT.FOOTER, odd_part, rid1)
    ref1 = OxmlElement('w:footerReference')
    ref1.set(qn('w:type'), 'default')
    ref1.set(qn('r:id'), rid1)
    doc.sections[0]._sectPr.append(ref1)
    p_odd = _first_para(odd_part)
    p_odd.alignment = WD_ALIGN_PARAGRAPH.RIGHT if odd_even else WD_ALIGN_PARAGRAPH.CENTER
    _page_field_run(p_odd, SZ_4, F_SONG)
    # 偶数页脚
    if odd_even:
        even_part = FooterPart.new(doc.part.package)
        rid2 = _new_rid(doc.part.rels)
        doc.part.rels.add_relationship(RT.FOOTER, even_part, rid2)
        ref2 = OxmlElement('w:footerReference')
        ref2.set(qn('w:type'), 'even')
        ref2.set(qn('r:id'), rid2)
        doc.sections[0]._sectPr.insert(0, ref2)
        p_even = _first_para(even_part)
        p_even.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _page_field_run(p_even, SZ_4, F_SONG)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', default='公文_GB9704.docx')
    ap.add_argument('--org', default='XX机关')
    ap.add_argument('--title', default='关于XXXX的通知')
    ap.add_argument('--sendto', default='各有关单位：')
    ap.add_argument('--docno', default='〔2026〕1号')
    ap.add_argument('--date', default='2026年7月24日')
    ap.add_argument('--body', default=None)
    ap.add_argument('--sign', default=None)
    ap.add_argument('--cc', default='')
    ap.add_argument('--print-org', default=None)
    ap.add_argument('--no-oddeven', action='store_true', help='页码不区分奇偶页')
    args = ap.parse_args()

    body_text = ""
    if args.body and os.path.exists(args.body):
        with open(args.body, 'r', encoding='utf-8') as f:
            body_text = f.read()
    else:
        body_text = ("一、提高思想认识。各单位要充分认识该项工作的重要意义，切实增强责任感和紧迫感。\n"
                     "（一）加强组织领导。成立专项工作小组，明确责任分工。\n"
                     "1. 明确时间表。逐月推进，确保按期完成。\n"
                     "（2）强化督导检查。\n"
                     "二、落实保障措施。加大资源投入，完善配套政策。")

    sign = args.sign or args.org
    print_org = args.print_org or (args.org + "办公室")

    doc = Document()
    setup_section(doc)
    setup_normal_style(doc)
    add_red_header(doc, args.org, args.docno)
    add_title(doc, args.title)
    add_sendto(doc, args.sendto)
    add_body(doc, body_text)
    add_sign_and_date(doc, sign, args.date)
    if args.cc or print_org:
        add_version_note(doc, args.cc, print_org, args.date)
    add_page_number(doc, odd_even=not args.no_oddeven)

    doc.save(args.output)
    print("已生成:", os.path.abspath(args.output))


if __name__ == '__main__':
    main()
