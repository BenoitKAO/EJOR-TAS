import time
from typing import Dict, List, Optional, Tuple

import pandas as pd
import numpy as np
from datetime import datetime

from tsa_algorithm import timeline_segmentation_allocator


def generate_synthetic_data(
    n_jobs: int,
    time_horizon: int = 86400,  # 24 hours in seconds
    avg_duration: float = 3600,  # 1 hour average
    duration_std: float = 1800,  # 30 minutes std dev
    resource_mean: float = 100.0,
    resource_std: float = 25.0,
    overlap_factor: float = 0.5,
    random_seed: Optional[int] = None
) -> pd.DataFrame:
    """
    Generate synthetic job data for algorithm benchmarking.
    
    Creates a dataset of jobs with configurable temporal distribution
    and resource consumption patterns. The overlap_factor parameter
    controls the degree of job concurrency.
    
    Parameters
    ----------
    n_jobs : int
        Number of jobs to generate.
    time_horizon : int, default=86400
        Total time horizon in seconds (default: 24 hours).
    avg_duration : float, default=3600
        Average job duration in seconds.
    duration_std : float, default=1800
        Standard deviation of job duration.
    resource_mean : float, default=100.0
        Mean resource consumption per job.
    resource_std : float, default=25.0
        Standard deviation of resource consumption.
    overlap_factor : float, default=0.5
        Controls job start time concentration (0=uniform, 1=clustered).
    random_seed : int, optional
        Random seed for reproducibility.
    
    Returns
    -------
    pd.DataFrame
        Synthetic job dataset with columns:
        job_id, start_time, end_time, resource_consumption
    """
    
    if random_seed is not None:
        np.random.seed(random_seed)
    
    # Generate job start times
    # Higher overlap_factor concentrates starts in shorter period
    effective_horizon = time_horizon * (1 - overlap_factor * 0.8)
    start_times = np.random.uniform(0, effective_horizon, n_jobs)
    
    # Generate job durations (truncated normal, positive values only)
    durations = np.abs(np.random.normal(avg_duration, duration_std, n_jobs))
    durations = np.maximum(durations, 60)  # Minimum 1 minute
    
    # Calculate end times
    end_times = start_times + durations
    
    # Generate resource consumption (truncated normal, positive values)
    resources = np.abs(np.random.normal(resource_mean, resource_std, n_jobs))
    resources = np.maximum(resources, 1.0)  # Minimum 1 unit
    
    # Create base datetime
    base_time = datetime(2024, 1, 1, 0, 0, 0)
    
    # Build DataFrame
    data = {
        'job_id': [f'J{i:06d}' for i in range(n_jobs)],
        'start_time': [
            base_time + pd.Timedelta(seconds=t) for t in start_times
        ],
        'end_time': [
            base_time + pd.Timedelta(seconds=t) for t in end_times
        ],
        'resource_consumption': resources
    }
    
    return pd.DataFrame(data)


def run_performance_benchmark(
    job_counts: List[int] = [100, 500, 1000, 5000, 10000, 50000, 100000],
    overlap_factors: List[float] = [0.3, 0.5, 0.7],
    n_trials: int = 5,
    random_seed: int = 42
) -> pd.DataFrame:
    """
    Execute comprehensive performance benchmark.
    
    Measures algorithm execution time across varying problem sizes
    and overlap configurations. Each configuration is tested multiple
    times to ensure statistical reliability.
    
    Parameters
    ----------
    job_counts : List[int]
        List of job counts to benchmark.
    overlap_factors : List[float]
        List of overlap factors to test.
    n_trials : int, default=5
        Number of trials per configuration.
    random_seed : int, default=42
        Base random seed for reproducibility.
    
    Returns
    -------
    pd.DataFrame
        Benchmark results with columns:
        n_jobs, overlap_factor, trial, execution_time_ms,
        n_segments, memory_mb
    """
    
    import tracemalloc
    
    results = []
    
    for n_jobs in job_counts:
        for overlap in overlap_factors:
            for trial in range(n_trials):
                # Set trial-specific seed for reproducibility
                seed = random_seed + trial
                
                # Generate synthetic data
                test_data = generate_synthetic_data(
                    n_jobs=n_jobs,
                    overlap_factor=overlap,
                    random_seed=seed
                )
                
                # Measure memory and execution time
                tracemalloc.start()
                
                start_time = time.perf_counter()
                result = timeline_segmentation_allocator(test_data)
                end_time = time.perf_counter()
                
                current, peak = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                
                execution_time_ms = (end_time - start_time) * 1000
                memory_mb = peak / (1024 * 1024)
                n_segments = result['segment_id'].nunique()
                
                results.append({
                    'n_jobs': n_jobs,
                    'overlap_factor': overlap,
                    'trial': trial,
                    'execution_time_ms': execution_time_ms,
                    'n_segments': n_segments,
                    'memory_mb': memory_mb
                })
                
                print(f"N={n_jobs:>6}, overlap={overlap:.1f}, "
                      f"trial={trial}: {execution_time_ms:>8.2f}ms, "
                      f"{n_segments:>6} segments, {memory_mb:>6.2f}MB")
    
    return pd.DataFrame(results)


def analyze_complexity(benchmark_df: pd.DataFrame) -> Dict:
    """
    Analyze empirical time complexity from benchmark results.
    
    Fits the benchmark data to theoretical O(N log N) complexity
    and reports goodness of fit.
    
    Parameters
    ----------
    benchmark_df : pd.DataFrame
        Results from run_performance_benchmark.
    
    Returns
    -------
    Dict
        Analysis results including fitted parameters and R-squared.
    """
    from scipy import optimize
    
    # Aggregate by job count
    agg_df = benchmark_df.groupby('n_jobs').agg({
        'execution_time_ms': ['mean', 'std'],
        'n_segments': 'mean',
        'memory_mb': 'mean'
    }).reset_index()
    
    agg_df.columns = ['n_jobs', 'time_mean', 'time_std', 
                      'segments_mean', 'memory_mean']
    
    # Fit O(N log N) model: T(N) = a * N * log(N) + b
    def nlogn_model(n, a, b):
        return a * n * np.log(n) + b
    
    n_values = agg_df['n_jobs'].values
    t_values = agg_df['time_mean'].values
    
    popt, pcov = optimize.curve_fit(nlogn_model, n_values, t_values)
    
    # Calculate R-squared
    t_predicted = nlogn_model(n_values, *popt)
    ss_res = np.sum((t_values - t_predicted) ** 2)
    ss_tot = np.sum((t_values - np.mean(t_values)) ** 2)
    r_squared = 1 - (ss_res / ss_tot)
    
    return {
        'coefficient_a': popt[0],
        'coefficient_b': popt[1],
        'r_squared': r_squared,
        'model': 'T(N) = a * N * log(N) + b',
        'aggregated_results': agg_df
    }


if __name__ == '__main__':
    # Execute benchmark
    print("=" * 60)
    print("Timeline Segmentation Algorithm - Performance Benchmark")
    print("=" * 60)
    
    results = run_performance_benchmark(
        job_counts=[100, 500, 1000, 5000, 10000],
        overlap_factors=[0.5],
        n_trials=3
    )
    
    # Analyze complexity
    analysis = analyze_complexity(results)
    
    print("\n" + "=" * 60)
    print("Complexity Analysis Results")
    print("=" * 60)
    print(f"Fitted Model: {analysis['model']}")
    print(f"Coefficient a: {analysis['coefficient_a']:.6f}")
    print(f"Coefficient b: {analysis['coefficient_b']:.6f}")
    print(f"R-squared: {analysis['r_squared']:.4f}")
    
    # Save results
    results.to_csv('benchmark_results.csv', index=False)
    print("\nResults saved to benchmark_results.csv")
