"""controlled experiments"""
from lunapath import *

#pairs each slope limit with a penalty weight
SETTINGS = [(15, 2), (20, 2), (25, 2), (20, 0), (20, 5)]

elevation, slope = load_terrain()
records = []

for category, row, col in select_regions(elevation, slope):
    if category != 'moderate':
        continue

    #finds open cells at the strictest slope limit
    _, _, base, _ = prepare(elevation, slope, row, col, limit=15)
    free = np.argwhere(base == 0)
    #skips regions without two distinct endpoints
    if len(free) < 2:
        continue
    start, goal = tuple(map(int, free[0])), tuple(map(int, free[-1]))

    #keeps both endpoints fixed across settings
    for limit, weight in SETTINGS:
        _, _, grid, cost = prepare(elevation, slope, row, col, limit=limit, weight=weight)
        results = compare(grid, cost, start, goal)
        check_results(grid, cost, start, goal, results)

        for record in table(results).to_dict('records'):
            record.update(row=row, col=col, limit=limit, weight=weight,
                          start=str(start), goal=str(goal),
                          blocked_pct=100 * grid.mean())
            records.append(record)

pd.DataFrame(records).to_csv('results/sensitivity.csv', index=False)
print('Sensitivity runs:', len(records))
