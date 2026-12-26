# Dashboard design

The dashboard is for exploring one question: *how does a magnesium dose change plasma magnesium, and for whom?*
The design therefore does three things: keeps the chart as the focus, says plainly what each view answers, and stays out of the way.

## Why Streamlit

The models are Python (NumPy) and the interaction is "change a parameter, see the curve". Streamlit gives that without a separate
front end, and the Clean Architecture keeps the UI a thin layer over `application/use_cases`.
Trade-off: every interaction reruns the script (hence the *Run simulation* button for Monte Carlo).

## Files

- `.streamlit/config.toml`: colours and base theme.
- `mg_pk_model/interfaces/web/theme.css`: typography and layout only.
- `mg_pk_model/interfaces/web/components.py`: the shared parts (intro, figure, table, callout).
- `mg_pk_model/interfaces/web/charts.py`: the interactive Plotly charts and their palette.
- `mg_pk_model/interfaces/plotting/`: static matplotlib figures used by the CLI (`PUBLICATION_THEME`). `DASHBOARD_THEME` is the earlier monochrome static look, kept for static export and no longer used by the dashboard.

## Known limits

- On phones, touch-drag on a chart zooms it instead of scrolling the page; scroll from the margins.
- Google Fonts are loaded from the web; offline, the fallbacks are used.
- The chart band and grid are translucent greys so they work on light and dark backgrounds; series colours were chosen for light backgrounds first.