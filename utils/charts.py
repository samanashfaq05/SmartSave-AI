"""Professional Plotly chart builders for SmartSave AI — fintech palette"""
import plotly.graph_objects as go

# ── Design tokens ─────────────────────────────────────────────────────────────
BG          = "rgba(0,0,0,0)"
SURFACE     = "#1E293B"
BORDER      = "#334155"
TEXT_PRI    = "#F8FAFC"
TEXT_MUT    = "#64748B"
FONT_FAMILY = "Inter, -apple-system, BlinkMacSystemFont, sans-serif"

PALETTE = [
    "#2563EB", "#10B981", "#F59E0B", "#EF4444",
    "#8B5CF6", "#06B6D4", "#F97316", "#EC4899",
]

AXIS_CFG = dict(
    gridcolor="rgba(51,65,85,0.6)",
    linecolor=BORDER,
    tickfont=dict(color=TEXT_MUT, size=11, family=FONT_FAMILY),
    zeroline=False,
)

LAYOUT_BASE = dict(
    paper_bgcolor=BG,
    plot_bgcolor=BG,
    font=dict(color=TEXT_PRI, family=FONT_FAMILY, size=12),
    margin=dict(t=12, b=12, l=12, r=12),
)


def pie_chart(expenses: dict) -> go.Figure:
    labels = list(expenses.keys())
    values = list(expenses.values())

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.58,
        marker=dict(
            colors=PALETTE,
            line=dict(color=SURFACE, width=2),
        ),
        textfont=dict(size=12, color=TEXT_PRI, family=FONT_FAMILY),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "PKR %{value:,.0f}<br>"
            "%{percent}<extra></extra>"
        ),
        textposition="inside",
    ))

    fig.update_layout(
        **LAYOUT_BASE,
        showlegend=True,
        legend=dict(
            orientation="v",
            font=dict(color=TEXT_MUT, size=11, family=FONT_FAMILY),
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    return fig


def bar_chart(expenses: dict, income: float) -> go.Figure:
    categories = list(expenses.keys())
    amounts    = list(expenses.values())
    colors     = [PALETTE[i % len(PALETTE)] for i in range(len(categories))]

    fig = go.Figure(go.Bar(
        x=categories,
        y=amounts,
        marker=dict(
            color=colors,
            line=dict(color=SURFACE, width=1),
            opacity=0.9,
        ),
        text=[f"PKR {v:,.0f}" for v in amounts],
        textposition="outside",
        textfont=dict(color=TEXT_MUT, size=11, family=FONT_FAMILY),
        hovertemplate="<b>%{x}</b><br>PKR %{y:,.0f}<extra></extra>",
    ))

    fig.update_layout(
        **LAYOUT_BASE,
        showlegend=False,
        xaxis=dict(**AXIS_CFG, showgrid=False),
        yaxis=dict(**AXIS_CFG, showgrid=True),
        bargap=0.35,
    )
    return fig


def gauge_chart(score: int, color: str) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain=dict(x=[0, 1], y=[0, 1]),
        number=dict(
            font=dict(size=44, color=TEXT_PRI, family=FONT_FAMILY),
            suffix="",
        ),
        gauge=dict(
            axis=dict(
                range=[0, 100],
                tickwidth=1,
                tickcolor=TEXT_MUT,
                tickfont=dict(color=TEXT_MUT, size=10, family=FONT_FAMILY),
                nticks=6,
            ),
            bar=dict(color=color, thickness=0.22),
            bgcolor="rgba(51,65,85,0.3)",
            borderwidth=0,
            steps=[
                dict(range=[0,  40], color="rgba(239,68,68,0.08)"),
                dict(range=[40, 60], color="rgba(245,158,11,0.08)"),
                dict(range=[60, 80], color="rgba(37,99,235,0.08)"),
                dict(range=[80,100], color="rgba(16,185,129,0.08)"),
            ],
            threshold=dict(
                line=dict(color=color, width=2),
                thickness=0.7,
                value=score,
            ),
        ),
    ))
    fig.update_layout(
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        font=dict(color=TEXT_PRI, family=FONT_FAMILY, size=12),
        height=210,
        margin=dict(t=16, b=16, l=28, r=28),
    )
    return fig


def savings_waterfall(income: float, expenses: dict, improved_saving: float) -> go.Figure:
    total_expense   = sum(expenses.values())
    current_saving  = income - total_expense
    extra_from_cut  = improved_saving - current_saving

    fig = go.Figure(go.Waterfall(
        orientation="v",
        measure=["absolute", "relative", "relative", "total"],
        x=["Income", "Expenses", "Potential Cut", "Projected Savings"],
        y=[income, -total_expense, extra_from_cut, 0],
        connector=dict(line=dict(color=BORDER, width=1, dash="dot")),
        increasing=dict(marker=dict(color="#10B981")),
        decreasing=dict(marker=dict(color="#EF4444")),
        totals=dict(marker=dict(color="#2563EB")),
        text=[
            f"PKR {income:,.0f}",
            f"-PKR {total_expense:,.0f}",
            f"+PKR {extra_from_cut:,.0f}",
            f"PKR {improved_saving:,.0f}",
        ],
        textposition="outside",
        textfont=dict(color=TEXT_MUT, size=11, family=FONT_FAMILY),
        hovertemplate="<b>%{x}</b><br>PKR %{y:,.0f}<extra></extra>",
    ))

    fig.update_layout(
        **LAYOUT_BASE,
        showlegend=False,
        xaxis=dict(**AXIS_CFG, showgrid=False),
        yaxis=dict(**AXIS_CFG, showgrid=True),
    )
    return fig


def category_type_bar(expenses: dict) -> go.Figure:
    from utils.ai_engine import CATEGORY_MAP
    essential     = sum(v for k, v in expenses.items() if CATEGORY_MAP.get(k) == "Essential")
    non_essential = sum(v for k, v in expenses.items() if CATEGORY_MAP.get(k) == "Non-Essential")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Essential",
        x=["Expense Type"],
        y=[essential],
        marker_color="#2563EB",
        marker_opacity=0.9,
        text=f"PKR {essential:,.0f}",
        textposition="inside",
        textfont=dict(color=TEXT_PRI, size=11, family=FONT_FAMILY),
        hovertemplate="<b>Essential</b><br>PKR %{y:,.0f}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Non-Essential",
        x=["Expense Type"],
        y=[non_essential],
        marker_color="#F59E0B",
        marker_opacity=0.9,
        text=f"PKR {non_essential:,.0f}",
        textposition="inside",
        textfont=dict(color=SURFACE, size=11, family=FONT_FAMILY),
        hovertemplate="<b>Non-Essential</b><br>PKR %{y:,.0f}<extra></extra>",
    ))

    fig.update_layout(
        **LAYOUT_BASE,
        barmode="stack",
        xaxis=dict(**AXIS_CFG, showgrid=False),
        yaxis=dict(**AXIS_CFG, showgrid=True),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(color=TEXT_MUT, size=11, family=FONT_FAMILY),
            bgcolor="rgba(0,0,0,0)",
        ),
        bargap=0.4,
    )
    return fig
