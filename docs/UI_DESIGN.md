# Dashboard design

The dashboard is for exploring one question: *how does a magnesium dose change plasma magnesium, and for whom?*

## Why Streamlit?

The models are Python (NumPy) and the interaction is "change a parameter, see the curve". Streamlit gives that without a separate
front end, and the Clean Architecture keeps the UI a thin layer over `application/use_cases`.
Trade-offs: every interaction reruns the script (hence the *Run simulation* button for Monte Carlo), and charts are static
matplotlib images rather than hoverable ones.

## Files

- `.streamlit/config.toml`: colours and base theme.
- `mg_pk_model/interfaces/web/theme.css`: typography and layout only.
- `mg_pk_model/interfaces/web/components.py`: the shared parts (intro, figure, table, callout).
- `mg_pk_model/interfaces/plotting/themes.py`: `DASHBOARD_THEME` (monochrome) and `PUBLICATION_THEME` (CLI, unchanged).

## Known limits

- Chart text is small on phones because charts are images scaled to the screen width.
- Google Fonts are loaded from the web; offline, the fallbacks are used.
- Charts have an opaque white background, so Streamlit's dark mode shows them as white panels.