import os
import csv
import io
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from pypdf import PdfReader, PdfWriter, PageObject

# --- Configuration ---
INPUT_CSV = "names.csv"
TEMPLATE_PDF = input("Enter Name (filepath) of the template : ")
FONT_PATH = "AlexBrush-Regular.ttf"
OUTPUT_DIR = "output_pdfs"

# PDF Coordinates: (0,0) is bottom-left
TEXT_X_POSITION = 350
TEXT_Y_POSITION = 300
TEXT_COLOR = "#633110"  # Hex format
MAX_WIDTH = 500         # Max width before font scaling triggers
DEFAULT_FONT_SIZE = 65
FONT_NAME = "CustomFont"

def register_custom_font(font_path, font_name):
    """Registers the TTF font with ReportLab engine."""
    try:
        pdfmetrics.registerFont(TTFont(font_name, font_path))
    except Exception as e:
        print(f"Error registering font: {e}. Falling back to Helvetica.")
        return "Helvetica"
    return font_name

def create_name_overlay(name, page_width, page_height, font_name):
    """
    Generates a temporary in-memory PDF page containing only the styled name.
    """
    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=(page_width, page_height))
    
    # Calculate text width to handle long names
    font_size = DEFAULT_FONT_SIZE
    text_width = c.stringWidth(name, font_name, font_size)
    
    # Iteratively reduce font size if text exceeds maximum allowed width
    while text_width > MAX_WIDTH and font_size > 10:
        font_size -= 2
        text_width = c.stringWidth(name, font_name, font_size)

    c.setFont(font_name, font_size)
    c.setFillColor(HexColor(TEXT_COLOR))
    c.drawCentredString(TEXT_X_POSITION, TEXT_Y_POSITION, name)
    
    c.save()
    packet.seek(0)
    return packet

def generate_certificates():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    # Load template dimensions
    try:
        template_reader = PdfReader(TEMPLATE_PDF)
        template_page = template_reader.pages[0]
        page_width = float(template_page.mediabox.width)
        page_height = float(template_page.mediabox.height)
    except FileNotFoundError:
        print(f"Error: Template file '{TEMPLATE_PDF}' not found.")
        return

    # Setup font
    active_font = FONT_NAME
    if os.path.exists(FONT_PATH):
        active_font = register_custom_font(FONT_PATH, FONT_NAME)
    else:
        print(f"Warning: Font file '{FONT_PATH}' not found. Using default.")
        active_font = "Helvetica"

    if not os.path.exists(INPUT_CSV):
        print(f"Error: CSV file '{INPUT_CSV}' not found.")
        return

    print("Starting generation...")
    
    with open(INPUT_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        if 'Full_Name' not in reader.fieldnames:
            print("Error: CSV must contain a 'Full_Name' column.")
            return

        count = 0
        for row in reader:
            name = row['Full_Name'].strip()
            if not name:
                continue

            # Generate the dynamic name layer
            overlay_io = create_name_overlay(name, page_width, page_height, active_font)
            overlay_page = PdfReader(overlay_io).pages[0]

            # Merge layers onto a fresh blank page
            # We use a blank page + merge to ensure we don't mutate the original template object
            output_writer = PdfWriter()
            output_page = PageObject.create_blank_page(width=page_width, height=page_height)
            
            output_page.merge_page(template_page) # Background
            output_page.merge_page(overlay_page)  # Foreground
            
            output_writer.add_page(output_page)

            # Write output
            safe_filename = "".join([c for c in name if c.isalpha() or c.isdigit() or c==' ']).rstrip()
            output_filename = os.path.join(OUTPUT_DIR, f"{safe_filename}.pdf")
            
            with open(output_filename, "wb") as out_f:
                output_writer.write(out_f)
            
            print(f"Generated: {output_filename}")
            count += 1

    print(f"\nCompleted! {count} certificates generated in '{OUTPUT_DIR}'.")

if __name__ == "__main__":
    generate_certificates()
