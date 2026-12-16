"""LunaPath — Menaal (2025400), Emaan Riaz (2025200), CS C1."""
from pathlib import Path
import random
import time
import numpy as np
import pandas as pd
import rasterio
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
ALGORITHMS=['BFS','UCS','Greedy','A*']

def load_terrain(folder=ROOT/'data'):
    folder=Path(folder)
    with rasterio.open(folder/'Site01_final_adj_5mpp_surf.tiff') as surf:
        if surf.res!=(5,5) or surf.transform.b!=0 or surf.transform.d!=0:
            raise ValueError('Expected north-up 5 m pixels')
        transform=surf.transform
        crs=surf.crs
        elevation=surf.read(1,masked=True).astype(float).filled(np.nan)

    with rasterio.open(folder/'Site01_final_adj_5mpp_slp (1).tiff') as slp:
        if slp.shape!=elevation.shape or slp.transform!=transform or slp.crs!=crs:
            raise ValueError('Rasters do not align')
        slope=slp.read(1,masked=True).astype(float).filled(np.nan)

    return elevation,slope
