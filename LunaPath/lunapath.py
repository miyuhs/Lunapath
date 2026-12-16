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
    surf=Path(folder)/'Site01_final_adj_5mpp_surf.tiff'
    slp=Path(folder)/'Site01_final_adj_5mpp_slp (1).tiff'

    with rasterio.open(surf) as a,rasterio.open(slp) as b:
        if (a.shape,a.transform,a.crs)!=(b.shape,b.transform,b.crs):
            raise ValueError('Rasters do not align')
        if a.res!=(5,5) or a.transform.b!=0 or a.transform.d!=0:
            raise ValueError('Expected north-up 5 m pixels')
        elevation=a.read(1,masked=True).astype(float).filled(np.nan)
        slope=b.read(1,masked=True).astype(float).filled(np.nan)
    return elevation,slope
