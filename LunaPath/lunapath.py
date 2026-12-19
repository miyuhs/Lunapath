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

def heuristic(node,goal):
    return 5*(abs(node[0]-goal[0])+abs(node[1]-goal[1]))

def reconstruct(parent,goal):
    path=[]
    node=goal
    while node is not None:
        path.append(node)
        node=parent[node]
    return path[::-1]

def bfs(grid,cost,start,goal):
    queue=[start]
    parent={start:None}
    explored=[]
    while queue:
        node=queue.pop(0)
        explored.append(node)
        if node==goal:
            return reconstruct(parent,goal),explored
        for child in neighbors(grid,node):
            if child not in parent:
                parent[child]=node
                queue.append(child)
    return [],explored

def greedy(grid,cost,start,goal):
    open_list=[start]
    parent={start:None}
    explored=[]
    h={start:heuristic(start,goal)}
    while open_list:
        best_node=open_list[0]
        for node in open_list:
            if h[node]<h[best_node]:
                best_node=node
        open_list.remove(best_node)
        explored.append(best_node)
        if best_node==goal:
            return reconstruct(parent,goal),explored
        for child in neighbors(grid,best_node):
            if child not in parent:
                parent[child]=best_node
                h[child]=heuristic(child,goal)
                open_list.append(child)
    return [],explored

def ucs(grid,cost,start,goal):
    open_list=[start]
    visited=set()
    explored=[]
    g={start:0}
    parent={start:None}
    while open_list:
        best_node=open_list[0]
        for node in open_list:
            if g[node]<g[best_node]:
                best_node=node
        open_list.remove(best_node)
        explored.append(best_node)
        if best_node==goal:
            return reconstruct(parent,goal),explored
        visited.add(best_node)
        for child in neighbors(grid,best_node):
            new_cost=g[best_node]+cost[child]
            if child not in visited and (child not in g or new_cost<g[child]):
                if child not in g:
                    open_list.append(child)
                g[child]=new_cost
                parent[child]=best_node
    return [],explored

def check_results(grid,cost,start,goal,results):
    assert len({r['found'] for r in results})==1
    for result in results:
        path=result['path']
        assert bool(path)==result['found']
        if not path:
            continue

        assert path[0]==start
        assert path[-1]==goal
        assert valid(grid,start)

        total_cost=0
        for i in range(1,len(path)):
            previous=path[i-1]
            current=path[i]
            assert current in neighbors(grid,previous)
            total_cost+=cost[current]

        assert np.isclose(result['path_cost'],total_cost)
        assert results[0]['distance_m']<=result['distance_m']

    if results[0]['found']:
        assert np.isclose(results[1]['path_cost'],results[3]['path_cost'])
