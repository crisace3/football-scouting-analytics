"""One-player scouting dossier as a PDF."""
from datetime import date
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Flowable, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.analytics import AUDIT_LABELS, CONFIDENCE_LABELS, METRICS, PRIORITY_LABELS, position_label

FONTS = Path(__file__).resolve().parents[1] / "assets" / "fonts"
INK, GOLD, GREY, RULE = HexColor("#11151a"), HexColor("#9c7c36"), HexColor("#6b7280"), HexColor("#dcd7cc")


def _fonts():
    if "Sans" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("Sans", str(FONTS / "DejaVuSans.ttf")))
        pdfmetrics.registerFont(TTFont("Sans-Bold", str(FONTS / "DejaVuSans-Bold.ttf")))
        pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans", boldItalic="Sans-Bold")


class _Bar(Flowable):
    def __init__(self, fraction, width=62 * mm):
        super().__init__()
        self.fraction, self.width, self.height = fraction, width, 3 * mm

    def draw(self):
        self.canv.setFillColor(RULE)
        self.canv.rect(0, 2, self.width, 3, stroke=0, fill=1)
        if self.fraction:
            self.canv.setFillColor(GOLD)
            self.canv.rect(0, 2, self.width * max(0, min(1, self.fraction)), 3, stroke=0, fill=1)


def build_dossier(record, pct, criteria_rows, observation=None):
    """Return PDF bytes. ``pct`` comes from analytics.percentiles."""
    _fonts()
    body = ParagraphStyle("body", fontName="Sans", fontSize=8.6, leading=12.4, textColor=INK)
    small = ParagraphStyle("small", parent=body, fontSize=7, leading=9.5, textColor=GREY)
    head = ParagraphStyle("head", parent=body, fontName="Sans-Bold", fontSize=8, textColor=GOLD, spaceBefore=11, spaceAfter=5)
    p = lambda text, style=body: Paragraph(escape(str(text)), style)
    report = record.get("report") or {}

    def table(rows, widths):
        t = Table(rows, colWidths=widths, hAlign="LEFT")
        t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), .4, RULE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]))
        return t

    def frame(canvas, doc):
        width, height = A4
        canvas.saveState()
        canvas.setFillColor(INK)
        canvas.rect(0, height - 34 * mm, width, 34 * mm, stroke=0, fill=1)
        canvas.setFillColor(GOLD)
        canvas.rect(0, height - 34.8 * mm, width, .8 * mm, stroke=0, fill=1)
        canvas.setFont("Sans", 7)
        canvas.drawString(18 * mm, height - 11 * mm, "SCOUTING INTELLIGENCE  ·  INFORME INDIVIDUAL")
        canvas.setFillColor(white)
        canvas.setFont("Sans-Bold", 19)
        canvas.drawString(18 * mm, height - 21 * mm, str(record.get("name", ""))[:46])
        canvas.setFont("Sans", 8.5)
        line = " · ".join(str(x) for x in (position_label(record.get("position")), record.get("team"),
                                           record.get("competition"), f'{record["age"]} años' if record.get("age") else None) if x)
        canvas.drawString(18 * mm, height - 28 * mm, line[:110])
        canvas.setFillColor(GREY)
        canvas.setFont("Sans", 6.5)
        canvas.drawString(18 * mm, 10 * mm, f"Confidencial · Generado el {date.today():%d/%m/%Y}")
        canvas.drawRightString(width - 18 * mm, 10 * mm, f"Página {doc.page}")
        canvas.restoreState()

    value = lambda v, d=0: "—" if v is None else f"{v:.{d}f}"
    facts = [("Rol de trabajo", record.get("role") or "—"), ("Pie", record.get("foot") or "—"),
             ("Prioridad", PRIORITY_LABELS.get(record.get("priority"), "Monitorizar")),
             ("Índice de producción", value(record.get("index"), 2)),
             ("Confianza", CONFIDENCE_LABELS.get(record.get("confidence"), "Baja")),
             ("Estado de auditoría", AUDIT_LABELS.get(record.get("audit_status"), "Pendiente"))]
    pairs = [facts[i] + facts[i + 1] for i in range(0, len(facts), 2)]
    story = [table([[p(a.upper(), small), p(b), p(c.upper(), small), p(d)] for a, b, c, d in pairs],
                   [34 * mm, 53 * mm, 36 * mm, 51 * mm])]

    story.append(p("PRODUCCIÓN FRENTE A SU POSICIÓN (PERCENTIL)", head))
    rows = []
    for key, (val, rank, size) in pct.items():
        rows.append([p(METRICS[key]), p(value(val, 2 if key.endswith("90") else 0)), _Bar((rank or 0) / 100),
                     p("—" if rank is None else f"P{rank} (n={size})", small)])
    story.append(table(rows, [52 * mm, 20 * mm, 68 * mm, 34 * mm]))
    story.append(p("Percentiles sobre jugadores de la misma posición con al menos 180 minutos. No ajustados por nivel de liga.", small))

    if criteria_rows:
        story.append(p("MATRIZ DE ROL · ESTIMACIÓN DE ESCRITORIO", head))
        story.append(table([[p(c["criterion"]), p(f'{c["weight"]}%', small), _Bar((c["score"] or 0) / 10),
                             p(value(c["score"], 1))] for c in criteria_rows], [68 * mm, 18 * mm, 68 * mm, 20 * mm]))
        story.append(p("Estimaciones a partir de estadísticas y perfiles públicos; no son observación de vídeo.", small))

    if observation:
        block = [p("OBSERVACIÓN DEL ANALISTA", head),
                 p(f'Valoración global: {value(observation.get("overall"), 2)}/10 · Analista: {observation.get("evaluator") or "—"}'),
                 p(f'Contexto: {observation.get("context") or "—"}', small)]
        if observation.get("comments"):
            block.append(p(observation["comments"]))
        story.append(KeepTogether(block))

    for title, items in (("FORTALEZAS DOCUMENTADAS", report.get("strengths")),
                         ("A VALIDAR EN VÍDEO", report.get("development_priorities")),
                         ("LIMITACIONES", report.get("data_limitations"))):
        if items:
            story.append(KeepTogether([p(title, head)] + [p("• " + str(i)) for i in items]))
    if record.get("stage_note"):
        story.append(KeepTogether([p("NOTA DE SEGUIMIENTO", head), p(record["stage_note"])]))
    sources = report.get("source_urls") or []
    if sources:
        story += [p("FUENTES", head)] + [p(url, small) for url in sources]

    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=42 * mm,
                            bottomMargin=17 * mm, title=f'Informe · {record.get("name", "")}', author="Scouting Intelligence")
    doc.build(story + [Spacer(1, 1)], onFirstPage=frame, onLaterPages=frame)
    return out.getvalue()
