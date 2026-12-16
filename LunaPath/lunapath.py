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

def prepare(elevation,slope,row,col,size=100,limit=20,weight=2):
    if size<1 or row<0 or col<0 or row+size>slope.shape[0] or col+size>slope.shape[1]:
        raise ValueError('Crop outside terrain')
    if not 0<limit<=90 or weight<0 or not np.isfinite(weight):
        raise ValueError('Invalid slope limit or weight')
    elev=elevation[row:row+size,col:col+size]
    slp=slope[row:row+size,col:col+size]
    blocked=(~np.isfinite(elev))|(~np.isfinite(slp))|(slp<0)|(slp>limit)
    grid=blocked.astype(int)
    cost=5*(1+weight*slp/limit)
    cost[blocked]=np.inf
    return elev,slp,grid,cost

def valid(grid,state):
    r,c=state
    return 0<=r<grid.shape[0] and 0<=c<grid.shape[1] and grid[r,c]==0

def neighbors(grid,state):
    r,c=state
    result=[]
    for dr,dc in [(0,1),(1,0),(0,-1),(-1,0)]:
        node=(r+dr,c+dc)
        if valid(grid,node):
            result.append(node)
    return result
