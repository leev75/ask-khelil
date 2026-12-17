# Ask Khelil videos

Two animated videos: a 1:44 overview of the whole project (all 8 phases), and a one-minute walkthrough of the data pipeline. Both are written in Python with [Manim](https://www.manim.community/) (free and open source). Everything on screen is drawn from code, so the videos can be re-rendered whenever a new phase lands.

| File | What it is |
| --- | --- |
| `overview.py` | The whole project: the problem, the design and all 8 phases (`ProjectOverview`) |
| `ask_khelil_overview.mp4` | Rendered overview with voiceover in my cloned voice, 1920x1080, 30 fps, about 1:44 |
| `pipeline.py` | The animation source: `PipelineVideo` (full video) and `PipelineLoop` (README banner) |
| `ask_khelil_pipeline.mp4` | Rendered video with voiceover in my cloned voice, 1920x1080, 30 fps, about 61 seconds |
| `pipeline.gif` | Seamless 4-second loop used at the top of the main README |
| `voiceover.py` | Makes the voiceover for either video: a free ready-made voice (Kokoro) or your own cloned voice (Chatterbox) |
| `voiceover.md` | The voiceover lines with timings, for captions or to record your own voice |

## What the pipeline video shows

1. **Title** (0:00): Ask Khelil, and the four stages of the project.
2. **Phase 1, ingestion** (0:06): 9 Olist CSV files and the Frankfurter BRL to USD API load into DuckDB's `raw` schema; 99,441 orders. Full refresh is idempotent; FX loads only new dates.
3. **Phase 2, dbt** (0:17): raw, staging, intermediate and marts layers, then the star schema and the 84 builds and tests passing. Then one finding: late orders average 2.27 stars against 4.29 for on-time orders.
4. **Phase 3, orchestration** (0:35): the Prefect flow (download, load CSVs, load FX, dbt build, export) inside `docker compose up`, running daily at 06:00 UTC, with a retry on the FX step.
5. **Next** (0:49): a teaser of the AI agent turning a question into SQL.
6. **End card** (0:57): repo link and stack.

## Render it yourself

Manim needs [FFmpeg](https://ffmpeg.org/) and, on Linux, the Pango headers (`sudo apt install libpango1.0-dev pkg-config`). On macOS and Windows the Manim install guide covers it. No LaTeX is needed. Run from the repo root:

```bash
# overview video
uv run --with manim manim -qh docs/animation/overview.py ProjectOverview

# pipeline video, 1080p 60 fps (about 1.5 minutes to render)
uv run --with manim manim -qh docs/animation/pipeline.py PipelineVideo

# re-encode so every player can open it (Windows players can show a green screen otherwise)
ffmpeg -i media/videos/pipeline/1080p60/PipelineVideo.mp4 -vf "fps=30,format=yuv420p" \
  -c:v libx264 -profile:v main -level 4.0 -crf 20 -color_primaries bt709 -color_trc bt709 \
  -colorspace bt709 -color_range tv -movflags +faststart -an docs/animation/ask_khelil_pipeline.mp4

# quick low-quality preview while editing
uv run --with manim manim -ql docs/animation/pipeline.py PipelineVideo

# README loop, then turn its first 4 seconds into a GIF
uv run --with manim manim -r 1200,360 --fps 20 docs/animation/pipeline.py PipelineLoop
ffmpeg -i media/videos/pipeline/360p20/PipelineLoop.mp4 \
  -vf "trim=end_frame=80,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle" \
  -loop 0 docs/animation/pipeline.gif
```

To add the voiceover, run `voiceover.py` (instructions at the top of the file), then:

```bash
ffmpeg -i docs/animation/ask_khelil_pipeline.mp4 -i voiceover.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-16:TP=-1.5" -ac 2 -c:a aac -b:a 160k -shortest -movflags +faststart with_voice.mp4
```

Manim writes its output to `media/` (ignored by git). Copy the finished files into this folder.

## Adding a phase

Each section of the video is one method on `PipelineVideo` (`ingestion`, `dbt_layers`, `orchestration`, `teaser`). When the agent ships, replace `teaser` with an `agent` method and add a new one for the evals or the app, then add it to `construct`. Colours and helpers (`card`, `cylinder`, `phase_header`, `flow_dots`) are at the top of the file.
