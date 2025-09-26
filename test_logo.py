"""
Test script to generate a simple PDF with logo
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect, String, Circle
from reportlab.graphics import renderPDF

def create_company_logo():
    # Create a drawing with width and height
    logo_width = 150
    logo_height = 60
    d = Drawing(logo_width, logo_height)
    
    # Background rectangle (light blue)
    d.add(Rect(0, 0, logo_width, logo_height, 
              fillColor=colors.lightblue, 
              strokeColor=colors.darkblue,
              strokeWidth=2))
    
    # Add circle for pill/capsule icon
    d.add(Circle(30, 30, 15, 
                fillColor=colors.white, 
                strokeColor=colors.darkblue,
                strokeWidth=1))
    
    # Add another circle for a simple pharmaceutical logo
    d.add(Circle(30, 30, 7, 
                fillColor=colors.darkblue, 
                strokeColor=None))
    
    # Add text for company name
    d.add(String(55, 37, "KPI", 
                fontName="Helvetica-Bold", 
                fontSize=16,
                fillColor=colors.darkblue))
    
    d.add(String(55, 20, "Pharmaceuticals", 
                fontName="Helvetica", 
                fontSize=10,
                fillColor=colors.darkblue))
    
    return d

def generate_test_pdf():
    # Create PDF document
    pdf_file = "logo_test.pdf"
    doc = SimpleDocTemplate(pdf_file, pagesize=A4)
    
    # Container for elements
    elements = []
    
    # Get styles
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    
    # Create logo
    logo = create_company_logo()
    
    # Create a flowable drawing for the logo
    elements.append(renderPDF.Drawing(logo.width, logo.height, logo))
    
    # Add some text
    elements.append(Spacer(1, 20))
    elements.append(Paragraph("Test PDF with Company Logo", title_style))
    
    # Build the document
    doc.build(elements)
    print(f"Test PDF created: {pdf_file}")

if __name__ == "__main__":
    generate_test_pdf()