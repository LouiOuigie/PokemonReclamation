# How far a player walks between wild battles

```python
"""Average steps between wild battles, from the rules in game/src/wild_encounter.c (no Repel, no ability or item)."""
import random
random.seed(1)
def once(rate):
    buff = since = steps = 0
    least = 8 if rate < 10 else 8 - rate // 10
    while True:
        steps += 1
        if since < least:
            since += 1
            if random.randrange(100) >= 5:
                continue
        if random.randrange(1600) < rate * 16 + buff * 16 // 200:
            return steps
        buff += rate
for rate in (4, 6, 7, 8, 13):
    n = [once(rate) for _ in range(200000)]
    print(rate, round(sum(n) / len(n), 1), 'steps on average')
```

```
4 30.5 steps on average
6 23.1 steps on average
7 21.1 steps on average
8 19.4 steps on average
13 14.0 steps on average
```
