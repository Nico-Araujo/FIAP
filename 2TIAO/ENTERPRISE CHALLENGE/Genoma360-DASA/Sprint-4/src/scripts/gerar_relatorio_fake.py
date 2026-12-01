"""
Genoma360 - Gerador de relatório genético FICTÍCIO (uso acadêmico)

Este script gera um PDF simulado no estilo de um relatório de teste genético
(inspirado na estrutura de relatórios como o do Genera, mas 100% fictício),
com marcadores textuais previsíveis (ex: "ID:", "Categoria:") para permitir
extração e estruturação confiável nas próximas etapas do pipeline.

NENHUM dado real de qualquer pessoa é utilizado.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
)
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PROJECT_ROOT = os.path.abspath(
    os.path.join(BASE_DIR, "..", "..")
)

OUTPUT_PATH = os.path.join(
    PROJECT_ROOT,
    "src",
    "data",
    "raw",
    "relatorio_genetico_ficticio.pdf"
)

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="Marcador",
    parent=styles["Normal"],
    fontName="Helvetica-Bold",
    fontSize=10,
    textColor=colors.HexColor("#5B3A9B"),
    spaceBefore=4,
))

styles.add(ParagraphStyle(
    name="CorpoResultado",
    parent=styles["Normal"],
    fontSize=10,
    leading=14,
    spaceAfter=10,
))

styles.add(ParagraphStyle(
    name="TituloSecao",
    parent=styles["Heading1"],
    fontSize=16,
    textColor=colors.HexColor("#2E1A47"),
    spaceBefore=16,
    spaceAfter=10,
))

story = []

# ------------------------------------------------------------------
# CAPA
# ------------------------------------------------------------------
story.append(Spacer(1, 4 * cm))
story.append(Paragraph("RELATÓRIO DE PERFIL GENÉTICO", styles["Title"]))
story.append(Spacer(1, 0.5 * cm))
story.append(Paragraph(
    "Documento simulado para fins acadêmicos — Projeto Genoma360 (Challenge Dasa / FIAP)",
    styles["Normal"]
))
story.append(Spacer(1, 2 * cm))
story.append(Paragraph("ID do Paciente: USR001", styles["Normal"]))
story.append(Paragraph("Nome (fictício): Paciente Exemplo", styles["Normal"]))
story.append(Paragraph("Data de emissão: 10/03/2026", styles["Normal"]))
story.append(Paragraph(
    "<i>Todos os dados presentes neste documento são fictícios e foram gerados "
    "exclusivamente para fins de demonstração de um projeto acadêmico. "
    "Nenhuma informação real de saúde ou genética de qualquer indivíduo foi utilizada.</i>",
    styles["Normal"]
))
story.append(PageBreak())

# ------------------------------------------------------------------
# SEÇÃO: ANCESTRALIDADE
# ------------------------------------------------------------------
story.append(Paragraph("SEÇÃO: ANCESTRALIDADE", styles["TituloSecao"]))
story.append(Paragraph(
    "Esta seção apresenta a estimativa de composição ancestral com base em "
    "marcadores genéticos simulados, comparados a populações de referência fictícias.",
    styles["Normal"]
))
story.append(Spacer(1, 0.5 * cm))

ancestralidade_data = [
    ["Região", "Percentual estimado"],
    ["Europa", "62%"],
    ["África", "18%"],
    ["América Indígena", "12%"],
    ["Ásia", "8%"],
]
table = Table(ancestralidade_data, colWidths=[8 * cm, 6 * cm])
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5B3A9B")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 10),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
]))
story.append(table)
story.append(PageBreak())

# ------------------------------------------------------------------
# SEÇÃO: RESULTADOS GENÉTICOS
# ------------------------------------------------------------------
story.append(Paragraph("SEÇÃO: RESULTADOS GENÉTICOS", styles["TituloSecao"]))
story.append(Paragraph(
    "Os resultados abaixo descrevem variantes genéticas simuladas associadas a "
    "características de metabolismo, resposta a estímulos e predisposições leves. "
    "Este relatório não constitui diagnóstico médico.",
    styles["Normal"]
))
story.append(Spacer(1, 0.4 * cm))

resultados = [
    {
        "id": "RES001",
        "categoria": "Metabolismo",
        "titulo": "Sensibilidade à cafeína",
        "classificacao": "Moderada",
        "texto": (
            "A variante simulada identificada na região analisada está associada, "
            "em estudos populacionais fictícios de referência, a uma metabolização "
            "moderadamente mais lenta da cafeína. Isso sugere, de forma simulada, "
            "que o consumo de café em grandes quantidades no período da tarde pode "
            "estar associado a maior dificuldade para dormir em parte da população "
            "com este perfil."
        ),
    },
    {
        "id": "RES002",
        "categoria": "Nutrição",
        "titulo": "Metabolismo de lactose",
        "classificacao": "Baixa tolerância",
        "texto": (
            "Foi identificado, de forma simulada, um padrão genético associado a "
            "menor produção da enzima lactase na fase adulta. Em populações de "
            "referência fictícias, esse padrão está frequentemente associado a "
            "desconforto digestivo após consumo de laticínios em grande quantidade."
        ),
    },
    {
        "id": "RES003",
        "categoria": "Atividade física",
        "titulo": "Perfil de fibras musculares",
        "classificacao": "Predominância de fibras de contração rápida",
        "texto": (
            "O perfil simulado indica maior predominância de fibras musculares de "
            "contração rápida, associadas em literatura fictícia de referência a "
            "melhor resposta a exercícios de força e explosão, como treinos de alta "
            "intensidade e curta duração."
        ),
    },
    {
        "id": "RES004",
        "categoria": "Sono",
        "titulo": "Cronotipo",
        "classificacao": "Vespertino",
        "texto": (
            "A análise simulada aponta tendência a um cronotipo vespertino, ou seja, "
            "uma predisposição a maior disposição e alerta no período da noite, "
            "com preferência simulada por horários de sono mais tardios."
        ),
    },
    {
        "id": "RES005",
        "categoria": "Metabolismo",
        "titulo": "Resposta simulada a vitamina D",
        "classificacao": "Absorção reduzida",
        "texto": (
            "Foi identificado um padrão simulado associado, em referências fictícias, "
            "a menor eficiência na conversão da vitamina D a partir da exposição solar. "
            "Este é um dado exclusivamente ilustrativo para fins do projeto acadêmico."
        ),
    },
]

for r in resultados:
    story.append(Paragraph(f"[RESULTADO]", styles["Marcador"]))
    story.append(Paragraph(f"ID: {r['id']}", styles["Normal"]))
    story.append(Paragraph(f"Categoria: {r['categoria']}", styles["Normal"]))
    story.append(Paragraph(f"Título: {r['titulo']}", styles["Normal"]))
    story.append(Paragraph(f"Classificação: {r['classificacao']}", styles["Normal"]))
    story.append(Paragraph(r["texto"], styles["CorpoResultado"]))

story.append(PageBreak())

# ------------------------------------------------------------------
# SEÇÃO: CARACTERÍSTICAS
# ------------------------------------------------------------------
story.append(Paragraph("SEÇÃO: CARACTERÍSTICAS", styles["TituloSecao"]))
story.append(Paragraph(
    "Esta seção apresenta características associadas a variantes genéticas simuladas, "
    "sem relação com risco de doenças.",
    styles["Normal"]
))
story.append(Spacer(1, 0.4 * cm))

caracteristicas = [
    {
        "id": "CAR001",
        "titulo": "Percepção de sabor amargo",
        "texto": (
            "Perfil simulado associado a maior sensibilidade a compostos amargos, "
            "podendo influenciar a preferência por determinados alimentos, como "
            "vegetais crucíferos e café mais forte."
        ),
    },
    {
        "id": "CAR002",
        "titulo": "Tipo de cabelo",
        "texto": (
            "Padrão genético simulado associado a fios de cabelo com tendência "
            "ondulada e espessura média."
        ),
    },
    {
        "id": "CAR003",
        "titulo": "Resposta simulada ao sal",
        "texto": (
            "Indicação simulada de leve maior sensibilidade ao sódio na dieta, "
            "sugerindo atenção moderada ao consumo de sal em excesso."
        ),
    },
]

for c in caracteristicas:
    story.append(Paragraph(f"[CARACTERISTICA]", styles["Marcador"]))
    story.append(Paragraph(f"ID: {c['id']}", styles["Normal"]))
    story.append(Paragraph(f"Título: {c['titulo']}", styles["Normal"]))
    story.append(Paragraph(c["texto"], styles["CorpoResultado"]))

story.append(PageBreak())

# ------------------------------------------------------------------
# DISCLAIMER FINAL
# ------------------------------------------------------------------
story.append(Paragraph("AVISO IMPORTANTE", styles["TituloSecao"]))
story.append(Paragraph(
    "Este documento é inteiramente fictício e foi produzido para fins acadêmicos "
    "no contexto do Challenge Dasa / FIAP. Nenhuma informação aqui apresentada deve "
    "ser interpretada como diagnóstico, prescrição ou orientação médica real. "
    "As informações não substituem avaliação de um profissional de saúde qualificado.",
    styles["Normal"]
))

doc = SimpleDocTemplate(
    OUTPUT_PATH,
    pagesize=A4,
    topMargin=2 * cm,
    bottomMargin=2 * cm,
    leftMargin=2 * cm,
    rightMargin=2 * cm,
)
doc.build(story)

print(f"PDF gerado em: {OUTPUT_PATH}")
