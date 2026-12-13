# Interactive Visualization: four-unit project

This project teaches interactive visualization from first Plotly charts through a business dashboard. All Python examples use the same generated fictional sales data, so they run without a separate download.

## Units and files

| Unit | Learn | Run |
| --- | --- | --- |
| 1. Plotly foundations | Scatter, bar and line charts; custom hover; zoom, pan, box select, legends, and HTML export | `python unit1_plotly_basics.py` |
| 2. Time and motion | Date aggregation, time-series lines, animation frames, fixed axis ranges, and a short business story | `python unit2_time_series.py` |
| 3. Dash callbacks | Page layout, dropdown inputs, callback outputs, filtered figures, and click details | `python dash_app.py` |
| 4. Business dashboard | Streamlit layout, filters, KPIs, CSV/API input, Plotly charts, downloads, and a refreshing demo feed | `streamlit run streamlit_app.py` |

The companion `github_pages/` folder is Unit 4's browser-based D3.js/SVG example. Its HTML and JSON files are static, so they can be served by GitHub Pages.

## Install and run locally

Use Python 3.10 or newer. From this folder:

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Run Unit 1 or 2 to write standalone charts to `outputs/`. Open the generated `.html` files in a browser. Start the Dash app with `python dash_app.py`, then visit `http://127.0.0.1:8050`. Start the Streamlit app with `streamlit run streamlit_app.py`; it prints the local URL (usually `http://localhost:8501`). Stop a running local server with Ctrl+C in its terminal.

### Unit 1: Plotly basics

The scatter plot relates revenue to profit; point size represents units and color represents product category. `hovertemplate` controls the tooltip text. The bar chart compares regional revenue. The line chart first groups rows by date because a time series should have one meaningful value per time step.

Plotly charts include browser controls for hover, zoom, pan, box/lasso selection, and saving an image. These are enabled in the standalone HTML output. A point click that changes application state needs a framework event, which Unit 3 demonstrates with Dash's `clickData`.

Try changing the scatter plot to `x="units", y="profit"`, color by region, or add a date range before grouping. Ask what comparison the chart makes before choosing chart type.

### Unit 2: animation and time-series storytelling

The line chart compares monthly revenue by region. The animated scatter moves each region's monthly revenue and profit through time. Fixed `range_x` and `range_y` make month-to-month changes comparable instead of rescaling every frame.

The script prints the strongest month and region as a starting point for a story. Improve it by checking whether the result is unusual, showing the comparison baseline, and annotating an actual business event. Animation is useful when the viewer needs to understand change; a small-multiple line chart can be easier to compare precisely.

### Unit 3: Dash layout and callbacks

`dash_app.py` uses `html` for page elements and `dcc` for interactive controls and charts. The first callback takes region and category dropdown values as `Input`s and returns a new chart plus summary as `Output`s. The second callback receives the chart's `clickData` and prints the clicked date and value.

Change the callback inputs or outputs, add a category breakdown, or replace the line with a bar chart. A Dash callback is a Python function wired to component properties; it reruns when an input property changes.

### Unit 4: Streamlit business case

The dashboard asks: **Which regions and product categories drive revenue, and does profit keep up?** It puts filters in the sidebar, key metrics at the top, trends and comparisons in a two-column layout, and a product-level scatter below. Hover to inspect points, zoom the trend, and download the filtered rows.

You can upload a CSV with these columns: `date, region, category, product, units, revenue, profit`. The app checks the column names and converts dates and numeric fields. The API option reads a trusted, read-only JSON endpoint from `SALES_API_URL`; it accepts a JSON list of rows or an object such as `{"data": [...]}`. Each row uses those same column names. The app caches API results for 60 seconds and falls back to fictional data if the configured endpoint is unavailable.

To configure an API locally, set the environment variable before starting the app:

```bash
export SALES_API_URL="https://your-trusted-host.example/api/sales"
streamlit run streamlit_app.py
```

On Streamlit Community Cloud, store the endpoint in the app's secrets as `SALES_API_URL` rather than hard-coding it in the source. The optional 10-second live feed creates sample rows inside the app session; it teaches refresh behavior and is not a production data stream. Replace it with a real API, database query, or message feed for a real business dashboard.

## D3.js and SVG: static web visualization

`github_pages/index.html` loads the included monthly JSON file, draws a D3 line chart and regional SVG bar chart, supports hover tooltips and keyboard activation, and links the charts: clicking a regional bar filters the line. D3 uses SVG elements so the marks remain sharp at different screen sizes.

Run it locally over HTTP so the browser can fetch the JSON file:

```bash
cd github_pages
python -m http.server 8000
```

Open `http://localhost:8000`. GitHub Pages can host this static HTML/JavaScript/SVG example. To publish from this project, copy `github_pages/index.html` and `github_pages/sales_data.json` into your repository's root or its `/docs` folder, then in **Settings → Pages** select **Deploy from a branch**, choose that branch, and choose the matching folder. The D3 script tag uses a CDN, so browsers need internet access to load the D3 library.

GitHub Pages does not run Python server code. To publish the Python dashboard, push this folder to GitHub and deploy `Interactive_Visualization/streamlit_app.py` on [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud) (choose the repository, branch, and app file). The `requirements.txt` beside the app declares its packages. The app can also remain on your own computer with the local command above.

## What to learn next

1. Replace the generated data with your own CSV and check units, missing values, and date ranges.
2. Add a target line or prior-period comparison so viewers can judge whether sales are on track.
3. Add a Dash callback that filters a second chart when a bar is clicked.
4. Add a D3 legend and an accessible text summary; test the static page on a phone-sized screen.
5. For larger data, aggregate before plotting, cache slow queries, and keep credentials in environment variables or deployment secrets.
