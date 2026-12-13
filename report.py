from datetime import date

from fpdf import FPDF


def _t(text):
    return (
        text.replace("’", "'")
        .replace("–", "-")
        .encode("latin-1", "replace")
        .decode("latin-1")
    )


def build_pdf(concerns, morning, night, products, tone=None):
    pdf = FPDF()
    pdf.set_auto_page_break(True, 15)
    pdf.add_page()
    pdf.set_fill_color(58, 36, 68)
    pdf.rect(0, 0, 210, 38, "F")
    pdf.set_text_color(236, 211, 168)
    pdf.set_font("Helvetica", "B", 26)
    pdf.set_xy(12, 10)
    pdf.cell(0, 10, "AUREVA AI")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_xy(12, 22)
    pdf.cell(0, 6, f"Cosmetic skin report  |  {date.today():%d %b %Y}")
    pdf.set_y(46)

    def heading(text):
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(122, 82, 40)
        pdf.cell(0, 9, _t(text), new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(40, 30, 50)
        pdf.set_font("Helvetica", "", 11)

    def line(text):
        pdf.multi_cell(0, 6, _t(text), new_x="LMARGIN", new_y="NEXT")

    heading("Observations")
    for c in concerns or [
        {"name": "None", "observation": "No strong visual pattern found."}
    ]:
        pdf.set_font("Helvetica", "B", 11)
        line(c["name"])
        pdf.set_font("Helvetica", "", 10)
        line(c["observation"])
        for name, contains, url in products.get(c.get("key"), []):
            line(f"   Suggested: {name} ({contains})")
        pdf.ln(2)
    if tone:
        heading("Skin tone (experimental)")
        line(
            f"Depth: {tone['depth']}   Undertone: {tone['undertone']}   Colour: {tone['hex']}"
        )
        pdf.ln(2)
    for title, steps in (("Morning routine", morning), ("Night routine", night)):
        heading(title)
        for number, step in enumerate(steps, 1):
            line(f"{number}. {step}")
        pdf.ln(2)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(110, 100, 120)
    line(
        "Experimental image measurements, not a medical diagnosis or a trained clinical model. "
        "Patch-test new products and read the pack label. See a doctor for painful or lasting concerns."
    )
    return bytes(pdf.output())
