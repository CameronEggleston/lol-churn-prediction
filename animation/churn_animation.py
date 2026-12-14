"""
Animated summary of the League of Legends churn project, made with Manim Community.

Render (from this folder):
    manim -qh churn_animation.py ChurnStory     # 1080p, final quality
    manim -ql churn_animation.py ChurnStory     # 480p, quick preview
    CHURN_THEME=light manim -qh churn_animation.py ChurnStory -o ChurnStory-light   # light-theme version

The numbers below come from the outputs of LOL_Churn_Project.ipynb.
No LaTeX is needed: all text uses Manim's Text (Pango).
"""
from manim import *

# ---------------------------------------------------------------- data (from LOL_Churn_Project.ipynb)
PLAYERS = "75,000"
CHURN_RATE = 6.4                                   # % of players with no ranked games in the 60 days after
GAMES = {"Stayed": 39.4, "Churned": 19.8}          # average ranked games in the 2-week window
REGIONS = {"Southeast Asia": 7.1, "Europe": 6.7, "Asia": 5.8, "Americas": 5.7}   # churn %
CORRELATIONS = {                                   # correlation of each feature with churning
    "Days since last game": 0.30,
    "Losing streak": 0.01,
    "KDA": -0.01,
    "Win rate": -0.03,
    "Games played": -0.17,
    "Days between first & last game": -0.17,
}
MODELS = {                                         # ROC AUC on the held-out test set
    "LightGBM": 0.820,
    "Random forest": 0.819,
    "Logistic regression": 0.803,
    "Days since last game alone": 0.793,
}
DECILES = [0.5, 0.4, 1.2, 1.3, 2.2, 3.8, 5.3, 8.4, 14.6, 25.5]   # actual churn % by predicted-risk decile, 1 to 10
TEST_AVERAGE = 6.3                                 # churn % in the test set

# ---------------------------------------------------------------- look (the portfolio site's palette)
# Same palette as cameroneggleston.github.io, so the video sits naturally on the site. The site's dark theme is the
# default; CHURN_THEME=light renders the light-theme version, which the site shows to visitors in light mode:
#     CHURN_THEME=light manim -qh churn_animation.py ChurnStory -o ChurnStory-light
import os

FONT = "Inter"            # the site's font; falls back to another sans-serif if Inter isn't installed
if os.environ.get("CHURN_THEME", "dark") != "light":
    config.background_color = "#0d1426"   # navy: the site's dark card colour
    INK = "#f8fafc"           # primary text
    MUTED = "#94a3b8"         # secondary text: subtitles, axis labels
    GRID = "#1e293b"          # hairlines
    AXIS = "#334155"          # baselines
    INDIGO = "#818cf8"        # main data colour (the site's second accent)
    TEAL = "#0fb19c"          # the one highlighted mark per chart (the site's chart teal)
    TEAL_TEXT = "#5eead4"     # the site's accent, for the big highlighted numbers
    ON_BAR = "#0d1426"        # text inside an indigo bar (white on indigo is too faint)
else:
    config.background_color = "#ffffff"   # the site's light card colour
    INK = "#0f172a"
    MUTED = "#64748b"
    GRID = "#e2e8f0"
    AXIS = "#cbd5e1"
    INDIGO = "#4f46e5"        # the light theme's second accent
    TEAL = "#0d9488"          # the light theme's chart teal
    TEAL_TEXT = "#0f766e"     # the light theme's accent
    ON_BAR = "#ffffff"        # white reads well on the deeper light-theme indigo


def txt(s, size=26, color=INK, weight=NORMAL):
    return Text(s, font=FONT, font_size=size, color=color, weight=weight)


def heading(title, subtitle=None):
    """Chart title (the finding) plus an optional subtitle (what is measured), pinned to the top left."""
    t = txt(title, 40, INK, SEMIBOLD)
    group = VGroup(t)
    if subtitle:
        group.add(txt(subtitle, 24, MUTED))
    group.arrange(DOWN, aligned_edge=LEFT, buff=0.18).to_corner(UL, buff=0.6)
    return group


def bar(width, height, color):
    return Rectangle(width=width, height=height, fill_color=color, fill_opacity=1, stroke_width=0)


class ChurnStory(Scene):
    def construct(self):
        self.title_card()
        self.design()
        self.who_churns()
        self.regions()
        self.what_predicts()
        self.models()
        self.deciles()
        self.takeaway()

    def clear_all(self, run_time=0.6):
        self.play(FadeOut(*self.mobjects), run_time=run_time)

    # ------------------------------------------------------------ 1. title
    def title_card(self):
        title = txt("Who quits ranked?", 64, INK, BOLD)
        sub = txt(f"Predicting churn among {PLAYERS} League of Legends players", 30, MUTED)
        VGroup(title, sub).arrange(DOWN, buff=0.4)
        self.play(Write(title), run_time=1.2)
        self.play(FadeIn(sub, shift=UP * 0.2))
        self.wait(1.5)
        self.clear_all()

    # ------------------------------------------------------------ 2. study design
    def design(self):
        head = heading("Two weeks of play, then a 60-day check")
        x0, total = -5.6, 11.2
        w_obs, w_fol = total * 14 / 74, total * 60 / 74          # drawn to scale: 14 days vs 60 days
        y = 0.4
        obs = bar(w_obs, 0.9, INDIGO).move_to([x0 + w_obs / 2, y, 0])
        fol = Rectangle(width=w_fol - 0.08, height=0.9, stroke_color=AXIS, stroke_width=2,
                        fill_color=GRID, fill_opacity=1).move_to([x0 + w_obs + 0.08 + (w_fol - 0.08) / 2, y, 0])
        obs_lbl = txt("Observe\n2 weeks", 24, ON_BAR, SEMIBOLD).move_to(obs)
        fol_lbl = txt("Follow up · 60 days", 28, INK, SEMIBOLD).move_to(fol)
        d1 = txt("15 Jul", 20, MUTED).next_to(obs, DOWN, buff=0.2).align_to(obs, LEFT)
        d2 = txt("29 Jul", 20, MUTED).next_to(obs, DOWN, buff=0.2).align_to(fol, LEFT)
        d3 = txt("27 Sep 2026", 20, MUTED).next_to(fol, DOWN, buff=0.2).align_to(fol, RIGHT)
        inputs = txt("Model inputs: games played, win rate,\nKDA, losing streaks, champions…", 22, MUTED)
        inputs.next_to(d1, DOWN, buff=0.45).align_to(obs, LEFT)
        label = txt("Did they play another ranked game?\nNo → churned", 22, MUTED)
        label.next_to(d3, DOWN, buff=0.45).align_to(fol, RIGHT)

        self.play(FadeIn(head, shift=DOWN * 0.2))
        self.play(GrowFromEdge(obs, LEFT), FadeIn(obs_lbl), FadeIn(d1), run_time=0.9)
        self.play(GrowFromEdge(fol, LEFT), FadeIn(fol_lbl), FadeIn(d2), FadeIn(d3), run_time=1.4)
        self.play(FadeIn(inputs), FadeIn(label))
        self.wait(2)
        self.clear_all()

        hero = txt(f"{CHURN_RATE}%", 120, TEAL_TEXT, BOLD)
        line = txt("of players stopped playing ranked within 60 days", 30, INK)
        VGroup(hero, line).arrange(DOWN, buff=0.35)
        self.play(FadeIn(hero, scale=0.8), run_time=0.8)
        self.play(FadeIn(line, shift=UP * 0.2))
        self.wait(1.8)
        self.clear_all()

    # ------------------------------------------------------------ 3. who churns
    def who_churns(self):
        head = heading("Churned players played half as many games",
                       "Average ranked games in the two-week window")
        x0, scale, rows = -3.2, 7.5 / max(GAMES.values()), VGroup()
        bars, values = [], []
        for i, (name, v) in enumerate(GAMES.items()):
            y = 0.2 - i * 1.6
            b = bar(v * scale, 1.0, TEAL if name == "Churned" else INDIGO).move_to([x0 + v * scale / 2, y, 0])
            name_lbl = txt(name, 30).next_to([x0, y, 0], LEFT, buff=0.3)
            val = txt(f"{v:.1f}", 30, INK, SEMIBOLD).next_to(b, RIGHT, buff=0.25)
            rows.add(name_lbl)
            bars.append(b)
            values.append(val)
        baseline = Line([x0, 1.0, 0], [x0, -2.4, 0], color=AXIS, stroke_width=2)

        self.play(FadeIn(head, shift=DOWN * 0.2), FadeIn(rows), Create(baseline))
        self.play(*[GrowFromEdge(b, LEFT) for b in bars], run_time=1.4)
        self.play(*[FadeIn(v) for v in values])
        self.wait(2)
        self.clear_all()

    # ------------------------------------------------------------ 4. regions
    def regions(self):
        head = heading("Churn varies a little by region", "Share of players who churned within 60 days")
        y0, scale, w, gap = -2.4, 4.4 / 8.0, 1.6, 1.0           # y axis from 0% to 8%
        names = list(REGIONS)
        x_start = -(len(names) * w + (len(names) - 1) * gap) / 2 + w / 2
        baseline = Line([x_start - w, y0, 0], [-x_start + w, y0, 0], color=AXIS, stroke_width=2)
        avg_y = y0 + CHURN_RATE * scale
        avg = DashedLine([x_start - w, avg_y, 0], [-x_start + w / 2 + 0.3, avg_y, 0], color=MUTED, dash_length=0.12)
        avg_lbl = txt(f"All players\n{CHURN_RATE}%", 20, MUTED).next_to(avg, RIGHT, buff=0.15)
        bars, labels = [], VGroup()
        for i, name in enumerate(names):
            v = REGIONS[name]
            x = x_start + i * (w + gap)
            b = bar(w, v * scale, INDIGO).move_to([x, y0 + v * scale / 2, 0])
            bars.append(b)
            labels.add(txt(name, 24).next_to([x, y0, 0], DOWN, buff=0.25))
            labels.add(txt(f"{v:.1f}%", 26, ON_BAR, SEMIBOLD).move_to(b.get_top() + DOWN * 0.35))   # inside the bar

        self.play(FadeIn(head, shift=DOWN * 0.2), Create(baseline))
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), run_time=1.4)
        avg.set_z_index(-1)                                     # behind the bars: shows only in the gaps
        labels.set_z_index(1)
        self.play(FadeIn(labels), Create(avg), FadeIn(avg_lbl))
        self.wait(2)
        self.clear_all()

    # ------------------------------------------------------------ 5. what predicts churn
    def what_predicts(self):
        head = heading("Activity predicts churn; skill barely does",
                       "Correlation of each feature with churning")
        x_mid, scale, row_h = 1.6, 9.0, 0.72                    # 0.30 -> 2.7 units
        top = 1.2
        zero = Line([x_mid, top + 0.5, 0], [x_mid, top - row_h * len(CORRELATIONS) + 0.2, 0],
                    color=AXIS, stroke_width=2)
        less = txt("← less churn", 20, MUTED).next_to(zero, DOWN, buff=0.15).shift(LEFT * 1.1)
        more = txt("more churn →", 20, MUTED).next_to(zero, DOWN, buff=0.15).shift(RIGHT * 1.1)
        bars, labels = [], VGroup()
        for i, (name, v) in enumerate(CORRELATIONS.items()):
            y = top - i * row_h
            length = max(abs(v) * scale, 0.04)                  # keep near-zero values visible as a sliver
            b = bar(length, 0.46, TEAL if v > 0 else INDIGO)   # more churn: teal, matching the next chart
            b.move_to([x_mid + (length / 2 if v > 0 else -length / 2), y, 0])
            bars.append((b, RIGHT if v < 0 else LEFT))
            labels.add(txt(name, 22).move_to([-1.6, y, 0], aligned_edge=RIGHT))
            val = txt(f"{v:+.2f}", 20, INK, SEMIBOLD)
            val.next_to(b, RIGHT if v > 0 else LEFT, buff=0.15)
            labels.add(val)

        self.play(FadeIn(head, shift=DOWN * 0.2), Create(zero), FadeIn(less), FadeIn(more))
        self.play(LaggedStart(*[GrowFromEdge(b, edge) for b, edge in bars], lag_ratio=0.12), run_time=1.6)
        self.play(FadeIn(labels))
        self.wait(2.2)
        self.clear_all()

    # ------------------------------------------------------------ 6. model comparison
    def models(self):
        head = heading("One feature does most of the work",
                       "ROC AUC on players the models never saw (0.5 = guessing)")
        x0, lo, hi, width, row_h = -1.4, 0.5, 0.85, 6.4, 0.95
        to_x = lambda v: x0 + (v - lo) / (hi - lo) * width
        top = 1.1
        grid = VGroup()
        for t in (0.5, 0.6, 0.7, 0.8):
            line = Line([to_x(t), top + 0.55, 0], [to_x(t), top - row_h * len(MODELS) + 0.4, 0],
                        color=AXIS if t == 0.5 else GRID, stroke_width=2 if t == 0.5 else 1)
            tick = txt(f"{t:.1f}", 20, MUTED).next_to(line, DOWN, buff=0.12)
            grid.add(line, tick)
        guess = txt("guessing", 18, MUTED).next_to(grid[1], DOWN, buff=0.06)
        bars, labels = [], VGroup()
        for i, (name, v) in enumerate(MODELS.items()):
            y = top - i * row_h
            alone = "alone" in name
            b = bar(to_x(v) - x0, 0.6, TEAL if alone else INDIGO).move_to([(x0 + to_x(v)) / 2, y, 0])
            bars.append(b)
            labels.add(txt(name, 24, INK, SEMIBOLD if alone else NORMAL).next_to([x0, y, 0], LEFT, buff=0.3))
            labels.add(txt(f"{v:.3f}", 24, INK, SEMIBOLD).next_to(b, RIGHT, buff=0.2))
        note = txt("The full models add only about 0.03 on top of one simple signal", 24, MUTED)
        note.to_edge(DOWN, buff=0.6)

        self.play(FadeIn(head, shift=DOWN * 0.2), FadeIn(grid), FadeIn(guess))
        self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.15), run_time=1.6)
        self.play(FadeIn(labels))
        self.play(FadeIn(note, shift=UP * 0.15))
        self.wait(2.2)
        self.clear_all()

    # ------------------------------------------------------------ 7. risk deciles
    def deciles(self):
        head = heading("The model finds who is about to quit",
                       "Actual churn rate by predicted-risk decile (test players)")
        y0, scale, w, gap = -2.5, 4.3 / 28.0, 0.82, 0.28        # y axis from 0% to 28%
        x_start = -(10 * w + 9 * gap) / 2 + w / 2 - 0.6
        right_end = x_start + 9 * (w + gap) + w / 2 + 0.2
        baseline = Line([x_start - w / 2 - 0.2, y0, 0], [right_end, y0, 0], color=AXIS, stroke_width=2)
        avg_y = y0 + TEST_AVERAGE * scale
        avg = DashedLine([x_start - w / 2 - 0.2, avg_y, 0], [right_end, avg_y, 0], color=MUTED, dash_length=0.12)
        avg_lbl = txt(f"Average {TEST_AVERAGE}%", 20, MUTED).next_to(avg, UP, buff=0.1).align_to(avg, LEFT)
        bars, ticks, values = [], VGroup(), VGroup()
        for i, v in enumerate(DECILES):
            x = x_start + i * (w + gap)
            top_decile = i == 9
            b = bar(w, max(v * scale, 0.03), TEAL if top_decile else INDIGO).move_to([x, y0 + v * scale / 2, 0])
            bars.append(b)
            ticks.add(txt(str(i + 1), 22, MUTED).next_to([x, y0, 0], DOWN, buff=0.2))
            values.add(txt(f"{v:.1f}%", 18 if not top_decile else 24, INK, SEMIBOLD if top_decile else NORMAL)
                       .next_to(b, UP, buff=0.12))
        axis_title = txt("Predicted-risk decile (10 = riskiest)", 20, MUTED).next_to(ticks, DOWN, buff=0.2)
        callout = VGroup(txt(f"{DECILES[-1] / TEST_AVERAGE:.1f}×", 56, TEAL_TEXT, BOLD),
                         txt("the average churn rate", 24, INK),
                         txt("in the riskiest 10%", 24, INK)).arrange(DOWN, buff=0.1, aligned_edge=RIGHT)
        callout.next_to(bars[-2], LEFT, buff=0.35).align_to(bars[-1], UP)

        self.play(FadeIn(head, shift=DOWN * 0.2), Create(baseline), FadeIn(ticks), FadeIn(axis_title))
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.12), run_time=2.2)
        for v in values:                                        # mask the dashed line behind each label
            v.add_background_rectangle(color=config.background_color, opacity=1, buff=0.06)
        values.set_z_index(1)
        avg.set_z_index(-1)
        self.play(FadeIn(values), Create(avg), FadeIn(avg_lbl))
        self.play(FadeIn(callout, shift=LEFT * 0.2))
        self.wait(2.5)
        self.clear_all()

    # ------------------------------------------------------------ 8. takeaway
    def takeaway(self):
        line1 = txt("Players fade out before they quit.", 46, INK, BOLD)
        line2 = txt("How recently someone played matters far more than how well they play.", 28, MUTED)
        VGroup(line1, line2).arrange(DOWN, buff=0.4)
        footer = txt("Data: Riot Games API, July–September 2026. Not endorsed by Riot Games.", 16, MUTED)
        footer.to_edge(DOWN, buff=0.35)
        self.play(Write(line1), run_time=1.2)
        self.play(FadeIn(line2, shift=UP * 0.2), FadeIn(footer))
        self.wait(3)
        self.play(FadeOut(*self.mobjects), run_time=1)
