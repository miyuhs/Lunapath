from lunapath import *

# Lab 4 grid, with a constant movement cost scaled to 5 m.
grid=np.array([[0,0,0,0,0],[0,1,1,1,0],[0,0,0,1,0],[0,1,0,0,0],[0,0,0,0,0]])
cost=np.where(grid==0,5.,np.inf)
results=compare(grid,cost,(0,0),(4,4))
check_results(grid,cost,(0,0),(4,4),results)
assert results[0]['distance_m']==40
# Shortest path is not necessarily cheapest.
grid=np.zeros((3,5),dtype=int);cost=np.full((3,5),5.)
cost[1,1:4]=15
results=compare(grid,cost,(1,0),(1,4))
check_results(grid,cost,(1,0),(1,4),results)
assert results[0]['distance_m']==20 and results[0]['path_cost']==50
assert results[1]['path_cost']==30 and results[3]['path_cost']==30
# Disconnected and start=goal.
grid=np.array([[0,1,0]]);cost=np.where(grid==0,5.,np.inf)
assert not any(r['found'] for r in compare(grid,cost,(0,0),(0,2)))
assert all(r['path_cost']==0 for r in compare(grid,cost,(0,0),(0,0)))
try:run_search('A*',grid,cost,(0,1),(0,2))
except ValueError:pass
else:raise AssertionError('Blocked endpoint accepted')
print('All five algorithm test cases passed.')
