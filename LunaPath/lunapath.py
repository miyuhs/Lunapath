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
        #replaces missing elevations with nan
        elevation=surf.read(1,masked=True).astype(float).filled(np.nan)

    with rasterio.open(slp_file) as slp:
        #checks that both maps cover the same grid
        if slp.shape!=elevation.shape or slp.transform!=transform or slp.crs!=crs:
            raise ValueError('Rasters do not align')
        slope=slp.read(1,masked=True).astype(float).filled(np.nan)

    return elevation,slope

def prepare(elevation,slope,row,col,size=100,limit=20,weight=2):
    #checks grid boundaries using the crop size
    if size<1 or row<0 or col<0 or row+size>slope.shape[0] or col+size>slope.shape[1]:
        raise ValueError('Crop outside terrain')
    if not 0<limit<=90 or weight<0 or not np.isfinite(weight):
        raise ValueError('Invalid slope limit or weight')
    elev=elevation[row:row+size,col:col+size]
    slp=slope[row:row+size,col:col+size]
    #blocks invalid cells and slopes above the limit
    blocked=(~np.isfinite(elev))|(~np.isfinite(slp))|(slp<0)|(slp>limit)
    grid=blocked.astype(int)
    #adds a slope penalty to each five metre step
    cost=5*(1+weight*slp/limit)
    cost[blocked]=np.inf
    return elev,slp,grid,cost

def valid(grid,state):
    r,c=state
    return 0<=r<grid.shape[0] and 0<=c<grid.shape[1] and grid[r,c]==0

def neighbors(grid,state):
    r,c=state
    result=[]
    #checks right, down, left and up in order
    for dr,dc in [(0,1),(1,0),(0,-1),(-1,0)]:
        node=(r+dr,c+dc)
        if valid(grid,node):
            result.append(node)
    return result

def heuristic(node,goal):
    #estimates remaining cost using manhattan distance
    return 5*(abs(node[0]-goal[0])+abs(node[1]-goal[1]))

def reconstruct(parent,goal):
    path=[]
    node=goal
    #follows parent links back to the start
    while node is not None:
        path.append(node)
        node=parent[node]
    return path[::-1]

def bfs(grid,cost,start,goal):
    queue=[start]
    parent={start:None}
    explored=[]
    while queue:
        #visits cells in queue order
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
        #chooses the lowest estimated cost to the goal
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
        #chooses the cheapest route so far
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
            #updates the route if a cheaper one appears
            if child not in visited and (child not in g or new_cost<g[child]):
                if child not in g:
                    open_list.append(child)
                g[child]=new_cost
                parent[child]=best_node
    return [],explored

def astar(grid,cost,start,goal):
    open_list=[start]
    visited=set()
    explored=[]
    g={start:0}
    h={start:heuristic(start,goal)}
    parent={start:None}
    while open_list:
        #combines the cost so far with the estimated cost left
        best_node=open_list[0]
        for node in open_list:
            if g[node]+h[node]<g[best_node]+h[best_node]:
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
                    h[child]=heuristic(child,goal)
                g[child]=new_cost
                parent[child]=best_node
    return [],explored

def run_search(name, grid, cost, start, goal):
    if not valid(grid, start) or not valid(grid, goal):
        raise ValueError('Start and goal must be traversable')

    functions = {'BFS': bfs, 'UCS': ucs, 'Greedy': greedy, 'A*': astar}

    #times the search and path reconstruction
    t = time.perf_counter()
    path, explored = functions[name](grid, cost, start, goal)
    elapsed = time.perf_counter() - t

    result = dict(algorithm=name, found=bool(path), distance_m=None,
                  path_cost=None, expanded=len(explored),
                  runtime_ms=elapsed * 1000, path=path, explored=explored)

    if path:
        #counts moves and skips the starting cell cost
        result['distance_m'] = 5 * (len(path) - 1)
        result['path_cost'] = float(sum(cost[p] for p in path[1:]))

    return result

def compare(grid,cost,start,goal):
    return [run_search(name,grid,cost,start,goal) for name in ALGORITHMS]

def table(results):
    return pd.DataFrame([{k:v for k,v in r.items() if k not in ('path','explored')} for r in results])

def plot_routes(elev,slope,grid,start,goal,results):
    fig,axes=plt.subplots(2,3,figsize=(13,8),constrained_layout=True)
    axes=axes.ravel()

    #shows elevation in metres
    im=axes[0].imshow(elev,cmap='terrain')
    fig.colorbar(im,ax=axes[0],label='Elevation (m)',shrink=.8)
    axes[0].set_title('NASA elevation')

    #shows slope in degrees
    im=axes[1].imshow(slope,cmap='viridis',vmin=0)
    fig.colorbar(im,ax=axes[1],label='Slope (degrees)',shrink=.8)
    axes[1].set_title('NASA slope')

    #pairs each remaining plot with one algorithm
    for ax,result in zip(axes[2:],results):
        ax.imshow(grid,cmap='gray_r',vmin=0,vmax=1)
        explored=result['explored']
        path=result['path']

        if explored:
            rows=[p[0] for p in explored]
            cols=[p[1] for p in explored]
            ax.scatter(cols,rows,s=2,c='skyblue',alpha=.45)

        if path:
            rows=[p[0] for p in path]
            cols=[p[1] for p in path]
            ax.plot(cols,rows,color='darkgreen',linewidth=1.5)

        ax.scatter([start[1],goal[1]],[start[0],goal[0]],
                   c=['green','red'],s=35,edgecolors='white')

        title=f"{result['algorithm']} | {result['expanded']} visited"
        if not path:
            title+=' | no route'
        ax.set_title(title)

    for ax in axes:
        ax.set_xlabel('Column')
        ax.set_ylabel('Row')

    fig.suptitle('LunaPath | black: blocked • blue: explored • green: route • red: goal')
    return fig

def select_regions(elevation, slope, seed=211):
    rng = random.Random(seed)
    groups = {'easy': [], 'moderate': [], 'difficult': [], 'extreme': []}
    for row in range(0, slope.shape[0] - 99, 100):
        for col in range(0, slope.shape[1] - 99, 100):
            _, _, grid, _ = prepare(elevation, slope, row, col)
            #measures difficulty by the percentage of blocked cells
            pct = 100 * grid.mean()
            category = 'easy' if pct < 5 else 'moderate' if pct < 20 else 'difficult' if pct < 50 else 'extreme'
            if np.count_nonzero(grid == 0) >= 2:
                groups[category].append((row, col))

    selected = []
    #samples up to five regions per category
    for category, cells in groups.items():
        for row, col in rng.sample(cells, min(5, len(cells))):
            selected.append((category, row, col))
    return selected

def check_results(grid,cost,start,goal,results):
    #checks that all searches agree on reachability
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

    #checks that ucs and a* agree on route cost
    if results[0]['found']:
        assert np.isclose(results[1]['path_cost'],results[3]['path_cost'])

def benchmark(elevation,slope,pairs=10,seed=211):
    #uses a fixed seed to repeat the same trials
    rng=random.Random(seed)
    records=[]

    for category,row,col in select_regions(elevation,slope,seed):
        _,_,grid,cost=prepare(elevation,slope,row,col)
        free=np.argwhere(grid==0).tolist()
        blocked_pct=100*grid.mean()

        for trial in range(pairs):
            start,goal=rng.sample(free,2)
            start=tuple(start)
            goal=tuple(goal)

            results=compare(grid,cost,start,goal)
            check_results(grid,cost,start,goal,results)

            for record in table(results).to_dict('records'):
                record.update(
                    category=category,
                    row=row,
                    col=col,
                    trial=trial,
                    start_row=start[0],
                    start_col=start[1],
                    goal_row=goal[0],
                    goal_col=goal[1],
                    blocked_pct=blocked_pct,
                    limit=20,
                    weight=2,
                    size=100
                )
                records.append(record)

    return pd.DataFrame(records)

def summary(df):
    grouped=df.groupby('algorithm')
    #excludes missing distances and costs from their averages
    result=grouped.agg(
        runs=('found','size'),
        success_rate=('found','mean'),
        mean_cost=('path_cost','mean'),
        mean_distance=('distance_m','mean'),
        mean_expanded=('expanded','mean'),
        mean_ms=('runtime_ms','mean')
    )
    return result.round(3)

if __name__=='__main__':
    out=Path('results')
    if 'select_regions' not in globals() or 'compare' not in globals():
        print('Showing saved results. The search and region helpers are needed to rerun the benchmark.')
        print(summary(pd.read_csv(out/'benchmark.csv')))
        raise SystemExit

    elevation,slope=load_terrain()
    out.mkdir(exist_ok=True)

    #saves one row per algorithm and trial
    df=benchmark(elevation,slope)
    df.to_csv(out/'benchmark.csv',index=False)
    print(summary(df))

    #finds a reachable example in a moderate region
    if 'plot_routes' not in globals():
        raise SystemExit

    for category,row,col in select_regions(elevation,slope):
        if category!='moderate':
            continue

        elev,slp,grid,cost=prepare(elevation,slope,row,col)
        free=[tuple(map(int,p)) for p in np.argwhere(grid==0)]
        start,goal=free[0],free[-1]
        results=compare(grid,cost,start,goal)
        if results[0]['found']:break
    else:
        print('No reachable example found in moderate regions.')
        raise SystemExit
    check_results(grid,cost,start,goal,results)
    table(results).to_csv(out/'example.csv',index=False)
    plot_routes(elev,slp,grid,start,goal,results).savefig(out/'example_routes.png',dpi=150)
    print('Example crop:',row,col,'start:',start,'goal:',goal)
