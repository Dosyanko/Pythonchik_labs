import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

LAB3_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if LAB3_ROOT not in sys.path:
    sys.path.insert(0, LAB3_ROOT)

RESULTS_DIR = os.path.join(LAB3_ROOT, "bench", "results")
FIGURES_DIR = os.path.join(LAB3_ROOT, "bench", "figures")

sns.set_theme(style="whitegrid", font_scale=1.1)
PALETTE = sns.color_palette("husl", 4)


def load_summary():
    path = os.path.join(RESULTS_DIR, "summary.csv")
    return pd.read_csv(path)


def load_bench():
    path = os.path.join(RESULTS_DIR, "bench.csv")
    return pd.read_csv(path)


def load_phases():
    path = os.path.join(RESULTS_DIR, "phases.csv")
    return pd.read_csv(path)


def load_dict_size():
    path = os.path.join(RESULTS_DIR, "dict_size.csv")
    return pd.read_csv(path)


def load_optimize():
    path = os.path.join(RESULTS_DIR, "optimize.csv")
    return pd.read_csv(path)


def load_resources(version, filetag="m10m"):
    path = os.path.join(RESULTS_DIR, f"resources_{version}_{filetag}.csv")
    if os.path.exists(path):
        return pd.read_csv(path)
    return None


def ensure_figures():
    os.makedirs(FIGURES_DIR, exist_ok=True)


def chart1_bar_with_error(df_summary):
    """Время обработки по версиям и размерам файла с разбросом (IQR)."""
    ensure_figures()
    fig, ax = plt.subplots(figsize=(9, 5))

    versions = df_summary["version"].unique()
    x = np.arange(len(versions))
    width = 0.2

    sizes = sorted(df_summary["rows"].unique(), reverse=True)
    for i, rows in enumerate(sizes):
        sub = (
            df_summary[df_summary["rows"] == rows]
            .set_index("version")
            .loc[list(versions)]
            .reset_index()
        )
        offset = (i - len(sizes) / 2) * width + width / 2
        ax.bar(
            x + offset,
            sub["median_s"],
            width,
            yerr=sub["iqr_s"],
            capsize=4,
            label=f"{rows:,} строк",
            color=PALETTE[i],
            edgecolor="black",
            linewidth=0.5,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(versions)
    ax.set_ylabel("Время, секунд (медиана ± IQR)")
    ax.set_xlabel("Версия решения")
    ax.set_title("Время обработки по версиям и размерам файла")
    ax.legend(title="Размер файла")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "01_bar_error.png"), dpi=150)
    plt.close(fig)


def chart2_distribution(df_bench):
    """Распределение замеров времени по версиям и размерам."""
    ensure_figures()
    fig, ax = plt.subplots(figsize=(9, 5))

    sns.boxplot(
        data=df_bench,
        x="version",
        y="wall_s",
        hue="file",
        ax=ax,
        palette=PALETTE,
        showfliers=False,
    )
    sns.stripplot(
        data=df_bench,
        x="version",
        y="wall_s",
        hue="file",
        ax=ax,
        palette=PALETTE,
        dodge=True,
        size=4,
        alpha=0.7,
        linewidth=0.3,
    )

    handles, labels = ax.get_legend_handles_labels()
    ax.legend(
        handles[: len(sizes := df_bench["file"].unique())],
        labels[: len(sizes)],
        title="Файл",
    )

    ax.set_ylabel("Время, секунд")
    ax.set_xlabel("Версия решения")
    ax.set_title("Распределение замеров времени по версиям")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "02_distribution.png"), dpi=150)
    plt.close(fig)


def chart3_loglog_lines(df_summary):
    """Масштабирование времени от размера файла в лог-логарифмических координатах."""
    ensure_figures()
    fig, ax = plt.subplots(figsize=(8, 6))

    for i, version in enumerate(sorted(df_summary["version"].unique())):
        sub = df_summary[df_summary["version"] == version].sort_values("rows")
        ax.plot(
            sub["rows"],
            sub["median_s"],
            marker="o",
            markersize=8,
            linewidth=2,
            label=version,
            color=PALETTE[i],
        )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Строк в файле")
    ax.set_ylabel("Время, секунд (медиана)")
    ax.set_title("Масштабирование времени от размера файла (лог-лог)")
    ax.legend(title="Версия")
    ax.grid(True, alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "03_loglog_lines.png"), dpi=150)
    plt.close(fig)


def chart4_facet_grid(df_bench):
    """Фасетная сетка: время выполнения по версиям и размерам файла."""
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
    )
    g.set_axis_labels("Версия", "Время, секунд")
    g.set_titles("{col_name} строк")
    g.fig.suptitle("Распределение времени по версиям и размерам файла", y=1.02)
    g.fig.tight_layout()
    g.savefig(os.path.join(FIGURES_DIR, "04_facet_grid.png"), dpi=150)
    plt.close(g.fig)


def chart5_heatmap(df_bench):
    """Тепловая карта корреляции метрик."""
    ensure_figures()
    fig, ax = plt.subplots(figsize=(7, 6))

    corr_cols = ["wall_s", "cpu_user_s", "cpu_sys_s", "peak_rss_bytes"]
    corr = df_bench[corr_cols].corr()

    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="rocket_r",
        ax=ax,
        square=True,
        cbar_kws={"label": "Корреляция"},
    )
    ax.set_title("Матрица корреляции метрик производительности")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "05_heatmap_corr.png"), dpi=150)
    plt.close(fig)


def chart6_stacked_bars(df_phases):
    """Разбиение времени по фазам (чтение/разбор/агрегация/вывод) для m10m."""
    ensure_figures()
    fig, ax = plt.subplots(figsize=(9, 5))

    sub = df_phases[df_phases["file"] == "m10m"].dropna(
        subset=["phase_read_s", "phase_parse_s", "phase_agg_s", "phase_out_s"]
    )
    sub = sub.groupby("version")[
        ["phase_read_s", "phase_parse_s", "phase_agg_s", "phase_out_s"]
    ].median()

    versions = sub.index.tolist()
    x = np.arange(len(versions))
    phases = ["phase_read_s", "phase_parse_s", "phase_agg_s", "phase_out_s"]
    labels = ["Чтение", "Разбор", "Агрегация", "Вывод"]
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]

    bottom = np.zeros(len(versions))
    for phase, label, color in zip(phases, labels, colors):
        values = sub[phase].values
        ax.bar(
            x,
            values,
            width=0.6,
            bottom=bottom,
            label=label,
            color=color,
            edgecolor="black",
            linewidth=0.5,
        )
        bottom += values

    ax.set_xticks(x)
    ax.set_xticklabels(versions)
    ax.set_ylabel("Время, секунд (медиана)")
    ax.set_xlabel("Версия решения")
    ax.set_title("Разбиение времени по фазам (файл m10m, медиана по 5 запускам)")
    ax.legend(title="Фаза")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "06_stacked_phases.png"), dpi=150)
    plt.close(fig)


def chart7_scatter(df_summary):
    """Диаграмма рассеяния: память vs время."""
    ensure_figures()
    fig, ax = plt.subplots(figsize=(8, 6))

    for i, version in enumerate(sorted(df_summary["version"].unique())):
        sub = df_summary[df_summary["version"] == version]
        ax.scatter(
            sub["peak_rss_mb"],
            sub["median_s"],
            s=sub["rows"] / 1e5,
            label=version,
            color=PALETTE[i],
            alpha=0.7,
            edgecolors="black",
            linewidth=0.5,
        )

    ax.set_xlabel("Пиковая память, МБ")
    ax.set_ylabel("Время, секунд (медиана)")
    ax.set_title("Память vs время (размер точки ~ строк в файле)")
    ax.legend(title="Версия")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "07_scatter_mem_time.png"), dpi=150)
    plt.close(fig)


def chart8_time_series():
    """Загрузка CPU и память во времени для первой и последней версий."""
    ensure_figures()
    fig, ax1 = plt.subplots(figsize=(10, 5))

    versions = ["v1_dict", "v4_chunks"]
    colors = {"v1_dict": "#1f77b4", "v4_chunks": "#d62728"}

    for version in versions:
        df = load_resources(version, "m10m")
        if df is None or df.empty:
            continue

        ax1.plot(
            df["t_s"],
            df["cpu_percent"],
            label=f"CPU {version}",
            color=colors[version],
            alpha=0.6,
            linewidth=1,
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
            label=f"RSS {version}",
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
    """Накопленное ускорение по шагам оптимизации."""
    ensure_figures()
    fig, ax = plt.subplots(figsize=(8, 5))

    sub = df_summary[df_summary["rows"] == 10_000_000].copy()
    order = ["v1-dict", "v2-class", "v3-slots", "v4-chunks"]
    sub = sub.set_index("version").reindex(order).reset_index()

    x = np.arange(len(sub))
    ax.bar(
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
            fontsize=10,
            fontweight="bold",
        )

    ax.set_xticks(x)
    ax.set_xticklabels(sub["version"])
    ax.set_ylabel("Накопленное ускорение (кратно)")
    ax.set_xlabel("Версия решения")
    ax.set_title("Накопленное ускорение по шагам оптимизации (m10m)")
    ax.axhline(1.0, color="red", linestyle="--", alpha=0.5, label="базовая версия")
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
    chart5_heatmap(df_bench)
    print("  05_heatmap_corr.png")
    chart6_stacked_bars(df_phases)
    print("  06_stacked_phases.png")
    chart7_scatter(df_summary)
    print("  07_scatter_mem_time.png")
    chart8_time_series()
    print("  08_time_series_cpu_mem.png")
    chart9_cumulative_speedup(df_summary)
    print("  09_cumulative_speedup.png")

    print(f"\nAll charts saved to {FIGURES_DIR}")


if __name__ == "__main__":
    main()
