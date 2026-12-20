"""controlled experiments"""
from lunapath import *

SETTINGS = [(15, 2), (20, 2), (25, 2), (20, 0), (20, 5)]  # (limit, weight)

elevation, slope = load_terrain()
records = []

for category, row, col in select_regions(elevation, slope):
    if category != 'moderate':
        continue

    _, _, base, _ = prepare(elevation, slope, row, col, limit=15)
    free = np.argwhere(base == 0)
    if len(free) < 2:
        continue
    start, goal = tuple(map(int, free[0])), tuple(map(int, free[-1]))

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