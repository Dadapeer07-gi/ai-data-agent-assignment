import os, uuid
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def save_chart_from_df(df, charts_dir):
    if df.shape[1] < 2:
        return None
    x = df.columns[0]
    y = df.columns[1]
    fig, ax = plt.subplots(figsize=(6,4))
    try:
        ax.bar(df[x].astype(str), df[y])
    except Exception:
        ax.plot(df[x].astype(str), df[y])
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.set_title('Auto chart')
    filename = f"chart_{uuid.uuid4().hex}.png"
    path = os.path.join(charts_dir, filename)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return f"/uploads/charts/{filename}"
