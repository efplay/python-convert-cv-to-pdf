import argparse
import json
import os
import platform
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


_SYSTEM_FONTS: dict[str, dict[str, str]] = {
    "Windows": {
        "regular": r"C:\Windows\Fonts\arial.ttf",
        "bold": r"C:\Windows\Fonts\arialbd.ttf",
    },
    "Darwin": {
        "regular": "/Library/Fonts/Arial.ttf",
        "bold": "/Library/Fonts/Arial Bold.ttf",
    },
    "Linux": {
        "regular": "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",
        "bold": "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf",
    },
}


def _resolve_font(variant: str) -> str:
    env_key = f"CV_FONT_{variant.upper()}"
    if path := os.getenv(env_key):
        return path
    system = platform.system()
    path = _SYSTEM_FONTS.get(system, {}).get(variant, "")
    if not path or not Path(path).is_file():
        raise FileNotFoundError(
            f"Arial font ({variant}) not found on {system}. "
            f"Set the {env_key} environment variable to the font file path."
        )
    return path


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("Arial", _resolve_font("regular")))
    pdfmetrics.registerFont(TTFont("Arial-Bold", _resolve_font("bold")))


def make_styles() -> dict:
    base = getSampleStyleSheet()

    return {
        "name": ParagraphStyle(
            "Name",
            parent=base["Title"],
            fontName="Arial-Bold",
            fontSize=22,
            leading=26,
            textColor=colors.HexColor("#1F2937"),
            spaceAfter=4,
        ),
        "role": ParagraphStyle(
            "Role",
            parent=base["Normal"],
            fontName="Arial",
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#4B5563"),
            spaceAfter=14,
        ),
        "section": ParagraphStyle(
            "Section",
            parent=base["Heading2"],
            fontName="Arial-Bold",
            fontSize=12,
            leading=16,
            textColor=colors.HexColor("#111827"),
            spaceBefore=10,
            spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Arial",
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#1F2937"),
            spaceAfter=4,
        ),
        "small": ParagraphStyle(
            "Small",
            parent=base["Normal"],
            fontName="Arial",
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#4B5563"),
            spaceBefore=10,
        ),
    }

def add_section(story: list, styles: dict, title: str, items) -> None:
    story.append(Paragraph(title, styles["section"]))
    if isinstance(items, str):
        story.append(Paragraph(items, styles["body"]))
        return

    for label, value in items:
        story.append(
            Paragraph(f"<b>{label}:</b> {value}", styles["body"])
        )


def build_pdf(output_path: Path, data: dict) -> None:
    styles = make_styles()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=1.6 * cm,
        leftMargin=1.6 * cm,
        topMargin=1.4 * cm,
        bottomMargin=1.3 * cm,
    )

    story = [
        Paragraph(data["name"], styles["name"]),
        Paragraph(data["role"], styles["role"]),
    ]

    for key in data.get("sections", []):
        add_section(story, styles, data[f"{key}_title"], data[key])

    if data.get("rodo"):
        story.append(Spacer(1, 8))
        story.append(Paragraph(data["rodo"], styles["small"]))

    doc.build(story)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a CV PDF from a JSON data file."
    )
    parser.add_argument(
        "data",
        nargs="?",
        default=str(Path(__file__).parent / "cv_data.json"),
        help="Path to the CV data JSON file (default: cv_data.json next to this script).",
    )
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).parent),
        help="Directory where the PDF will be saved (default: same folder as this script).",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()

    data_path = Path(args.data)
    if not data_path.is_file():
        raise FileNotFoundError(f"CV data file not found: {data_path}")

    with data_path.open(encoding="utf-8") as f:
        data = json.load(f)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{data['name'].lower().replace(' ', '_')}_cv.pdf"
    output_path = output_dir / filename

    register_fonts()
    build_pdf(output_path, data)
    print(f"Created: {output_path}")


if __name__ == "__main__":
    main()