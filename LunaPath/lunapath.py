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
    files=list(Path(folder).glob('*.tif*'))
    surf=[f for f in files if '5mpp_surf' in f.name]
    slp=[f for f in files if '5mpp_slp' in f.name and 'slperr' not in f.name]
    if len(surf)!=1 or len(slp)!=1:
        raise ValueError('Place one Site01 elevation and one slope TIFF in data/.')
    with rasterio.open(surf[0]) as a,rasterio.open(slp[0]) as b:
        if (a.shape,a.transform,a.crs)!=(b.shape,b.transform,b.crs):
            raise ValueError('Rasters do not align')
        if a.res!=(5,5) or a.transform.b!=0 or a.transform.d!=0:
            raise ValueError('Expected north-up 5 m pixels')
        elevation=a.read(1,masked=True).astype(float).filled(np.nan)
        slope=b.read(1,masked=True).astype(float).filled(np.nan)
    return elevation,slope
