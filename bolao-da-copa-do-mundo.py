from reportlab.lib.pagesizes import a4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect, Circle, Polygon, Line
from reportlab.pdfgen import canvas

# --- INTERAÇÃO COM O USUÁRIO (INPUTS) ---
print("="*40)
print("   CONFIGURAÇÃO DO BOLÃO COM BANDEIRAS")
print("="*40)
time1 = input("Digite o nome do Time 1 (Ex: Brasil): ").strip()
time2 = input("Digite o nome do Time 2 (Ex: Escócia): ").strip()
data_jogo = input("Digite a data do jogo (Ex: 24/06): ").strip()
print("="*40)
print("Gerando o PDF... Por favor, aguarde.")

# TRATAMENTO DE TEXTO PARA O LAYOUT
time1_upper = time1.upper()
time2_upper = time2.upper()
time1_cap = time1.capitalize()
time2_cap = time2.capitalize()

pdf_path = f"bolao_{time1.lower()}_x_{time2.lower()}.pdf"


# --- GERADOR DINÂMICO DE PÁGINAS (Página X de Y) ---
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            super().showPage()
        super().save()

    def draw_page_number(self, page_count):
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor('#666666'))
        text = f"Página {self._pageNumber} de {page_count}"
        self.drawRightString(a4[0] - 28, 15, text)


# --- FUNÇÕES VETORIAIS DAS BANDEIRAS FIXAS ---
def get_brazil_flag():
    d = Drawing(22, 15)
    d.add(Rect(0, 0, 22, 15, fillColor=colors.HexColor('#009c3b'), strokeColor=None))
    d.add(Polygon([11, 13.5, 20, 7.5, 11, 1.5, 2, 7.5], fillColor=colors.HexColor('#ffdf00'), strokeColor=None))
    d.add(Circle(11, 7.5, 3.5, fillColor=colors.HexColor('#002776'), strokeColor=None))
    return d

def get_scotland_flag():
    d = Drawing(22, 15)
    d.add(Rect(0, 0, 22, 15, fillColor=colors.HexColor('#005eb8'), strokeColor=colors.HexColor('#ccc'), strokeWidth=0.5))
    d.add(Line(0, 0, 22, 15, strokeColor=colors.white, strokeWidth=1.8))
    d.add(Line(0, 15, 22, 0, strokeColor=colors.white, strokeWidth=1.8))
    return d

# Função inteligente para buscar a bandeira ou retornar um espaço vazio estrutural
def get_team_flag(team_name):
    name_norm = team_name.lower().replace("ó", "o").replace("é", "e").strip()
    if name_norm == "brasil":
        return get_brazil_flag()
    elif name_norm == "escocia":
        return get_scotland_flag()
    else:
        # Retorna um desenho invisível do mesmo tamanho para não desalinhar a tabela
        return Drawing(22, 15)


# --- CONFIGURAÇÃO DO DOCUMENTO ---
doc = SimpleDocTemplate(
    pdf_path,
    pagesize=a4,
    leftMargin=28,
    rightMargin=28,
    topMargin=28,
    bottomMargin=28
)

styles = getSampleStyleSheet()
title_style = ParagraphStyle(
    'TitleMain',
    parent=styles['Normal'],
    fontName='Helvetica-Bold',
    fontSize=15,
    textColor=colors.HexColor('#002776'),
    spaceAfter=2
)

story = []

# --- MONTAGEM DO CABEÇALHO COM BANDEIRAS DETECTÁVEIS ---
flag1 = get_team_flag(time1)
flag2 = get_team_flag(time2)

# Grid do confronto ajustado para conter as bandeiras nas pontas do texto
sub_data = [
    [flag1, f" {time1_upper}  _____  X  _____  {time2_upper} ", flag2, f"Data do jogo: {data_jogo}"]
]
# Larguras calculadas milimetricamente para somar exatamente 369 pontos do lado esquerdo
sub_table = Table(sub_data, colWidths=[22, 215, 22, 110])
sub_table.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('FONTNAME', (1, 0), (1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (1, 0), (1, 0), 10.5),
    ('TEXTCOLOR', (1, 0), (1, 0), colors.HexColor('#222222')),
    ('FONTNAME', (3, 0), (3, 0), 'Helvetica'),
    ('FONTSIZE', (3, 0), (3, 0), 9.5),
    ('TEXTCOLOR', (3, 0), (3, 0), colors.HexColor('#555555')),
    ('ALIGN', (3, 0), (3, 0), 'RIGHT'),
    ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ('RIGHTPADDING', (0, 0), (-1, -1), 0),
]))

left_flowables = [
    Paragraph("BOLÃO DA COPA DO MUNDO 2026", title_style),
    sub_table
]

# Caixa de Informações Financeiras
info_data = [
    [Paragraph("<b>VALOR DA APOSTA:</b> R$ _________", ParagraphStyle('Info1', fontName='Helvetica', fontSize=9, textColor=colors.HexColor('#002776')))],
    [Paragraph("<b>COMISSÃO DA ORG.:</b> <font color='#c62828'><b>30%</b></font>", ParagraphStyle('Info2', fontName='Helvetica', fontSize=9, textColor=colors.HexColor('#002776')))]
]
info_table = Table(info_data, colWidths=[165])
info_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f9f9f9')),
    ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#009c3b')),
    ('PADDING', (0, 0), (-1, -1), 4),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
]))

header_table = Table([[left_flowables, info_table]], colWidths=[369, 170])
header_table.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LINEBELOW', (0, 0), (-1, -1), 2, colors.HexColor('#ffdf00')),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ('RIGHTPADDING', (0, 0), (-1, -1), 0),
]))


# --- FUNÇÃO PARA GERAR A TABELA DE APOSTAS ---
def generate_page_table(start, end):
    grid_data = [["Nº", "Nome do Apostador", "Telefone / Contato", f"Palpite ({time1_cap} x {time2_cap})", "Pago"]]
    row_heights = [18] 
    
    grid_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#002776')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (0, 0), 'CENTER'),
        ('ALIGN', (1, 0), (2, 0), 'LEFT'),
        ('ALIGN', (3, 0), (4, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#666666')),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ])
    
    current_row = 1
    for i in range(start, end + 1):
        row_heights.append(14.0) 
        
        cb_table = Table([['']], colWidths=[9], rowHeights=[9])
        cb_table.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 0.8, colors.black),
            ('BACKGROUND', (0, 0), (-1, -1), colors.white),
            ('PADDING', (0, 0), (-1, -1), 0),
        ]))
        
        grid_data.append([
            f"{i:03d}",
            "",
            "",
            f"{time1_cap}   ___   X   ___   {time2_cap}",
            cb_table
        ])
        
        if current_row % 2 == 0:
            grid_style.add('BACKGROUND', (0, current_row), (-1, current_row), colors.HexColor('#f8fafc'))
            
        grid_style.add('BACKGROUND', (0, current_row), (0, current_row), colors.HexColor('#f2f2f2'))
        grid_style.add('TEXTCOLOR', (0, current_row), (0, current_row), colors.HexColor('#002776'))
        grid_style.add('FONTNAME', (0, current_row), (0, current_row), 'Helvetica-Bold')
        grid_style.add('FONTSIZE', (0, current_row), (0, current_row), 9.5)
        grid_style.add('ALIGN', (0, current_row), (0, current_row), 'CENTER')
        
        grid_style.add('BACKGROUND', (3, current_row), (3, current_row), colors.HexColor('#fffdf2'))
        grid_style.add('FONTSIZE', (3, current_row), (3, current_row), 9.5)
        grid_style.add('ALIGN', (3, current_row), (3, current_row), 'CENTER')
        
        grid_style.add('ALIGN', (4, current_row), (4, current_row), 'CENTER')
        
        current_row += 1
        
    main_table = Table(grid_data, colWidths=[35, 214, 100, 150, 40], rowHeights=row_heights)
    main_table.setStyle(grid_style)
    return main_table


# --- ESTRUTURAÇÃO DAS 4 PÁGINAS ---
for page in range(4):
    start_num = (page * 50) + 1
    end_num = start_num + 49
    
    story.append(header_table)
    story.append(Spacer(1, 5))
    story.append(generate_page_table(start_num, end_num))
    
    if page < 3:
        story.append(PageBreak())

# --- COMPILAÇÃO FINAL ---
doc.build(story, canvasmaker=NumberedCanvas)
print("-" * 40)
print(f"Sucesso! O arquivo foi salvo como: '{pdf_path}'")
print("-" * 40)