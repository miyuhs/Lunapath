# LunaPath

LunaPath compares BFS, UCS, Greedy Best-First Search and A* on lunar terrain at Connecting Ridge. Each grid cell spans 5 m. The default settings block slopes above 20 degrees and apply a slope penalty of 2.

## Run locally

Use Python 3.10 or newer. Activate your Python environment and run these commands from the repository root.

```sh
cd LunaPath
python -m pip install -r requirements.txt
python test_lunapath.py
python -m streamlit run app.py
```

For later launches, run `python -m streamlit run app.py` from the `LunaPath` directory. Running `python app.py` directly will not start the server.

In the sidebar, choose the top-left row and column, grid size, slope limit and penalty. Select **Load terrain** to apply the settings. The entire square must fit within the 3200 by 3200 grid.

## Terrain data

The two GeoTIFFs in `LunaPath/data/` come from [NASA's Site 01 LOLA topography](https://pgda.gsfc.nasa.gov/products/78). To replace them, download the Site 01 LDEM and slope layers and save them under these exact names.

- `Site01_final_adj_5mpp_surf.tiff`
- `Site01_final_adj_5mpp_slp (1).tiff`

## Reproduce the results

Run these commands from the `LunaPath` directory.

```sh
python lunapath.py
python experiments.py
```

The first command benchmarks four algorithms on 200 start-goal pairs and generates an example route comparison. The second runs 100 searches with different slope limits and penalties. Both commands write to `results/`. Runtime varies by machine.
