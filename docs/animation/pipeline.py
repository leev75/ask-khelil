"""Animated walkthrough of the Ask Khelil data pipeline, made with Manim.

Two scenes:
    PipelineVideo  the full video (about one minute, 1080p) for LinkedIn and the portfolio
    PipelineLoop   a short seamless loop for the top of the README (turned into a GIF)

See docs/animation/README.md for the render commands.
Only plain Text is used (no LaTeX), so Manim is the only thing to install.
"""

from __future__ import annotations

import itertools

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UL,
    UP,
    Arc,
    Arrow,
    Create,
    DashedVMobject,
    Dot,
    Ellipse,
    FadeIn,
    FadeOut,
    Group,
    GrowArrow,
    GrowFromEdge,
    Indicate,
    LaggedStart,
    Line,
    MoveAlongPath,
    Rectangle,
    RoundedRectangle,
    Scene,
    Text,
    Transform,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    always_redraw,
    config,
    linear,
    smooth,
)

# ---------------------------------------------------------------- look and feel

BG = "#0B1220"
PANEL = "#131C2E"
EDGE = "#2A3954"
TEXT = "#E6EDF7"
MUTED = "#8A9BB5"
BLUE = "#4C9BFF"  # sources and ingestion
AMBER = "#FFB547"  # DuckDB, warnings
TEAL = "#2DD4BF"  # dbt
GREEN = "#4ADE80"  # passing, done
VIOLET = "#A78BFA"  # orchestration
PINK = "#F472B6"  # the agent
RED = "#F87171"

FONT = "Inter"
MONO = "DejaVu Sans Mono"

config.background_color = BG


def label(text, size=24, color=TEXT, weight="NORMAL", font=FONT):
    """Text in the house style. Lines split on newlines are centred."""
    if "\n" in text:
        lines = [
            Text(t, font=font, font_size=size, color=color, weight=weight) for t in text.split("\n")
        ]
        return VGroup(*lines).arrange(DOWN, buff=size / 160)
    return Text(text, font=font, font_size=size, color=color, weight=weight)


def card(text, color, width=2.6, height=0.8, size=22, font=FONT, fill=0.14):
    box = RoundedRectangle(
        corner_radius=0.14, width=width, height=height, stroke_color=color, stroke_width=2.5
    )
    box.set_fill(color, opacity=fill)
    txt = label(text, size=size, font=font)
    if txt.width > width - 0.3:
        txt.scale_to_fit_width(width - 0.3)
    txt.move_to(box)
    return VGroup(box, txt)


def cylinder(color, width=2.6, height=2.4, ry=0.3):
    """A database drum: top ellipse, side lines and the lower curve."""

    top = Ellipse(width=width, height=2 * ry, stroke_color=color, stroke_width=3)
    top.set_fill(color, opacity=0.35).shift(UP * height / 2)
    body = Rectangle(width=width, height=height, stroke_width=0).set_fill(color, opacity=0.14)
    left = Line(top.get_left(), top.get_left() + DOWN * height, color=color, stroke_width=3)
    right = Line(top.get_right(), top.get_right() + DOWN * height, color=color, stroke_width=3)
    bottom = Arc(radius=1, start_angle=np.pi, angle=np.pi, color=color, stroke_width=3)
    bottom.stretch_to_fit_width(width).stretch_to_fit_height(ry).move_to(
        top.get_center() + DOWN * height + DOWN * ry / 2
    )
    return VGroup(body, top, left, right, bottom)


def check_mark(color=GREEN, size=0.3):
    mark = VMobject(stroke_color=color, stroke_width=6)
    mark.set_points_as_corners(
        [np.array([-0.5, 0, 0]), np.array([-0.15, -0.35, 0]), np.array([0.5, 0.4, 0])]
    )
    return mark.scale(size)


def phase_header(tag, title, color):
    pill_text = label(tag, size=20, color=BG, weight="BOLD")
    pill = RoundedRectangle(
        corner_radius=0.18, width=pill_text.width + 0.5, height=0.42, stroke_width=0
    ).set_fill(color, opacity=1)
    pill_text.move_to(pill)
    heading = label(title, size=40, weight="BOLD")
    group = VGroup(VGroup(pill, pill_text), heading).arrange(RIGHT, buff=0.35)
    return group.to_corner(UL, buff=0.55)


def flow_dots(path, color, n=6, run_time=1.6, radius=0.06):
    """Little data packets running along a path. Returns (dots, animation)."""
    dots = VGroup(*[Dot(path.get_start(), radius=radius, color=color) for _ in range(n)])
    anim = LaggedStart(
        *[MoveAlongPath(d, path, rate_func=linear, run_time=run_time) for d in dots],
        lag_ratio=0.18,
    )
    return dots, anim


# ---------------------------------------------------------------- full video


class PipelineVideo(Scene):
    def construct(self):
        self.intro()
        self.ingestion()
        self.dbt_layers()
        self.orchestration()
        self.teaser()
        self.outro()

    # ---- title
    def intro(self):
        title = label("Ask Khelil", size=96, weight="BOLD")
        subtitle = label("An AI data analyst, built on a real data pipeline", size=34, color=MUTED)
        steps = VGroup(
            label("Ingestion", size=26, color=BLUE),
            label("→", size=26, color=MUTED),
            label("dbt warehouse", size=26, color=TEAL),
            label("→", size=26, color=MUTED),
            label("Orchestration", size=26, color=VIOLET),
            label("→", size=26, color=MUTED),
            label("AI agent", size=26, color=PINK),
        ).arrange(RIGHT, buff=0.25)
        block = VGroup(title, subtitle, steps).arrange(DOWN, buff=0.45)
        self.play(FadeIn(title, shift=UP * 0.3), run_time=1.0)
        self.play(FadeIn(subtitle), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(s, shift=RIGHT * 0.2) for s in steps], lag_ratio=0.12))
        self.wait(1.4)
        self.play(FadeOut(block))

    # ---- phase 1
    def ingestion(self):
        header = phase_header("PHASE 1", "Ingestion: raw data into DuckDB", BLUE)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        names = [
            "orders",
            "order_items",
            "order_payments",
            "order_reviews",
            "customers",
            "sellers",
            "products",
            "geolocation",
            "category_translation",
        ]
        files = VGroup()
        for name in names:
            tag = label("CSV", size=13, color=BG, weight="BOLD")
            tag_box = RoundedRectangle(
                corner_radius=0.06, width=0.52, height=0.28, stroke_width=0
            ).set_fill(BLUE, 1)
            tag.move_to(tag_box)
            text = label(name, size=19, font=MONO)
            row = VGroup(VGroup(tag_box, tag), text).arrange(RIGHT, buff=0.18)
            box = RoundedRectangle(
                corner_radius=0.08, width=4.0, height=0.46, stroke_color=EDGE, stroke_width=1.5
            ).set_fill(PANEL, 1)
            row.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.14)
            files.add(VGroup(box, row))
        files.arrange(DOWN, buff=0.1).move_to(LEFT * 4.5 + DOWN * 0.45)
        files_title = label("Olist e-commerce · 9 CSV files", size=22, color=MUTED)
        files_title.next_to(files, UP, buff=0.22)

        api = card("Frankfurter API\nBRL → USD daily", BLUE, width=3.2, height=1.2, size=22)
        api.move_to(UP * 1.7 + RIGHT * 0.2)
        api_title = label("Exchange rates", size=22, color=MUTED).next_to(api, UP, buff=0.18)

        db = cylinder(AMBER, width=2.8, height=2.2).move_to(RIGHT * 4.5 + DOWN * 0.2)
        db_name = label("DuckDB", size=34, weight="BOLD").move_to(db.get_center() + DOWN * 0.05)
        db_schema = label("raw schema", size=22, color=AMBER).next_to(db_name, DOWN, buff=0.12)

        self.play(
            FadeIn(files_title),
            LaggedStart(*[FadeIn(f, shift=RIGHT * 0.3) for f in files], lag_ratio=0.07),
            run_time=1.6,
        )
        self.play(FadeIn(api_title), FadeIn(api, shift=DOWN * 0.2), run_time=0.8)
        self.play(Create(db), FadeIn(db_name), FadeIn(db_schema), run_time=1.0)

        csv_path = Line(files.get_right() + RIGHT * 0.15, db.get_left() + LEFT * 0.15 + DOWN * 0.4)
        csv_arrow = Arrow(
            csv_path.get_start(), csv_path.get_end(), buff=0, color=BLUE, stroke_width=5
        )
        fx_path = Line(api.get_right() + RIGHT * 0.1, db.get_top() + LEFT * 0.6 + UP * 0.1)
        fx_arrow = Arrow(fx_path.get_start(), fx_path.get_end(), buff=0, color=BLUE, stroke_width=5)
        self.play(GrowArrow(csv_arrow), GrowArrow(fx_arrow), run_time=0.7)

        counter = ValueTracker(0)
        count_text = always_redraw(
            lambda: label(
                f"{int(counter.get_value()):,}", size=44, weight="BOLD", color=AMBER
            ).next_to(db, DOWN, buff=0.45)
        )
        count_caption = label("orders loaded", size=22, color=MUTED)
        count_caption.add_updater(lambda m: m.next_to(count_text, DOWN, buff=0.1))
        self.add(count_text, count_caption)

        dots1, anim1 = flow_dots(csv_path, BLUE, n=10, run_time=1.3)
        dots2, anim2 = flow_dots(fx_path, BLUE, n=5, run_time=1.1)
        self.add(dots1, dots2)
        self.play(
            anim1,
            anim2,
            counter.animate(rate_func=smooth).set_value(99441),
            run_time=2.6,
        )
        self.remove(dots1, dots2)

        badge_full = card("Full refresh · idempotent", BLUE, width=3.6, height=0.55, size=19)
        badge_full.next_to(files, DOWN, buff=0.25)
        badge_fx = card("Incremental · only new dates", BLUE, width=3.6, height=0.55, size=19)
        badge_fx.next_to(api, DOWN, buff=0.3)
        self.play(FadeIn(badge_full, shift=UP * 0.2), FadeIn(badge_fx, shift=UP * 0.2))
        self.wait(2.0)
        count_caption.clear_updaters()
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)

    # ---- phase 2
    def dbt_layers(self):
        header = phase_header("PHASE 2", "dbt: clean, model and test", TEAL)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        def layer(title, models, color, more=None):
            items = [label(m, size=19, font=MONO) for m in models]
            if more:
                items.append(label(more, size=19, color=MUTED))
            body = VGroup(*items).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
            head = label(title, size=26, weight="BOLD", color=color)
            inner = VGroup(head, body).arrange(DOWN, buff=0.3)
            box = RoundedRectangle(
                corner_radius=0.16, width=3.3, height=4.3, stroke_color=color, stroke_width=2.5
            ).set_fill(color, opacity=0.08)
            inner.move_to(box).align_to(box, UP).shift(DOWN * 0.3)
            return VGroup(box, inner)

        raw = cylinder(AMBER, width=1.6, height=1.5, ry=0.22)
        raw_label = label("raw", size=24, weight="BOLD").move_to(raw.get_center() + DOWN * 0.3)
        raw_group = VGroup(raw, raw_label)
        staging = layer(
            "staging",
            ["stg_orders", "stg_order_items", "stg_customers", "stg_products", "stg_fx_rates"],
            TEAL,
            "+ 4 more",
        )
        intermediate = layer(
            "intermediate",
            [
                "int_order_revenue",
                "int_order_delivery",
                "int_order_reviews",
                "int_customer_orders",
                "int_fx_daily",
            ],
            TEAL,
        )
        marts = layer(
            "marts",
            [
                "fct_orders",
                "fct_order_items",
                "dim_customers",
                "dim_sellers",
                "dim_products",
                "dim_date",
            ],
            GREEN,
        )
        row = VGroup(raw_group, staging, intermediate, marts).arrange(RIGHT, buff=0.55)
        row.move_to(DOWN * 0.55)
        captions = VGroup(
            label("cleaned & typed", size=18, color=MUTED).next_to(staging, DOWN, buff=0.15),
            label("business rules", size=18, color=MUTED).next_to(intermediate, DOWN, buff=0.15),
            label("star schema", size=18, color=MUTED).next_to(marts, DOWN, buff=0.15),
        )

        self.play(FadeIn(raw_group), run_time=0.6)
        parts = [raw_group, staging, intermediate, marts]
        for i, (left, right) in enumerate(itertools.pairwise(parts)):
            arrow = Arrow(left.get_right(), right.get_left(), buff=0.1, color=TEAL, stroke_width=5)
            dots, anim = flow_dots(
                Line(left.get_right(), right.get_left()), TEAL, n=4, run_time=0.7
            )
            self.add(dots)
            self.play(
                GrowArrow(arrow),
                anim,
                GrowFromEdge(right, LEFT),
                FadeIn(captions[i]),
                run_time=1.1,
            )
            self.remove(dots)
        self.wait(1.2)

        # Zoom into the marts: the star schema the agent will query.
        others = [m for m in self.mobjects if m is not header]
        star_title = label("The star schema the agent will query", size=26, color=MUTED)
        star_title.next_to(header, DOWN, buff=0.35).align_to(header, LEFT)

        fo = card("fct_orders", GREEN, width=2.6, height=0.8, size=22, font=MONO, fill=0.25)
        foi = card("fct_order_items", GREEN, width=3.0, height=0.8, size=22, font=MONO, fill=0.25)
        fo.move_to(LEFT * 1.75 + DOWN * 0.5)
        foi.move_to(RIGHT * 1.75 + DOWN * 0.5)
        dc = card("dim_customers", TEAL, width=2.8, size=20, font=MONO).move_to(LEFT * 5 + UP * 1.0)
        dd = card("dim_date", TEAL, width=2.8, size=20, font=MONO).move_to(LEFT * 5 + DOWN * 2.0)
        ds = card("dim_sellers", TEAL, width=2.8, size=20, font=MONO).move_to(RIGHT * 5 + UP * 1.0)
        dp = card("dim_products", TEAL, width=2.8, size=20, font=MONO).move_to(
            RIGHT * 5 + DOWN * 2.0
        )
        links = VGroup(
            Line(fo.get_right(), foi.get_left(), color=EDGE, stroke_width=3),
            Line(fo.get_left(), dc.get_right(), color=EDGE, stroke_width=3),
            Line(fo.get_left(), dd.get_right(), color=EDGE, stroke_width=3),
            Line(foi.get_right(), ds.get_left(), color=EDGE, stroke_width=3),
            Line(foi.get_right(), dp.get_left(), color=EDGE, stroke_width=3),
        )

        self.play(FadeOut(Group(*others)), run_time=0.6)
        self.play(FadeIn(star_title), FadeIn(fo, scale=0.8), FadeIn(foi, scale=0.8), run_time=0.8)
        self.play(
            LaggedStart(*[Create(line) for line in links], lag_ratio=0.12),
            LaggedStart(*[FadeIn(d, scale=0.8) for d in (dc, dd, ds, dp)], lag_ratio=0.12),
            run_time=1.4,
        )

        tests_box = RoundedRectangle(
            corner_radius=0.2, width=7.6, height=0.8, stroke_color=GREEN, stroke_width=2.5
        ).set_fill(GREEN, opacity=0.15)
        mark = check_mark(GREEN, 0.45)
        tests_text = label("84 dbt builds and tests passing", size=26, weight="BOLD")
        tests_row = VGroup(mark, tests_text).arrange(RIGHT, buff=0.3).move_to(tests_box)
        tests = VGroup(tests_box, tests_row).move_to(DOWN * 3.15)
        self.play(FadeIn(tests_box), Create(mark), Write(tests_text), run_time=1.2)
        self.wait(1.4)

        # One finding straight from the marts.
        self.play(FadeOut(VGroup(fo, foi, dc, dd, ds, dp, links, tests, star_title)), run_time=0.6)
        finding = label("What the data already says", size=26, color=MUTED)
        finding.next_to(header, DOWN, buff=0.35).align_to(header, LEFT)
        question = label("Average review score by delivery", size=34, weight="BOLD")
        question.move_to(UP * 1.2)

        unit = 1.6  # width of one star on the bar
        bars = VGroup()
        for name, value, color in (("On time", 4.29, GREEN), ("Late", 2.27, RED)):
            name_text = label(name, size=26, color=TEXT)
            track = RoundedRectangle(
                corner_radius=0.12, width=5 * unit, height=0.6, stroke_width=0
            ).set_fill(PANEL, 1)
            bar = RoundedRectangle(
                corner_radius=0.12, width=value * unit, height=0.6, stroke_width=0
            ).set_fill(color, 1)
            bar.align_to(track, LEFT)
            value_text = label(f"{value:.2f} / 5", size=26, weight="BOLD", color=color)
            value_text.next_to(track, RIGHT, buff=0.3)
            name_text.next_to(track, LEFT, buff=0.35)
            bars.add(VGroup(name_text, track, bar, value_text))
        bars.arrange(DOWN, buff=0.45, aligned_edge=RIGHT).move_to(DOWN * 0.6)
        for group in bars:
            group[0].next_to(group[1], LEFT, buff=0.35)

        self.play(FadeIn(finding), FadeIn(question, shift=UP * 0.2), run_time=0.8)
        for group in bars:
            self.play(
                FadeIn(group[0]),
                FadeIn(group[1]),
                GrowFromEdge(group[2], LEFT),
                FadeIn(group[3]),
                run_time=0.9,
            )
        takeaway = label("Late deliveries cut ratings almost in half.", size=26, color=MUTED)
        takeaway.next_to(bars, DOWN, buff=0.6)
        self.play(FadeIn(takeaway, shift=UP * 0.2), run_time=0.7)
        self.wait(2.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)

    # ---- phase 3
    def orchestration(self):
        header = phase_header("PHASE 3", "Orchestration: Prefect + Docker", VIOLET)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        steps = [
            "Download\ndata",
            "Load\n9 CSVs",
            "Load\nFX rates",
            "dbt build\n+ tests",
            "Export\ndemo DB",
        ]
        boxes = VGroup(*[card(s, EDGE, width=2.0, height=1.25, size=21, fill=0.0) for s in steps])
        boxes.arrange(RIGHT, buff=0.55).move_to(DOWN * 0.2)
        arrows = VGroup(
            *[
                Arrow(a.get_right(), b.get_left(), buff=0.08, color=MUTED, stroke_width=4)
                for a, b in itertools.pairwise(boxes)
            ]
        )

        container = RoundedRectangle(
            corner_radius=0.3,
            width=boxes.width + 1.0,
            height=boxes.height + 2.2,
            stroke_color=BLUE,
            stroke_width=2.5,
        ).move_to(boxes.get_center() + DOWN * 0.15)
        container_dashed = DashedVMobject(container, num_dashes=70)
        docker_label = label("docker compose up", size=22, font=MONO, color=BLUE)
        docker_label.next_to(container, UP, buff=0.15).align_to(container, LEFT).shift(RIGHT * 0.2)
        flow_label = label("Prefect flow · daily_pipeline", size=22, color=VIOLET)
        flow_label.next_to(boxes, UP, buff=0.4)

        schedule = card("Every day · 06:00 UTC", VIOLET, width=3.4, height=0.6, size=20)
        schedule.next_to(container, UP, buff=0.15).align_to(container, RIGHT)

        self.play(Create(container_dashed), FadeIn(docker_label), run_time=1.0)
        self.play(
            FadeIn(flow_label),
            LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in boxes], lag_ratio=0.1),
            LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.1),
            run_time=1.4,
        )
        self.play(FadeIn(schedule, shift=DOWN * 0.2), run_time=0.6)

        def done_state(box):
            target = box.copy()
            target[0].set_stroke(GREEN).set_fill(GREEN, opacity=0.2)
            return target

        status = VGroup()
        for i, box in enumerate(boxes):
            if i > 0:
                self.play(arrows[i - 1].animate.set_color(GREEN), run_time=0.25)
            running = box.copy()
            running[0].set_stroke(VIOLET).set_fill(VIOLET, opacity=0.2)
            self.play(Transform(box, running), run_time=0.3)
            if i == 2:
                # The FX API is flaky sometimes: Prefect retries it.
                retry = box.copy()
                retry[0].set_stroke(AMBER).set_fill(AMBER, opacity=0.2)
                retry_tag = label("retry 1/3", size=18, color=AMBER).next_to(box, DOWN, buff=0.2)
                self.play(Transform(box, retry), FadeIn(retry_tag), run_time=0.4)
                self.play(Indicate(box, color=AMBER, scale_factor=1.05), run_time=0.6)
                self.play(FadeOut(retry_tag), run_time=0.2)
            mark = check_mark(GREEN, 0.3).next_to(box, DOWN, buff=0.22)
            self.play(Transform(box, done_state(box)), Create(mark), run_time=0.4)
            status.add(mark)

        footer = (
            VGroup(
                card("Retries on flaky steps", VIOLET, width=3.4, height=0.55, size=18),
                card(
                    "Run history + logs in the dashboard", VIOLET, width=4.6, height=0.55, size=18
                ),
                card("One command to run it all", BLUE, width=3.6, height=0.55, size=18),
            )
            .arrange(RIGHT, buff=0.3)
            .to_edge(DOWN, buff=0.45)
        )
        self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.2) for f in footer], lag_ratio=0.2))

        # A tiny run history: one green square per day.
        history = VGroup(
            *[
                RoundedRectangle(
                    corner_radius=0.04, width=0.22, height=0.22, stroke_width=0
                ).set_fill(GREEN, 0.9)
                for _ in range(14)
            ]
        ).arrange(RIGHT, buff=0.08)
        history_label = label("daily runs", size=16, color=MUTED)
        history_group = VGroup(history_label, history).arrange(RIGHT, buff=0.2)
        history_group.next_to(container, DOWN, buff=0.12).align_to(container, RIGHT).shift(
            LEFT * 0.2
        )
        history_group.shift(UP * 0.62)
        self.play(
            FadeIn(history_label),
            LaggedStart(*[FadeIn(sq, scale=0.5) for sq in history], lag_ratio=0.08),
            run_time=1.2,
        )
        self.wait(1.8)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)

    # ---- what comes next
    def teaser(self):
        header = phase_header("NEXT", "The AI agent", PINK)
        self.play(FadeIn(header, shift=DOWN * 0.2), run_time=0.7)

        question = card(
            "Which states have the most\nlate deliveries?",
            PINK,
            width=5.0,
            height=1.4,
            size=26,
        ).move_to(LEFT * 4.0 + UP * 1.4)
        you = label("You ask", size=20, color=MUTED).next_to(question, UP, buff=0.15)
        you.align_to(question, LEFT)

        sql_lines = [
            "SELECT c.state, COUNT(*) AS late_orders",
            "FROM marts.fct_orders o",
            "JOIN marts.dim_customers c USING (customer_key)",
            "WHERE o.is_late",
            "GROUP BY 1 ORDER BY 2 DESC",
            "LIMIT 5;",
        ]
        sql = VGroup(*[label(s, size=19, font=MONO, color=TEXT) for s in sql_lines])
        sql.arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        sql_box = RoundedRectangle(
            corner_radius=0.16,
            width=sql.width + 0.6,
            height=sql.height + 0.5,
            stroke_color=EDGE,
            stroke_width=2,
        ).set_fill(PANEL, 1)
        sql.move_to(sql_box)
        sql_group = VGroup(sql_box, sql).move_to(RIGHT * 2.9 + DOWN * 0.8)
        agent = label("The agent writes the SQL, runs it, and explains", size=20, color=MUTED)
        agent.next_to(sql_group, UP, buff=0.15).align_to(sql_group, LEFT)

        arrow = Arrow(
            question.get_bottom() + DOWN * 0.05,
            sql_group.get_left() + LEFT * 0.1,
            buff=0.1,
            color=PINK,
            stroke_width=5,
            path_arc=0.8,
        )

        self.play(FadeIn(you), FadeIn(question, shift=RIGHT * 0.3), run_time=0.8)
        self.play(Create(arrow), FadeIn(agent), FadeIn(sql_box), run_time=0.8)
        self.play(
            LaggedStart(*[FadeIn(line, shift=RIGHT * 0.15) for line in sql], lag_ratio=0.25),
            run_time=2.0,
        )
        soon = card(
            "Coming next: agent, evals and a chat app", PINK, width=6.4, height=0.65, size=22
        )
        soon.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(soon, shift=UP * 0.2), run_time=0.6)
        self.wait(2.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)

    # ---- end card
    def outro(self):
        title = label("Ask Khelil", size=80, weight="BOLD")
        repo = label("github.com/leev75/ask-khelil", size=32, font=MONO, color=BLUE)
        stack = label("Python · DuckDB · dbt · Prefect · Docker · free LLMs", size=26, color=MUTED)
        VGroup(title, repo, stack).arrange(DOWN, buff=0.4)
        self.play(FadeIn(title, shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(repo), FadeIn(stack), run_time=0.8)
        self.wait(2.5)


# ---------------------------------------------------------------- README loop


class PipelineLoop(Scene):
    """A seamless loop: data packets travel through the pipeline forever.

    Render it wide and short, for example 1200x360 pixels (see README.md).
    The last frame matches the first one, so the GIF loops without a jump.
    """

    CYCLE = 4.0  # seconds for one packet to cross the whole pipeline

    def construct(self):
        width = config.frame_width
        nodes_spec = [
            ("Sources", "9 CSVs + FX API", BLUE),
            ("DuckDB", "raw layer", AMBER),
            ("dbt", "84 builds + tests", TEAL),
            ("Marts", "star schema", GREEN),
            ("AI agent", "coming next", PINK),
        ]
        node_w = width / 7.2
        texts = [
            VGroup(label(title, size=40, weight="BOLD"), label(sub, size=24, color=color)).arrange(
                DOWN, buff=0.2
            )
            for title, sub, color in nodes_spec
        ]
        # One scale for every node so all titles end up the same size.
        widest = max(t.width for t in texts)
        if widest > node_w - 0.4:
            for t in texts:
                t.scale((node_w - 0.4) / widest)
        nodes = VGroup()
        for (_, _, color), txt in zip(nodes_spec, texts):
            box = RoundedRectangle(
                corner_radius=0.2, width=node_w, height=2.0, stroke_color=color, stroke_width=4
            ).set_fill(color, opacity=0.14)
            txt.move_to(box)
            nodes.add(VGroup(box, txt))
        nodes.arrange(RIGHT, buff=(width - 5 * node_w) / 6.0).move_to(UP * 0.2)
        # Make the last node look "coming soon": dashed outline.
        last_box = nodes[-1][0]
        dashed = DashedVMobject(last_box.copy(), num_dashes=40)
        nodes[-1][0].set_stroke(opacity=0)
        self.add(dashed)

        links = VGroup(
            *[
                Line(a.get_right(), b.get_left(), color=EDGE, stroke_width=5)
                for a, b in itertools.pairwise(nodes)
            ]
        )
        caption = label(
            "Ask Khelil · an AI data analyst on a tested data pipeline", size=30, color=MUTED
        ).next_to(nodes, DOWN, buff=0.45)
        self.add(links, nodes, caption)

        # One straight path through all node centres; packets only show on the links.
        start = nodes[0].get_center()
        end = nodes[-1].get_center()
        t = ValueTracker(0)
        per_node = 5  # packets per link
        n = per_node * (len(nodes) - 1)
        colors = [c for _, _, c in nodes_spec]

        def packet(k):
            def build():
                u = (t.get_value() + k / n) % 1.0
                pos = start + (end - start) * u
                dot = Dot(pos, radius=0.1)
                # Visible only between boxes.
                visible = any(
                    link.get_left()[0] + 0.05 < pos[0] < link.get_right()[0] - 0.05
                    for link in links
                )
                seg = min(int(u * (len(nodes) - 1)), len(nodes) - 2)
                dot.set_color(colors[seg])
                dot.set_opacity(1 if visible else 0)
                return dot

            return always_redraw(build)

        packets = VGroup(*[packet(k) for k in range(n)])
        self.add(packets)
        # Two full cycles; the value goes 0 -> 2, and (2 + k/n) % 1 == (0 + k/n) % 1.
        self.play(t.animate.set_value(2), run_time=2 * self.CYCLE, rate_func=linear)
