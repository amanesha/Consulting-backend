import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT


def generate_invoice_pdf(booking) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20*mm, bottomMargin=20*mm,
                            leftMargin=20*mm, rightMargin=20*mm)
    styles = getSampleStyleSheet()
    blue = colors.HexColor('#2563EB')
    dark = colors.HexColor('#111827')
    gray = colors.HexColor('#6B7280')

    title_style = ParagraphStyle('title', parent=styles['Normal'],
                                 fontSize=22, textColor=blue, fontName='Helvetica-Bold')
    sub_style = ParagraphStyle('sub', parent=styles['Normal'],
                               fontSize=10, textColor=gray)
    label_style = ParagraphStyle('label', parent=styles['Normal'],
                                 fontSize=9, textColor=gray, fontName='Helvetica')
    value_style = ParagraphStyle('value', parent=styles['Normal'],
                                 fontSize=10, textColor=dark, fontName='Helvetica-Bold')
    total_style = ParagraphStyle('total', parent=styles['Normal'],
                                 fontSize=14, textColor=blue, fontName='Helvetica-Bold',
                                 alignment=TA_RIGHT)
    note_style = ParagraphStyle('note', parent=styles['Normal'],
                                fontSize=9, textColor=gray, alignment=TA_CENTER)

    plan_labels = {
        '30min': 'Quick Consult — 30-Minute Session',
        '60min': 'Standard — 60-Minute Session',
        'premium': 'Premium — 60-Minute Session + Extras',
    }

    elements = [
        Paragraph('Bethlehem Consulting', title_style),
        Paragraph('DHA • MOH • DOH License Consulting | Dubai, UAE', sub_style),
        Spacer(1, 6*mm),
        HRFlowable(width='100%', thickness=1, color=blue),
        Spacer(1, 6*mm),
        Paragraph('INVOICE', ParagraphStyle('inv', parent=styles['Normal'],
                                            fontSize=18, textColor=dark,
                                            fontName='Helvetica-Bold')),
        Spacer(1, 4*mm),
    ]

    info_data = [
        [Paragraph('Invoice #', label_style), Paragraph(f'BC-{booking.id:05d}', value_style)],
        [Paragraph('Date', label_style), Paragraph(booking.created_at.strftime('%d %B %Y'), value_style)],
        [Paragraph('Status', label_style), Paragraph('Payment Received — Pending Verification', value_style)],
    ]
    info_table = Table(info_data, colWidths=[40*mm, 130*mm])
    info_table.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'),
                                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
    elements += [info_table, Spacer(1, 6*mm), HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#E5E7EB')), Spacer(1, 6*mm)]

    client_data = [
        [Paragraph('CLIENT DETAILS', ParagraphStyle('ch', parent=styles['Normal'],
                                                     fontSize=9, textColor=blue,
                                                     fontName='Helvetica-Bold'))],
        [Paragraph(booking.full_name, value_style)],
        [Paragraph(booking.email, label_style)],
        [Paragraph(booking.phone, label_style)],
    ]
    client_table = Table(client_data, colWidths=[170*mm])
    client_table.setStyle(TableStyle([('BOTTOMPADDING', (0, 0), (-1, -1), 3)]))
    elements += [client_table, Spacer(1, 6*mm)]

    service_data = [
        ['Service', 'Duration', 'Amount'],
        [plan_labels.get(booking.service_plan, booking.service_plan),
         '30 min' if booking.service_plan == '30min' else '60 min',
         f'{int(booking.amount_due):,} ETB'],
    ]
    service_table = Table(service_data, colWidths=[90*mm, 40*mm, 40*mm])
    service_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), blue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#F9FAFB'), colors.white]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB')),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
    ]))
    elements += [service_table, Spacer(1, 4*mm), Paragraph(f'TOTAL: {int(booking.amount_due):,} ETB', total_style), Spacer(1, 8*mm)]

    elements += [
        HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#E5E7EB')),
        Spacer(1, 4*mm),
        Paragraph('Thank you for choosing Bethlehem Consulting. We will verify your payment within 24 hours '
                  'and confirm your booking via email. Please keep this invoice for your records.',
                  note_style),
        Spacer(1, 4*mm),
        Paragraph('info@bethlehemconsulting.com | wa.me/971000000000', note_style),
    ]

    doc.build(elements)
    return buffer.getvalue()
