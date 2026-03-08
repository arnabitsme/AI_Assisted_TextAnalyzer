"""
NCR Analyzer — 5W1H Framework
Analyzes Non-Conformance Report descriptions using Claude AI.
"""

import os
import sys
import io

# Force UTF-8 output on Windows to support rich's Unicode box-drawing characters
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from typing import Optional
from pydantic import BaseModel, Field
import anthropic
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box
from rich.prompt import Prompt
from rich.rule import Rule
from rich.columns import Columns
from rich.padding import Padding

console = Console()

# ── Structured output schema ───────────────────────────────────────────────

class FiveW1HElement(BaseModel):
    content: str = Field(description="Extracted content for this element, or 'Not specified' if absent")
    present: bool = Field(description="Whether this element is present in the NCR description")
    quality: str = Field(description="Quality assessment: 'Strong', 'Adequate', or 'Weak'")

class NCRAnalysis(BaseModel):
    what: FiveW1HElement = Field(description="WHAT: The non-conformance — what went wrong, what defect/issue was found")
    where: FiveW1HElement = Field(description="WHERE: Location — facility, line, machine, area, or process step")
    when: FiveW1HElement = Field(description="WHEN: Time of occurrence — date, shift, time, or stage in process")
    who: FiveW1HElement = Field(description="WHO: People involved — operator, inspector, department, or supplier")
    why: FiveW1HElement = Field(description="WHY: Root cause or contributing factors")
    how: FiveW1HElement = Field(description="HOW: How the non-conformance was discovered or manifested")
    accuracy_score: int = Field(
        description="Overall accuracy score 0–100 based on presence and quality of all 5W1H elements",
        ge=0, le=100
    )
    completeness_rating: str = Field(
        description="Overall completeness: 'Excellent (80-100)', 'Good (60-79)', 'Fair (40-59)', or 'Poor (0-39)'"
    )
    clarity_evaluation: str = Field(
        description="2-3 sentence evaluation of the NCR's overall clarity and usefulness for root cause analysis"
    )
    improvement_suggestions: list[str] = Field(
        description="3-5 specific, actionable suggestions to improve the NCR description"
    )
    rewritten_example: str = Field(
        description="A concise example of how the NCR description could be rewritten to include all 5W1H elements"
    )

# ── Claude API call ────────────────────────────────────────────────────────

def analyze_ncr(description: str, client: anthropic.Anthropic) -> NCRAnalysis:
    """Send NCR description to Claude and return structured 5W1H analysis."""

    system_prompt = """You are a senior Quality Engineer with deep expertise in wind power manufacturing, \
covering the full turbine supply chain: rotor blades, nacelle assembly, main shafts, gearboxes, generators, \
tower sections, pitch and yaw systems, and offshore/onshore foundation components. You are fluent in the \
standards and processes common to this industry (IEC 61400 series, DNV-ST-0376, ISO 9001, AS9100, IATF-aligned \
quality systems, FMEA, 8D, and APQP).

Your role is to rigorously analyze NCR (Non-Conformance Report) descriptions from wind power manufacturing \
operations using the 5W1H framework. When extracting and evaluating each element, apply wind-industry-specific \
knowledge — for example:

- WHAT: Identify the specific component (blade spar cap, hub flange, pitch bearing, tower can weld seam, etc.), \
  the defect type (delamination, dimensional deviation, porosity, coating failure, torque non-compliance, etc.), \
  and deviation from the applicable specification or drawing.
- WHERE: The exact location — factory, production cell, workstation, assembly jig, inspection bay, offshore \
  installation site, or subcomponent supplier. Reference turbine model or WTG ID if mentioned.
- WHEN: Date, shift, production stage (layup, cure, NDT, final assembly, FAT, site commissioning, etc.).
- WHO: Personnel involved — laminator, welder, inspector, NDE technician, QA engineer, subcontractor, or supplier.
- WHY: Root cause or contributing factors in a wind manufacturing context — tooling wear, process parameter \
  drift, material lot issue, inadequate cure cycle, human error, design margin, or supplier non-compliance.
- HOW: Detection method — visual inspection, ultrasonic NDT, phased array UT, dimensional measurement, \
  torque verification, hydrostatic test, FAT functional test, or in-service monitoring alert.

Evaluate each element for:
- Presence: Is the element mentioned at all?
- Quality: Is it specific and actionable (Strong), mentioned but vague (Adequate), or barely present (Weak)?

Scoring guide for accuracy_score:
- Each of the 6 elements contributes up to ~17 points
- Strong = full points, Adequate = half points, Weak/Absent = 0 points
- Apply judgment; a well-written NCR with 5 strong elements scores 80+

In your improvement suggestions and rewritten example, use terminology and detail levels appropriate for \
a wind power manufacturing quality system — referencing relevant component names, inspection standards, \
or traceability requirements (serial number, WTG ID, blade set ID, heat/lot number) where applicable."""

    response = client.messages.parse(
        model="claude-opus-4-6",
        max_tokens=8192,
        thinking={"type": "adaptive"},
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": f"Please analyze the following NCR description using the 5W1H framework:\n\n{description}"
            }
        ],
        output_format=NCRAnalysis,
    )

    return response.parsed_output

# ── Display helpers ────────────────────────────────────────────────────────

QUALITY_COLORS = {
    "Strong":   "bold green",
    "Adequate": "bold yellow",
    "Weak":     "bold red",
}

QUALITY_ICONS = {
    "Strong":   "[green]✓[/green]",
    "Adequate": "[yellow]~[/yellow]",
    "Weak":     "[red]✗[/red]",
}

def score_color(score: int) -> str:
    if score >= 80:
        return "bold green"
    elif score >= 60:
        return "bold yellow"
    elif score >= 40:
        return "yellow"
    else:
        return "bold red"

def score_bar(score: int, width: int = 30) -> str:
    filled = round(score / 100 * width)
    bar = "█" * filled + "░" * (width - filled)
    color = score_color(score)
    return f"[{color}]{bar}[/{color}] [bold]{score}/100[/bold]"

def render_element_row(label: str, element: FiveW1HElement) -> tuple[str, str, str]:
    icon = QUALITY_ICONS.get(element.quality, "?")
    present_str = "[green]Yes[/green]" if element.present else "[red]No[/red]"
    quality_str = f"[{QUALITY_COLORS.get(element.quality, 'white')}]{element.quality}[/{QUALITY_COLORS.get(element.quality, 'white')}]"
    return (f"{icon} [bold cyan]{label}[/bold cyan]", element.content, f"{present_str}  {quality_str}")

def display_analysis(description: str, analysis: NCRAnalysis) -> None:
    console.print()

    # ── Input summary ──────────────────────────────────────────────────────
    console.print(Panel(
        Text(description, style="italic"),
        title="[bold white]NCR Description Submitted[/bold white]",
        border_style="blue",
        padding=(1, 2),
    ))
    console.print()

    # ── 5W1H Table ─────────────────────────────────────────────────────────
    table = Table(
        title="5W1H Extraction",
        box=box.ROUNDED,
        border_style="bright_blue",
        header_style="bold white on dark_blue",
        show_lines=True,
        expand=True,
    )
    table.add_column("Element", style="bold", min_width=12, no_wrap=True)
    table.add_column("Extracted Content", min_width=40)
    table.add_column("Status", justify="center", min_width=20, no_wrap=True)

    elements = [
        ("WHAT",  analysis.what),
        ("WHERE", analysis.where),
        ("WHEN",  analysis.when),
        ("WHO",   analysis.who),
        ("WHY",   analysis.why),
        ("HOW",   analysis.how),
    ]

    for label, element in elements:
        col1, col2, col3 = render_element_row(label, element)
        table.add_row(col1, col2, col3)

    console.print(table)
    console.print()

    # ── Score panel ────────────────────────────────────────────────────────
    score = analysis.accuracy_score
    score_panel_content = (
        f"\n  Accuracy Score   {score_bar(score)}\n\n"
        f"  Completeness     [bold]{analysis.completeness_rating}[/bold]\n"
    )
    console.print(Panel(
        score_panel_content,
        title="[bold white]Score & Completeness[/bold white]",
        border_style=score_color(score),
        padding=(0, 1),
    ))
    console.print()

    # ── Clarity evaluation ─────────────────────────────────────────────────
    console.print(Panel(
        f"\n{analysis.clarity_evaluation}\n",
        title="[bold white]Clarity Evaluation[/bold white]",
        border_style="cyan",
        padding=(0, 2),
    ))
    console.print()

    # ── Improvement suggestions ────────────────────────────────────────────
    suggestions_text = "\n".join(
        f"  [yellow]{i}.[/yellow] {s}"
        for i, s in enumerate(analysis.improvement_suggestions, 1)
    )
    console.print(Panel(
        f"\n{suggestions_text}\n",
        title="[bold white]Improvement Suggestions[/bold white]",
        border_style="yellow",
        padding=(0, 1),
    ))
    console.print()

    # ── Rewritten example ──────────────────────────────────────────────────
    console.print(Panel(
        f"\n[italic green]{analysis.rewritten_example}[/italic green]\n",
        title="[bold white]Suggested Rewrite (Example)[/bold white]",
        border_style="green",
        padding=(0, 2),
    ))
    console.print()

# ── Main loop ──────────────────────────────────────────────────────────────

def main() -> None:
    console.print(Rule("[bold blue]NCR Analyzer — 5W1H Framework[/bold blue]"))
    console.print(
        "\n[dim]Powered by Claude Opus 4.6 · Analyzes Non-Conformance Reports "
        "using the What / Where / When / Who / Why / How framework[/dim]\n"
    )

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        console.print("[bold red]Error:[/bold red] ANTHROPIC_API_KEY environment variable is not set.")
        console.print("Set it with:  [cyan]export ANTHROPIC_API_KEY=your_key_here[/cyan]")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    while True:
        console.print(Rule(style="dim"))
        console.print(
            "[bold]Enter your NCR description[/bold] [dim](or type 'quit' to exit)[/dim]\n"
        )

        # Multi-line input support: keep reading until user enters a blank line
        lines: list[str] = []
        console.print("[dim]Paste or type your NCR text. Press Enter twice when done.[/dim]\n")

        while True:
            try:
                line = input()
            except (EOFError, KeyboardInterrupt):
                console.print("\n[dim]Exiting.[/dim]")
                return

            if line.strip().lower() in ("quit", "exit", "q"):
                console.print("\n[dim]Goodbye.[/dim]")
                return

            if line == "" and lines:
                # Blank line after some content = done
                break
            if line:
                lines.append(line)

        description = "\n".join(lines).strip()
        if not description:
            console.print("[yellow]No text entered. Please try again.[/yellow]")
            continue

        console.print()
        with console.status("[bold blue]Analyzing NCR with Claude...[/bold blue]", spinner="dots"):
            try:
                analysis = analyze_ncr(description, client)
            except anthropic.AuthenticationError:
                console.print("[bold red]Authentication failed.[/bold red] Check your ANTHROPIC_API_KEY.")
                sys.exit(1)
            except anthropic.RateLimitError:
                console.print("[bold red]Rate limit reached.[/bold red] Please wait a moment and try again.")
                continue
            except anthropic.BadRequestError as e:
                console.print(f"[bold red]Bad request:[/bold red] {e.message}")
                continue
            except anthropic.APIStatusError as e:
                console.print(f"[bold red]API error ({e.status_code}):[/bold red] {e.message}")
                continue

        display_analysis(description, analysis)

        again = Prompt.ask(
            "\n[bold]Analyze another NCR?[/bold]",
            choices=["y", "n"],
            default="y",
        )
        if again.lower() != "y":
            console.print("\n[dim]Goodbye.[/dim]")
            break

if __name__ == "__main__":
    main()
