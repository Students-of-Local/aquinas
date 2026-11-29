# Aquinas design tokens

Aquinas pages, slides, study guides, and printable sheets look like a well-kept university press notebook: cream paper, dark ink, one rust accent. Calm, exact, and readable in both screen and grayscale print.

## Palette

| Token | Light | Dark | Role |
| --- | --- | --- | --- |
| `--paper` | `#f7f3e9` | `#0f1e24` | Page background |
| `--paper-raised` | `#fffcf5` | `#15282f` | Cards and slide stage |
| `--paper-sunken` | `#efe8d8` | `#0b171c` | Wells, table headers, inline code |
| `--ink` | `#16313b` | `#ece6d8` | Primary text |
| `--muted` | `#4c6269` | `#a3b3b2` | Secondary text (WCAG AA on paper and cards) |
| `--rule` | `#e3dccb` | `#23383f` | Hairlines |
| `--rule-strong` | `#c9c1ad` | `#34505a` | Card and table borders |
| `--accent` | `#a54320` | `#e8835a` | Rust: primary buttons, item numbers, recall markers |
| `--teal` | `#165d78` | `#7cc0d6` | Focus rings, hinted states |
| `--code-bg` | `#16313b` | `#0a1519` | Code blocks |

Use one accent per view. Rust marks what matters; never use color as the only signal. Every text pair above meets WCAG AA (at least 4.5:1).

## Type

| Role | Web (Google Fonts) | Fallback stack |
| --- | --- | --- |
| Display and headings | **Newsreader** 400 to 600, optical size 6 to 72 | `Newsreader, Georgia, 'Times New Roman', 'DejaVu Serif', serif` |
| Interface and body | **Inter** 400 to 700 | `Inter, 'IBM Plex Sans', 'Helvetica Neue', Arial, 'DejaVu Sans', sans-serif` |
| Code and formulas | **JetBrains Mono** 400 to 500 | `'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace` |

- Headlines use Newsreader at weight 500 with slightly tight tracking (-0.01 to -0.025em).
- Small labels use uppercase Inter 700 with wide tracking (0.12 to 0.16em).
- SVG text stays real `<text>` so it fits with DejaVu Serif/Sans fallbacks.
- No gradients, grain, noise, glassmorphism, auto-play, or looping animations.

## Voice

Direct, warm, adult. Plain American English, short sentences, concrete verbs, exact numbers, and no em or en dashes. Cite sources and state limits plainly.
