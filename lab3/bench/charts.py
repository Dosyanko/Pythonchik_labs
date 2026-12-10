import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pstats
import seaborn as sns

LAB3_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if LAB3_ROOT not in sys.path:
    sys.path.insert(0, LAB3_ROOT)

RESULTS_DIR = os.path.join(LAB3_ROOT, "bench", "results")
FIGURES_DIR = os.path.join(LAB3_ROOT, "bench", "figures")

sns.set_theme(style="whitegrid", font_scale=1.1)
PALETTE = sns.color_palette("husl", 4)
VERSION_ORDER = ["v1-dict", "v2-class", "v3-slots", "v4-chunks"]
FILE_ORDER = [1_000_000, 10_000_000, 100_000_000]


def load_summary():
    path = os.path.join(RESULTS_DIR, "summary.csv")
    return pd.read_csv(path)


def load_bench():
    path = os.path.join(RESULTS_DIR, "bench.csv")
    return pd.read_csv(path)


def load_phases():
    path = os.path.join(RESULTS_DIR, "phases.csv")
    return pd.read_csv(path)


def load_resources(version, filetag="m10m"):
    path = os.path.join(RESULTS_DIR, f"resources_{version}_{filetag}.csv")
    if os.path.exists(path):
        return pd.read_csv(path)
    return None


def ensure_figures():
    os.makedirs(FIGURES_DIR, exist_ok=True)


def chart1_bar_with_error(df_summary):
    ensure_figures()
    fig, ax = plt.subplots(figsize=(10, 6))

    versions = VERSION_ORDER
    x = np.arange(len(versions))
    width = 0.25

    sizes = sorted(df_summary["rows"].unique(), reverse=True)
    for i, rows in enumerate(sizes):
        sub = (
            df_summary[df_summary["rows"] == rows]
            .set_index("version")
            .loc[versions]
            .reset_index()
        )
        offset = (i - len(sizes) / 2) * width + width / 2
        ax.bar(
            x + offset,
            sub["median_s"],
            width,
            yerr=sub["iqr_s"],
            capsize=4,
            label=f"{rows // 1_000_000}M строк",
            color=PALETTE[i],
            edgecolor="black",
            linewidth=0.5,
        )

    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(versions)
    ax.set_ylabel("Время, секунд (медиана ± IQR, лог-шкала)")
    ax.set_xlabel("Версия решения")
    ax.set_title("Время обработки по версиям и размерам файла (секунды, лог-шкала)")
    ax.legend(title="Размер файла")
    ax.grid(True, axis="y", alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "01_bar_error.png"), dpi=150)
    plt.close(fig)


def chart2_distribution(df_bench):
    ensure_figures()
    fig, ax = plt.subplots(figsize=(10, 6))

    sns.boxplot(
        data=df_bench,
        x="version",
        y="wall_s",
        hue="file",
        ax=ax,
        palette=PALETTE,
        showfliers=False,
        order=VERSION_ORDER,
        hue_order=sorted(df_bench["file"].unique(), reverse=True),
    )
    sns.stripplot(
        data=df_bench,
        x="version",
        y="wall_s",
        hue="file",
        ax=ax,
        palette=PALETTE,
        dodge=True,
        size=3,
        alpha=0.6,
        linewidth=0.3,
        order=VERSION_ORDER,
        hue_order=sorted(df_bench["file"].unique(), reverse=True),
    )

    handles, labels = ax.get_legend_handles_labels()
    n_files = len(df_bench["file"].unique())
    ax.legend(handles[:n_files], labels[:n_files], title="Файл", loc="upper left")

    ax.set_ylabel("Время, секунд")
    ax.set_xlabel("Версия решения")
    ax.set_title("Распределение замеров времени по версиям")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "02_distribution.png"), dpi=150)
    plt.close(fig)


def chart3_loglog_lines(df_summary):
    ensure_figures()
    fig, ax = plt.subplots(figsize=(9, 6))

    for i, version in enumerate(VERSION_ORDER):
        sub = df_summary[df_summary["version"] == version].sort_values("rows")
        ax.plot(
            sub["rows"],
            sub["median_s"],
            marker="o",
            markersize=8,
            linewidth=2.5,
            label=version,
            color=PALETTE[i],
        )
        for _, row in sub.iterrows():
            ax.annotate(
                f"{row['median_s']:.1f}",
                (row["rows"], row["median_s"]),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=8,
                alpha=0.7,
            )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(FILE_ORDER)
    ax.set_xticklabels(["1M", "10M", "100M"])
    ax.set_xlabel("Строк в файле")
    ax.set_ylabel("Время, секунд (медиана, лог-шкала)")
    ax.set_title("Масштабирование времени от размера файла (лог-лог)")
    ax.legend(title="Версия")
    ax.grid(True, alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "03_loglog_lines.png"), dpi=150)
    plt.close(fig)


def chart4_facet_grid(df_bench):
    ensure_figures()
    g = sns.catplot(
        data=df_bench,
        x="version",
        y="wall_s",
        col="file",
        kind="box",
        palette=PALETTE,
        height=4,
        aspect=1.1,
        sharey=False,
        order=VERSION_ORDER,
    )
    g.set_axis_labels("Версия", "Время, секунд")
    g.set_titles("{col_name} строк")
    g.fig.suptitle("Распределение времени по версиям и размерам файла", y=1.02)
    g.fig.tight_layout()
    g.savefig(os.path.join(FIGURES_DIR, "04_facet_grid.png"), dpi=150)
    plt.close(g.fig)


def chart5_heatmap(df_summary):
    ensure_figures()
    import pstats

    BLOCK_MAP = {
        "<method 'readlines' of '_io._IOBase' objects>": "Чтение файла",
        "<method 'read' of '_io.BufferedReader' objects>": "Чтение файла",
        "<built-in method _io.open>": "Чтение файла",
        "<built-in method _codecs.utf_8_decode>": "Чтение файла",
        "decode": "Чтение файла",
        "<method 'split' of 'str' objects>": "Разбор строк",
        "<method 'strip' of 'str' objects>": "Разбор строк",
        "<method 'find' of 'bytes' objects>": "Разбор строк",
        "<method 'split' of 'bytes' objects>": "Разбор строк",
        "<built-in method builtins.len>": "Разбор строк",
        "math.floor": "Разбор строк",
        "<method 'get' of 'dict' objects>": "Агрегация статистики",
        "update": "Агрегация статистики",
        "<method 'append' of 'list' objects>": "Агрегация статистики",
        "<built-in method builtins.sorted>": "Агрегация статистики",
        "<method 'write' of '_io.TextIOWrapper' objects>": "Вывод результатов",
        "<built-in method builtins.print>": "Вывод результатов",
    }

    EXCLUDE = {
        "main",
        "<built-in method time.perf_counter>",
        "<module>",
        "<method 'disable' of '_lsprof.Profiler' objects>",
        "<method '__exit__' of '_io._IOBase' objects>",
        "<built-in method builtins.exec>",
    }

    records = []
    for version in VERSION_ORDER:
        prof_path = os.path.join(RESULTS_DIR, f"{version}.prof")
        if not os.path.exists(prof_path):
            continue
        stats = pstats.Stats(prof_path)
        version_total = sum(st[2] for st in stats.stats.values())
        block_time = {}
        for (file, line, func), (
            cc,
            ncalls,
            tottime,
            cumtime,
            callers,
        ) in stats.stats.items():
            fname = str(func)
            if fname in EXCLUDE:
                continue
            block = BLOCK_MAP.get(fname)
            if block is None:
                continue
            block_time[block] = block_time.get(block, 0.0) + tottime
        for block, t in block_time.items():
            records.append(
                {
                    "version": version,
                    "block": block,
                    "tottime": t,
                    "share_pct": 100 * t / version_total if version_total > 0 else 0.0,
                }
            )

    prof_df = pd.DataFrame(records)
    if prof_df.empty:
        return

    block_order = [
        "Чтение файла",
        "Разбор строк",
        "Агрегация статистики",
        "Вывод результатов",
    ]
    blocks = [b for b in block_order if b in prof_df["block"].values]

    pivot = (
        prof_df[prof_df["block"].isin(blocks)]
        .pivot_table(
            index="block",
            columns="version",
            values="share_pct",
            aggfunc="sum",
            fill_value=0,
        )
        .reindex(index=blocks)
    )
    pivot = pivot.reindex(columns=[v for v in VERSION_ORDER if v in pivot.columns])

    fig, ax = plt.subplots(figsize=(9, 4))
    sns.heatmap(
        pivot,
        annot=True,
        fmt=".1f",
        cmap="YlOrRd",
        ax=ax,
        cbar_kws={"label": "Доля времени, % (от общего профилируемого времени)"},
        linewidths=0.5,
        linecolor="gray",
    )
    ax.set_xlabel("Версия решения")
    ax.set_ylabel("Логический блок")
    ax.set_title("Доля времени профилировщика по логическим блокам (блок × версия)\n")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "05_heatmap_time.png"), dpi=150)
    plt.close(fig)


def chart7_scatter(df_summary):
    ensure_figures()
    fig, ax = plt.subplots(figsize=(10, 6))

    markers = {1_000_000: "o", 10_000_000: "s", 100_000_000: "^"}
    size_labels = {1_000_000: "1M", 10_000_000: "10M", 100_000_000: "100M"}
    x_jitter = {"v1-dict": -0.04, "v2-class": 0.0, "v3-slots": 0.04, "v4-chunks": 0.0}

    for i, version in enumerate(VERSION_ORDER):
        sub = df_summary[df_summary["version"] == version].sort_values("rows")
        xs = []
        ys = []
        labels = []
        for _, row in sub.iterrows():
            rows = row["rows"]
            x = row["peak_rss_mb"] + x_jitter[version]
            y = row["median_s"]
            xs.append(x)
            ys.append(y)
            labels.append(f"{version}\n{size_labels[rows]}")
            ax.scatter(
                x,
                y,
                s=130,
                color=PALETTE[i],
                marker=markers[rows],
                alpha=0.85,
                edgecolors="black",
                linewidth=1.0,
                zorder=3,
            )
            ax.annotate(
                labels[-1],
                (x, y),
                textcoords="offset points",
                xytext=(6, 6),
                ha="left",
                va="bottom",
                fontsize=7.5,
                alpha=0.9,
            )
        ax.plot(xs, ys, color=PALETTE[i], alpha=0.35, linewidth=1.2, zorder=2)

    ax.set_yscale("log")
    ax.set_xlabel("Пиковая память, МБ")
    ax.set_ylabel("Время, секунд (медиана, лог-шкала)")
    ax.set_title("Память vs время (цвет = версия, маркер = размер файла)")
    ax.grid(True, alpha=0.3, which="both")

    from matplotlib.lines import Line2D

    color_handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="w",
            label=v,
            markerfacecolor=PALETTE[i],
            markersize=10,
            markeredgecolor="black",
        )
        for i, v in enumerate(VERSION_ORDER)
    ]
    marker_handles = [
        Line2D(
            [0],
            [0],
            marker=m,
            color="w",
            label=f"{size_labels[r]} строк",
            markerfacecolor="gray",
            markersize=10,
            markeredgecolor="black",
        )
        for r, m in markers.items()
    ]
    leg1 = ax.legend(
        handles=color_handles,
        title="Версия",
        loc="upper left",
        bbox_to_anchor=(1.02, 1.0),
        borderaxespad=0.0,
    )
    ax.add_artist(leg1)
    ax.legend(
        handles=marker_handles,
        title="Размер файла",
        loc="lower left",
        bbox_to_anchor=(1.02, 0.0),
        borderaxespad=0.0,
    )

    fig.subplots_adjust(right=0.76)
    fig.savefig(os.path.join(FIGURES_DIR, "07_scatter_mem_time.png"), dpi=150)
    plt.close(fig)


def chart8_time_series():
    ensure_figures()
    fig, ax1 = plt.subplots(figsize=(10, 5))

    versions = ["v1_dict", "v4_chunks"]
    colors = {"v1_dict": "#1f77b4", "v4_chunks": "#d62728"}
    version_labels = {"v1_dict": "v1-dict", "v4_chunks": "v4-chunks"}

    for version in versions:
        df = load_resources(version, "m10m")
        if df is None or df.empty:
            continue

        ax1.plot(
            df["t_s"],
            df["cpu_percent"],
            label=f"CPU {version_labels[version]}",
            color=colors[version],
            alpha=0.7,
            linewidth=1.5,
        )

    ax1.set_xlabel("Время, секунды")
    ax1.set_ylabel("Загрузка CPU, %")
    ax1.set_ylim(0, 110)
    ax1.grid(True, alpha=0.3)

    ax2 = ax1.twinx()
    for version in versions:
        df = load_resources(version, "m10m")
        if df is None or df.empty:
            continue
        rss_mb = df["rss_bytes"] / 1e6
        ax2.plot(
            df["t_s"],
            rss_mb,
            label=f"RSS {version_labels[version]}",
            color=colors[version],
            alpha=0.9,
            linewidth=2,
            linestyle="--",
        )

    ax2.set_ylabel("Память RSS, МБ")
    ax2.set_ylim(0, None)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=9)

    ax1.set_title("Загрузка CPU и память во времени (файл m10m)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "08_time_series_cpu_mem.png"), dpi=150)
    plt.close(fig)


def chart9_cumulative_speedup(df_summary):
    ensure_figures()
    fig, ax = plt.subplots(figsize=(9, 5))

    sub = df_summary[df_summary["rows"] == 10_000_000].copy()
    sub = sub.set_index("version").reindex(VERSION_ORDER).reset_index()

    x = np.arange(len(sub))
    bars = ax.bar(
        x,
        sub["speedup_cumulative"],
        width=0.6,
        color=PALETTE,
        edgecolor="black",
        linewidth=0.5,
    )

    for i, (_, row) in enumerate(sub.iterrows()):
        ax.text(
            i,
            row["speedup_cumulative"] + 0.02,
            f"{row['speedup_cumulative']:.2f}x",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )

    ax.set_xticks(x)
    ax.set_xticklabels(sub["version"])
    ax.set_ylabel("Накопленное ускорение (кратно)")
    ax.set_xlabel("Версия решения")
    ax.set_title("Накопленное ускорение по шагам оптимизации (m10m)")
    ax.axhline(1.0, color="red", linestyle="--", alpha=0.5, label="базовая версия")
    ax.set_ylim(0, max(sub["speedup_cumulative"]) * 1.2)
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "09_cumulative_speedup.png"), dpi=150)
    plt.close(fig)


def main():
    df_summary = load_summary()
    df_bench = load_bench()
    df_phases = load_phases()

    print("Generating charts...")
    chart1_bar_with_error(df_summary)
    print("  01_bar_error.png")
    chart2_distribution(df_bench)
    print("  02_distribution.png")
    chart3_loglog_lines(df_summary)
    print("  03_loglog_lines.png")
    chart4_facet_grid(df_bench)
    print("  04_facet_grid.png")
    chart5_heatmap(df_summary)
    print("  05_heatmap_time.png")
    chart7_scatter(df_summary)
    print("  06_scatter_mem_time.png")
    chart8_time_series()
    print("  07_time_series_cpu_mem.png")
    chart9_cumulative_speedup(df_summary)
    print("  08_cumulative_speedup.png")

    print(f"\nAll charts saved to {FIGURES_DIR}")


if __name__ == "__main__":
    main()
