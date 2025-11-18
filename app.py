import io
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl


# Page configuration
st.set_page_config(page_title="Radar Plot Generator", layout="wide")

# Minimal dark styling so plot's white text is visible
st.markdown(
    """
    <style>
    .reportview-container, .main, .block-container {
        background-color: #0b0b0b;
        color: black;
    }
    .stTextInput>div>div>input {
        color: black;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- PLOT STYLE (as provided) ---
# fonts
font_family = 'Futura'
plt.rcParams['font.family'] = font_family

# color palette
colors = ['yellow', 'white', 'darkorange', 'cyan']

# algemene stijl
facecolor_plot = 'none'
facecolor_ax = 'none'
title_color = 'white'
xlabel_color = 'white'
ylabel_color = 'white'
tick_color = 'white'
grid_color = 'gray'
grid_alpha = 0.5
xtick_color = 'white'
ytick_color = 'white'
text_color = 'white'
text_fontweight = 'bold'
text_fontsize = 9


def radar_plot(df, title=None, r_max=6):
    """Create a radar plot from a DataFrame with columns ['Category','Score','Benchmark'].
    This uses the exact styling and code logic you provided (with fixes for Python syntax).
    Returns the matplotlib Axes object.
    """
    df = df.copy()
    # Ensure Score is float even when comma decimal is used
    df['Score'] = df['Score'].astype(str).str.replace(',', '.', regex=False).astype(float)
    df['Benchmark'] = pd.to_numeric(df['Benchmark'], errors='coerce')

    cats = df['Category'].tolist()
    vals = df['Score'].to_numpy()
    base = df['Benchmark'].to_numpy()

    # close the loop for plotting
    vals = np.append(vals, vals[0])
    base = np.append(base, base[0])

    angles = np.linspace(0, 2 * np.pi, len(cats), endpoint=False).tolist()
    angles = angles + angles[:1]

    fig = plt.figure(figsize=(8, 8), facecolor=facecolor_plot)
    ax = plt.subplot(111, polar=True, facecolor=facecolor_ax)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(cats, color=xtick_color, fontweight=text_fontweight, fontsize=text_fontsize)
    ax.set_ylim(0, r_max)
    ax.set_yticks(range(0, r_max + 1, 1))
    ax.set_yticklabels([str(t) for t in range(0, r_max + 1, 1)], color=ytick_color, fontsize=text_fontsize)
    ax.grid(True, color=grid_color, alpha=grid_alpha)
    ax.spines['polar'].set_color(grid_color)

    ax.plot(angles, base, linestyle='--', linewidth=1.5, color='red')
    ax.scatter(angles, base, color="red", s=30)
    ax.plot(angles, vals, linewidth=2, color=colors[0], marker='o')

    if title:
        ax.set_title(title, color=title_color, fontweight=text_fontweight, fontsize=12, pad=20)
    plt.tight_layout()
    return ax


# --- Helper to parse pasted text ---

def parse_text_table(text: str) -> pd.DataFrame:
    """Try to parse pasted text using several common separators.
    Expect columns Category, Score, Benchmark (case-insensitive).
    """
    text = text.strip()
    if not text:
        raise ValueError("Lege invoer")

    # Try tab, comma, semicolon in that order
    separators = ['\t', ',', ';']
    last_err = None
    for sep in separators:
        try:
            df = pd.read_csv(io.StringIO(text), sep=sep, engine='python')
            # If it parsed into a single column, try next
            if df.shape[1] < 2:
                continue

            # Normalize column names
            df.columns = [c.strip() for c in df.columns]
            cols_lower = [c.lower() for c in df.columns]
            # Try to identify required columns
            if any('category' == c for c in cols_lower) and any('score' == c for c in cols_lower) and any('benchmark' == c for c in cols_lower):
                # rename to expected exact names
                rename_map = {}
                for orig in df.columns:
                    low = orig.lower()
                    if low == 'category':
                        rename_map[orig] = 'Category'
                    if low == 'score':
                        rename_map[orig] = 'Score'
                    if low == 'benchmark':
                        rename_map[orig] = 'Benchmark'
                df = df.rename(columns=rename_map)
                return df[['Category', 'Score', 'Benchmark']]
            else:
                # Maybe header missing: try to parse as three columns
                if df.shape[1] == 3:
                    df.columns = ['Category', 'Score', 'Benchmark']
                    return df
                # else keep trying
        except Exception as e:
            last_err = e
            continue
    raise ValueError(f"Kon de tabel niet parsen. Zorg voor kolommen Category, Score en Benchmark. Fout: {last_err}")


# --- UI ---
st.title("Radar Plot Generator")
st.write("Plak hieronder je tabel (Category, Score, Benchmark). Decimalen met komma worden ondersteund.")

example_data = """Category	Score	Benchmark
Tracking	4,6	4
Account Settings	4,3	4
Budgets And Bidding	3,8	4
Search	4,0	4
Pmax	4,3	4
Ad Copy	4,0	4
Ad Extensions	3,9	4
"""

with st.expander("Voorbeeld / Plak hier je data", expanded=True):
    text = st.text_area("Data (tab- of comma-separated)", value=example_data, height=220)

col1, col2 = st.columns([3, 1])

with col2:
    if st.button("Genereer radar plot"):
        try:
            df = parse_text_table(text)
            st.success("Data succesvol ingelezen")
            st.dataframe(df)
            # Determine r_max automatically (round up to next integer, max 10)
            max_val = max(df['Score'].astype(str).str.replace(',', '.', regex=False).astype(float).max(),
                          pd.to_numeric(df['Benchmark'], errors='coerce').max())
            r_max = int(np.ceil(max(5, max_val)))
            ax = radar_plot(df, r_max=r_max)
            fig = ax.get_figure()
            st.pyplot(fig)
            plt.close(fig)
        except Exception as e:
            st.error(f"Fout bij verwerken: {e}")
