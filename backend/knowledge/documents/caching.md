
# Spark Caching and Persistence Optimization

Category: Memory Management
Topics: cache, persist, unpersist, memory management

## 1. Caching

Caching stores a DataFrame's computed partitions for reuse.

Example:

```python
df.cache()

df.count()
```

The action materializes the cached DataFrame.

Potential benefits:
- Avoids recomputing reused transformations.
- Can improve iterative processing.
- Useful when the same DataFrame is accessed multiple times.

## 2. Persistence

Persistence allows selecting a storage level.

Example:

```python
from pyspark import StorageLevel

df.persist(StorageLevel.MEMORY_AND_DISK)
```

This can help when the dataset does not fit entirely in memory.

## 3. Unpersist

Release cached data when it is no longer required.

```python
df.unpersist()
```

This helps avoid unnecessary storage and memory pressure.

## 4. When to Cache

Consider caching when:
- A DataFrame is reused multiple times.
- Recomputing an expensive transformation is costly.
- Available executor memory can accommodate the cached data.

Avoid caching when:
- A DataFrame is used only once.
- The dataset is very large relative to available memory.
- Caching creates memory pressure or eviction.

## 5. Diagnostic Signals

Potential indicators:
- Repeated computation of the same transformations.
- Repeated scans of the same source.
- Expensive reused intermediate DataFrames.
- Memory pressure caused by excessive caching.

Caching should be recommended based on reuse and measured performance,
not simply because a DataFrame is large.
