
# Adaptive Query Execution and Data Skew

Category: Spark SQL
Topics: AQE, skew join, partition optimization, query execution

## 1. Adaptive Query Execution

Adaptive Query Execution (AQE) optimizes Spark SQL execution plans
using runtime statistics.

Enable AQE:

```python
spark.conf.set("spark.sql.adaptive.enabled", "true")
```

AQE can:
- Coalesce small shuffle partitions.
- Optimize certain join strategies.
- Handle skewed shuffle partitions.
- Adapt execution based on runtime statistics.

## 2. Skewed Data

Data skew occurs when some partitions contain significantly
more data than others.

Example:
A customer_id with millions of records while most customer IDs
have only a few hundred records.

Potential consequences:
- A few tasks take significantly longer.
- Some executors remain busy while others finish early.
- Overall job runtime increases.

## 3. Skew Join Optimization

AQE supports skew join optimization.

Example configuration:

```python
spark.conf.set(
    "spark.sql.adaptive.skewJoin.enabled",
    "true"
)
```

This can split skewed shuffle partitions and improve
the execution of supported joins.

## 4. Diagnostic Signals

Potential indicators:
- Large differences in task durations.
- Uneven partition sizes.
- One or a few tasks taking much longer than others.
- High shuffle volume.

## 5. Optimization Guidelines

- Inspect partition-level data distribution.
- Check AQE configuration.
- Investigate heavily skewed join keys.
- Consider salting for severe skew when appropriate.
- Validate the actual execution plan.

Do not assume every slow job has a data skew problem.
