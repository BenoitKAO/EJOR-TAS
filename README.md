# Timeline Segmentation Algorithm (TSA)

**An Efficient O(N log N) Algorithm for Ex-Post Allocation of Divisible Resources in Concurrent Operations with Application to Carbon Accounting**

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-brightgreen.svg)](https://www.python.org/)

---

## Overview

This repository contains the reference implementation, performance benchmarking suite, and electronic supplementary materials accompanying the manuscript:

> **An Efficient Timeline Segmentation Algorithm for Ex-Post Allocation of Divisible Resources in Concurrent Operations with Application to Carbon Accounting**
>
> Kun-Tai Kao and Ruey-Feng Chang
>
> *European Journal of Operational Research* (EJOR), 2026

The Timeline Segmentation Algorithm (TSA) resolves the **Proportional Overlap Allocation Problem**: the deterministic, equitable, ex-post distribution of divisible resources among temporally overlapping activities that share common infrastructure. Rooted in the sweep-line paradigm from computational geometry, the algorithm achieves **linearithmic (O(N log N)) time complexity** and **linear (O(N)) space complexity**, rendering high-volume industrial deployment tractable where naive pairwise methods scale quadratically and cooperative game-theoretic approaches scale exponentially.

---

## Table of Contents

- [Repository Structure](#repository-structure)
- [Key Features](#key-features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Reference](#api-reference)
  - [tsa_algorithm.py](#tsa_algorithmpy)
  - [benchmark.py](#benchmarkpy)
- [Algorithmic Details](#algorithmic-details)
  - [Three-Phase Architecture](#three-phase-architecture)
  - [Axiomatic Framework](#axiomatic-framework)
  - [Formal Properties](#formal-properties)
- [Computational Results](#computational-results)
- [Industrial Case Study](#industrial-case-study)
- [Regulatory Context](#regulatory-context)
- [Supplementary Materials](#supplementary-materials)
- [Citation](#citation)
- [License](#license)
- [Authors](#authors)

---

## Repository Structure

```
EJOR-TimelineSegmentationAlgorithm/
|-- LICENSE                              # Apache License 2.0
|-- README.md                            # This file
|-- Supplementary_Materials/
|   |-- SupplementaryMaterials.pdf       # Electronic Supplementary Materials (Sections S1-S6)
|   |-- python_code/
|       |-- tsa_algorithm.py             # Core TSA implementation
|       |-- benchmark.py                 # Performance benchmarking suite
```

---

## Key Features

- **Novel axiomatic framework** resolves fair resource attribution among overlapping jobs
- **Sweep-line algorithm** achieves linearithmic complexity for timeline segmentation
- **Conservation theorem** guarantees complete allocation without double counting
- **Industrial case study** reveals substantial correction of overstatement in carbon footprints
- **Stochastic sensitivity analysis** across 1,000 trials validates allocation stability

---

## Installation

### Prerequisites

- Python 3.8 or later
- pip package manager

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| pandas | >= 1.3.0 | DataFrame operations and time series handling |
| numpy | >= 1.21.0 | Numerical computations |
| scipy | >= 1.7.0 | Curve fitting for complexity analysis (benchmark only) |

### Setup

```bash
# Clone the repository
git clone https://github.com/BenoitKAO/EJOR-TimelineSegmentationAlgorithm.git
cd EJOR-TimelineSegmentationAlgorithm/Supplementary_Materials/python_code

# Install dependencies
pip install pandas numpy scipy
```

No additional installation steps are required. The modules operate as standalone Python scripts and importable libraries.

---

## Quick Start

### Basic Resource Allocation

```python
import pandas as pd
from tsa_algorithm import timeline_segmentation_allocator, verify_conservation

# Prepare input data
data = pd.DataFrame({
    'job_id': ['J1', 'J2', 'J3'],
    'start_time': ['2024-01-15 08:00', '2024-01-15 09:00', '2024-01-15 10:00'],
    'end_time':   ['2024-01-15 12:00', '2024-01-15 11:00', '2024-01-15 13:00'],
    'resource_consumption': [40.0, 30.0, 45.0]
})

# Execute the Timeline Segmentation Algorithm
allocations = timeline_segmentation_allocator(data)

# Verify the Conservation Property
conserved, comparison = verify_conservation(data, allocations)
print(f"Conservation property satisfied: {conserved}")
print(comparison)
```

### Using Legacy Column Formats

```python
import pandas as pd
from tsa_algorithm import Algorithms

# Industrial datasets with non-standard column naming conventions
legacy_data = pd.DataFrame({
    'WorkID': ['W-0001', 'W-0002', 'W-0003'],
    'Dispatch_StartTime': ['2024-01-15 08:00', '2024-01-15 08:45', '2024-01-15 09:00'],
    'Dispatch_EndTime':   ['2024-01-15 10:30', '2024-01-15 11:15', '2024-01-15 12:00'],
    'ElectricPower_kWh': [45.2, 52.8, 67.5]
})

# Automatic column standardization and allocation
allocations = Algorithms.timeline_segmentation(legacy_data, auto_standardize=True)
print(allocations)
```

### Running Performance Benchmarks

```bash
cd Supplementary_Materials/python_code
python benchmark.py
```

This command generates benchmark results across multiple problem sizes (N = 100 to 10,000) and saves the output to `benchmark_results.csv` in the current working directory.

---

## API Reference

### tsa_algorithm.py

The core module containing the Timeline Segmentation Algorithm implementation and supporting utilities.

#### `timeline_segmentation_allocator(df, resource_col, start_col, end_col, job_id_col)`

Primary allocation function implementing the three-phase sweep-line algorithm.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `df` | `pd.DataFrame` | *(required)* | Input DataFrame containing job records |
| `resource_col` | `str` | `'resource_consumption'` | Column name for resource consumption values |
| `start_col` | `str` | `'start_time'` | Column name for job start timestamps |
| `end_col` | `str` | `'end_time'` | Column name for job end timestamps |
| `job_id_col` | `str` | `'job_id'` | Column name for unique job identifiers |

**Returns:** `pd.DataFrame` with the following columns:

| Column | Type | Description |
|--------|------|-------------|
| `segment_id` | `int` | Unique identifier for each time segment |
| `segment_start` | `datetime` | Start timestamp of the segment |
| `segment_end` | `datetime` | End timestamp of the segment |
| `job_id` | `str` | Job identifier |
| `allocated_resource` | `float` | Proportionally allocated resource quantity |
| `active_jobs` | `int` | Number of concurrent jobs in the segment |
| `segment_duration` | `float` | Duration of the segment in seconds |

**Raises:** `ValueError` if any required column is missing from the input DataFrame.

**Behavior Notes:**
- Timestamps must be parseable by `pandas.to_datetime`.
- Jobs with zero or negative duration (instantaneous jobs) are excluded from processing.
- An empty input DataFrame returns an empty DataFrame with the correct output schema.

---

#### `verify_conservation(original_df, allocation_df, resource_col, job_id_col, tolerance)`

Verifies the Conservation Property: for each job, the sum of allocated resources across all segments equals the original resource consumption.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `original_df` | `pd.DataFrame` | *(required)* | Original input DataFrame with job records |
| `allocation_df` | `pd.DataFrame` | *(required)* | Allocation results from `timeline_segmentation_allocator` |
| `resource_col` | `str` | `'resource_consumption'` | Column name for resource consumption in `original_df` |
| `job_id_col` | `str` | `'job_id'` | Column name for job identifiers |
| `tolerance` | `float` | `1e-9` | Numerical tolerance for floating-point comparison |

**Returns:** `Tuple[bool, pd.DataFrame]`
- `bool`: `True` if the Conservation Property holds for all jobs; `False` otherwise.
- `pd.DataFrame`: Comparison table with columns `job_id`, `original_resource`, `total_allocated`, `difference`, and `conserved`.

---

#### `class Algorithms`

Wrapper class providing backward compatibility with industrial datasets that use non-standard column naming conventions.

**Class Attribute:**

```python
LEGACY_MAPPINGS = {
    'WorkID': 'job_id',
    'Dispatch_StartTime': 'start_time',
    'Dispatch_EndTime': 'end_time',
    'kwh': 'resource_consumption',
    'ElectricPower_kWh': 'resource_consumption'
}
```

**Methods:**

- `standardize_columns(cls, df: pd.DataFrame) -> pd.DataFrame`
  Renames legacy column names to the standard conventions expected by the algorithm.

- `timeline_segmentation(cls, df: pd.DataFrame, auto_standardize: bool = True) -> pd.DataFrame`
  Executes the Timeline Segmentation Algorithm with optional automatic column standardization.

---

### benchmark.py

Performance benchmarking suite for empirical complexity analysis.

#### `generate_synthetic_data(n_jobs, time_horizon, avg_duration, duration_std, resource_mean, resource_std, overlap_factor, random_seed)`

Generates synthetic job datasets with configurable temporal distribution and resource consumption patterns.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_jobs` | `int` | *(required)* | Number of jobs to generate |
| `time_horizon` | `int` | `86400` | Total time horizon in seconds (default: 24 hours) |
| `avg_duration` | `float` | `3600` | Average job duration in seconds (default: 1 hour) |
| `duration_std` | `float` | `1800` | Standard deviation of job duration in seconds |
| `resource_mean` | `float` | `100.0` | Mean resource consumption per job |
| `resource_std` | `float` | `25.0` | Standard deviation of resource consumption |
| `overlap_factor` | `float` | `0.5` | Controls job start time concentration (0 = uniform, 1 = clustered) |
| `random_seed` | `int` or `None` | `None` | Random seed for reproducibility |

**Returns:** `pd.DataFrame` with columns: `job_id`, `start_time`, `end_time`, `resource_consumption`.

---

#### `run_performance_benchmark(job_counts, overlap_factors, n_trials, random_seed)`

Executes comprehensive performance benchmarks, measuring execution time and peak memory consumption via `tracemalloc`.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `job_counts` | `List[int]` | `[100, 500, 1000, 5000, 10000, 50000, 100000]` | List of problem sizes |
| `overlap_factors` | `List[float]` | `[0.3, 0.5, 0.7]` | List of overlap configurations |
| `n_trials` | `int` | `5` | Number of independent trials per configuration |
| `random_seed` | `int` | `42` | Base random seed for reproducibility |

**Returns:** `pd.DataFrame` with columns: `n_jobs`, `overlap_factor`, `trial`, `execution_time_ms`, `n_segments`, `memory_mb`.

---

#### `analyze_complexity(benchmark_df)`

Fits empirical benchmark data to the theoretical O(N log N) complexity model T(N) = a * N * log(N) + b using nonlinear least squares (`scipy.optimize.curve_fit`).

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `benchmark_df` | `pd.DataFrame` | Results from `run_performance_benchmark` |

**Returns:** `Dict` containing:
- `coefficient_a` (`float`): Fitted scaling coefficient
- `coefficient_b` (`float`): Fitted constant term
- `r_squared` (`float`): Coefficient of determination (R-squared)
- `model` (`str`): Model equation string
- `aggregated_results` (`pd.DataFrame`): Aggregated benchmark statistics

---

## Algorithmic Details

### Three-Phase Architecture

The Timeline Segmentation Algorithm operates through three sequential phases:

**Phase 1: Event Generation** -- For each of the N jobs, two events (START and END) are generated, each annotated with the job identifier and resource consumption rate r_i = R_i / D_i. Complexity: O(N).

**Phase 2: Event Sorting** -- The 2N events are sorted by timestamp, with END events ordered before START events at identical timestamps to ensure proper handling of job boundaries. Complexity: O(N log N).

**Phase 3: Sweep-Line Processing** -- A single left-to-right pass over the sorted event stream maintains an active job set (hash table). At each event boundary, a new segment is emitted, and resources are allocated proportionally to each active job based on its consumption rate. Complexity: O(N).

**Overall Complexity:** O(N log N) time, O(N) space.

### Axiomatic Framework

The allocation mechanism satisfies three axioms:

1. **Axiom of Conservation** -- For each job j, the sum of allocated resources across all segments in which j is active equals the original resource consumption R_j. No resource is created or destroyed during allocation.

2. **Axiom of Symmetry** -- Two jobs with identical resource consumption rates active during the same segment receive equal allocations within that segment, regardless of job identity or ordering.

3. **Axiom of Positivity** -- Every active job in a segment receives a strictly positive allocation, provided its resource consumption rate is positive.

### Formal Properties

- **Conservation Theorem (Theorem 1):** For any job j_i in the job set, the sum of allocated resources A_{i,k} across all segments k where j_i is active equals R_i. The proof follows from the partitioning of each job's active interval into contiguous, non-overlapping segments.

- **Uniqueness Theorem (Theorem 2):** Given the three axioms, the proportional rate-based allocation is the unique allocation satisfying all axiomatic requirements simultaneously.

- **Monotonicity Theorem (Theorem 3):** Increasing a job's resource consumption (while holding all other parameters fixed) increases that job's allocation in every segment where it is active.

- **Optimality Corollary:** The O(N log N) time complexity is asymptotically optimal among comparison-based algorithms for the Timeline Segmentation Problem, as establishing the correct event ordering requires Omega(N log N) comparisons in the worst case.

Complete formal proofs are provided in Section S3 of the Supplementary Materials.

---

## Computational Results

### Performance Benchmarks

Benchmarking was conducted across **210 synthetic instances** spanning problem sizes from N = 10^2 to N = 10^6.

| Problem Size (N) | Mean Execution Time | Empirical Complexity Fit |
|:-:|:-:|:-:|
| 100 | < 10 ms | -- |
| 1,000 | < 50 ms | -- |
| 10,000 | < 500 ms | -- |
| 100,000 | < 5 s | -- |
| **Overall R-squared** | -- | **> 0.99** |

The fitted model T(N) = a * N * log(N) + b achieves a coefficient of determination exceeding 0.99, confirming that empirical performance conforms to the theoretical O(N log N) bound.

### Hardware Environment

| Component | Specification |
|-----------|---------------|
| Processor | Intel Core i7-11850H |
| Memory | 64 GB DDR4-3200 |
| Runtime | Python 3.9 |

### Sensitivity Analysis

Monte Carlo sensitivity analysis across **1,000 replications** under temporal perturbation yields:
- Coefficient of variation (CV): < 1.1%
- Observed elasticity: -0.98 +/- 0.12 (theoretical value: -1.0)

These results confirm robust allocation stability under measurement uncertainty.

---

## Industrial Case Study

Operational data from a **bicycle components manufacturer** (Facility A, Taiwan) validate the algorithm:

| Metric | Value |
|--------|-------|
| Dispatch records | 179 |
| Distinct product SKUs | 65 |
| CNC machines | 3 (DMG MORI NLX 2500 x2, Mazak QTN 200 x1) |
| Total CO2 equivalent | 4,250.204 kg CO2e |
| Raw machine-hours (before TSA) | 57.08 h |
| Effective machine-hours (after TSA) | 18.47 h |
| Overlap correction | 67.64% reduction in double-counted hours |
| Maximum concurrent jobs | 11 simultaneous activities |
| Mean concurrency | 3.09 jobs |
| Processing time (179 records) | 47 ms |
| Estimated annual tariff reduction | ~492,000 EUR |

The 67.64% correction demonstrates that conventional allocation methods substantially overstate product-level carbon footprints when temporal overlaps remain unaccounted.

Extended case study data, including work order dispatch records, machine specifications, utility billing validation, and before-after overlap correction tables, are provided in Section S5 of the Supplementary Materials.

---

## Regulatory Context

The Timeline Segmentation Algorithm is designed for compliance with the following regulatory and standardization frameworks:

- **EU Carbon Border Adjustment Mechanism (CBAM)** -- Regulation (EU) 2023/956. The transitional reporting phase concludes in December 2025; the definitive regime with financial adjustments commences in January 2026. Importers bear mandatory obligations to quantify and declare embedded emissions for CBAM-covered goods.

- **ISO 14064** -- Specification with guidance at the organization level for quantification and reporting of greenhouse gas emissions and removals.

- **ISO 14067** -- Carbon footprint of products, including requirements and guidelines for quantification. Explicit prohibitions against attributing identical emissions to multiple products apply.

The algorithm's Conservation Property ensures that total allocated emissions equal measured totals exactly, satisfying the completeness and consistency requirements mandated by these standards.

---

## Supplementary Materials

The file `Supplementary_Materials/SupplementaryMaterials.pdf` contains six sections:

| Section | Title | Content |
|---------|-------|---------|
| S1 | Python Implementation | Complete source code listing for `tsa_algorithm.py` with inline documentation |
| S2 | Performance Benchmark Scripts | Complete source code listing for `benchmark.py` with data generation and complexity analysis |
| S3 | Formal Proofs of Algorithm Complexity | Rigorous proofs of O(N log N) time complexity, O(N) space complexity, optimality, and the Conservation Property |
| S4 | 16-Scenario Manufacturing Analysis | Systematic analysis of all 16 configurations from four binary dimensions of manufacturing resource allocation granularity |
| S5 | Extended Case Study Data | Work order dispatch records, machine specifications, utility billing validation, and overlap correction impact tables from Facility A |
| S6 | Detailed Algorithm Execution Trace | Step-by-step walkthrough of the three-phase algorithm using a three-job illustrative example |

---

## Citation

If this work contributes to published research, the following BibTeX entry is appropriate:

```bibtex
@article{Kao2026TSA,
  title     = {An Efficient Timeline Segmentation Algorithm for Ex-Post Allocation 
               of Divisible Resources in Concurrent Operations with Application 
               to Carbon Accounting},
  author    = {Kao, Kun-Tai and Chang, Ruey-Feng},
  journal   = {European Journal of Operational Research},
  year      = {2026},
  note      = {Under review},
  keywords  = {Scheduling, Carbon Border Adjustment Mechanism, 
               Timeline Segmentation Algorithm, Sustainable Supply Chain, ISO 14067}
}
```

---

## License

This project is licensed under the **Apache License 2.0**. See the [LICENSE](LICENSE) file for full terms and conditions.

---

## Authors

- **Kun-Tai Kao** -- Department of Computer Science and Information Engineering, National Taiwan University
- **Ruey-Feng Chang** (Corresponding Author) -- Department of Computer Science and Information Engineering; Graduate Institute of Biomedical Electronics and Bioinformatics, National Taiwan University

Correspondence: rfchang@csie.ntu.edu.tw
