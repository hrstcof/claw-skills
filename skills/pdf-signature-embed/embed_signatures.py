# -*- coding: utf-8 -*-
"""
pdf-signature-embed —— 从扫描型「电子签名页」PDF 提取手写签名，
按行嵌入文本型「申报书」PDF 的对应空白单元格，其余内容不变，输出新文件。

依赖: fitz(PyMuPDF) / numpy / scipy.ndimage / PIL  (受管 Python 3.12.10 系统版已装)

用法:
    python embed_signatures.py --form 申报书.pdf --sig 电子签名页.pdf --out 输出.pdf

说明:
    ROW_BOUNDS_*/COL_X_* 等坐标在本脚本中是「南京市概念验证中心申报书」示例值。
    换其他文档时务必先用 detect_grid_lines() 重新检测真实表格线，不要套用线性映射。
"""
import argparse
import fitz
import numpy as np
from PIL import Image
import io, os
from scipy import ndimage


# ====================== 文档专属坐标（示例，须按文档重测） ======================
# 扫描图: 表格行真实边界(像素y) 与 签名列x范围(表格竖线内侧)
ROW_BOUNDS_SCAN = {
    1: [316, 691, 1069, 1643, 1840, 2037, 2232],
    2: [209, 353, 498, 690, 882],
}
COL_X_SCAN = {1: (1246, 1435), 2: (1296, 1490)}

# 申报书: 表格行边界(pt) 与 签名列x范围
ROW_BOUNDS_FORM = {
    1: [166.4, 291.7, 417.0, 589.1, 652.0, 714.9, 762.1],
    2: [101.1, 148.4, 195.7, 258.6, 321.5],
}
COL_X_FORM = (453.3, 527.2)

ROWS = {
    1: ["王胜先", "陈洲文", "张潇", "晁琦", "范国华", "吴昊"],
    2: ["谢信亮", "刘承禄", "戴祖明", "林晨"],
}
# 额外水平偏移(pt, 正=右移 负=左移) —— 按用户反馈微调单签
SHIFT_X = {
    (2, "戴祖明"): -3.0,
}


# ====================== 网格线检测（换文档时调用） ======================
def detect_grid_lines(pdf_sig, page_num, dpi=200):
    """渲染扫描页为图像，检测水平线(行边界)与竖线(列边界)。返回 (row_bounds_px, col_x_px)。"""
    doc = fitz.open(pdf_sig)
    page = doc[page_num - 1]
    img = None
    for info in page.get_images(full=True):
        pix = fitz.Pixmap(doc, info[0])
        if pix.n - pix.alpha >= 4:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        break
    doc.close()
    if img is None:
        raise RuntimeError(f"第 {page_num} 页无内嵌图像")
    gray = np.array(img.convert("L"))
    h, w = gray.shape
    binary = (gray < 170).astype(np.uint8)
    # 水平线(暗像素行 > 宽度50%)
    row_dark = binary.sum(axis=1)
    hlines = [y for y in range(h) if row_dark[y] > w * 0.5]
    # 竖线(暗像素列 > 高度45%)
    col_dark = binary.sum(axis=0)
    vlines = [x for x in range(w) if col_dark[x] > h * 0.45]
    # 合并相邻(间距<10)的线为一个边界
    def merge(lines, gap=10):
        if not lines:
            return []
        out = [lines[0]]
        for v in lines[1:]:
            if v - out[-1] <= gap:
                out[-1] = (out[-1] + v) // 2
            else:
                out.append(v)
        return out
    return merge(hlines), merge(vlines), img


# ====================== 签名提取 + 净化 ======================
def extract_sig(img, x0, x1, y0, y1, pad_x=0, pad_y=10):
    """提取单元格内签名, 返回 (PNG字节, 签名绝对像素y范围, 行像素范围)。"""
    c_x0 = max(0, x0 + pad_x); c_x1 = min(img.width, x1 - pad_x)
    c_y0 = max(0, y0 + pad_y); c_y1 = min(img.height, y1 - pad_y)
    cropped = img.crop((c_x0, c_y0, c_x1, c_y1))
    gray = np.array(cropped.convert("L"))
    h, w = gray.shape
    binary = (gray < 170).astype(np.uint8)

    # 裁剪窗口左右边缘若仍含表格竖线, 移除
    col_dark0 = binary.sum(axis=0)
    for cx in range(min(6, w)):
        if col_dark0[cx] > h * 0.45:
            binary[:, cx] = 0
    for cx in range(max(0, w - 6), w):
        if col_dark0[cx] > h * 0.45:
            binary[:, cx] = 0
    # 残留横线/竖线清除
    row_dark = binary.sum(axis=1)
    binary[row_dark > w * 0.45, :] = 0
    col_dark = binary.sum(axis=0)
    binary[:, col_dark > h * 0.45] = 0
    # 连通域去噪
    labeled, num = ndimage.label(binary > 0)
    if num == 0:
        return None
    sizes = ndimage.sum(binary > 0, labeled, range(1, num + 1))
    keep = np.zeros_like(binary)
    for i, s in enumerate(sizes):
        if s >= 15:
            keep[labeled == i + 1] = 1
    ys, xs = np.where(keep > 0)
    if len(ys) == 0:
        return None
    # 主体行过滤: 截取最长连续笔迹段, 剔除稀疏噪点前缀/后缀
    row_dark2 = keep.sum(axis=1)
    max_row = int(row_dark2.max()) if row_dark2.max() > 0 else 1
    thr_row = max(3, int(max_row * 0.05))
    body_rows = row_dark2 >= thr_row
    segs, start = [], None
    for yy in range(h):
        if body_rows[yy] and start is None:
            start = yy
        elif not body_rows[yy] and start is not None:
            segs.append((start, yy - 1)); start = None
    if start is not None:
        segs.append((start, h - 1))
    if not segs:
        return None
    merged = [segs[0]]
    for s in segs[1:]:
        if s[0] - merged[-1][1] < 60:
            merged[-1] = (merged[-1][0], s[1])
        else:
            merged.append(s)
    main = max(merged, key=lambda s: s[1] - s[0])
    keep[:main[0], :] = 0
    keep[main[1] + 1:, :] = 0

    ys, xs = np.where(keep > 0)
    if len(ys) == 0:
        return None
    m = 6
    min_y, max_y, min_x, max_x = ys.min(), ys.max(), xs.min(), xs.max()
    box = (max(0, min_x - m), max(0, min_y - m),
           min(w, max_x + m + 1), min(h, max_y + m + 1))
    sig_bin = keep[box[1]:box[3], box[0]:box[2]]
    sh, sw = sig_bin.shape
    rgba = np.zeros((sh, sw, 4), dtype=np.uint8)
    rgba[:, :, 3] = sig_bin * 255
    out = Image.fromarray(rgba, mode="RGBA")
    buf = io.BytesIO(); out.save(buf, format="PNG")
    return buf.getvalue(), (c_y0 + box[1], c_y0 + box[3]), (y0, y1)


# ====================== 主流程 ======================
def main(form_pdf, sig_pdf, out_pdf):
    # 1. 提取签名
    sig_doc = fitz.open(sig_pdf)
    sig_imgs = {}
    for p in [1, 2]:
        page = sig_doc[p - 1]
        for info in page.get_images(full=True):
            pix = fitz.Pixmap(sig_doc, info[0])
            if pix.n - pix.alpha >= 4:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            sig_imgs[p] = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            break
    sig_doc.close()

    sig_data = {}
    for p in [1, 2]:
        img = sig_imgs[p]; x0, x1 = COL_X_SCAN[p]; bounds = ROW_BOUNDS_SCAN[p]
        for i, name in enumerate(ROWS[p]):
            res = extract_sig(img, x0, x1, bounds[i], bounds[i + 1])
            if res:
                sig_data[(p, name)] = res
                print(f"  签名页{p} {name}: y={res[1][0]}-{res[1][1]}")

    # 2. 嵌入申报书
    form_doc = fitz.open(form_pdf)
    col_w_form = COL_X_FORM[1] - COL_X_FORM[0]
    for p in [1, 2]:
        page = form_doc[p - 1]; bounds = ROW_BOUNDS_FORM[p]
        x0_f, x1_f = COL_X_FORM
        for i, name in enumerate(ROWS[p]):
            if (p, name) not in sig_data:
                print(f"  !! {name}: 无签名数据"); continue
            png, (sy0, sy1), (ry0s, ry1s) = sig_data[(p, name)]
            tmp = Image.open(io.BytesIO(png)); sw, sh = tmp.size
            rel_y = (sy0 + sy1) / 2
            rel_y = (rel_y - ry0s) / (ry1s - ry0s)
            rel_y = max(0.25, min(0.75, rel_y))
            col_w_s = COL_X_SCAN[p][1] - COL_X_SCAN[p][0]
            target_w = col_w_form * (sw / col_w_s) * 0.92
            target_h = target_w * sh / sw
            row_h = bounds[i + 1] - bounds[i]
            if target_h > row_h * 0.85:
                target_h = row_h * 0.85; target_w = target_h * sw / sh
            cx = (x0_f + x1_f) / 2 + SHIFT_X.get((p, name), 0.0)
            rx0, rx1 = cx - target_w / 2, cx + target_w / 2
            cy = bounds[i] + rel_y * row_h
            ry0, ry1 = cy - target_h / 2, cy + target_h / 2
            margin = 2.5
            if ry0 < bounds[i] + margin or ry1 > bounds[i + 1] - margin:
                avail = (bounds[i + 1] - margin) - (bounds[i] + margin)
                if avail <= 0:
                    continue
                new_h = min(target_h, avail)
                ry0 = max(bounds[i] + margin, cy - new_h / 2)
                ry1 = min(bounds[i + 1] - margin, ry0 + new_h)
                if ry1 - ry0 < new_h:
                    ry0 = ry1 - new_h
                target_h = ry1 - ry0; target_w = target_h * sw / sh
                rx0, rx1 = cx - target_w / 2, cx + target_w / 2
            page.insert_image(fitz.Rect(rx0, ry0, rx1, ry1),
                              stream=png, keep_proportion=True, overlay=True)
            print(f"  嵌入{p} {name}: rect=({rx0:.1f},{ry0:.1f},{rx1:.1f},{ry1:.1f})")
    # 3. 保存(容错)
    try:
        form_doc.save(out_pdf, garbage=4, deflate=True)
    except Exception:
        out2 = out_pdf.replace(".pdf", "_new.pdf")
        form_doc.save(out2, garbage=4, deflate=True); out_pdf = out2
        print(f"原文件被占用, 已输出: {out2}")
    form_doc.close()
    print(f"完成: {out_pdf} ({os.path.getsize(out_pdf)/1024:.1f} KB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--form", required=True, help="文本型申报书 PDF")
    ap.add_argument("--sig", required=True, help="扫描型电子签名页 PDF")
    ap.add_argument("--out", required=True, help="输出 PDF 路径")
    args = ap.parse_args()
    main(args.form, args.sig, args.out)
