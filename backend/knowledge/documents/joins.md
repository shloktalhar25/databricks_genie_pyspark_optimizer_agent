
# Spark Join Optimization

Category: Joins
Topics: BroadcastHashJoin, SortMergeJoin, shuffle, join optimization

## 1. Broadcast Hash Join

A broadcast join sends a smaller DataFrame to all worker nodes
so that it can be joined with a larger DataFrame locally.

Potential benefits:
- Reduces shuffle for the large DataFrame.
- Can improve performance when one side is sufficiently small.
- Avoids sorting both sides for a typical equi-join.

Example:

```python
from pyspark.sql.functions import broadcast

result = large_df.join(
    broadcast(small_df),
    "customer_id"
)
```

Considerations:
- The smaller DataFrame must fit safely in executor memory.
- Broadcasting a large DataFrame can cause memory pressure.
- Check the physical execution plan to verify the join strategy.

## 2. Sort Merge Join

SortMergeJoin is commonly used for large equi-joins.

Characteristics:
- Both datasets are generally shuffled by join key.
- Data is sorted within partitions.
- Can handle larger datasets than a broadcast join.

Potential optimization:
- Check whether one side is small enough for broadcasting.
- Avoid unnecessary repartitioning.
- Check whether AQE changes the join strategy.

## 3. Join Optimization Decision

Before recommending a broadcast join, consider:

1. Size of both DataFrames.
2. Available executor memory.
3. Join key distribution.
4. Existing partitioning.
5. Actual physical execution plan.

Do not recommend broadcast joins based only on
the presence of a join operation.

## 4. Diagnostic Signals

Potential indicators:
- Large shuffle read and write.
- Expensive SortMergeJoin stages.
- Data skew across join partitions.
- Excessive task execution time.

These signals require further investigation;
they do not independently prove that a join is inefficient.
