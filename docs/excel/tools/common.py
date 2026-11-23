"""SIer 風 Excel 設計書の共通部品（Excel 方眼紙・表紙・改訂履歴・ヘッダ枠・表・画面モック）"""
import math
import unicodedata

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins

SYSTEM_NAME = "受注管理システム"
SUBSYSTEM = "受注管理（ASP.NET Core 版）"
AUTHOR = "Claude Code"
DATE = "2026/10/25"
VERSION = "1.0"
SPLIT_VERSION = "1.1"  # 機能別に分冊した版
SPLIT_REVISION = (SPLIT_VERSION, "2026/11/02", "全体", "機能別に分冊。機能に拠らない内容は共通設計書へ移動")
MSG_VERSION = "1.2"  # メッセージ定義一覧を別冊にした版
MSG_DATE = "2026/11/23"
MSG_REF_REVISION = (MSG_VERSION, MSG_DATE, "表紙", "メッセージ ID の参照先を「メッセージ定義一覧」（共通設計書フォルダ）に変更")

FONT = "Meiryo UI"
NCOL = 64          # 方眼紙の列数
COL_W = 2.6        # 方眼 1 マスの幅（文字数）
ROW_H = 16.5

THIN = Side(style="thin", color="000000")
HAIR = Side(style="hair", color="808080")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

FILL_HEAD = PatternFill("solid", fgColor="DDEBF7")   # 表の見出し
FILL_LABEL = PatternFill("solid", fgColor="F2F2F2")  # ヘッダ枠の項目名
FILL_SEC = PatternFill("solid", fgColor="1F4E78")    # 大見出し
FILL_GRAY = PatternFill("solid", fgColor="D9D9D9")


def font(size=9, bold=False, color="000000", underline=None):
    return Font(name=FONT, size=size, bold=bold, color=color, underline=underline)


def text_width(s):
    """表示幅（全角 2、半角 1）"""
    return sum(2 if unicodedata.east_asian_width(ch) in "WFA" else 1 for ch in str(s))


def lines_needed(text, span):
    if text is None or text == "":
        return 1
    cap = max(1.0, span * COL_W * 1.15)
    return sum(max(1, math.ceil(text_width(line) / cap)) for line in str(text).split("\n"))


def new_book():
    wb = Workbook()
    wb.remove(wb.active)
    return wb


def grid_sheet(wb, title, ncol=NCOL):
    ws = wb.create_sheet(title)
    for c in range(1, ncol + 1):
        ws.column_dimensions[get_column_letter(c)].width = COL_W
    ws.sheet_format.defaultRowHeight = ROW_H
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 100
    ps = ws.page_setup
    ps.orientation = "landscape"
    ps.paperSize = ws.PAPERSIZE_A4
    ps.fitToWidth = 1
    ps.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)
    ws.print_area = f"A1:{get_column_letter(ncol)}{ws.max_row}"
    ws.oddFooter.center.text = "&P / &N"
    return ws


def put(ws, row, c1, c2, value=None, *, bold=False, fill=None, border=True, align="left",
        valign="center", wrap=True, size=9, color="000000", underline=None, r2=None):
    """方眼紙上の (row, c1)〜(r2, c2) を結合して値を書く"""
    r2 = r2 or row
    if c2 > c1 or r2 > row:
        ws.merge_cells(start_row=row, start_column=c1, end_row=r2, end_column=c2)
    cell = ws.cell(row=row, column=c1, value=value)
    cell.font = font(size, bold, color, underline)
    cell.alignment = Alignment(horizontal=align, vertical=valign, wrap_text=wrap)
    for r in range(row, r2 + 1):
        for c in range(c1, c2 + 1):
            x = ws.cell(row=r, column=c)
            if border:
                x.border = BOX
            if fill:
                x.fill = fill
    return cell


def fit_row(ws, row, cells):
    """[(text, span), ...] から行の高さを決める（結合セルは Excel が自動調整しないため）"""
    n = max(lines_needed(t, s) for t, s in cells) if cells else 1
    ws.row_dimensions[row].height = max(ROW_H, 13.5 * n + 3)


# ---------------------------------------------------------------- 定型シート

def header_block(ws, doc_name, sheet_name, date=DATE):
    """各シート先頭のヘッダ枠（2 行）。次に書ける行番号を返す"""
    lab = dict(fill=FILL_LABEL, align="center", bold=True)
    put(ws, 1, 1, 5, "システム名", **lab)
    put(ws, 1, 6, 18, SYSTEM_NAME)
    put(ws, 1, 19, 23, "ドキュメント", **lab)
    put(ws, 1, 24, 40, doc_name)
    put(ws, 1, 41, 44, "作成者", **lab)
    put(ws, 1, 45, 52, AUTHOR)
    put(ws, 1, 53, 56, "作成日", **lab)
    put(ws, 1, 57, 64, date, align="center")
    put(ws, 2, 1, 5, "サブシステム", **lab)
    put(ws, 2, 6, 18, SUBSYSTEM)
    put(ws, 2, 19, 23, "シート名", **lab)
    put(ws, 2, 24, 40, sheet_name)
    put(ws, 2, 41, 44, "更新者", **lab)
    put(ws, 2, 45, 52, "")
    put(ws, 2, 53, 56, "更新日", **lab)
    put(ws, 2, 57, 64, "", align="center")
    ws.print_title_rows = "1:2"
    ws.freeze_panes = "A4"
    return 4


def section(ws, row, title, level=1):
    if level == 1:
        put(ws, row, 1, NCOL, f"■ {title}", bold=True, fill=FILL_SEC, color="FFFFFF", border=False, size=10)
        ws.row_dimensions[row].height = 19
    else:
        put(ws, row, 1, NCOL, f"【{title}】", bold=True, border=False)
    return row + 1


def note(ws, row, text, c1=1, c2=NCOL, **kw):
    put(ws, row, c1, c2, text, border=False, **kw)
    fit_row(ws, row, [(text, c2 - c1 + 1)])
    return row + 1


def table(ws, row, cols, rows, c1=1, head_fill=FILL_HEAD, center_cols=()):
    """cols = [(見出し, 幅), ...]、rows = [[値, ...], ...]。次の行番号を返す"""
    c = c1
    for name, w in cols:
        put(ws, row, c, c + w - 1, name, bold=True, fill=head_fill, align="center")
        c += w
    fit_row(ws, row, [(n, w) for n, w in cols])
    row += 1
    for values in rows:
        c = c1
        for i, (name, w) in enumerate(cols):
            v = values[i] if i < len(values) else ""
            put(ws, row, c, c + w - 1, v, align="center" if i in center_cols else "left",
                valign="top" if len(str(v)) > 0 else "center")
            c += w
        fit_row(ws, row, [(values[i] if i < len(values) else "", w) for i, (n, w) in enumerate(cols)])
        row += 1
    return row


def scale_cols(cols, total=NCOL):
    """幅の比率から合計 total マスになるよう調整"""
    s = sum(w for _, w in cols)
    out, acc = [], 0
    for i, (n, w) in enumerate(cols):
        ww = total - acc if i == len(cols) - 1 else max(2, round(w * total / s))
        out.append((n, ww))
        acc += ww
    return out


def cover(wb, doc_name, purpose, extra=None, version=VERSION, date=DATE):
    ws = grid_sheet(wb, "表紙")
    # 押印欄
    for i, lab in enumerate(["承認", "確認", "作成"]):
        c = 46 + i * 6
        put(ws, 2, c, c + 5, lab, align="center", fill=FILL_LABEL, bold=True)
        put(ws, 3, c, c + 5, "", r2=6)
    put(ws, 12, 6, 59, SYSTEM_NAME, size=20, bold=True, align="center", border=False)
    ws.row_dimensions[12].height = 34
    put(ws, 15, 6, 59, doc_name, size=28, bold=True, align="center", border=False)
    ws.row_dimensions[15].height = 46
    for c in range(14, 52):
        ws.cell(row=16, column=c).border = Border(top=Side(style="medium"))
    put(ws, 18, 6, 59, f"第 {version} 版", size=14, align="center", border=False)
    ws.row_dimensions[18].height = 24
    info = [("システム名", SYSTEM_NAME), ("サブシステム", SUBSYSTEM), ("ドキュメント名", doc_name),
            ("版数", version), ("作成日", date), ("作成者", AUTHOR)]
    r = 22
    for k, v in info:
        put(ws, r, 18, 25, k, fill=FILL_LABEL, bold=True, align="center")
        put(ws, r, 26, 47, v)
        r += 1
    r += 1
    put(ws, r, 10, 55, "【本書の目的】", bold=True, border=False)
    r += 1
    r = note(ws, r, purpose, 10, 55)
    for t in (extra or []):
        r = note(ws, r, t, 10, 55)
    ws.print_area = f"A1:{get_column_letter(NCOL)}40"
    return ws


def history(wb, doc_name, revisions=(), created=(VERSION, DATE, "新規作成（ASP.NET Core 版のソースから作成）"), date=DATE):
    """created = 初版の (版数, 日付, 改訂内容)。revisions = 2 行目以降の (版数, 改訂日, 改訂箇所, 改訂内容)"""
    ws = grid_sheet(wb, "改訂履歴")
    r = header_block(ws, doc_name, "改訂履歴", date)
    r = section(ws, r, "改訂履歴")
    cols = [("No", 3), ("版数", 4), ("改訂日", 6), ("改訂箇所", 12), ("改訂内容", 27), ("改訂者", 6), ("承認者", 6)]
    rows = [["1", created[0], created[1], "全体", created[2], AUTHOR, ""]]
    rows += [[str(i + 2), v, d, where, what, AUTHOR, ""] for i, (v, d, where, what) in enumerate(revisions)]
    rows += [[str(i), "", "", "", "", "", ""] for i in range(len(rows) + 1, 16)]
    table(ws, r, cols, rows, center_cols=(0, 1, 2))
    return ws


def toc(wb, doc_name, entries, title="目次", date=DATE):
    """entries = [(シート名, 内容), ...]"""
    ws = grid_sheet(wb, title)
    r = header_block(ws, doc_name, title, date)
    r = section(ws, r, title)
    cols = [("No", 3), ("シート名", 18), ("内容", 43)]
    rows = [[str(i + 1), s, d] for i, (s, d) in enumerate(entries)]
    end = table(ws, r, cols, rows, center_cols=(0,))
    for i, (s, _) in enumerate(entries):
        cell = ws.cell(row=r + 1 + i, column=4)
        cell.hyperlink = f"#'{s}'!A1"
        cell.font = font(color="0563C1", underline="single")
    return ws


def finish(wb, path):
    for ws in wb.worksheets:
        if ws.title != "表紙":
            ws.print_area = f"A1:{get_column_letter(NCOL)}{ws.max_row}"
    wb.active = 0
    wb.save(path)


# ---------------------------------------------------------------- 画面モック

CIRCLED = [chr(0x2460 + i) for i in range(20)] + [chr(0x3251 + i) for i in range(15)] + [chr(0x32B1 + i) for i in range(15)]


def circled(n):
    return CIRCLED[n - 1]


class Mock:
    """方眼紙に画面イメージを描く。座標は (行, 列) をモック左上からの相対で指定"""

    BLUE = PatternFill("solid", fgColor="0D6EFD")
    GREEN = PatternFill("solid", fgColor="198754")
    NAV = PatternFill("solid", fgColor="0D6EFD")
    LIGHT = PatternFill("solid", fgColor="F8F9FA")
    THEAD = PatternFill("solid", fgColor="E9ECEF")
    OK = PatternFill("solid", fgColor="D1E7DD")
    NG = PatternFill("solid", fgColor="F8D7DA")
    BADGE = {"受注": "0D6EFD", "出荷済": "198754", "キャンセル": "6C757D"}

    def __init__(self, ws, top, height, left=2, width=NCOL - 2):
        self.ws, self.top, self.left, self.h, self.w = ws, top, left, height, width
        self.callouts = []
        for r in range(top, top + height):
            ws.row_dimensions[r].height = 17
        # 外枠（ブラウザ）
        put(ws, top, left, left + width - 1, "  ● ● ●     http://localhost:5099", fill=FILL_GRAY, size=8, color="404040")
        for r in range(top, top + height):
            ws.cell(row=r, column=left).border = Border(left=THIN, top=ws.cell(row=r, column=left).border.top,
                                                       bottom=ws.cell(row=r, column=left).border.bottom)
            cc = left + width - 1
            ws.cell(row=r, column=cc).border = Border(right=THIN, top=ws.cell(row=r, column=cc).border.top,
                                                     bottom=ws.cell(row=r, column=cc).border.bottom)
        for c in range(left, left + width):
            x = ws.cell(row=top + height - 1, column=c)
            x.border = Border(bottom=THIN, left=x.border.left, right=x.border.right)

    def _rc(self, r, c):
        return self.top + r, self.left + c

    def navbar(self, r=1):
        R, C = self._rc(r, 0)
        for c in range(C + 1, C + self.w - 1):
            self.ws.cell(row=R, column=c).fill = self.NAV
        put(self.ws, R, C + 2, C + 11, "受注管理システム", fill=self.NAV, color="FFFFFF", bold=True, border=False, size=10)
        put(self.ws, R, C + 13, C + 15, "受注", fill=self.NAV, color="E0E0E0", border=False)
        put(self.ws, R, C + 17, C + 22, "顧客マスタ", fill=self.NAV, color="E0E0E0", border=False)
        put(self.ws, R, C + 24, C + 29, "商品マスタ", fill=self.NAV, color="E0E0E0", border=False)

    def footer(self, text="受注管理システム（ASP.NET Core MVC + SQL Server + SmartSql サンプル）"):
        R, C = self._rc(self.h - 2, 0)
        for c in range(C + 1, C + self.w - 1):
            self.ws.cell(row=R, column=c).border = Border(top=HAIR)
        put(self.ws, R, C + 2, C + 40, text, border=False, size=8, color="6C757D")
        self.flush()

    def label(self, r, c, w, text, bold=False, size=9, color="000000", align="left"):
        R, C = self._rc(r, c)
        put(self.ws, R, C, C + w - 1, text, border=False, bold=bold, size=size, color=color, align=align, wrap=False)

    def title(self, r, c, text):
        self.label(r, c, 20, text, bold=True, size=13)
        self.ws.row_dimensions[self.top + r].height = 22

    def input(self, r, c, w, text="", align="left"):
        R, C = self._rc(r, c)
        put(self.ws, R, C, C + w - 1, text, align=align, wrap=False)

    def textarea(self, r, c, w, h, text=""):
        R, C = self._rc(r, c)
        put(self.ws, R, C, C + w - 1, text, r2=R + h - 1, valign="top")

    def select(self, r, c, w, text=""):
        R, C = self._rc(r, c)
        put(self.ws, R, C, C + w - 2, text, wrap=False)
        put(self.ws, R, C + w - 1, C + w - 1, "▼", align="center", size=7)

    def button(self, r, c, w, text, kind="primary"):
        R, C = self._rc(r, c)
        styles = {
            "primary": dict(fill=self.BLUE, color="FFFFFF"),
            "success": dict(fill=self.GREEN, color="FFFFFF"),
            "outline": dict(color="0D6EFD"),
            "secondary": dict(color="6C757D"),
            "danger": dict(color="DC3545"),
        }
        put(self.ws, R, C, C + w - 1, text, align="center", wrap=False, **styles[kind])

    def link(self, r, c, w, text):
        R, C = self._rc(r, c)
        put(self.ws, R, C, C + w - 1, text, border=False, color="0D6EFD", underline="single", wrap=False)

    def alert(self, r, c, w, text, ok=True):
        R, C = self._rc(r, c)
        put(self.ws, R, C, C + w - 1, text, fill=self.OK if ok else self.NG,
            color="0F5132" if ok else "842029", wrap=False)

    def badge(self, r, c, w, text):
        R, C = self._rc(r, c)
        put(self.ws, R, C, C + w - 1, text, align="center", border=False, size=8, color="FFFFFF",
            fill=PatternFill("solid", fgColor=self.BADGE.get(text, "6C757D")), wrap=False)

    def card(self, r, c, w, h):
        R, C = self._rc(r, c)
        ws = self.ws
        for rr in range(R, R + h):
            for cc in range(C, C + w):
                b = Border(left=THIN if cc == C else None, right=THIN if cc == C + w - 1 else None,
                           top=THIN if rr == R else None, bottom=THIN if rr == R + h - 1 else None)
                ws.cell(row=rr, column=cc).border = b

    def grid(self, r, c, cols, rows, foot=None, foot_col=None):
        """cols=[(見出し, 幅, 寄せ)], rows=[[値 or ('badge', 値) or ('link', 値) or ('btn', 値, kind)]]"""
        R, C = self._rc(r, c)
        x = C
        for name, w, al in cols:
            put(self.ws, R, x, x + w - 1, name, fill=self.THEAD, bold=True, align=al, wrap=False)
            x += w
        for i, vals in enumerate(rows):
            x = C
            for (name, w, al), v in zip(cols, vals):
                if isinstance(v, tuple) and v[0] == "badge":
                    put(self.ws, R + 1 + i, x, x + w - 1, v[1], align="center", size=8, color="FFFFFF",
                        fill=PatternFill("solid", fgColor=self.BADGE.get(v[1], "6C757D")), wrap=False)
                elif isinstance(v, tuple) and v[0] == "btn":
                    kind = v[2] if len(v) > 2 else "outline"
                    put(self.ws, R + 1 + i, x, x + w - 1, v[1], align="center", wrap=False, size=8,
                        color={"outline": "0D6EFD", "danger": "DC3545"}[kind])
                elif isinstance(v, tuple) and v[0] == "link":
                    put(self.ws, R + 1 + i, x, x + w - 1, v[1], align=al, color="0D6EFD", underline="single", wrap=False)
                elif isinstance(v, tuple) and v[0] == "input":
                    put(self.ws, R + 1 + i, x, x + w - 1, v[1], align=al, wrap=False, fill=PatternFill("solid", fgColor="FFFFFF"))
                else:
                    put(self.ws, R + 1 + i, x, x + w - 1, v, align=al, wrap=False)
                x += w
        if foot:
            widths = [w for _, w, _ in cols]
            idx = foot_col if foot_col is not None else len(cols) - 1
            start = C + sum(widths[:idx])
            end = start + widths[idx] - 1
            last = C + sum(widths) - 1
            for j, (lab, val) in enumerate(foot):
                rr = R + 1 + len(rows) + j
                b = j == len(foot) - 1
                put(self.ws, rr, C, start - 1, lab, align="right", bold=b)
                put(self.ws, rr, start, end, val, align="right", bold=b)
                if end < last:
                    put(self.ws, rr, end + 1, last, "")

    def pager(self, r, c, text, pages=True):
        self.label(r, c, 24, text, color="6C757D")
        if pages:
            R, C = self._rc(r, c)
            x = C + self.w - 20
            for t, act in [("前へ", False), ("1", True), ("2", False), ("次へ", False)]:
                w = 3 if len(t) > 1 else 2
                put(self.ws, R, x, x + w - 1, t, align="center", size=8,
                    fill=self.BLUE if act else None, color="FFFFFF" if act else "0D6EFD")
                x += w

    def callout(self, r, c, n):
        """丸数字は描画の最後（footer）にまとめて置く。結合セルに当たったら近くの空きセルへずらす"""
        self.callouts.append((r, c, n))

    def _merged_range(self, R, C):
        for rng in self.ws.merged_cells.ranges:
            if rng.min_row <= R <= rng.max_row and rng.min_col <= C <= rng.max_col:
                return rng
        return None

    def flush(self):
        for r, c, n in self.callouts:
            R, C = self._rc(r, c)
            cands = [(R, C)]
            rng = self._merged_range(R, C)
            if rng:
                cands += [(R, rng.min_col - 1), (R, rng.max_col + 1), (rng.min_row - 1, C), (rng.max_row + 1, C)]
            for rr, cc in cands:
                if self._merged_range(rr, cc) is None and self.ws.cell(row=rr, column=cc).value in (None, ""):
                    cell = self.ws.cell(row=rr, column=cc, value=circled(n))
                    cell.font = font(10, True, "C00000")
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                    break
            else:
                print(f"  ! callout {n} を置けない: {self.ws.title} R{R}C{C}")
        self.callouts = []
