# JustPutTheNameOnIt 📄✨

A no-nonsense Python script to slap names from a CSV onto a PDF template.

## Why?
Because life is too short to manually type 100 names onto certificates. This script automates the soul-crushing task of copy-pasting names, letting you turn a boring CSV into a pile of fancy PDFs in seconds.

## Features
- **Bulk Generation:** Cranks out unique PDFs for every name in your list.
- **Smart Scaling:** Automatically shrinks the font size if a name is too long, so it fits perfectly.
- **Customizable:** Easily adjust the text position, color (`#HEX`), and font.
- **Clean Output:** Saves all generated files neatly into an `output_pdfs` folder.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Prepare your files** (place these in the root folder):
   - `template.pdf`: The blank certificate background.
   - `names.csv`: A simple CSV with a header column named `Full_Name`.
   - `font.ttf`: Your desired font file (update the filename in the script if different).

## Usage

1. **Run the script:**
   ```bash
   python generate_certificates.py
   ```

2. **Done!**
   Check the `output_pdfs/` folder for your generated certificates.

## Configuration

Open `generate_certificates.py` and adjust the variables at the top to match your template's layout:

```python
# PDF Coordinates: (0,0) is bottom-left
TEXT_X_POSITION = 350   # Horizontal center of your text field
TEXT_Y_POSITION = 300   # Vertical height
TEXT_COLOR = "#633110"  # Hex color code
```

*Tip: If your text isn't centered, tweaking `TEXT_X_POSITION` is usually all you need.*

## Dependencies
- `reportlab`: For drawing the text.
- `pypdf`: For merging the text onto the template.
