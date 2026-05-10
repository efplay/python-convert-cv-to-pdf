# CV PDF Generator

Generates a styled A4 CV/resume PDF from a JSON data file using [ReportLab](https://www.reportlab.com/).

## Requirements

- Python 3.10+
- Arial font installed on the system (or set via env variables — see below)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Use default cv_data.json in the same folder
python convert_to_pdf.py

# Use a custom data file
python convert_to_pdf.py my_cv.json

# Save the PDF to a specific folder
python convert_to_pdf.py my_cv.json --output-dir ./output
```

The output filename is derived from the `name` field in the JSON (e.g. `john_doe_cv.pdf`).

## CV Data Format

Edit `cv_data.json` to fill in your details. The `sections` array controls the order of sections in the PDF:

```json
{
  "name": "JOHN DOE",
  "role": "Software Engineer",
  "sections": ["personal", "summary", "education", "skills", "experience", "languages"],
  "personal_title": "Personal Info",
  "personal": [
    ["Email", "john@example.com"],
    ["Phone", "+48 000 000 000"]
  ],
  "summary_title": "Summary",
  "summary": "Short professional summary...",
  ...
}
```

For sections with multiple items use a list of `["Label", "Value"]` pairs.  
For a plain text section (e.g. Summary) use a single string.

## Font Configuration

The script auto-detects the Arial font path based on the OS:

| OS      | Path used                                                              |
|---------|------------------------------------------------------------------------|
| Windows | `C:\Windows\Fonts\arial.ttf`                                           |
| macOS   | `/Library/Fonts/Arial.ttf`                                             |
| Linux   | `/usr/share/fonts/truetype/msttcorefonts/Arial.ttf`                   |

To override, set environment variables before running:

```bash
# Linux / macOS
export CV_FONT_REGULAR=/path/to/arial.ttf
export CV_FONT_BOLD=/path/to/arialbd.ttf

# Windows (PowerShell)
$env:CV_FONT_REGULAR = "C:\path\to\arial.ttf"
$env:CV_FONT_BOLD    = "C:\path\to\arialbd.ttf"
```
