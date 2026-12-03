#!/usr/bin/env python3
"""Build the public guide from its Markdown sources and the reusable prompt."""
from html import escape
from pathlib import Path
import re

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Flowable, Frame, PageBreak, PageTemplate, Paragraph,
    Preformatted, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'downloads' / 'fortnite-linux-guia-completa.pdf'
WIDTH, HEIGHT = A4
MARGIN = 48
CONTENT = WIDTH - 2 * MARGIN
NAVY = colors.HexColor('#0b1729')
INK = colors.HexColor('#1e293b')
MUTED = colors.HexColor('#64748b')
PURPLE = colors.HexColor('#6d28d9')
CYAN = colors.HexColor('#22d3ee')
PALE = colors.HexColor('#f1f5f9')
REPO = 'https://github.com/QuetzalXibal/fortnite-linux-guide'


def register_fonts():
    folder = Path(reportlab.__file__).parent / 'fonts'
    for name, filename in (
        ('Vera', 'Vera.ttf'), ('Vera-Bold', 'VeraBd.ttf'),
        ('Vera-Italic', 'VeraIt.ttf'), ('Vera-BoldItalic', 'VeraBI.ttf'),
    ):
        pdfmetrics.registerFont(TTFont(name, str(folder / filename)))
    pdfmetrics.registerFontFamily('Vera', normal='Vera', bold='Vera-Bold',
                                  italic='Vera-Italic', boldItalic='Vera-BoldItalic')


def styles():
    result = {}
    common = dict(fontName='Vera', textColor=INK, alignment=TA_LEFT)
    result['body'] = ParagraphStyle('Body', fontSize=9.6, leading=14.5,
                                   spaceAfter=9, **common)
    result['chapter'] = ParagraphStyle(
        'Chapter', fontName='Vera-Bold', fontSize=22, leading=28,
        textColor=NAVY, spaceAfter=20, keepWithNext=True,
    )
    result['sub'] = ParagraphStyle(
        'Subhead', fontName='Vera-Bold', fontSize=12, leading=17,
        textColor=PURPLE, spaceBefore=10, spaceAfter=9, keepWithNext=True,
    )
    result['bullet'] = ParagraphStyle('Bullet', parent=result['body'],
                                     leftIndent=12, firstLineIndent=-10, spaceAfter=6)
    result['callout'] = ParagraphStyle(
        'Callout', parent=result['body'], backColor=PALE, borderColor=CYAN,
        borderWidth=0.8, borderPadding=10, spaceBefore=5, spaceAfter=16,
    )
    result['code'] = ParagraphStyle(
        'Code', fontName='Courier', fontSize=7.25, leading=10.5,
        textColor=NAVY, backColor=PALE, borderPadding=9,
        spaceBefore=5, spaceAfter=15,
    )
    result['cell'] = ParagraphStyle('Cell', parent=result['body'], fontSize=8.3,
                                   leading=12, spaceAfter=0)
    result['cell_head'] = ParagraphStyle('CellHead', parent=result['cell'],
                                        fontName='Vera-Bold', textColor=colors.white)
    result['toc'] = ParagraphStyle(
        'ContentsEntry', fontName='Vera', fontSize=8.7, leading=12.2,
        textColor=INK, leftIndent=0, firstLineIndent=0,
        spaceAfter=5, rightIndent=18,
    )
    return result


def inline(text):
    """Render this repository's simple inline Markdown without raw HTML."""
    tokens = re.split(r'(`[^`]+`|\[[^\]]+\]\([^\s)]+\)|\*\*[^*]+\*\*)', text)
    rendered = []
    for token in tokens:
        if token.startswith('`') and token.endswith('`'):
            rendered.append('<font name="Courier">' + escape(token[1:-1]) + '</font>')
        elif token.startswith('**') and token.endswith('**'):
            rendered.append('<b>' + escape(token[2:-2]) + '</b>')
        else:
            match = re.fullmatch(r'\[([^\]]+)\]\(([^\s)]+)\)', token)
            if match:
                label, target = match.groups()
                if not target.startswith(('https://', 'http://')):
                    target = REPO + '/blob/main/docs/' + target
                rendered.append('<link href="' + escape(target, quote=True)
                                + '" color="#6d28d9">' + escape(label) + '</link>')
            else:
                rendered.append(escape(token))
    return ''.join(rendered)


class ChapterRule(Flowable):
    def __init__(self):
        super().__init__()
        self.width = CONTENT
        self.height = 15

    def draw(self):
        self.canv.setFillColor(CYAN)
        self.canv.roundRect(0, 8, 42, 4, 2, stroke=0, fill=1)
        self.canv.setFillColor(PURPLE)
        self.canv.roundRect(47, 8, 17, 4, 2, stroke=0, fill=1)


class GuideDoc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and hasattr(flowable, 'bookmark_key'):
            key = flowable.bookmark_key
            title = flowable.getPlainText()
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title, key, level=0, closed=False)
            self.notify('TOCEntry', (0, title, self.page, key))


def cover(canvas):
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, WIDTH, HEIGHT, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor('#211741'))
    canvas.circle(WIDTH + 30, HEIGHT - 180, 250, fill=1, stroke=0)
    canvas.setStrokeColor(colors.HexColor('#203249'))
    canvas.setLineWidth(0.4)
    for x in range(0, int(WIDTH), 35):
        canvas.line(x, 0, x, HEIGHT)
    for y in range(0, int(HEIGHT), 35):
        canvas.line(0, y, WIDTH, y)
    canvas.setFillColor(CYAN)
    canvas.roundRect(MARGIN, HEIGHT - 95, 229, 27, 13, fill=1, stroke=0)
    canvas.setFillColor(NAVY)
    canvas.setFont('Vera-Bold', 9)
    canvas.drawString(MARGIN + 14, HEIGHT - 85, 'GUÍA PÚBLICA EN ESPAÑOL')
    canvas.setFillColor(colors.white)
    canvas.setFont('Vera-Bold', 53)
    canvas.drawString(MARGIN - 3, HEIGHT - 214, 'FORTNITE')
    canvas.setFillColor(CYAN)
    canvas.drawString(MARGIN - 3, HEIGHT - 278, 'EN LINUX')
    canvas.setFont('Vera', 17)
    canvas.setFillColor(colors.HexColor('#ddd6fe'))
    canvas.drawString(MARGIN, HEIGHT - 324, 'Tu distribución. Tu hardware. Tu ruta.')
    canvas.setFont('Vera', 11)
    canvas.setFillColor(colors.HexColor('#cbd5e1'))
    canvas.drawString(MARGIN, HEIGHT - 352, 'Instalación, confianza, gráficos y dual boot con Windows')
    box_y = 202
    for number, title, subtitle in (
        ('01', 'DESCUBRE', 'Identifica el equipo y elige su ruta'),
        ('02', 'VERIFICA', 'Comprueba la cadena de arranque EAC'),
        ('03', 'JUEGA', 'Valida una partida y conserva tus alternativas'),
    ):
        canvas.setFillColor(colors.HexColor('#132239'))
        canvas.roundRect(MARGIN, box_y, CONTENT, 59, 8, fill=1, stroke=0)
        canvas.setFillColor(CYAN)
        canvas.setFont('Vera-Bold', 15)
        canvas.drawString(MARGIN + 16, box_y + 24, number)
        canvas.setFillColor(colors.white)
        canvas.setFont('Vera-Bold', 11)
        canvas.drawString(MARGIN + 60, box_y + 34, title)
        canvas.setFillColor(colors.HexColor('#cbd5e1'))
        canvas.setFont('Vera', 9)
        canvas.drawString(MARGIN + 60, box_y + 17, subtitle)
        box_y -= 70
    canvas.setFont('Vera', 8)
    canvas.setFillColor(colors.HexColor('#94a3b8'))
    canvas.drawString(MARGIN, 42, 'Edición 1.0 | 2 de diciembre de 2026 | Incluye prompt para Codex')
    canvas.linkURL(REPO, (MARGIN, 20, WIDTH - MARGIN, 38), relative=0)
    canvas.drawString(MARGIN, 27, 'github.com/QuetzalXibal/fortnite-linux-guide')


def page_canvas(canvas, doc):
    canvas.saveState()
    if doc.page == 1:
        cover(canvas)
    else:
        canvas.setStrokeColor(colors.HexColor('#e2e8f0'))
        canvas.setLineWidth(0.6)
        canvas.line(MARGIN, HEIGHT - 38, WIDTH - MARGIN, HEIGHT - 38)
        canvas.setFont('Vera-Bold', 7.4)
        canvas.setFillColor(PURPLE)
        canvas.drawString(MARGIN, HEIGHT - 29, 'FORTNITE EN LINUX')
        canvas.setFillColor(MUTED)
        canvas.setFont('Vera', 7)
        canvas.drawRightString(WIDTH - MARGIN, HEIGHT - 29, 'Guía pública | Edición 1.0')
        canvas.line(MARGIN, 38, WIDTH - MARGIN, 38)
        canvas.drawString(MARGIN, 25, 'Revisa la documentación vigente antes de modificar el arranque.')
        canvas.drawRightString(WIDTH - MARGIN, 25, f'{doc.page:02d}')
    canvas.restoreState()


class Markdown:
    def __init__(self, style):
        self.style = style
        self.counter = 0

    def chapter(self, title):
        self.counter += 1
        heading = Paragraph(inline(title), self.style['chapter'])
        heading.bookmark_key = f'section-{self.counter}'
        return [PageBreak(), ChapterRule(), heading]

    def table(self, lines):
        rows = [[cell.strip() for cell in line.strip().strip('|').split('|')]
                for line in lines]
        rows = [r for r in rows if not all(re.fullmatch(r':?-+:?', c) for c in r)]
        count = len(rows[0])
        widths = [CONTENT * .31, CONTENT * .69] if count == 2 else [CONTENT/count]*count
        data = [[Paragraph(inline(cell), self.style['cell_head' if n == 0 else 'cell'])
                 for cell in row] for n, row in enumerate(rows)]
        table = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), NAVY),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [PALE, colors.white]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 9),
            ('RIGHTPADDING', (0, 0), (-1, -1), 9),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LINEBELOW', (0, 0), (-1, 0), 1, CYAN),
        ]))
        return [table, Spacer(1, 14)]

    def parse(self, content, chapters=True):
        lines = content.splitlines()
        story, paragraph = [], []

        def flush():
            if paragraph:
                story.append(Paragraph(inline(' '.join(paragraph)), self.style['body']))
                paragraph.clear()

        index = 0
        while index < len(lines):
            line = lines[index]
            if line.startswith('# '):
                flush()  # Document title is supplied by the designed cover.
            elif line.startswith('## '):
                flush()
                if chapters:
                    story.extend(self.chapter(line[3:]))
                else:
                    story.append(Paragraph(inline(line[3:]), self.style['sub']))
            elif line.startswith('### '):
                flush()
                story.append(Paragraph(inline(line[4:]), self.style['sub']))
            elif line.startswith('```'):
                flush()
                code = []
                index += 1
                while index < len(lines) and not lines[index].startswith('```'):
                    code.append(lines[index])
                    index += 1
                # Preformatted preserves literal shell redirections and quotes.
                for code_line in code:
                    if pdfmetrics.stringWidth(code_line, 'Courier', 7.25) > CONTENT - 18:
                        raise ValueError(f'Code line too wide; wrap it in Markdown: {code_line}')
                story.append(Preformatted('\n'.join(code), self.style['code']))
            elif line.startswith('|'):
                flush()
                table_lines = []
                while index < len(lines) and lines[index].startswith('|'):
                    table_lines.append(lines[index])
                    index += 1
                story.extend(self.table(table_lines))
                continue
            elif line.startswith('> '):
                flush()
                story.append(Paragraph(inline(line[2:]), self.style['callout']))
            elif line.startswith('- '):
                flush()
                item = line[2:]
                prefix = '- '
                if item.startswith('[ ] '):
                    prefix, item = '[ ] ', item[4:]
                story.append(Paragraph(prefix + inline(item), self.style['bullet']))
            elif re.match(r'^\d+\. ', line):
                flush()
                story.append(Paragraph(inline(line), self.style['bullet']))
            elif not line.strip():
                flush()
            else:
                paragraph.append(line.strip())
            index += 1
        flush()
        return story


def main():
    register_fonts()
    style = styles()
    parser = Markdown(style)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = GuideDoc(
        str(OUTPUT), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=58, bottomMargin=53,
        title='Fortnite en Linux - guía completa para público general',
        author='QuetzalXibal', subject='EAC Linux v2, distribuciones, Secure Boot y dual boot',
    )
    frame = Frame(MARGIN, 53, CONTENT, HEIGHT - 111,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates(PageTemplate(id='guide', frames=frame, onPage=page_canvas))
    story = [Spacer(1, 600), PageBreak(), ChapterRule(),
             Paragraph('Elige tu camino', style['chapter']),
             Paragraph('Un proceso por etapas, con rutas específicas por distribución y '
                       'una recuperación preparada antes de cambiar el arranque.', style['body']),
             Spacer(1, 8)]
    toc = TableOfContents()
    toc.levelStyles = [style['toc']]
    toc.dotsMinLevel = 0
    toc.tableStyle = TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ])
    story.extend([toc, PageBreak(), ChapterRule(),
                  Paragraph('Antes de empezar', style['chapter'])])
    story.extend(parser.parse((ROOT/'docs/guia-completa.md').read_text()))
    story.extend(parser.chapter('Anexo A. Caso Omarchy + Limine'))
    story.extend(parser.parse((ROOT/'docs/caso-omarchy-limine.md').read_text(), chapters=False))
    story.extend(parser.chapter('Anexo B. Prompt para Codex'))
    story.append(Paragraph(
        'Copia el archivo TXT del repositorio para conservar el texto completo sin '
        'saltos de página. El prompt se adapta al equipo destino y mantiene los pasos '
        'manuales y las autorizaciones necesarias.', style['callout']))
    prompt = (ROOT/'prompts/codex-fortnite-linux.txt').read_text()
    for block in re.split(r'\n\s*\n', prompt):
        block = ' '.join(block.splitlines()).strip()
        if not block:
            continue
        heading = bool(re.match(r'^\d+\. [A-ZÁÉÍÓÚÑ ,]+$', block))
        story.append(Paragraph(inline(block), style['sub' if heading else 'body']))
    doc.multiBuild(story)
    print(f'PDF creado: {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
