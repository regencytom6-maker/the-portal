"""
QC Test Report PDF Generator - Creates professionally formatted QC test reports as PDFs
"""

import os
import sys
import django
from pathlib import Path
import io
from datetime import datetime

# Set up Django environment
sys.path.append('new system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kampala_pharma.settings')
django.setup()

# Import required modules for PDF generation
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm

# Import Django models
from raw_materials.models import RawMaterialQC
from django.shortcuts import get_object_or_404

def generate_qc_report_pdf(test_id):
    """Generate a professional QC Test Report PDF"""
    
    # Get the QC test data
    qc_test = get_object_or_404(RawMaterialQC, id=test_id)
    batch = qc_test.material_batch
    material = batch.material
    
    # Create a file-like buffer to receive PDF data
    buffer = io.BytesIO()
    
    # Create the PDF document using ReportLab
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72,
        title=f"QC Test Report - {material.material_name} - Batch {batch.batch_number}"
    )
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    heading_style = styles['Heading1']
    subheading_style = styles['Heading2']
    normal_style = styles['Normal']
    
    # Create a custom style for the company name
    company_style = ParagraphStyle(
        'CompanyStyle',
        parent=styles['Title'],
        fontSize=18,
        alignment=1,  # Center alignment
        spaceAfter=6
    )
    
    # Create a custom style for section headings
    section_style = ParagraphStyle(
        'SectionStyle',
        parent=styles['Heading2'],
        fontSize=14,
        spaceBefore=12,
        spaceAfter=6,
        textColor=colors.darkblue
    )
    
    # Create centered company name header (no logo)
    elements.append(Paragraph("KAMPALA PHARMACEUTICAL INDUSTRIES", company_style))
    
    # Create centered laboratory name below company name
    elements.append(Paragraph("Quality Control Laboratory", ParagraphStyle(
        'SubCompanyStyle',
        parent=styles['Title'],
        fontSize=14,
        alignment=1,
        spaceAfter=12
    )))
    
    # Add horizontal line
    elements.append(Spacer(1, 10))
    elements.append(Table([['']], colWidths=[450], style=TableStyle([
        ('LINEBELOW', (0, 0), (-1, 0), 1, colors.black)
    ])))
    elements.append(Spacer(1, 10))
    
    # Add report title
    elements.append(Paragraph("QC TEST REPORT", title_style))
    elements.append(Spacer(1, 12))
    
    # Add report metadata
    report_date = datetime.now().strftime("%B %d, %Y")
    report_data = [
        ["Report Date:", report_date],
        ["Report ID:", f"QC-{test_id}-{datetime.now().strftime('%Y%m%d')}"],
        ["Test Status:", qc_test.status.upper()]
    ]
    
    report_table = Table(report_data, colWidths=[100, 300])
    report_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey)
    ]))
    elements.append(report_table)
    elements.append(Spacer(1, 20))
    
    # Add Material Information section
    elements.append(Paragraph("1. Material Information", section_style))
    elements.append(Spacer(1, 6))
    
    material_data = [
        ["Material Name:", material.material_name],
        ["Material Code:", material.material_code],
        ["Category:", material.get_category_display()],
        ["Batch Number:", batch.batch_number],
        ["Supplier:", batch.supplier],
        ["Quantity Received:", f"{batch.quantity_received} {material.unit_of_measure}"],
        ["Manufacturing Date:", batch.manufacturing_date.strftime("%B %d, %Y") if batch.manufacturing_date else "N/A"],
        ["Expiry Date:", batch.expiry_date.strftime("%B %d, %Y")]
    ]
    
    material_table = Table(material_data, colWidths=[120, 280])
    material_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey)
    ]))
    elements.append(material_table)
    elements.append(Spacer(1, 20))
    
    # Add Test Information section
    elements.append(Paragraph("2. Test Information", section_style))
    elements.append(Spacer(1, 6))
    
    test_data = [
        ["Test Date:", qc_test.started_date.strftime("%B %d, %Y") if qc_test.started_date else "N/A"],
        ["Completed Date:", qc_test.completed_date.strftime("%B %d, %Y") if qc_test.completed_date else "Pending"],
        ["Tested By:", qc_test.tested_by.get_full_name() if qc_test.tested_by else "N/A"],
        ["Approved By:", qc_test.approved_by.get_full_name() if qc_test.approved_by else "N/A"],
        ["Final Result:", qc_test.final_result.upper() if qc_test.final_result else "PENDING"]
    ]
    
    test_table = Table(test_data, colWidths=[120, 280])
    test_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (1, 4), (1, 4), colors.green if qc_test.final_result == 'pass' else colors.red if qc_test.final_result == 'fail' else colors.orange),
        ('FONTNAME', (1, 4), (1, 4), 'Helvetica-Bold')
    ]))
    elements.append(test_table)
    elements.append(Spacer(1, 20))
    
    # Add Test Parameters section
    elements.append(Paragraph("3. Test Parameters", section_style))
    elements.append(Spacer(1, 6))
    
    # Header row for parameters table
    parameter_data = [['Parameter', 'Result', 'Status']]
    
    # Add appearance row if it exists
    if hasattr(qc_test, 'appearance_result'):
        status = "Performed" if qc_test.appearance_result else "Not Performed"
        parameter_data.append(['Appearance', qc_test.appearance_result or "Not Performed", status])
        
    # Add identification row if it exists
    if hasattr(qc_test, 'identification_result'):
        status = "Performed" if qc_test.identification_result else "Not Performed"
        parameter_data.append(['Identification', qc_test.identification_result or "Not Performed", status])
    
    # Add assay row if it exists
    if hasattr(qc_test, 'assay_result'):
        status = "Performed" if qc_test.assay_result else "Not Performed"
        parameter_data.append(['Assay', qc_test.assay_result or "Not Performed", status])
    
    # Add purity row if it exists
    if hasattr(qc_test, 'purity_result'):
        status = "Performed" if qc_test.purity_result else "Not Performed"
        parameter_data.append(['Purity', qc_test.purity_result or "Not Performed", status])
    
    # Add pH value row if it exists
    if hasattr(qc_test, 'ph_value') and qc_test.ph_value is not None:
        parameter_data.append(['pH Value', str(qc_test.ph_value), "Performed"])
    
    # Add loss on drying row if it exists
    if hasattr(qc_test, 'loss_on_drying') and qc_test.loss_on_drying is not None:
        parameter_data.append(['Loss on Drying (%)', str(qc_test.loss_on_drying), "Performed"])
    
    parameters_table = Table(parameter_data, colWidths=[150, 150, 100])
    parameters_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (0, 1), (0, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (1, 0), (2, -1), 'CENTER')
    ]))
    elements.append(parameters_table)
    elements.append(Spacer(1, 20))
    
    # Add Notes section if there are test notes
    if qc_test.test_notes:
        elements.append(Paragraph("4. Notes", section_style))
        elements.append(Spacer(1, 6))
        elements.append(Paragraph(qc_test.test_notes, normal_style))
        elements.append(Spacer(1, 20))
    
    # Add Signature section
    elements.append(Paragraph("5. Signatures", section_style))
    elements.append(Spacer(1, 6))
    
    signature_data = [
        ['Tested By:', 'Verified By:', 'Approved By:'],
        ['____________', '____________', '____________'],
        [qc_test.tested_by.get_full_name() if qc_test.tested_by else "", "", qc_test.approved_by.get_full_name() if qc_test.approved_by else ""],
        ['Date: __________', 'Date: __________', 'Date: __________']
    ]
    
    signature_table = Table(signature_data, colWidths=[150, 150, 150])
    signature_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold')
    ]))
    elements.append(signature_table)
    
    # Add footer
    elements.append(Spacer(1, 40))
    elements.append(Table([['This is an official quality control document generated by Kampala Pharmaceutical Industries Quality Management System.']], 
                        colWidths=[450], 
                        style=TableStyle([
                            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Oblique'),
                            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                            ('FONTSIZE', (0, 0), (-1, -1), 8),
                            ('TEXTCOLOR', (0, 0), (-1, -1), colors.grey)
                        ])))
    
    # Build the PDF document
    doc.build(elements)
    
    # Get the value of the BytesIO buffer and return it
    pdf = buffer.getvalue()
    buffer.close()
    
    return pdf

def main():
    """Main function to execute when script is run directly"""
    if len(sys.argv) < 2:
        print("Usage: python generate_qc_report.py <test_id>")
        sys.exit(1)
    
    try:
        test_id = int(sys.argv[1])
        pdf = generate_qc_report_pdf(test_id)
        
        # Write the PDF to a file
        output_file = f"QC_Test_Report_{test_id}.pdf"
        with open(output_file, 'wb') as f:
            f.write(pdf)
        
        print(f"PDF report generated successfully: {output_file}")
        
    except Exception as e:
        print(f"Error generating PDF report: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()