import io
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Radar Plot Generator", layout="wide")

st.markdown(
    """
    <style>
    .reportview-container, .main, .block-container {
        background-color: #0b0b0b;
        color: white;
    }

    label, .stMarkdown, .stTextInput>div>div>input {
        color: white !important;
    }

    .stButton>button, .stDownloadButton>button {
        color: white !important;
        background-color: #262730 !important;
        border: 1px solid white !important;
        border-radius: 4px;
    }

    .stButton>button:hover, .stDownloadButton>button:hover {
        background-color: #404040 !important;
        color: white !important;
    }

    textarea {
        color: black !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

plt.rcParams['font.family'] = 'Futura'
colors = ['yellow', 'white', 'darkorange', 'cyan']
facecolor_plot = 'none'
facecolor_ax = 'none'
grid_color = 'gray'
grid_alpha = 0.5
text_fontweight = "bold"
text_fontsize = 9
xtick_color = "white"
ytick_color = "white"


def radar_plot(df, r_max=6):
    df = df.copy()
    df["Score"] = df["Score"].astype(str).str.replace(",", ".", regex=False).astype(float)
    df["Benchmark"] = pd.to_numeric(df["Benchmark"], errors="coerce")

    cats = df["Category"].tolist()
    vals = np.append(df["Score"].to_numpy(), df["Score"].iloc[0])
    base = np.append(df["Benchmark"].to_numpy(), df["Benchmark"].iloc[0])

    angles = np.linspace(0, 2 * np.pi, len(cats), endpoint=False).tolist()
    angles += angles[:1]

    fig = plt.figure(figsize=(8, 8))
    ax = fig.add_subplot(111, polar=True)
    ax.set_facecolor(facecolor_ax)
    fig.patch.set_facecolor(facecolor_plot)

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(cats, color=xtick_color, fontsize=text_fontsize, fontweight=text_fontweight)
    ax.set_ylim(0, r_max)
    ax.set_yticks(range(0, r_max + 1))
    ax.set_yticklabels(range(0, r_max + 1), color=ytick_color, fontsize=text_fontsize)

    ax.grid(True, color=grid_color, alpha=grid_alpha)
    ax.spines["polar"].set_color(grid_color)

    ax.plot(angles, base, linestyle="--", color="red", linewidth=1.5)
    ax.scatter(angles, base, color="red", s=30)
    ax.plot(angles, vals, color=colors[0], linewidth=2, marker="o")

    plt.tight_layout()
    return ax


def parse_text_table(text):
    text = text.strip()
    separators = ["\t", ",", ";"]
    for sep in separators:
        try:
            df = pd.read_csv(io.StringIO(text), sep=sep)
            if df.shape[1] == 3:
                df.columns = ["Category", "Score", "Benchmark"]
                return df
        except:
            pass
    raise ValueError("Kon tabel niet parsen. Gebruik 3 kolommen: Category, Score, Benchmark.")


st.title("Radar Plot Generator")
st.write("Plak hieronder je tabel (Category, Score, Benchmark). Decimalen met komma worden ondersteund.")

example_data = """Category\tScore\tBenchmark
Tracking\t4,6\t4
Account Settings\t4,3\t4
Budgets And Bidding\t3,8\t4
Search\t4,0\t4
Pmax\t4,3\t4
Ad Copy\t4,0\t4
Ad Extensions\t3,9\t4
"""

text = st.text_area("Plak hier je data:", value=example_data, height=240)

generate = st.button("Genereer radar plot")

if generate:
    try:
        df = parse_text_table(text)

        max_val = max(
            df["Score"].astype(str).str.replace(",", ".", regex=False).astype(float).max(),
            pd.to_numeric(df["Benchmark"], errors="coerce").max()
        )
        r_max = int(np.ceil(max(5, max_val)))

        ax = radar_plot(df, r_max=r_max)
        fig = ax.get_figure()

        buf_img = io.BytesIO()
        fig.savefig(buf_img, format="png", dpi=300, bbox_inches="tight")
        buf_img.seek(0)

        left, mid, right = st.columns([1, 2, 1])
        with mid:
            st.pyplot(fig, width='stretch')
            st.download_button(
                "Download afbeelding (PNG)",
                data=buf_img,
                file_name="radar_plot.png",
                mime="image/png"
            )

        plt.close(fig)

    except Exception as e:
        st.error(f"Fout: {e}")