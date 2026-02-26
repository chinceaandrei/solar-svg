import streamlit as st
import pandas as pd
import numpy as np
import re
import xml.etree.ElementTree as ET
import datetime as dt

st.set_page_config(page_title="Solar SVG Converter", layout="centered")

st.title("Solar Plant SVG → CSV Converter")
st.write("Upload daily SVG export from SCADA / Highcharts")

uploaded_file = st.file_uploader("Upload SVG file", type=["svg"])

if uploaded_file is not None:
    tree = ET.parse(uploaded_file)
    root = tree.getroot()

    d_graph = None
    for el in root.iter():
        if el.tag.split('}')[-1] == 'path' and el.attrib.get('class') == 'highcharts-graph':
            d_graph = el.attrib.get('d')
            break

    if d_graph is None:
        st.error("Graph path not found.")
    else:
        nums = list(map(float, re.findall(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?', d_graph)))

        mx, my = nums[0], nums[1]
        coords = [(mx, my)]

        i = 2
        while i + 5 < len(nums):
            x1, y1, x2, y2, x, y = nums[i:i+6]
            coords.append((x, y))
            i += 6

        ys = np.array([y for x, y in coords])

        # Axis scaling (adjust only if chart changes)
        max_power = 2000000
        chart_height = 372

        power = (1 - ys / chart_height) * max_power
        power = np.maximum(power, 0)

        start = dt.datetime(2000, 1, 1, 7, 55)
        times = [(start + dt.timedelta(minutes=5*k)).strftime("%H:%M") for k in range(len(coords))]

        df = pd.DataFrame({
            "time": times,
            "power_w": np.round(power).astype(int)
        })

        st.success("Conversion complete")
        st.dataframe(df)

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="solar_power_timeseries.csv",
            mime="text/csv"
        )
