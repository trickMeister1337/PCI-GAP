"""
Gerador de PDF - Relatório de Gap Analysis PCI DSS v4.0.1
Estilo executivo Big4
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.platypus.flowables import HRFlowable
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import os

# ── Paleta de cores Big4 ──────────────────────────────────────────────────────
AZUL_ESCURO   = HexColor("#0D2340")   # cabeçalho / títulos principais
AZUL_MEDIO    = HexColor("#1A4A7A")   # seções
AZUL_CLARO    = HexColor("#2E6DA4")   # sub-seções
CINZA_ESCURO  = HexColor("#333333")   # corpo de texto
CINZA_MEDIO   = HexColor("#666666")   # texto secundário
CINZA_CLARO   = HexColor("#F4F6F9")   # fundo de células de tabela alternadas
LINHA_TABELA  = HexColor("#D0D8E4")
VERMELHO      = HexColor("#C0392B")   # crítico
LARANJA       = HexColor("#E67E22")   # alto
AMARELO_ESC   = HexColor("#B7950B")   # médio
VERDE         = HexColor("#1E8449")   # conforme
BRANCO        = colors.white

PAGE_W, PAGE_H = A4
MARGIN_L = 2.2 * cm
MARGIN_R = 2.2 * cm
MARGIN_T = 2.5 * cm
MARGIN_B = 2.5 * cm


# ── Número de página ──────────────────────────────────────────────────────────
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for page_num, state in enumerate(self._saved_page_states, start=1):
            self.__dict__.update(state)
            self.draw_page_number(page_num, num_pages)
            super().showPage()
        super().save()

    def draw_page_number(self, page_num, page_count):
        self.setFillColor(CINZA_MEDIO)
        self.setFont("Helvetica", 8)
        self.drawRightString(
            PAGE_W - MARGIN_R,
            1.2 * cm,
            f"Página {page_num} de {page_count}  |  Confidencial — Uso Restrito"
        )
        # linha de rodapé
        self.setStrokeColor(LINHA_TABELA)
        self.setLineWidth(0.5)
        self.line(MARGIN_L, 1.6 * cm, PAGE_W - MARGIN_R, 1.6 * cm)


def build_header(canvas_obj, doc):
    """Cabeçalho em todas as páginas."""
    canvas_obj.saveState()
    # Barra superior
    canvas_obj.setFillColor(AZUL_ESCURO)
    canvas_obj.rect(0, PAGE_H - 1.5 * cm, PAGE_W, 1.5 * cm, fill=1, stroke=0)
    # Texto cabeçalho
    canvas_obj.setFillColor(BRANCO)
    canvas_obj.setFont("Helvetica-Bold", 9)
    canvas_obj.drawString(MARGIN_L, PAGE_H - 0.95 * cm,
                          "BEE2PAY TRAVEL SOLUTIONS")
    canvas_obj.setFont("Helvetica", 8)
    canvas_obj.drawRightString(
        PAGE_W - MARGIN_R, PAGE_H - 0.95 * cm,
        "Gap Analysis PCI DSS v4.0.1  |  Maio 2026"
    )
    canvas_obj.restoreState()


# ── Estilos ───────────────────────────────────────────────────────────────────
def build_styles():
    base = getSampleStyleSheet()

    styles = {
        "cover_title": ParagraphStyle(
            "cover_title", fontName="Helvetica-Bold",
            fontSize=26, textColor=AZUL_ESCURO,
            leading=34, alignment=TA_LEFT, spaceAfter=6
        ),
        "cover_subtitle": ParagraphStyle(
            "cover_subtitle", fontName="Helvetica",
            fontSize=14, textColor=AZUL_MEDIO,
            leading=20, alignment=TA_LEFT, spaceAfter=4
        ),
        "cover_meta": ParagraphStyle(
            "cover_meta", fontName="Helvetica",
            fontSize=10, textColor=CINZA_MEDIO,
            leading=14, alignment=TA_LEFT
        ),
        "section_h1": ParagraphStyle(
            "section_h1", fontName="Helvetica-Bold",
            fontSize=13, textColor=BRANCO,
            leading=18, alignment=TA_LEFT,
            spaceAfter=0, spaceBefore=14,
            leftIndent=0, rightIndent=0,
            backColor=AZUL_ESCURO,
            borderPad=6
        ),
        "section_h2": ParagraphStyle(
            "section_h2", fontName="Helvetica-Bold",
            fontSize=11, textColor=AZUL_ESCURO,
            leading=15, alignment=TA_LEFT,
            spaceBefore=12, spaceAfter=4,
            borderPad=4
        ),
        "section_h3": ParagraphStyle(
            "section_h3", fontName="Helvetica-Bold",
            fontSize=10, textColor=AZUL_MEDIO,
            leading=14, alignment=TA_LEFT,
            spaceBefore=8, spaceAfter=3
        ),
        "body": ParagraphStyle(
            "body", fontName="Helvetica",
            fontSize=9.5, textColor=CINZA_ESCURO,
            leading=14, alignment=TA_JUSTIFY,
            spaceAfter=5
        ),
        "body_bold": ParagraphStyle(
            "body_bold", fontName="Helvetica-Bold",
            fontSize=9.5, textColor=CINZA_ESCURO,
            leading=14, alignment=TA_JUSTIFY
        ),
        "quote": ParagraphStyle(
            "quote", fontName="Helvetica-Oblique",
            fontSize=9, textColor=CINZA_MEDIO,
            leading=13, alignment=TA_JUSTIFY,
            leftIndent=12, rightIndent=12,
            spaceAfter=4
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName="Helvetica",
            fontSize=9.5, textColor=CINZA_ESCURO,
            leading=13, alignment=TA_LEFT,
            leftIndent=14, spaceAfter=2,
            bulletIndent=4
        ),
        "table_header": ParagraphStyle(
            "table_header", fontName="Helvetica-Bold",
            fontSize=8.5, textColor=BRANCO,
            leading=12, alignment=TA_CENTER
        ),
        "table_cell": ParagraphStyle(
            "table_cell", fontName="Helvetica",
            fontSize=8.5, textColor=CINZA_ESCURO,
            leading=12, alignment=TA_LEFT
        ),
        "table_cell_center": ParagraphStyle(
            "table_cell_center", fontName="Helvetica",
            fontSize=8.5, textColor=CINZA_ESCURO,
            leading=12, alignment=TA_CENTER
        ),
        "footer_note": ParagraphStyle(
            "footer_note", fontName="Helvetica-Oblique",
            fontSize=8, textColor=CINZA_MEDIO,
            leading=11, alignment=TA_JUSTIFY
        ),
        "criticidade_critico": ParagraphStyle(
            "criticidade_critico", fontName="Helvetica-Bold",
            fontSize=8.5, textColor=BRANCO,
            leading=12, alignment=TA_CENTER
        ),
        "criticidade_alto": ParagraphStyle(
            "criticidade_alto", fontName="Helvetica-Bold",
            fontSize=8.5, textColor=BRANCO,
            leading=12, alignment=TA_CENTER
        ),
        "criticidade_medio": ParagraphStyle(
            "criticidade_medio", fontName="Helvetica-Bold",
            fontSize=8.5, textColor=BRANCO,
            leading=12, alignment=TA_CENTER
        ),
    }
    return styles


# ── Helpers de tabela ─────────────────────────────────────────────────────────
def crit_badge(nivel, s):
    cor_map = {
        "CRÍTICO": VERMELHO,
        "ALTO":    LARANJA,
        "MÉDIO":   AMARELO_ESC,
    }
    cor = cor_map.get(nivel, CINZA_MEDIO)
    p = Paragraph(nivel, s[f"criticidade_{'critico' if nivel=='CRÍTICO' else 'alto' if nivel=='ALTO' else 'medio'}"])
    return p, cor


def make_section_title(text, s):
    """Retorna parágrafo com fundo azul escuro para seção H1."""
    return Paragraph(f"&nbsp;&nbsp;{text}", s["section_h1"])


# ── Construção do conteúdo ────────────────────────────────────────────────────
def build_story(s):
    story = []
    usable_w = PAGE_W - MARGIN_L - MARGIN_R

    # ── CAPA ─────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 3.5 * cm))
    story.append(HRFlowable(width="100%", thickness=3, color=AZUL_ESCURO, spaceAfter=14))
    story.append(Paragraph("RELATÓRIO DE GAP ANALYSIS", s["cover_title"]))
    story.append(Paragraph("PCI DSS v4.0.1", s["cover_subtitle"]))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        "Política de Segurança da Informação e Cibernética",
        ParagraphStyle("ct2", fontName="Helvetica-Bold", fontSize=16,
                       textColor=AZUL_MEDIO, leading=22, alignment=TA_LEFT)
    ))
    story.append(Spacer(1, 1.2 * cm))
    story.append(HRFlowable(width="100%", thickness=1, color=LINHA_TABELA, spaceAfter=14))

    meta = [
        ["Cliente",         "Bee2Pay Travel Solutions"],
        ["Documento base",  "PSI&C — Revisão Nº 2, fevereiro/2025"],
        ["Padrão aplicado", "PCI DSS v4.0.1 (Payment Card Industry Security Standards Council)"],
        ["Data de análise", "07 de maio de 2026"],
        ["Classificação",   "Confidencial — Uso Restrito"],
    ]
    meta_table = Table(meta, colWidths=[4.5 * cm, usable_w - 4.5 * cm])
    meta_table.setStyle(TableStyle([
        ("FONTNAME",    (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",    (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE",    (0, 0), (-1, -1), 9.5),
        ("TEXTCOLOR",   (0, 0), (0, -1), AZUL_MEDIO),
        ("TEXTCOLOR",   (1, 0), (1, -1), CINZA_ESCURO),
        ("TOPPADDING",  (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW",   (0, 0), (-1, -2), 0.3, LINHA_TABELA),
        ("VALIGN",      (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 1.5 * cm))
    story.append(HRFlowable(width="100%", thickness=3, color=AZUL_ESCURO))
    story.append(PageBreak())

    # ── 1. SUMÁRIO EXECUTIVO ──────────────────────────────────────────────────
    story.append(make_section_title("1. SUMÁRIO EXECUTIVO", s))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        "A análise realizada sobre a Política de Segurança da Informação e Cibernética (PSI&C) "
        "da Bee2Pay Travel Solutions identificou <b>11 gaps de conformidade</b> em relação aos requisitos "
        "do PCI DSS v4.0.1 — padrão atualmente vigente e de cumprimento obrigatório desde "
        "<b>31 de março de 2024</b>, com requisitos futuros tornados mandatórios em 31 de março de 2025.",
        s["body"]
    ))
    story.append(Paragraph(
        "A política, revisada em fevereiro/2025, permanece estruturalmente referenciada no padrão "
        "<b>PCI DSS v3.2.1</b>, aposentado em março de 2024, e apresenta lacunas materiais nos temas de "
        "autenticação multifator, comprimento de senhas, gestão de terceiros, análise de risco direcionada "
        "e programa de conscientização. Três dos gaps identificados são classificados como <b>Críticos</b> "
        "por exporem a organização a não-conformidade direta e verificável pelo QSA em qualquer processo "
        "de auditoria ou renovação de certificação.",
        s["body"]
    ))
    story.append(Spacer(1, 0.4 * cm))

    # Painel de totais — nomes de estilo únicos para evitar colisão de cache
    def _num_style(name, cor_texto):
        return ParagraphStyle(
            name, fontName="Helvetica-Bold", fontSize=26,
            textColor=cor_texto, alignment=TA_CENTER, leading=30
        )

    def _lbl_style(name, cor_texto):
        return ParagraphStyle(
            name, fontName="Helvetica-Bold", fontSize=8,
            textColor=cor_texto, alignment=TA_CENTER, leading=11
        )

    w4 = usable_w / 4
    totais = [
        # linha de rótulos
        [Paragraph("CRÍTICOS",     _lbl_style("lbl_crit", BRANCO)),
         Paragraph("ALTOS",        _lbl_style("lbl_alto", BRANCO)),
         Paragraph("MÉDIOS",       _lbl_style("lbl_med",  BRANCO)),
         Paragraph("TOTAL DE GAPS",_lbl_style("lbl_tot",  AZUL_ESCURO))],
        # linha de números
        [Paragraph("3",  _num_style("num_crit", BRANCO)),
         Paragraph("4",  _num_style("num_alto", BRANCO)),
         Paragraph("4",  _num_style("num_med",  BRANCO)),
         Paragraph("11", _num_style("num_tot",  AZUL_ESCURO))],
    ]
    tot_table = Table(totais, colWidths=[w4, w4, w4, w4],
                      rowHeights=[1.0 * cm, 1.6 * cm])
    tot_table.setStyle(TableStyle([
        # fundos por coluna
        ("BACKGROUND",    (0, 0), (0, -1), VERMELHO),
        ("BACKGROUND",    (1, 0), (1, -1), LARANJA),
        ("BACKGROUND",    (2, 0), (2, -1), AMARELO_ESC),
        ("BACKGROUND",    (3, 0), (3, -1), CINZA_CLARO),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, 0), 6),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 4),
        ("TOPPADDING",    (0, 1), (-1, 1), 4),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
        ("BOX",           (0, 0), (-1, -1), 0.5, LINHA_TABELA),
        ("INNERGRID",     (0, 0), (-1, -1), 0.5, BRANCO),
    ]))
    story.append(tot_table)
    story.append(Spacer(1, 0.5 * cm))

    # ── 2. CONTEXTO E BASE DE ANÁLISE ────────────────────────────────────────
    story.append(make_section_title("2. CONTEXTO E BASE DE ANÁLISE", s))
    story.append(Spacer(1, 0.3 * cm))

    col1 = 5.2 * cm
    col2 = usable_w - col1

    def _ctx_key(txt):
        return Paragraph(txt, ParagraphStyle(
            "ctx_k", fontName="Helvetica-Bold", fontSize=8.5,
            textColor=AZUL_MEDIO, leading=12, wordWrap="LTR"
        ))

    def _ctx_val(txt):
        return Paragraph(txt, ParagraphStyle(
            "ctx_v", fontName="Helvetica", fontSize=8.5,
            textColor=CINZA_ESCURO, leading=12, wordWrap="LTR"
        ))

    ctx_data = [
        [Paragraph("Item", s["table_header"]), Paragraph("Detalhe", s["table_header"])],
        [_ctx_key("Padrão de referência"),
         _ctx_val("PCI DSS v4.0.1 (abril 2024)")],
        [_ctx_key("Padrão anterior citado na política"),
         _ctx_val("PCI DSS v3.2.1 (aposentado em 31/03/2024)")],
        [_ctx_key("Requisitos PCI DSS primariamente mapeados"),
         _ctx_val("8.3, 8.4, 12.1, 12.2, 12.3, 12.5, 12.6, 12.7, 12.8, 12.10")],
        [_ctx_key("Escopo do documento analisado"),
         _ctx_val("PSI&C — 24 páginas, Revisão Nº 2, fev/2025")],
        [_ctx_key("Metodologia"),
         _ctx_val("Leitura integral do documento + mapeamento cláusula por cláusula "
                  "contra os requisitos do PCI DSS v4.0.1")],
    ]
    ctx_table = Table(ctx_data, colWidths=[col1, col2])
    ctx_table.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), AZUL_ESCURO),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [BRANCO, CINZA_CLARO]),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
        ("BOX",           (0, 0), (-1, -1), 0.5, LINHA_TABELA),
        ("INNERGRID",     (0, 0), (-1, -1), 0.3, LINHA_TABELA),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(ctx_table)
    story.append(Spacer(1, 0.5 * cm))

    # ── 3. MAPA CONSOLIDADO DE GAPS ───────────────────────────────────────────
    story.append(make_section_title("3. MAPA CONSOLIDADO DE GAPS", s))
    story.append(Spacer(1, 0.3 * cm))

    gap_headers = ["#", "Gap", "Seção da Política", "Requisito PCI DSS v4.0.1", "Criticidade"]
    gaps_raw = [
        ("G-01", "Referência explícita ao PCI DSS v3.2.1 (aposentado)", "§3.2", "12.1.1 / 12.8.4", "CRÍTICO"),
        ("G-02", "Comprimento mínimo de senha inadequado (8 vs. 12 caracteres)", "§4.5", "8.3.6", "CRÍTICO"),
        ("G-03", "Ausência de requisito de Autenticação Multifator (MFA)", "§4.5", "8.4.1 / 8.4.2 / 8.4.3", "CRÍTICO"),
        ("G-04", "Responsabilidade de Segurança não atribuída ao CISO / Executivo", "§3.4 / §2", "12.1.4", "ALTO"),
        ("G-05", "Programa de conscientização sem obrigatoriedade e sem escopo mínimo", "§4.12", "12.6.3 / 12.6.3.1 / 12.6.3.2", "ALTO"),
        ("G-06", "Gestão de Terceiros (TPSP) incompleta — sem matriz de responsabilidades", "§3.2", "12.8.2 / 12.8.3 / 12.8.5", "ALTO"),
        ("G-07", "Resposta a Incidentes superficial — sem papéis 24/7 e sem teste anual", "§4.10 / §3.3", "12.10.2 / 12.10.3 / 12.10.7", "ALTO"),
        ("G-08", "Ausência de Análise de Risco Direcionada (Targeted Risk Analysis)", "Ausente", "12.3.1", "MÉDIO"),
        ("G-09", "Ausência de confirmação e documentação anual do escopo PCI (CDE)", "Ausente", "12.5.1 / 12.5.2", "MÉDIO"),
        ("G-10", "Criptografia — versões de protocolo e revisão anual de cipher suites não endereçadas", "§4.7", "12.3.3 / 4.2.1", "MÉDIO"),
        ("G-11", "Ausência de triagem de pessoal com acesso ao CDE", "Ausente", "12.7.1", "MÉDIO"),
    ]

    cor_crit = {
        "CRÍTICO": VERMELHO,
        "ALTO":    LARANJA,
        "MÉDIO":   AMARELO_ESC,
    }

    gap_data = [[Paragraph(h, s["table_header"]) for h in gap_headers]]
    for g in gaps_raw:
        cor = cor_crit[g[4]]
        badge = Paragraph(g[4], ParagraphStyle(
            "badge", fontName="Helvetica-Bold", fontSize=8,
            textColor=BRANCO, alignment=TA_CENTER
        ))
        gap_data.append([
            Paragraph(g[0], s["table_cell_center"]),
            Paragraph(g[1], s["table_cell"]),
            Paragraph(g[2], s["table_cell_center"]),
            Paragraph(g[3], s["table_cell_center"]),
            badge,
        ])

    col_widths = [1.2*cm, 6.8*cm, 2.5*cm, 4.0*cm, 2.0*cm]
    gap_table = Table(gap_data, colWidths=col_widths, repeatRows=1)

    ts = [
        ("BACKGROUND",    (0, 0), (-1, 0), AZUL_ESCURO),
        ("TEXTCOLOR",     (0, 0), (-1, 0), BRANCO),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0), 8.5),
        ("ALIGN",         (0, 0), (0, -1), "CENTER"),
        ("ALIGN",         (2, 0), (2, -1), "CENTER"),
        ("ALIGN",         (3, 0), (3, -1), "CENTER"),
        ("ALIGN",         (4, 0), (4, -1), "CENTER"),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [BRANCO, CINZA_CLARO]),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 5),
        ("BOX",           (0, 0), (-1, -1), 0.5, LINHA_TABELA),
        ("INNERGRID",     (0, 0), (-1, -1), 0.3, LINHA_TABELA),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("FONTNAME",      (0, 1), (0, -1), "Helvetica-Bold"),
    ]
    # Cor das células de criticidade
    for i, g in enumerate(gaps_raw, start=1):
        ts.append(("BACKGROUND", (4, i), (4, i), cor_crit[g[4]]))

    gap_table.setStyle(TableStyle(ts))
    story.append(gap_table)
    story.append(Spacer(1, 0.5 * cm))

    # ── 4. DETALHAMENTO DOS GAPS ─────────────────────────────────────────────
    story.append(PageBreak())
    story.append(make_section_title("4. DETALHAMENTO DOS GAPS", s))
    story.append(Spacer(1, 0.3 * cm))

    gaps_detail = [
        {
            "id": "G-01",
            "titulo": "Referência ao PCI DSS v3.2.1 (Aposentado)",
            "crit": "CRÍTICO",
            "secao": "§3.2",
            "req": "12.1.1 / 12.8.4",
            "politica": (
                '"Os prestadores de serviço citados acima estão em conformidade com o '
                'PCI DSS versão 3.2.1 e a Bee2Pay monitora constantemente os prestadores e sua certificação AoC."'
            ),
            "exige": (
                "O PCI DSS v3.2.1 foi formalmente aposentado em 31 de março de 2024. Qualquer referência a esse "
                "padrão como base de conformidade — da própria organização ou de seus prestadores — é inválida "
                "para fins de certificação. O Requisito 12.8.4 exige que o monitoramento de conformidade dos TPSPs "
                "seja baseado no padrão vigente."
            ),
            "impacto": (
                "Auditores QSA identificarão a referência diretamente como finding de não-conformidade. "
                "O AoC emitido por qualquer TPSP ainda referenciado ao PCI DSS v3.2.1 não será aceito "
                "como evidência de controle após a data de aposentadoria do padrão."
            ),
            "acao": [
                "Substituir toda menção ao PCI DSS v3.2.1 por PCI DSS v4.0.1 na política.",
                "Atualizar o processo de monitoramento de AoC dos TPSPs para exigir certificações emitidas sob o padrão v4.0.1.",
                "Adicionar a exigência de que TPSPs forneçam evidências de conformidade com PCI DSS v4.0.1 nos acordos e no ciclo anual de revisão.",
            ],
        },
        {
            "id": "G-02",
            "titulo": "Comprimento Mínimo de Senha Inadequado",
            "crit": "CRÍTICO",
            "secao": "§4.5",
            "req": "8.3.6",
            "politica": (
                '"As senhas devem conter no mínimo 8 caracteres, dentre os quais letras maiúsculas e '
                'minúsculas, números e caracteres especiais."'
            ),
            "exige": (
                "O Requisito 8.3.6 (mandatório desde 31/03/2025) estabelece que senhas usadas como fator de "
                "autenticação devem ter, no mínimo, 12 caracteres — ou 8 caracteres apenas quando o sistema "
                "não suportar tecnicamente 12, o que deve ser documentado e tratado como exceção controlada."
            ),
            "impacto": (
                "Qualquer sistema que aceite senhas de 8 caracteres sem justificativa técnica formal estará "
                "em não-conformidade com um requisito verificável e mensurável pelo QSA. "
                "Este é um finding direto em assessments de SAQ ou ROC."
            ),
            "acao": [
                "Atualizar o requisito de comprimento mínimo de senhas para 12 caracteres na política.",
                "Para sistemas legados que não suportem 12 caracteres: documentar a limitação técnica, "
                "aplicar controles compensatórios e incluir em roadmap de remediação com prazo definido.",
                "Revisar a Política de Gestão de Acessos e Usuários de forma consistente.",
            ],
        },
        {
            "id": "G-03",
            "titulo": "Ausência de Autenticação Multifator (MFA)",
            "crit": "CRÍTICO",
            "secao": "§4.5",
            "req": "8.4.1 / 8.4.2 / 8.4.3",
            "politica": (
                "A seção de identidade de usuários trata apenas de usuário e senha. "
                "Não há qualquer menção a MFA em nenhuma seção da política."
            ),
            "exige": (
                "O Requisito 8.4 expandiu significativamente o escopo obrigatório de MFA: "
                "8.4.1 — MFA obrigatório para todos os acessos administrativos não-console ao CDE; "
                "8.4.2 — MFA obrigatório para todos os acessos ao CDE (mandatório desde 31/03/2025); "
                "8.4.3 — MFA obrigatório para todos os acessos remotos à rede que partem de fora do ambiente."
            ),
            "impacto": (
                "Ausência de MFA para acesso ao CDE representa uma das não-conformidades mais frequentemente "
                "identificadas em auditorias PCI DSS v4.0.1. Dados os parceiros de escopo "
                "(Braspag, MasterCard, AWS), o perímetro de CDE da Bee2Pay possui múltiplas "
                "superfícies de acesso que requerem MFA."
            ),
            "acao": [
                "Inserir seção dedicada a MFA na PSI&C definindo os casos obrigatórios de uso "
                "(acesso administrativo ao CDE, qualquer acesso ao CDE, acesso remoto).",
                "Referenciar a Política de Gestão de Acessos para os procedimentos operacionais de provisionamento de MFA.",
                "Definir os fatores aceitos (TOTP, FIDO2, hardware token) e os proibidos.",
            ],
        },
        {
            "id": "G-04",
            "titulo": "Responsabilidade de Segurança Não Atribuída Formalmente ao CISO ou Executivo",
            "crit": "ALTO",
            "secao": "§3.4 / §2",
            "req": "12.1.4",
            "politica": (
                "A responsabilidade pela segurança cibernética é atribuída à "
                '"Gerência de Tecnologia", sem designação de cargo individual com responsabilidade executiva formal.'
            ),
            "exige": (
                "O Requisito 12.1.4 exige que a responsabilidade pela segurança da informação seja formalmente "
                "atribuída a um CISO ou a outro membro do executive management com conhecimento comprovado "
                "em segurança da informação, com atribuição documentada."
            ),
            "impacto": (
                "A atribuição genérica a uma 'gerência' não satisfaz o requisito de responsabilidade executiva "
                "nominal. Em uma auditoria QSA, a ausência de um responsável nomeado pode resultar em finding "
                "em 12.1.4, afetando o resultado do ROC."
            ),
            "acao": [
                "Nomear formalmente o cargo responsável (CISO, Diretor de Segurança ou equivalente) na política.",
                "Documentar as atribuições executivas de segurança em ata de comitê ou instrumento equivalente.",
                "Garantir que esse responsável participe formalmente do processo de revisão e aprovação da política.",
            ],
        },
        {
            "id": "G-05",
            "titulo": "Programa de Conscientização Sem Obrigatoriedade e Sem Escopo Mínimo",
            "crit": "ALTO",
            "secao": "§4.12",
            "req": "12.6.3 / 12.6.3.1 / 12.6.3.2",
            "politica": (
                '"Como medidas complementares ainda poderão ser disponibilizados treinamentos, '
                'eventos relacionados à segurança da informação..."'
            ),
            "exige": (
                "O Requisito 12.6.3 exige treinamento de conscientização obrigatório na admissão e ao menos "
                "uma vez a cada 12 meses. Os sub-requisitos 12.6.3.1 e 12.6.3.2 tornam obrigatória a cobertura "
                "de phishing/engenharia social e da política de uso aceitável de tecnologias, respectivamente."
            ),
            "impacto": (
                "O uso do verbo 'poderão' caracteriza o programa como opcional, diretamente contrário ao "
                "requisito. A ausência de evidências de treinamento anual obrigatório é um dos findings "
                "mais comuns e mais fáceis de identificar por um QSA."
            ),
            "acao": [
                "Reescrever a seção de conscientização substituindo a linguagem permissiva por obrigação formal.",
                "Incluir os temas mínimos exigidos: phishing, engenharia social, uso aceitável de tecnologia.",
                "Definir frequência: admissão + anual obrigatório + confirmação de ciência do colaborador.",
                "Definir mecanismo de rastreamento de conclusão e evidência para o QSA.",
            ],
        },
        {
            "id": "G-06",
            "titulo": "Gestão de Terceiros (TPSP) Incompleta",
            "crit": "ALTO",
            "secao": "§3.2",
            "req": "12.8.2 / 12.8.3 / 12.8.5",
            "politica": (
                "A seção lista os TPSPs do escopo CDE e menciona monitoramento de AoC. "
                "Não há menção a acordos contratuais de responsabilidade, processo de due diligence "
                "para novos TPSPs, ou matriz de responsabilidades."
            ),
            "exige": (
                "12.8.2 — Acordos escritos com TPSPs devem incluir reconhecimento explícito de responsabilidade "
                "pela segurança dos dados de conta. "
                "12.8.3 — Processo formalizado de due diligence antes do engajamento de novos TPSPs. "
                "12.8.5 — Manutenção de Responsibility Assignment Matrix (RAM) documentando a divisão de controles."
            ),
            "impacto": (
                "A ausência de RAM e de cláusulas contratuais explícitas coloca a Bee2Pay em situação "
                "de responsabilidade compartilhada não documentada com TPSPs críticos como Braspag e AWS, "
                "impedindo a delimitação clara do escopo de auditoria."
            ),
            "acao": [
                "Incluir na política a exigência de contratos com cláusulas explícitas de responsabilidade "
                "PCI DSS para todo TPSP do escopo CDE.",
                "Formalizar o processo de due diligence de novos fornecedores do escopo.",
                "Criar e manter uma Responsibility Assignment Matrix (RAM) documentando a divisão de controles.",
                "Definir o ciclo anual de revisão dos acordos e do status de conformidade.",
            ],
        },
        {
            "id": "G-07",
            "titulo": "Resposta a Incidentes Superficial",
            "crit": "ALTO",
            "secao": "§4.10 / §3.3",
            "req": "12.10.2 / 12.10.3 / 12.10.7",
            "politica": (
                "O incidente é reportado ao suporte corporativo, que abre chamado e redireciona. "
                "Em casos de indisponibilidade, instala-se uma 'sala de crise'. "
                "O detalhamento é mínimo e remete à Política de Gestão de Incidentes sem definir conteúdo mínimo."
            ),
            "exige": (
                "12.10.2 — Plano de IR deve ser revisado e testado ao menos uma vez a cada 12 meses. "
                "12.10.3 — Pessoal específico deve estar disponível em regime 24x7 para resposta. "
                "12.10.7 (mandatório desde 31/03/2025) — Mecanismos automatizados devem detectar: "
                "armazenamento de PAN em computadores pessoais, wireless não autorizado, conexões não autorizadas."
            ),
            "impacto": (
                "A falta de designação 24x7 e de teste anual documentado são findings diretos. "
                "A ausência de detecção automatizada de PAN fora do CDE é um requisito novo "
                "(12.10.7) com alto potencial de exposição em auditorias de 2025/2026."
            ),
            "acao": [
                "Definir na política a exigência de disponibilidade 24x7 para resposta a incidentes.",
                "Estabelecer a obrigatoriedade de teste e revisão anual do plano de IR com evidência documentada.",
                "Incluir a exigência de mecanismos automatizados de detecção de PAN fora do ambiente controlado.",
                "Descrever os papéis e responsabilidades mínimos do time de resposta.",
            ],
        },
        {
            "id": "G-08",
            "titulo": "Ausência de Análise de Risco Direcionada (Targeted Risk Analysis — TRA)",
            "crit": "MÉDIO",
            "secao": "Ausente",
            "req": "12.3.1",
            "politica": "O conceito de Targeted Risk Analysis (TRA) não existe na política.",
            "exige": (
                "O Requisito 12.3.1 introduz a TRA como mecanismo obrigatório para todos os requisitos "
                "PCI DSS que permitem flexibilidade na frequência de execução. A organização deve documentar "
                "formalmente a análise de risco que justifica cada frequência escolhida."
            ),
            "impacto": (
                "Sem TRA documentada, a organização não pode justificar formalmente ao QSA as frequências "
                "de execução de controles que utilizam a abordagem 'definida pela entidade'. "
                "Isso pode invalidar controles existentes que seriam, de outra forma, conformes."
            ),
            "acao": [
                "Inserir na política a definição e obrigatoriedade do processo de TRA.",
                "Criar ou referenciar um procedimento de TRA que cubra os requisitos flexíveis relevantes.",
            ],
        },
        {
            "id": "G-09",
            "titulo": "Ausência de Confirmação Anual do Escopo PCI (CDE)",
            "crit": "MÉDIO",
            "secao": "Ausente",
            "req": "12.5.1 / 12.5.2",
            "politica": "A política não menciona confirmação periódica do escopo do CDE.",
            "exige": (
                "12.5.1 — Manter inventário atualizado de todos os componentes de sistema no escopo PCI DSS. "
                "12.5.2 — O escopo PCI DSS deve ser confirmado e documentado ao menos uma vez a cada "
                "12 meses e após mudanças significativas no ambiente."
            ),
            "impacto": (
                "A ausência de um processo formal de confirmação de escopo é um finding recorrente em auditorias "
                "v4.0.1. Sem este processo, sistemas fora do escopo podem ser inadvertidamente adicionados "
                "ao CDE ou vice-versa, comprometendo toda a avaliação."
            ),
            "acao": [
                "Incluir na política a obrigatoriedade de revisão e confirmação anual do escopo do CDE.",
                "Definir o responsável, o processo e a evidência de conclusão desta revisão.",
            ],
        },
        {
            "id": "G-10",
            "titulo": "Criptografia: Versões de Protocolo e Revisão Anual de Cipher Suites",
            "crit": "MÉDIO",
            "secao": "§4.7",
            "req": "12.3.3 / 4.2.1",
            "politica": (
                '"A totalidade dos serviços disponibilizados pela Bee2Pay deve ser disponibilizada através '
                'de protocolos seguros como HTTPS, TLS, SSH." — Sem especificação de versões mínimas ou revisão periódica.'
            ),
            "exige": (
                "4.2.1 — TLS 1.0 e TLS 1.1 são explicitamente proibidos; o padrão exige TLS 1.2 como mínimo. "
                "12.3.3 — Todos os cipher suites e protocolos criptográficos em uso devem ser documentados "
                "e revisados ao menos uma vez a cada 12 meses."
            ),
            "impacto": (
                "A menção genérica a 'TLS' sem especificação de versão pode ser interpretada como permissão "
                "implícita ao uso de TLS 1.0/1.1, protocolos com vulnerabilidades conhecidas (POODLE, BEAST). "
                "A ausência de revisão anual de cipher suites impede a identificação de algoritmos deprecados."
            ),
            "acao": [
                "Especificar as versões mínimas aceitas (TLS 1.2+) e as explicitamente proibidas (TLS 1.0, TLS 1.1, SSL).",
                "Incluir a obrigatoriedade de revisão anual dos cipher suites e protocolos em uso.",
                "Ampliar a seção de gestão de ciclo de vida de chaves criptográficas.",
            ],
        },
        {
            "id": "G-11",
            "titulo": "Ausência de Triagem de Pessoal com Acesso ao CDE",
            "crit": "MÉDIO",
            "secao": "Ausente",
            "req": "12.7.1",
            "politica": (
                "A política não menciona processo de triagem ou background check de colaboradores "
                "antes do acesso ao CDE."
            ),
            "exige": (
                "O Requisito 12.7.1 exige que potenciais colaboradores que terão acesso ao CDE sejam "
                "triados antes da contratação, dentro dos limites impostos pela legislação local."
            ),
            "impacto": (
                "Sem triagem documentada, a organização não pode evidenciar ao QSA que controles de "
                "insider threat estão em vigor para o pessoal com acesso ao ambiente de dados de cartão."
            ),
            "acao": [
                "Incluir na política a exigência de triagem prévia para colaboradores com acesso ao CDE.",
                "Referenciar os limites da LGPD aplicáveis ao processo de background check.",
                "Definir o responsável pelo processo e a documentação de evidência.",
            ],
        },
    ]

    cor_crit_bg = {
        "CRÍTICO": VERMELHO,
        "ALTO":    LARANJA,
        "MÉDIO":   AMARELO_ESC,
    }

    for gap in gaps_detail:
        cor_bg = cor_crit_bg[gap["crit"]]

        # Cabeçalho do gap — tabela 2 colunas
        badge_p = Paragraph(gap["crit"], ParagraphStyle(
            "gb", fontName="Helvetica-Bold", fontSize=9,
            textColor=BRANCO, alignment=TA_CENTER
        ))
        id_p = Paragraph(gap["id"], ParagraphStyle(
            "gid", fontName="Helvetica-Bold", fontSize=10,
            textColor=BRANCO, alignment=TA_LEFT
        ))
        titulo_p = Paragraph(gap["titulo"], ParagraphStyle(
            "gtit", fontName="Helvetica-Bold", fontSize=10,
            textColor=BRANCO, alignment=TA_LEFT
        ))
        req_p = Paragraph(f"Req. PCI DSS v4.0.1: {gap['req']}  |  Seção: {gap['secao']}", ParagraphStyle(
            "greq", fontName="Helvetica", fontSize=8.5,
            textColor=BRANCO, alignment=TA_LEFT
        ))

        hdr_left = Table([[id_p], [titulo_p], [req_p]], colWidths=[usable_w - 2.5*cm])
        hdr_left.setStyle(TableStyle([
            ("TOPPADDING",    (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ]))

        hdr_table = Table([[hdr_left, badge_p]], colWidths=[usable_w - 2.5*cm, 2.5*cm])
        hdr_table.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), cor_bg),
            ("TOPPADDING",    (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ]))

        # Corpo do gap
        body_rows = [
            [Paragraph("O que diz a política atual:", s["body_bold"]),
             Paragraph(f'"{gap["politica"]}"', s["quote"])],
            [Paragraph("O que o PCI DSS v4.0.1 exige:", s["body_bold"]),
             Paragraph(gap["exige"], s["body"])],
            [Paragraph("Impacto do gap:", s["body_bold"]),
             Paragraph(gap["impacto"], s["body"])],
        ]
        body_table = Table(body_rows, colWidths=[3.8*cm, usable_w - 3.8*cm])
        body_table.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (0, -1), CINZA_CLARO),
            ("FONTNAME",      (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE",      (0, 0), (-1, -1), 9),
            ("TOPPADDING",    (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING",   (0, 0), (-1, -1), 6),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
            ("VALIGN",        (0, 0), (-1, -1), "TOP"),
            ("BOX",           (0, 0), (-1, -1), 0.5, LINHA_TABELA),
            ("INNERGRID",     (0, 0), (-1, -1), 0.3, LINHA_TABELA),
            ("TEXTCOLOR",     (0, 0), (0, -1), AZUL_MEDIO),
        ]))

        # Ações recomendadas
        acoes_content = []
        for i, acao in enumerate(gap["acao"], 1):
            acoes_content.append(
                Paragraph(f"{i}.  {acao}", s["bullet"])
            )

        acoes_header = Paragraph("Ações recomendadas:", ParagraphStyle(
            "ah", fontName="Helvetica-Bold", fontSize=9,
            textColor=AZUL_ESCURO, alignment=TA_LEFT
        ))

        acao_inner = [[acoes_header]] + [[a] for a in acoes_content]
        acao_table = Table(acao_inner, colWidths=[usable_w])
        acao_table.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), HexColor("#E8EEF5")),
            ("TOPPADDING",    (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ("BOX",           (0, 0), (-1, -1), 0.5, LINHA_TABELA),
        ]))

        story.append(KeepTogether([hdr_table, body_table, acao_table]))
        story.append(Spacer(1, 0.4 * cm))

    # ── 5. QUADRO DE PRIORIZAÇÃO ─────────────────────────────────────────────
    story.append(PageBreak())
    story.append(make_section_title("5. QUADRO RESUMO DE PRIORIZAÇÃO", s))
    story.append(Spacer(1, 0.3 * cm))

    prio_headers = ["Prioridade", "Gaps", "Prazo Recomendado", "Justificativa"]
    prio_data = [
        [Paragraph(h, s["table_header"]) for h in prio_headers],
        [
            Paragraph("IMEDIATO\n(0–30 dias)", ParagraphStyle(
                "pi", fontName="Helvetica-Bold", fontSize=9,
                textColor=BRANCO, alignment=TA_CENTER
            )),
            Paragraph("G-01, G-02, G-03", s["table_cell_center"]),
            Paragraph("Até junho/2026", s["table_cell_center"]),
            Paragraph("Não-conformidade direta, verificável em qualquer auditoria QSA atual.", s["table_cell"]),
        ],
        [
            Paragraph("CURTO PRAZO\n(30–90 dias)", ParagraphStyle(
                "pc", fontName="Helvetica-Bold", fontSize=9,
                textColor=BRANCO, alignment=TA_CENTER
            )),
            Paragraph("G-04, G-05,\nG-06, G-07", s["table_cell_center"]),
            Paragraph("Até agosto/2026", s["table_cell_center"]),
            Paragraph("Impacto material em program maturity e risco operacional.", s["table_cell"]),
        ],
        [
            Paragraph("MÉDIO PRAZO\n(90–180 dias)", ParagraphStyle(
                "pm", fontName="Helvetica-Bold", fontSize=9,
                textColor=BRANCO, alignment=TA_CENTER
            )),
            Paragraph("G-08, G-09,\nG-10, G-11", s["table_cell_center"]),
            Paragraph("Até novembro/2026", s["table_cell_center"]),
            Paragraph("Requisitos novos do v4.0.1, menor exposição imediata, mas mandatórios para renovação.", s["table_cell"]),
        ],
    ]
    prio_widths = [3.0*cm, 3.0*cm, 3.5*cm, usable_w - 9.5*cm]
    prio_table = Table(prio_data, colWidths=prio_widths)
    prio_table.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), AZUL_ESCURO),
        ("BACKGROUND",    (0, 1), (0, 1), VERMELHO),
        ("BACKGROUND",    (0, 2), (0, 2), LARANJA),
        ("BACKGROUND",    (0, 3), (0, 3), AMARELO_ESC),
        ("TEXTCOLOR",     (0, 0), (-1, 0), BRANCO),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0), 8.5),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [BRANCO, CINZA_CLARO, BRANCO]),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("ALIGN",         (3, 1), (3, -1), "LEFT"),
        ("BOX",           (0, 0), (-1, -1), 0.5, LINHA_TABELA),
        ("INNERGRID",     (0, 0), (-1, -1), 0.3, LINHA_TABELA),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(prio_table)
    story.append(Spacer(1, 0.5 * cm))

    # ── 6. PRÓXIMOS PASSOS ───────────────────────────────────────────────────
    story.append(make_section_title("6. PRÓXIMOS PASSOS RECOMENDADOS", s))
    story.append(Spacer(1, 0.3 * cm))

    passos = [
        ("1", "Revisão emergencial da PSI&C",
         "Atualizar os Gaps G-01 a G-03 em ciclo acelerado sem aguardar o próximo ciclo anual de revisão, "
         "com nova aprovação pelo Comitê Tático."),
        ("2", "Revisão das políticas satélite",
         "Os gaps identificados nesta política têm reflexo direto nas políticas de Gestão de Acessos, "
         "Gestão de Incidentes e Controles Criptográficos — análise equivalente deve ser conduzida naqueles documentos."),
        ("3", "Sessão de validação com QSA",
         "Recomenda-se alinhar as alterações com o QSA responsável pela próxima certificação antes da "
         "publicação da versão revisada, para validar que a redação atende ao escrutínio de auditoria."),
        ("4", "Gap Assessment das demais políticas",
         "Este relatório cobre exclusivamente a PSI&C. A análise das demais 17 políticas do portfólio "
         "identificado deve ser conduzida de forma estruturada para produzir um mapa completo de conformidade."),
    ]

    for num, titulo, desc in passos:
        passo_data = [
            [
                Paragraph(num, ParagraphStyle(
                    "pnum", fontName="Helvetica-Bold", fontSize=14,
                    textColor=BRANCO, alignment=TA_CENTER
                )),
                Table([
                    [Paragraph(titulo, ParagraphStyle(
                        "ptit", fontName="Helvetica-Bold", fontSize=10,
                        textColor=AZUL_ESCURO
                    ))],
                    [Paragraph(desc, s["body"])],
                ], colWidths=[usable_w - 1.8*cm])
            ]
        ]
        passo_table = Table(passo_data, colWidths=[1.2*cm, usable_w - 1.2*cm])
        passo_table.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (0, 0), AZUL_MEDIO),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING",   (0, 0), (0, 0), 4),
            ("LEFTPADDING",   (1, 0), (1, 0), 10),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("BOX",           (0, 0), (-1, -1), 0.5, LINHA_TABELA),
        ]))
        story.append(passo_table)
        story.append(Spacer(1, 0.25 * cm))

    # ── Nota final ───────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=LINHA_TABELA, spaceAfter=8))
    story.append(Paragraph(
        "Este relatório foi produzido com base na leitura integral do documento e no PCI DSS v4.0.1 "
        "(Payment Card Industry Security Standards Council, abril 2024). "
        "Não substitui uma avaliação formal conduzida por QSA certificado. "
        "Classificação: Confidencial — Uso Restrito — Bee2Pay Travel Solutions.",
        s["footer_note"]
    ))

    return story


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    output_dir = "/home/trick/politicas_pci"
    filename = "analise_Política de Segurança da Informação e Cibernética.pdf"
    output_path = os.path.join(output_dir, filename)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T + 1.5 * cm,   # espaço para o cabeçalho
        bottomMargin=MARGIN_B,
        title="Gap Analysis PCI DSS v4.0.1 — PSI&C — Bee2Pay",
        author="Análise de Conformidade PCI DSS v4.0.1",
        subject="Política de Segurança da Informação e Cibernética",
    )

    styles = build_styles()
    story = build_story(styles)

    doc.build(
        story,
        onFirstPage=build_header,
        onLaterPages=build_header,
        canvasmaker=NumberedCanvas,
    )
    print(f"PDF gerado: {output_path}")


if __name__ == "__main__":
    main()
