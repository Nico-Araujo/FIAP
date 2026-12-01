from html import escape
from pathlib import Path
import os
import re

from reportlab.graphics import renderSVG
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parents[1]
ARQUIVO = RAIZ / 'output/pdf/CardioIA-Fase7-Relatorio-Final.pdf'
TINTA = colors.HexColor('#173243')
VERDE = colors.HexColor('#08766E')
MUTED = colors.HexColor('#496271')
LINHA = colors.HexColor('#D3E2E8')
FUNDO = colors.HexColor('#F2F8FA')
PENDENTE = colors.HexColor('#8F561A')
AMBAR = colors.HexColor('#FFF8ED')
FONTES = Path(os.environ.get('CARDIOIA_REPORT_FONT_DIR', '/usr/share/fonts/truetype/liberation'))
pdfmetrics.registerFont(TTFont('LiberationSans', str(FONTES / 'LiberationSans-Regular.ttf')))
pdfmetrics.registerFont(TTFont('LiberationSans-Bold', str(FONTES / 'LiberationSans-Bold.ttf')))
pdfmetrics.registerFontFamily('LiberationSans', normal='LiberationSans', bold='LiberationSans-Bold')


def diagrama():
    d = Drawing(495, 459)
    d.add(Rect(0, 0, 495, 459, rx=12, ry=12, fillColor=FUNDO, strokeColor=LINHA))

    def texto(x, y, valor, tam=10, negrito=False, cor=TINTA, ancora='start'):
        d.add(String(x, y, valor, fontName='LiberationSans-Bold' if negrito else 'LiberationSans',
                     fontSize=tam, fillColor=cor, textAnchor=ancora))

    def seta(top, bottom, rotulo, cor=VERDE, tracejado=False):
        d.add(Line(77, top, 77, bottom + 6, strokeColor=cor, strokeWidth=1.6,
                   strokeDashArray=[4, 3] if tracejado else None))
        d.add(Polygon([73, bottom + 7, 81, bottom + 7, 77, bottom], fillColor=cor, strokeColor=None))
        texto(92, (top + bottom) / 2 - 3, rotulo, 9, False, cor)

    def etapa(n, y, titulo, linhas, altura=51, planejada=False):
        cor = PENDENTE if planejada else VERDE
        d.add(Rect(25, y, 445, altura, rx=8, ry=8, fillColor=AMBAR if planejada else colors.white,
                   strokeColor=cor, strokeWidth=0.85, strokeDashArray=[4, 3] if planejada else None))
        d.add(Rect(39, y + altura - 27, 26, 16, rx=4, ry=4, fillColor=cor, strokeColor=None))
        texto(52, y + altura - 23, n, 8.5, True, colors.white, 'middle')
        texto(77, y + altura - 23, titulo, 12.5, True)
        for i, linha in enumerate(linhas):
            texto(77, y + altura - 39 - i * 13, linha, 9.8, False, MUTED)

    texto(27, 435, 'FLUXO DA DEMONSTRAÇÃO', 10, True)
    texto(467, 435, 'Web e APK publicados', 9.1, False, MUTED, 'end')
    etapa('01', 367, 'Sensores simulados no Wokwi', ['DHT22: temperatura em °C  |  Potenciômetro: BPM'])
    seta(367, 342, 'Leitura digital e conversão do sinal analógico')
    etapa('02', 291, 'ESP32 com MicroPython', ['Feedback por LED/OLED e fila local de até 20 leituras'])
    seta(291, 262, 'POST /api/v1/telemetry • HTTPS via Cloudflare Quick Tunnel')
    etapa('03', 198, 'Backend Python + SQLite', ['FastAPI valida o token e associa a leitura ao caso.',
           'Histórico, contexto sintético, previsão e análise persistidos.'], 64)
    seta(198, 169, 'Execução local da previsão e da análise assíncrona')
    etapa('04', 105, 'Modelo da Fase 6 + agentes no Ollama', ['StandardScaler e LogisticRegression calculam o score.',
           'Quatro agentes e Qwen3:0.6b compõem a análise.'], 64)
    seta(105, 79, 'Risco e recomendações retornam via FastAPI em JSON')
    etapa('05', 15, 'Web na Vercel e APK do Expo', ['Login com JWT e consulta periódica ao painel.',
           'Web validada  |  login e leituras no Android 16'], 64)
    return d


def inline(texto):
    texto = escape(texto)
    texto = re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)', r'<a href="\2" color="#08766E"><u>\1</u></a>', texto)
    texto = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', texto)
    return re.sub(r'`([^`]+)`', r'<font face="Courier">\1</font>', texto)


TEXTO = ParagraphStyle('Corpo', fontName='LiberationSans', fontSize=10.7, leading=15.4,
                       textColor=TINTA, spaceAfter=10, alignment=TA_LEFT)
TITULO = ParagraphStyle('Título', fontName='LiberationSans-Bold', fontSize=30, leading=35,
                        textColor=TINTA, spaceAfter=14)
SECAO = ParagraphStyle('Seção', fontName='LiberationSans-Bold', fontSize=14.5, leading=19,
                       textColor=VERDE, spaceBefore=13, spaceAfter=7, keepWithNext=True)
CELULA = ParagraphStyle('Célula', parent=TEXTO, fontSize=9.8, leading=14, spaceAfter=0)
CABECALHO = ParagraphStyle('Cabeçalho', parent=CELULA, fontName='LiberationSans-Bold', textColor=colors.white)
LEGENDA = ParagraphStyle('Legenda', parent=TEXTO, fontSize=9.7, leading=14, textColor=MUTED)


def tabela(bloco):
    rows = [x.strip().strip('|').split('|') for x in bloco.splitlines()]
    rows = [rows[0], *rows[2:]]
    cells = [[Paragraph(inline(x.strip()), CABECALHO if i == 0 else CELULA) for x in row]
             for i, row in enumerate(rows)]
    t = Table(cells, colWidths=[120, 375], repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), VERDE),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [FUNDO, colors.white]),
        ('LINEBELOW', (0, 1), (-1, -1), 0.5, LINHA),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    return KeepTogether([t, Spacer(1, 12)])


def rodape(c, doc):
    largura, altura = A4
    c.setFillColor(VERDE)
    c.rect(50, altura - 36, 3, 13, fill=1, stroke=0)
    c.setFont('LiberationSans-Bold', 9)
    c.drawString(61, altura - 32, 'CARDIOIA  /  FIAP')
    c.setFillColor(MUTED)
    c.setFont('LiberationSans', 8.5)
    c.drawRightString(largura - 50, altura - 32, 'FASE 7  |  RELATÓRIO TÉCNICO')
    c.setStrokeColor(LINHA)
    c.line(50, 44, largura - 50, 44)
    c.drawString(50, 29, 'Arquitetura e validação  |  10/11/2026')
    c.drawRightString(largura - 50, 29, f'PÁGINA {doc.page:02d}')


def main():
    figura = diagrama()
    svg = PASTA / 'arquitetura.svg'
    renderSVG.drawToFile(figura, str(svg))
    texto_svg = svg.read_text(encoding='utf-8')
    texto_svg = texto_svg.replace('font-family: LiberationSans-Bold;', 'font-family: Arial, sans-serif; font-weight: bold;')
    texto_svg = texto_svg.replace('font-family: LiberationSans;', 'font-family: Arial, sans-serif;')
    svg.write_text(texto_svg, encoding='utf-8')
    story = []
    for bloco in (PASTA / 'relatorio-tecnico.md').read_text(encoding='utf-8').strip().split('\n\n'):
        if bloco == '<!-- quebra -->':
            story.append(PageBreak())
        elif bloco.startswith('# '):
            story.append(Paragraph(inline(bloco[2:]), TITULO))
        elif bloco.startswith('## '):
            story.append(Paragraph(inline(bloco[3:]), SECAO))
        elif bloco.startswith('!['):
            story.extend([figura, Spacer(1, 10)])
        elif bloco.startswith('|'):
            story.append(tabela(bloco))
        elif re.match(r'^\d+\. ', bloco):
            story.extend(Paragraph(inline(x), TEXTO) for x in bloco.splitlines())
        else:
            estilo = LEGENDA if bloco.startswith('**Figura') else TEXTO
            story.append(Paragraph(inline(bloco), estilo))
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(ARQUIVO), pagesize=A4, leftMargin=50, rightMargin=50,
                            topMargin=60, bottomMargin=59, title='CardioIA: Coração sob Controle - Fase 7',
                            author='Nicolas Antonio Silva Araujo e Vitória Pereira Bagatin')
    doc.build(story, onFirstPage=rodape, onLaterPages=rodape)


if __name__ == '__main__':
    main()
