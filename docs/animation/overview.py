"""The whole Ask Khelil project in about 90 seconds: the problem, the design and all 8 phases.

Shares its look and helpers with pipeline.py. Render from the repo root:

    uv run --with manim manim -qh docs/animation/overview.py ProjectOverview

The timings of each section match the lines in overview_voiceover.md.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Circle,
    Create,
    CurvedArrow,
    DashedVMobject,
    FadeIn,
    FadeOut,
    Group,
    GrowArrow,
    GrowFromEdge,
    Indicate,
    LaggedStart,
    Line,
    Rectangle,
    RoundedRectangle,
    Scene,
    VGroup,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))

import itertools

from pipeline import (
    AMBER,
    BG,
    BLUE,
    EDGE,
    GREEN,
    MONO,
    MUTED,
    PANEL,
    PINK,
    RED,
    TEAL,
    TEXT,
    VIOLET,
    card,
    cylinder,
    flow_dots,
    label,
    phase_header,
)

YELLOW = "#FACC15"

PHASES = [
    ("0", "Setup", BLUE),
    ("1", "Ingest", BLUE),
    ("2", "Model", TEAL),
    ("3", "Automate", VIOLET),
    ("4", "Agent", PINK),
    ("5", "Evaluate", YELLOW),
    ("6", "App", GREEN),
    ("7", "Ship", RED),
]
DONE = 4  # phases 0 to 3 are built


def pill(text, color, size=18, fill=1.0, text_color=BG):
    t = label(text, size=size, color=text_color, weight="BOLD")
    box = RoundedRectangle(
        corner_radius=0.16, width=t.width + 0.45, height=t.height + 0.25, stroke_width=0
    ).set_fill(color, fill)
    t.move_to(box)
    return VGroup(box, t)


def status_tag(done):
    return pill("BUILT", GREEN, size=14) if done else pill("NEXT", EDGE, size=14, text_color=TEXT)


class ProjectOverview(Scene):
    def construct(self):
        self.sections = {}
        for name in (
            "hook",
            "big_picture",
            "roadmap",
            "data_platform",
            "agent",
            "evaluation",
            "app",
            "ship",
            "outro",
        ):
            self.sections[name] = round(self.renderer.time, 2)
            getattr(self, name)()
        # Start time of each section, used to time the voiceover lines.
        print("SECTIONS", self.sections)

    def clear(self, run_time=0.7):
        self.play(FadeOut(Group(*self.mobjects)), run_time=run_time)

    # ------------------------------------------------------------ 1. the problem
    def hook(self):
        q = card(
            "Which states had the most\nlate deliveries last quarter?",
            BLUE,
            width=6.4,
            height=1.4,
            size=28,
        ).move_to(UP * 1.6 + LEFT * 2.6)
        who = label("A manager asks", size=22, color=MUTED).next_to(q, UP, buff=0.15)
        who.align_to(q, LEFT)
        wait = card("Waits 2 to 3 days for an analyst", RED, width=5.6, height=0.8, size=24)
        wait.next_to(q, DOWN, buff=0.5).align_to(q, LEFT)
        self.play(FadeIn(who), FadeIn(q, shift=RIGHT * 0.3), run_time=0.9)
        self.play(FadeIn(wait, shift=UP * 0.2), run_time=0.7)
        self.wait(1.4)

        title = label("Ask Khelil", size=84, weight="BOLD").move_to(DOWN * 1.6 + RIGHT * 2.2)
        sub = label("answers in seconds, and shows its work", size=30, color=GREEN)
        sub.next_to(title, DOWN, buff=0.25)
        strike = Line(wait.get_left(), wait.get_right(), color=RED, stroke_width=5)
        self.play(Create(strike), run_time=0.5)
        self.play(FadeIn(title, shift=UP * 0.3), run_time=0.8)
        self.play(FadeIn(sub), run_time=0.7)
        self.wait(3.8)
        self.clear()

    # ------------------------------------------------------------ 2. the design
    def big_picture(self):
        header = phase_header("DESIGN", "Two halves, joined by a warehouse", BLUE)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        platform = card("Data platform", BLUE, width=3.6, height=1.5, size=28)
        warehouse = VGroup(cylinder(AMBER, width=2.6, height=1.6, ry=0.26))
        wh_label = label("Warehouse", size=26, weight="BOLD").move_to(
            warehouse.get_center() + DOWN * 0.15
        )
        warehouse.add(wh_label)
        agent = card("AI agent", PINK, width=3.6, height=1.5, size=28)
        VGroup(platform, warehouse, agent).arrange(RIGHT, buff=1.5).move_to(DOWN * 0.1)

        sources = label("files + API", size=22, color=MUTED).next_to(platform, UP, buff=0.25)
        user = label("you ask in English", size=22, color=MUTED).next_to(agent, UP, buff=0.25)

        a1 = Arrow(platform.get_right(), warehouse.get_left(), buff=0.1, color=BLUE, stroke_width=6)
        a2 = Arrow(agent.get_left(), warehouse.get_right(), buff=0.1, color=PINK, stroke_width=6)
        ro = label("read-only", size=18, color=PINK).next_to(a2, DOWN, buff=0.12)

        de = card("Data engineering", BLUE, width=3.8, height=0.65, size=22, fill=0.3)
        de.next_to(platform, DOWN, buff=0.7)
        ai = card("AI engineering", PINK, width=3.8, height=0.65, size=22, fill=0.3)
        ai.next_to(agent, DOWN, buff=0.7)
        clean = label("clean, tested tables", size=20, color=AMBER).next_to(
            warehouse, DOWN, buff=0.3
        )

        self.play(FadeIn(platform, shift=RIGHT * 0.3), FadeIn(sources), run_time=0.8)
        self.play(GrowArrow(a1), FadeIn(warehouse), FadeIn(clean), run_time=0.9)
        self.play(FadeIn(agent, shift=LEFT * 0.3), FadeIn(user), run_time=0.8)
        self.play(GrowArrow(a2), FadeIn(ro), run_time=0.7)
        self.play(FadeIn(de, shift=UP * 0.2), FadeIn(ai, shift=UP * 0.2), run_time=0.8)
        self.wait(9.0)
        self.clear()

    # ------------------------------------------------------------ 3. the plan
    def roadmap(self):
        header = phase_header("THE PLAN", "8 phases, about 8 weeks", GREEN)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        xs = np.linspace(-6.0, 6.0, len(PHASES))
        line_done = Line([xs[0], 0.3, 0], [xs[DONE - 1], 0.3, 0], color=GREEN, stroke_width=6)
        line_next = DashedVMobject(
            Line([xs[DONE - 1], 0.3, 0], [xs[-1], 0.3, 0], color=EDGE, stroke_width=6),
            num_dashes=30,
        )
        dots = VGroup()
        names = VGroup()
        tags = VGroup()
        for i, ((num, name, color), x) in enumerate(zip(PHASES, xs, strict=True)):
            done = i < DONE
            c = Circle(radius=0.36, stroke_color=color, stroke_width=4).move_to([x, 0.3, 0])
            c.set_fill(color if done else BG, 1)
            n = label(num, size=26, weight="BOLD", color=BG if done else color).move_to(c)
            dots.add(VGroup(c, n))
            names.add(
                label(name, size=22, color=TEXT if done else MUTED).next_to(c, DOWN, buff=0.3)
            )
            tags.add(status_tag(done).scale(0.9).next_to(c, UP, buff=0.3))

        self.play(Create(line_done), Create(line_next), run_time=0.8)
        self.play(
            LaggedStart(*[FadeIn(d, scale=0.6) for d in dots], lag_ratio=0.1),
            LaggedStart(*[FadeIn(n) for n in names], lag_ratio=0.1),
            run_time=1.4,
        )
        self.play(LaggedStart(*[FadeIn(t, shift=DOWN * 0.1) for t in tags], lag_ratio=0.08))
        note = label(
            "Each phase ends with something working, pushed to GitHub.", size=24, color=MUTED
        ).to_edge(DOWN, buff=0.9)
        self.play(FadeIn(note), run_time=0.6)
        self.wait(4.5)
        self.clear()

    # ------------------------------------------------------------ 4. phases 1 to 3
    def data_platform(self):
        header = phase_header("PHASES 1 TO 3", "The data platform", BLUE)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        steps = [
            ("Ingest", "9 CSVs + FX API\n99,441 orders", BLUE, "Python"),
            ("Store", "raw tables\nin one file", AMBER, "DuckDB"),
            ("Model + test", "star schema\n84 checks pass", TEAL, "dbt"),
            ("Automate", "daily at 06:00\nwith retries", VIOLET, "Prefect + Docker"),
        ]
        cols = VGroup()
        for title, body, color, tool in steps:
            box = RoundedRectangle(
                corner_radius=0.18, width=2.8, height=3.0, stroke_color=color, stroke_width=3
            ).set_fill(color, 0.1)
            t = label(title, size=28, weight="BOLD")
            b = label(body, size=21, color=MUTED)
            tl = pill(tool, color, size=16)
            inner = VGroup(t, b, tl).arrange(DOWN, buff=0.35).move_to(box)
            cols.add(VGroup(box, inner))
        cols.arrange(RIGHT, buff=0.55).move_to(UP * 0.2)
        arrows = VGroup(
            *[
                Arrow(a.get_right(), b.get_left(), buff=0.05, color=MUTED, stroke_width=4)
                for a, b in itertools.pairwise(cols)
            ]
        )
        path = Line(cols[0].get_left() + RIGHT * 0.2, cols[-1].get_right() + LEFT * 0.2)
        path.shift(DOWN * 1.8)
        for i, col in enumerate(cols):
            anims = [FadeIn(col, shift=UP * 0.2)]
            if i:
                anims.append(GrowArrow(arrows[i - 1]))
            self.play(*anims, run_time=0.7)
        pkts, anim = flow_dots(path, TEAL, n=12, run_time=1.6, radius=0.07)
        self.add(pkts)
        self.play(anim, run_time=2.2)
        self.remove(pkts, *pkts)

        finding = VGroup(
            label("Already found:", size=24, color=MUTED),
            label("late orders average 2.27 stars, on-time orders 4.29", size=24, weight="BOLD"),
        ).arrange(RIGHT, buff=0.25)
        finding.to_edge(DOWN, buff=0.7)
        self.play(FadeIn(finding, shift=UP * 0.2), run_time=0.7)
        self.wait(10.4)
        self.clear()

    # ------------------------------------------------------------ 5. phase 4
    def agent(self):
        header = phase_header("PHASE 4", "The agent: an LLM in a loop with tools", PINK)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        brain = card("LLM\n(free: Groq,\nGemini, Ollama)", PINK, width=3.0, height=1.9, size=22)
        brain.move_to(LEFT * 3.6 + DOWN * 0.1)
        question = card("question", BLUE, width=2.0, height=0.7, size=22)
        question.next_to(brain, UP, buff=0.75)
        answer = card("answer + chart + SQL", GREEN, width=3.4, height=0.7, size=22)
        answer.next_to(brain, DOWN, buff=0.75)

        tools = VGroup(
            *[
                card(t, PINK, width=3.4, height=0.58, size=19, font=MONO, fill=0.06)
                for t in (
                    "search_schema",
                    "get_metric_definitions",
                    "find_similar_examples",
                    "run_sql",
                    "make_chart",
                    "ask_clarifying_question",
                )
            ]
        ).arrange(DOWN, buff=0.14)
        tools.move_to(RIGHT * 0.9 + DOWN * 0.1)
        tools_title = label("tools", size=22, color=MUTED).next_to(tools, UP, buff=0.2)
        call = CurvedArrow(
            brain.get_right() + UP * 0.35, tools.get_left() + UP * 0.6, angle=-0.6, color=PINK
        )
        back = CurvedArrow(
            tools.get_left() + DOWN * 0.6, brain.get_right() + DOWN * 0.35, angle=-0.6, color=MUTED
        )

        shield_box = RoundedRectangle(
            corner_radius=0.2, width=3.9, height=3.9, stroke_color=AMBER, stroke_width=3
        ).set_fill(AMBER, 0.08)
        rules = VGroup(
            label("SQL guardrails", size=24, weight="BOLD", color=AMBER),
            *[
                label(r, size=19)
                for r in (
                    "read-only connection",
                    "one SELECT, parsed",
                    "marts tables only",
                    "no file or network calls",
                    "LIMIT 200, 10 s timeout",
                    "fix a failed query 2x",
                )
            ],
        ).arrange(DOWN, buff=0.17, aligned_edge=LEFT)
        rules.move_to(shield_box)
        shield = VGroup(shield_box, rules).move_to(RIGHT * 5.0 + DOWN * 0.1)

        self.play(FadeIn(question, shift=DOWN * 0.2), run_time=0.6)
        self.play(
            FadeIn(brain),
            GrowArrow(Arrow(question.get_bottom(), brain.get_top(), buff=0.08, color=BLUE)),
            run_time=0.7,
        )
        self.play(
            FadeIn(tools_title),
            LaggedStart(*[FadeIn(t, shift=LEFT * 0.2) for t in tools], lag_ratio=0.1),
            run_time=1.2,
        )
        self.play(Create(call), run_time=0.6)
        self.play(Indicate(tools[3], color=PINK, scale_factor=1.06), run_time=0.7)
        self.play(Create(back), run_time=0.6)
        self.play(FadeIn(shield, shift=LEFT * 0.3), run_time=0.9)
        self.play(
            Indicate(VGroup(tools[3]), color=AMBER, scale_factor=1.06),
            Indicate(shield_box, color=AMBER, scale_factor=1.02),
            run_time=0.8,
        )
        self.play(
            GrowArrow(Arrow(brain.get_bottom(), answer.get_top(), buff=0.08, color=GREEN)),
            FadeIn(answer, shift=DOWN * 0.2),
            run_time=0.7,
        )
        self.wait(7.0)
        self.clear()

    # ------------------------------------------------------------ 6. phase 5
    def evaluation(self):
        header = phase_header("PHASE 5", "Evaluation: measured, not guessed", YELLOW)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        grid = VGroup(
            *[
                RoundedRectangle(
                    corner_radius=0.05, width=0.32, height=0.32, stroke_width=0
                ).set_fill(EDGE, 1)
                for _ in range(80)
            ]
        ).arrange_in_grid(rows=5, cols=16, buff=0.1)
        grid.move_to(LEFT * 2.4 + UP * 0.2)
        grid_title = label("80 test questions with checked answers", size=24, color=MUTED)
        grid_title.next_to(grid, UP, buff=0.3)

        rng = np.random.default_rng(7)
        right = rng.random(80) < 0.8

        how = VGroup(
            label("For each question:", size=22, weight="BOLD"),
            label("1. the agent writes SQL", size=21),
            label("2. run it and the correct SQL", size=21),
            label("3. same result = correct", size=21),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        how.move_to(RIGHT * 4.3 + UP * 0.2)

        self.play(FadeIn(grid_title), FadeIn(grid), run_time=0.9)
        self.play(FadeIn(how, shift=LEFT * 0.2), run_time=0.7)
        self.play(
            LaggedStart(
                *[
                    sq.animate.set_fill(GREEN if ok else RED, 1)
                    for sq, ok in zip(grid, right, strict=True)
                ],
                lag_ratio=0.03,
            ),
            run_time=2.4,
        )
        metric = card(
            "headline number: execution accuracy", YELLOW, width=6.6, height=0.75, size=24
        )
        metric.to_edge(DOWN, buff=1.0)
        ci = label("15-question check runs in CI on every push", size=21, color=MUTED)
        ci.next_to(metric, DOWN, buff=0.2)
        example = label("(colours here are an example, not results)", size=16, color=MUTED)
        example.next_to(grid, DOWN, buff=0.15)
        self.play(FadeIn(metric, shift=UP * 0.2), FadeIn(ci), FadeIn(example), run_time=0.8)
        self.wait(3.6)
        self.clear()

    # ------------------------------------------------------------ 7. phase 6
    def app(self):
        header = phase_header("PHASE 6", "The app, with memory", GREEN)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        window = RoundedRectangle(
            corner_radius=0.2, width=8.6, height=5.4, stroke_color=EDGE, stroke_width=2
        ).set_fill(PANEL, 1)
        window.move_to(LEFT * 2.0 + DOWN * 0.45)
        bar = Rectangle(width=8.6, height=0.4, stroke_width=0).set_fill(EDGE, 1)
        bar.move_to(window.get_top() + DOWN * 0.2)
        dots = VGroup(
            *[Circle(radius=0.06, stroke_width=0).set_fill(c, 1) for c in (RED, YELLOW, GREEN)]
        ).arrange(RIGHT, buff=0.1)
        dots.move_to(bar).align_to(bar, LEFT).shift(RIGHT * 0.25)
        app_name = label("Ask Khelil", size=16, color=MUTED).move_to(bar)

        q1 = card("Revenue by month in 2018?", BLUE, width=4.0, height=0.55, size=18)
        q1.align_to(window, UP).align_to(window, RIGHT).shift(DOWN * 0.65 + LEFT * 0.3)

        bars_vals = [3.1, 3.4, 3.9, 3.6, 4.2, 4.0, 4.4, 4.6]
        chart_bars = VGroup(
            *[
                Rectangle(width=0.36, height=v * 0.45, stroke_width=0).set_fill(TEAL, 1)
                for v in bars_vals
            ]
        ).arrange(RIGHT, buff=0.14, aligned_edge=DOWN)
        chart_bars.next_to(q1, DOWN, buff=0.35).align_to(window, LEFT).shift(RIGHT * 0.5)
        reply = VGroup(
            label("Revenue grew 48% from Jan to Aug.", size=17),
            label("Peak: August, R$ 1.0M", size=17, color=MUTED),
            label("▸ Show SQL", size=17, color=BLUE, font=MONO),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        reply.next_to(chart_bars, RIGHT, buff=0.35).align_to(chart_bars, UP)
        q2 = card("now split that by state", BLUE, width=3.8, height=0.55, size=18)
        q2.align_to(window, RIGHT).align_to(window, DOWN).shift(UP * 0.35 + LEFT * 0.3)

        memory = VGroup(
            label("Memory", size=26, weight="BOLD", color=GREEN),
            label("follow-ups change the", size=20),
            label("last query, not start over", size=20),
            label("good answers saved as", size=20),
            label("examples for next time", size=20),
        ).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        memory.move_to(RIGHT * 4.95 + DOWN * 0.3)
        tag = (
            pill("Streamlit", GREEN, size=16).next_to(window, UP, buff=0.15).align_to(window, RIGHT)
        )
        example = label("(mock-up, numbers are illustrative)", size=16, color=MUTED)
        example.next_to(window, DOWN, buff=0.12).align_to(window, LEFT)

        self.play(
            FadeIn(window), FadeIn(bar), FadeIn(dots), FadeIn(app_name), FadeIn(tag), run_time=0.7
        )
        self.play(FadeIn(q1, shift=LEFT * 0.3), run_time=0.6)
        self.play(
            LaggedStart(*[GrowFromEdge(b, DOWN) for b in chart_bars], lag_ratio=0.1), run_time=1.0
        )
        self.play(FadeIn(reply, shift=UP * 0.1), FadeIn(example), run_time=0.7)
        self.play(FadeIn(q2, shift=LEFT * 0.3), run_time=0.6)
        self.play(FadeIn(memory, shift=LEFT * 0.2), run_time=0.8)
        self.wait(4.6)
        self.clear()

    # ------------------------------------------------------------ 8. phase 7
    def ship(self):
        header = phase_header("PHASE 7", "Ship it, free", RED)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        items = [
            ("Live demo", "Hugging Face Spaces", RED),
            ("Tests on every push", "GitHub Actions", BLUE),
            ("Runs anywhere", "Docker compose", VIOLET),
            ("Show the results", "README, video, LinkedIn", GREEN),
        ]
        cards = VGroup()
        for title, sub, color in items:
            box = RoundedRectangle(
                corner_radius=0.18, width=3.1, height=1.9, stroke_color=color, stroke_width=3
            ).set_fill(color, 0.1)
            t = label(title, size=21, weight="BOLD")
            s = label(sub, size=16, color=MUTED)
            VGroup(t, s).arrange(DOWN, buff=0.25).move_to(box)
            cards.add(VGroup(box, t, s))
        cards.arrange(RIGHT, buff=0.3).move_to(UP * 0.5)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.3) for c in cards], lag_ratio=0.2))

        stack = [
            ("Python", BLUE),
            ("SQL", BLUE),
            ("DuckDB", AMBER),
            ("dbt", TEAL),
            ("Prefect", VIOLET),
            ("Docker", VIOLET),
            ("free LLMs", PINK),
            ("Streamlit", GREEN),
            ("GitHub Actions", RED),
        ]
        chips = VGroup(*[pill(n, c, size=17) for n, c in stack]).arrange(RIGHT, buff=0.18)
        chips.to_edge(DOWN, buff=1.4)
        cost_box = card("Total cost: $0", GREEN, width=3.6, height=0.7, size=26, fill=0.25)
        cost_box.next_to(chips, DOWN, buff=0.35)
        self.play(LaggedStart(*[FadeIn(c, scale=0.7) for c in chips], lag_ratio=0.06))
        self.play(FadeIn(cost_box, scale=0.9), run_time=0.6)
        self.wait(5.4)
        self.clear()

    # ------------------------------------------------------------ end card
    def outro(self):
        title = label("Ask Khelil", size=84, weight="BOLD")
        line = label("Data engineering + AI engineering, in one project", size=30, color=MUTED)
        repo = label("github.com/leev75/ask-khelil", size=32, font=MONO, color=BLUE)
        progress = VGroup(
            *[
                RoundedRectangle(
                    corner_radius=0.06, width=1.0, height=0.2, stroke_width=0
                ).set_fill(GREEN if i < DONE else EDGE, 1)
                for i in range(len(PHASES))
            ]
        ).arrange(RIGHT, buff=0.12)
        prog_label = label("4 of 8 phases built", size=20, color=MUTED)
        prog = VGroup(progress, prog_label).arrange(DOWN, buff=0.15)
        VGroup(title, line, repo, prog).arrange(DOWN, buff=0.45)
        self.play(FadeIn(title, shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(line), FadeIn(repo), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(p) for p in progress], lag_ratio=0.1), FadeIn(prog_label))
        self.wait(3.0)
