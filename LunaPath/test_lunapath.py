import numpy as np
from lunapath import compare,check_results,run_search

#checks that bfs reaches the goal in eight moves
grid=np.array([
    [0,0,0,0,0],
    [0,1,1,1,0],
    [0,0,0,1,0],
    [1,1,0,0,0],
    [0,0,0,0,0]
])
cost=np.where(grid==0,5.0,np.inf)
results=compare(grid,cost,(0,0),(4,4))
check_results(grid,cost,(0,0),(4,4),results)
assert results[0]['distance_m']==40

#checks that ucs and a* choose the cheaper detour
grid=np.zeros((3,5),dtype=int)
cost=np.full((3,5),5.0)
cost[1,1:4]=15
results=compare(grid,cost,(1,0),(1,4))
check_results(grid,cost,(1,0),(1,4),results)
bfs,ucs,greedy,astar=results
assert bfs['distance_m']==20
assert bfs['path_cost']==50
for result in (ucs,astar):
    assert result['distance_m']==30
    assert result['path_cost']==30

#checks that a blocked middle cell separates the endpoints
grid=np.array([[0,1,0]])
cost=np.where(grid==0,5.0,np.inf)
for result in compare(grid,cost,(0,0),(0,2)):
    assert not result['found']
    assert result['path']==[]
    assert result['distance_m'] is None
    assert result['path_cost'] is None

#checks that starting at the goal costs nothing
for result in compare(grid,cost,(0,0),(0,0)):
    assert result['found']
    assert result['distance_m']==0
    assert result['path_cost']==0

#checks that a blocked start raises an error
try:
    run_search('A*',grid,cost,(0,1),(0,2))
except ValueError:
    pass
else:
    raise AssertionError('Blocked start accepted')

print('All five algorithm test cases passed.')
