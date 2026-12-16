"""A print in two parts."""

from pathlib import Path
from paper import fan, print_svg


top = fan(12)

leaf = (
    "#095435",
    "#0FBF3E",
    "#B7FF51",
    "#EDFFCC",
)

iris = (
    "#352674",
    "#6952F2",
    "#C78CFF",
    "#FFE5FF",
)

bottom = fan(12)


if __name__ == "__main__":
    drawing = print_svg(top, leaf, bottom, iris)
    Path(__file__).with_suffix(".svg").write_text(drawing, encoding="utf-8")
