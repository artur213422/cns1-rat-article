import io
import sys

from lxml import etree
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from cairosvg import svg2png
from PIL import Image
from io import BytesIO
from pathlib import Path
import imageio.v3 as iio

from protocols.formating import DPI, PX_PER_CM, S_PT_TO_PX, Unit, CM_TO_INCH, IMAGE_SCALE, MARGIN, \
    LABEL_FONT_SIZE


def create_page() -> Figure:
    return plt.figure(figsize=(11.7, 16.5), dpi=DPI)


def read_svg_as_image(path, side=None):
    path = Path(path)
    #uri = path.as_uri()
    with open(path, "rb") as f:
        svg_bytes = f.read()
    png_bytes = svg2png(bytestring=svg_bytes, scale=IMAGE_SCALE) # raw bytes about png pixels

    image = Image.open(BytesIO(png_bytes)) # convert raw bytes to useful Image object

    w, h = image.size
    s = min(w, h)

    # Crop image
    if side == "right":
        left, top, right, bottom = w - s, 0, w, s
        image = image.crop((left, top, right, bottom))
    elif side == "left":
        left, top, right, bottom = 0, 0, s, s
        image = image.crop((left, top, right, bottom))
    return image

def create_panel_cm(x, y):
    fig = plt.figure(figsize=(x*CM_TO_INCH, y*CM_TO_INCH), dpi=DPI)
    return fig

def figure_to_xml(fig: plt.Figure):
    # Save the figure to an in-memory buffer as SVG
    svg_buffer = io.BytesIO()
    fig.savefig(svg_buffer, format='svg', dpi=DPI)
    svg_buffer.seek(0)

    # Parse the SVG from the buffer
    tree = etree.parse(svg_buffer)
    plot_xml = tree.getroot()
    return plot_xml



def add_svg_flattened(page, plot_svg, x_cm, y_cm, label: str = None):
    # translate in *px* (page units), then scale pt→px
    tx = x_cm * PX_PER_CM
    ty = y_cm * PX_PER_CM

    outer = etree.Element('g', transform=f"translate({tx},{ty})")



    # Insert panel content
    inner = etree.SubElement(outer, 'g', transform=f"scale({S_PT_TO_PX})")
    for child in list(plot_svg):
        inner.append(child)
    page.append(outer)

    # Add the panel label if provided
    if label is not None:
        text = etree.SubElement(
            outer, "text",
            x="10",             # px inside panel
            y="20",             # px inside panel
            fill="black",
            **{
                "font-size": str(LABEL_FONT_SIZE),
                "font-weight": "bold",
                "font-family": "Arial",
            }
        )
        text.text = label

    return page


def create_xml_root():
    root = etree.Element(
        'svg',
        xmlns="http://www.w3.org/2000/svg",
        width=f"{297-MARGIN*2*10}mm",
        height=f"420mm",
        version="1.1")
    return root

def create_xml_panel(width_cm: float, height_cm: float, plot_func, unit: Unit):
    if unit != Unit.CM:
        sys.exit("Only cm are allowed")

    fig = create_panel_cm(width_cm, height_cm)
    try:
        plot_func(fig)
        return figure_to_xml(fig)
    finally:
        plt.close(fig)



def xml_to_svg(src, file: Path):
    tree = etree.ElementTree(src)
    tree.write(file, pretty_print=True, xml_declaration=True, encoding="UTF-8")

def crop_tiff_img(path_to_tif: Path):
    arr = iio.imread(path_to_tif)  # NumPy array
    h, w = arr.shape[:2]
    s = min(w, h)

    return arr[:, w - s:w]  # rightmost square



