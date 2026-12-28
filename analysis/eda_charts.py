"""Ten Matplotlib figures. Each receives an already computed Study."""
import numpy as np
import seaborn as sns
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from analysis.check_plotting import INK, MARK, MUTED, TEAL

BLUE = "#345a94"
GRID = "#dfe8ec"
PALE = "#98cfc5"


def page(number, topic, source, title, sub, note, box=(.105, .255, .835, .435)):
    fig = Figure(figsize=(12, 6.75), dpi=140, facecolor="white")
    FigureCanvasAgg(fig)
    fig.text(.05, .927, "CRICKETIQ    /    PSL    /    " + topic.upper(),
             color=TEAL, weight="bold", size=10)
    fig.text(.95, .927, f"{number:02}    /    10", ha="right", color=MUTED, size=10, weight="bold")
    fig.text(.05, .824, title, color=INK, weight="bold", size=21)
    fig.text(.05, .762, sub, color=MUTED, size=12)
    fig.text(.05, .085, note, color=INK, weight="bold", size=10.7)
    fig.text(.05, .037, "Source  ·  Muhammad Khalid, Pakistan Super League Datasets (Kaggle)"
             f"    /    {source}    /    Selected records, v1", color=MUTED, size=9.3)
    ax = fig.add_axes(box)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=7, colors=MUTED)
    ax.spines[:].set_visible(False)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)
    return fig, ax


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, lw=.85)
    ax.xaxis.labelpad = 8
    ax.yaxis.labelpad = 10


def key(fig, x, label, color):
    fig.text(x, .666, label, fontsize=10, weight="bold", color=color)


def coverage_chart(s):
    a = s.annual
    fig, ax = page(1, "Coverage", "T01 + T02", "How much of each fixture is visible?",
                   f"{sum(map(len, s.totals.values()))} listed innings across {a['keys'].sum()} candidate fixtures"
                   "   ·   Labels show the total for each year",
                   "Each key combines a date, ground and team pair. Calendar years have incomplete coverage.",
                   (.11, .252, .835, .375))
    key(fig, .11, "One innings listed", TEAL)
    key(fig, .345, "Both innings listed", BLUE)
    grid(ax)
    ax.bar(a.year, a.single, width=.64, color=TEAL)
    ax.bar(a.year, a.paired, bottom=a.single, width=.64, color=BLUE)
    for r in a.itertuples():
        for y, value in [(r.single / 2, r.single), (r.single + r.paired / 2, r.paired)]:
            ax.text(r.year, y, str(value), ha="center", va="center", color="white", fontsize=9.5)
        ax.text(r.year, r.single + r.paired + .8, str(r.single + r.paired), ha="center",
                color=INK, weight="bold")
    ax.set(xticks=list(a.year), ylabel="Candidate fixtures", xlabel="Calendar year",
           ylim=(0, a["keys"].max() + 5))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    return fig


def columns(ax, y, label, n, span=None):
    def put(x, text, **style):
        ax.text(x, y, text, transform=ax.get_yaxis_transform(), va="center", **style)
    put(-.495, label, fontsize=10.4, weight="bold", color=INK)
    if span is not None:
        put(-.175, span, fontsize=9.6, color=MUTED)
    put(1.115, n, ha="center", fontsize=10.8, color=INK)


def board_chart(s, wins):
    if wins:
        d = s.wins
        fig, ax = page(2, "Team results", "T03", "Multan won 45 of 77 decided games",
                       f"{len(d)} team summaries   ·   Wins include tie-breaks   ·   No-results are excluded",
                       "The reported spans differ. Quetta has 44 wins here and 43 at the last timeline step.",
                       (.32, .253, .543, .38))
        xlabel, head, right, limit = "Wins as a share of decided games (%)", "TEAM", "WINS / GAMES", 70
    else:
        b = s.averages
        d = b[b["rank"] <= 8]
        fig, ax = page(8, "Batting average", "B02", "Who leads after ten dismissals?",
                       f"Top eight ranks   ·   {len(b)} of {b.attrs['rows']} batting spans qualify"
                       f"   ·   {b.attrs['unavailable']} lack a usable average",
                       "A short span can still qualify. Missing not-out counts remain unknown.",
                       (.32, .25, .543, .39))
        xlabel, head, right, limit = "Runs per dismissal", "BATTER", "DISMISSALS", 62
    grid(ax, "x")
    for x, name in [(.051, head), (.225, "SPAN"), (.925, right)]:
        fig.text(x, .662, name, color=MUTED, weight="bold", size=9.1,
                 ha="center" if x > .9 else "left")
    for y, r in enumerate(d.itertuples()):
        label = r.label if wins else r.player_display
        n = f"{r.numerator} / {r.denominator}" if wins else str(r.denominator)
        columns(ax, y, label, n, r.span)
        ax.barh(y, r.value, height=.54, color=TEAL if y == 0 else BLUE)
        ax.text(r.value + .85, y, f"{r.value:.2f}" + ("%" if wins else ""),
                va="center", color=INK, weight="bold", fontsize=10)
    ax.set(yticks=[], ylim=(len(d)-.5, -.5), xlim=(0, limit), xlabel=xlabel)
    return fig


def matrix_chart(s):
    fig, ax = page(3, "Batting relationships", "B02", "Runs track opportunity more closely than pace",
                   f"Spearman rank correlation   ·   {len(s.batting)} spans per cell   ·   At least 100 balls faced",
                   "Strike rate uses runs and balls faced. Shared inputs and playing time can influence these correlations.",
                   (.161, .237, .578, .46))
    cbar = fig.add_axes((.787, .237, .018, .46))
    palette = sns.blend_palette([MARK, "#f6f8f9", TEAL], as_cmap=True)
    sns.heatmap(s.corr.to_numpy(float), cmap=palette, vmin=-1, vmax=1, annot=True, fmt=".2f",
                linewidths=2, linecolor="white", xticklabels=s.corr.columns, yticklabels=s.corr.index,
                ax=ax, cbar_ax=cbar, cbar_kws={"ticks": [-1, -.5, 0, .5, 1]})
    cbar.set_ylabel("Spearman’s ρ", color=INK, labelpad=9)
    cbar.tick_params(colors=MUTED, length=0, pad=6)
    ax.tick_params(axis="both", labelrotation=0, labelsize=10)
    return fig


def totals_chart(s):
    hi, lo = s.spread["T01"], s.spread["T02"]
    fig, ax = page(4, "Team scores", "T01 + T02", "The two lists leave a gap in the middle",
                   "Team totals in five-run intervals   ·   The shaded range is absent from both lists",
                   "Selection by score creates this gap. The full PSL scoring distribution is unknown.",
                   (.106, .252, .838, .385))
    grid(ax)
    for code, name, info, color, x in [("T02", "Lowest", lo, BLUE, .106),
                                        ("T01", "Highest", hi, TEAL, .53)]:
        key(fig, x, f"{name} totals   ·   {info['n']} innings   ·   Median {info['median']:g}", color)
        ax.hist(s.totals[code], bins=np.arange(55, 271, 5), color=color, edgecolor="white")
    start, end = lo["high"] + 1, hi["low"]
    ax.axvspan(start, end, color="#f9eadf", zorder=0)
    ax.text((start + end) / 2, .67, f"{start}–{end-1}\nruns", transform=ax.get_xaxis_transform(),
            ha="center", color=MARK, weight="bold", fontsize=10)
    ax.set(xlim=(53, 271), xlabel="Team runs per innings", ylabel="Listed innings")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    return fig


def trends_chart(s):
    a = s.annual
    fig, ax = page(5, "Scoring rates", "T01 and T02", "Scoring rates within each list by year",
                   "Six times total runs divided by legal balls   ·   Labels give the number of innings",
                   "The high list has no 2018 entry. Changes in the mix of selected innings affect both lines.",
                   (.106, .25, .835, .38))
    grid(ax)
    for code, name, color, marker, offset in [("T01", "Highest totals", TEAL, "o", 10),
                                               ("T02", "Lowest totals", BLUE, "s", -17)]:
        x = .106 if code == "T01" else .40
        key(fig, x, f"{name}   ·   {len(s.totals[code])} innings", color)
        ax.plot(a.year, a[code], color=color, lw=2.3, marker=marker, ms=7)
        for year, rate, n in zip(a.year, a[code], a[code + "_n"]):
            if n:
                ax.annotate(str(n), (year, rate), xytext=(0, offset), textcoords="offset points",
                            color=color, fontsize=9, weight="bold", ha="center")
    ax.text(2018, 10.15, "No entry", color=MARK, ha="center", size=9)
    ax.set(xticks=list(a.year), xlabel="Calendar year", ylim=(6, 11.65), ylabel="Runs per over")
    return fig


def venues_chart(s):
    v = s.venues
    fig, ax = page(6, "Wickets lost", "T01 + T02", "How many wickets did batting teams lose?",
                   f"{v['count'].sum()} of {v['size'].sum()} listed scores specify wickets   ·   Venue means use those innings only",
                   "A bare total gives no explicit wicket count. Missing counts are more frequent in the low list.",
                   (.26, .25, .567, .38))
    grid(ax, "x")
    for x, name in [(.05, "GROUND"), (.905, "KNOWN / LISTED")]:
        fig.text(x, .666, name, color=MUTED, weight="bold", size=9.4, ha="center" if x > .9 else "left")
    for y, (name, row) in enumerate(v.iterrows()):
        ax.text(-.37, y, name, transform=ax.get_yaxis_transform(), weight="bold", color=INK, va="center")
        ax.text(1.14, y, f"{int(row['count'])} / {int(row['size'])}", transform=ax.get_yaxis_transform(),
                ha="center", va="center", color=MUTED)
        ax.hlines(y, 0, row["mean"], lw=2.5, color=PALE)
        ax.scatter(row["mean"], y, s=75, color=TEAL, zorder=3)
        ax.text(row["mean"] + .21, y, f"{row['mean']:.2f}", va="center", weight="bold", color=INK)
    ax.set(yticks=[], ylim=(len(v)-.5, -.5), xlim=(0, 8), xlabel="Mean team wickets lost per known innings")
    return fig


def scatter_chart(s, batting):
    if batting:
        d, field = s.batting, "numerator"
        fig, ax = page(7, "Batting", "B02", "The leading scorer and fastest scorer differ",
                       f"{len(d)} of {d.attrs['rows']} batting spans   ·   At least {d.attrs['minimum']} balls faced"
                       "   ·   Each point represents one span",
                       "Qualification removes small samples. The runs list still favours batters with more opportunities.")
        ax.set(xlabel="Total runs in the reported span", ylabel="Runs per 100 balls",
               xlim=(0, 3680), ylim=(78, 197))
    else:
        d, field = s.bowling, "wickets"
        fig, ax = page(9, "Bowling", "W02", "Who took wickets at a low cost per over?",
                       f"{len(d)} qualifying bowling spans   ·   At least {d.attrs['minimum']} legal balls"
                       "   ·   Lower economy means fewer runs conceded",
                       "More overs create more chances to take wickets. Each source identity remains separate.")
        ax.set(xlabel="Wickets in the reported span", ylabel="Runs conceded per over",
               xlim=(0, 120), ylim=(5.35, 11.5))
    grid(ax, "both")
    ax.scatter(d[field], d.value, color=TEAL, edgecolor="white", alpha=.79, s=46, linewidths=.65)
    for row, dx, dy, align in [(d.iloc[0], 14, 11 if batting else -19, "left"),
                                (d.loc[d[field].idxmax()], -12, -30, "right")]:
        x, y = row[field], row.value
        label = "runs" if batting else "wickets"
        ax.scatter(x, y, s=85, color=MARK, edgecolor="white", zorder=4)
        ax.annotate(f"{row.player_display}\n{x:,} {label}  ·  {y:.2f}", xy=(x, y),
                    xytext=(dx, dy), textcoords="offset points", ha=align,
                    color=INK, fontsize=9.5, weight="bold",
                    bbox=dict(boxstyle="round,pad=0.17", fc="white", alpha=.94, ec="none"))
    return fig


def ranges_chart(s):
    d = s.repeated
    fig, ax = page(10, "Repeated high scores", "B01", "How much do repeated high scores vary?",
                   f"{len(d)} labels with at least three entries   ·   {d.n.sum()} selected scores"
                   "   ·   Bars show the middle 50%, dots the median",
                   "Narrow ranges here describe selected high scores. They cannot establish career consistency.",
                   (.265, .235, .53, .416))
    grid(ax, "x")
    for x, text in [(.05, "BATTER"), (.86, "SCORES"), (.94, "IQR")]:
        fig.text(x, .662, text, color=MUTED, weight="bold", size=9, ha="center" if x > .8 else "left")
    for y, r in enumerate(d.itertuples()):
        for x, text in [(-.405, r.name), (1.12, str(r.n)), (1.275, f"{r.iqr:g}")]:
            ax.text(x, y, text, transform=ax.get_yaxis_transform(), color=INK, va="center",
                    ha="left" if x < 0 else "center", size=9.8, weight="bold" if x < 0 else "normal")
        ax.hlines(y, r.q1, r.q3, color=TEAL, lw=5)
        ax.scatter(r.median, y, s=46, color=INK, edgecolor="white", lw=.7, zorder=3)
    ax.set(yticks=[], ylim=(len(d)-.5, -.5), xlim=(73, 136), xlabel="Runs per selected innings")
    return fig


CHARTS = {
    "01_fixture_coverage": coverage_chart,
    "02_team_decisions": lambda s: board_chart(s, True),
    "03_batting_correlations": matrix_chart,
    "04_team_totals": totals_chart,
    "05_run_rates": trends_chart,
    "06_wickets_by_ground": venues_chart,
    "07_batting_pace": lambda s: scatter_chart(s, True),
    "08_batting_averages": lambda s: board_chart(s, False),
    "09_bowling_economy": lambda s: scatter_chart(s, False),
    "10_high_score_spread": ranges_chart,
}
