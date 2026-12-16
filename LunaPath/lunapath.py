"""LunaPath — Menaal (2025400), Emaan Riaz (2025200), CS C1."""
from pathlib import Path
import random
import time
import numpy as np
import pandas as pd
import rasterio
import matplotlib.pyplot as plt

ALGORITHMS=['BFS','UCS','Greedy','A*']

def load_terrain():
    surf_file=Path('data/Site01_final_adj_5mpp_surf.tiff')
    slp_file=Path('data/Site01_final_adj_5mpp_slp (1).tiff')
    if not surf_file.is_file() or not slp_file.is_file():
        raise FileNotFoundError(f"The required data is missing. Expected {surf_file} and {slp_file}.")

    with rasterio.open(surf_file) as surf:
        if surf.res!=(5,5) or surf.transform.b!=0 or surf.transform.d!=0:
            raise ValueError('Expected north-up 5 m pixels')
        transform=surf.transform
        crs=surf.crs
        elevation=surf.read(1,masked=True).astype(float).filled(np.nan)

    with rasterio.open(slp_file) as slp:
        if slp.shape!=elevation.shape or slp.transform!=transform or slp.crs!=crs:
            raise ValueError('Rasters do not align')
        slope=slp.read(1,masked=True).astype(float).filled(np.nan)

    return elevation,slope
