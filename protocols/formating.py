from enum import Enum

# IMAGE_SCALE controls how densely vector SVGs are rasterized before being passed to Matplotlib.
# Higher Matplotlib DPI values require proportionally higher IMAGE_SCALE,
# because Matplotlib rescales imported PIL Images relative to figure DPI rather than preserving native pixels.
# In short: increase IMAGE_SCALE when raising figure DPI to keep embedded images sharp.
IMAGE_SCALE = 2

DPI = 600

CM_TO_INCH = 0.39370079
PX_PER_CM = 96.0 / 2.54
S_PT_TO_PX = 96.0 / 72.0  # 1.333333... # Converts Matplotlib’s pt to CairoSVG / browsers / Inkscape CSS pixels
PX_PER_CM_AT_DPI = DPI / 2.54
MARGIN = 1.5 # cm
LABEL_FONT_SIZE = 18


class Colors(Enum):
    BLUE = '#1256C7'
    RED = '#9F2319'
    GREEN = '#00441B'
    YELLOW = '#C78512'

class Genotype(Enum):
    KO = 'KO'
    HE = 'HE'

class Unit(Enum):
    CM = "cm"
