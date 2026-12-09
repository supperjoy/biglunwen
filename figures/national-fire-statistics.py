"""Render the thesis fire statistics figure as a vector PDF using ReportLab."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


FIGURE_DIR = Path(__file__).resolve().parent
YEARS = range(2013, 2026)
# 2013–2024: values transcribed from the reference figure.
# 2025: National Fire and Rescue Administration press briefing, 2026-03-17.
# https://js.119.gov.cn/202603/jsxfww-menu-zxft-zxftlb_c_4093535d4c52493d9e46ec54cc9cbbec.html
SERIES = [
    ("火灾起数（万起）", "#2367AB",
     [38.9, 39.5, 33.8, 31.2, 28.1, 23.7, 23.3, 25.2, 74.8, 82.5, 87.8, 90.8, 84.1]),
    ("死亡人数（百人）", "#B64D22",
     [21.13, 18.17, 17.42, 15.82, 13.96, 14.07, 13.35, 11.83, 19.87, 20.53, 14.87, 20.01, 18.27]),
    ("受伤人数（百人）", "#505C69",
     [16.39, 14.93, 11.12, 10.65, 8.83, 7.98, 8.37, 7.75, 22.25, 21.22, 17.02, 26.65, 21.61]),
    ("直接财产损失（亿元）", "#916000",
     [48.5, 43.9, 39.5, 37.22, 36.1, 36.75, 36.12, 40.09, 67.5, 71.6, 61.5, 77.4, 85.3]),
]


def main():
    pdfmetrics.registerFont(TTFont("Song", str(FIGURE_DIR.parent / "SimSun.ttc")))
    width, height = 490, 248
    plot_left, plot_right, bottom, top = 35, 479, 34, 219
    chart = Canvas(str(FIGURE_DIR / "national-fire-statistics.pdf"), pagesize=(width, height))
    chart.setTitle("2013—2025 年全国火灾统计")
    year_x = {year: 52 + 34.4 * index for index, year in enumerate(YEARS)}

    def value_y(value):
        return bottom + (top - bottom) * value / 100

    ink = HexColor("#343B43")
    for tick in range(0, 101, 10):
        y = value_y(tick)
        chart.setLineWidth(0.45)
        chart.setStrokeColor(HexColor("#D9DEE3"))
        chart.line(plot_left, y, plot_right, y)
        chart.setFillColor(ink)
        chart.setFont("Helvetica", 8.5)
        chart.drawRightString(plot_left - 5, y - 2.8, str(tick))

    chart.setStrokeColor(HexColor("#939DA7"))
    chart.line(plot_left, bottom, plot_right, bottom)
    for year, x in year_x.items():
        chart.line(x, bottom, x, bottom - 3)
        chart.drawCentredString(x, bottom - 14, str(year))
    chart.setFont("Song", 10)
    chart.drawCentredString(width / 2, 5, "年份")

    for (label, color, values), legend_x in zip(SERIES, (38, 141, 244, 347), strict=True):
        points = [(year_x[year], value_y(value)) for year, value in zip(YEARS, values, strict=True)]
        chart.setStrokeColor(HexColor(color))
        chart.setFillColor(HexColor(color))
        chart.setLineWidth(1.4)
        path = chart.beginPath()
        path.moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        chart.drawPath(path)
        for x, y in points:
            chart.circle(x, y, 2.35, stroke=0, fill=1)
        chart.line(legend_x, 235, legend_x + 16, 235)
        chart.circle(legend_x + 8, 235, 2.35, stroke=0, fill=1)
        chart.setFont("Song", 10)
        chart.setFillColor(ink)
        chart.drawString(legend_x + 21, 232, label)

    # Keep the labels for neighboring series on opposite sides of the curves.
    above_label_years = [
        {2018, 2019, 2020, 2021, 2022, 2023, 2024},
        set(range(2013, 2021)),
        set(range(2021, 2026)),
        {*range(2013, 2021), 2025},
    ]
    label_x_offsets = [{2020: -7}, {}, {}, {2020: -7, 2021: 10, 2024: 7}]
    for (_, color, values), above, x_offsets in zip(
        SERIES, above_label_years, label_x_offsets, strict=True
    ):
        chart.setFont("Helvetica", 8)
        chart.setFillColor(HexColor(color))
        for year, value in zip(YEARS, values, strict=True):
            offset = 5 if year in above else -10
            chart.drawCentredString(
                year_x[year] + x_offsets.get(year, 0), value_y(value) + offset, f"{value:g}"
            )

    chart.save()


if __name__ == "__main__":
    main()
