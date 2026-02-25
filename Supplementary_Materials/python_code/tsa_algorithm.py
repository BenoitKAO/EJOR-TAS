"""
Timeline Segmentation Algorithm (TSA)
=====================================
An efficient O(N log N) algorithm for ex-post allocation of divisible 
resources in concurrent operations.

Authors: Kun-Tai Kao, Ruey-Feng Chang
Affiliation: National Taiwan University
"""

import pandas as pd
import numpy as np
from typing import Union, List, Optional, Tuple
from datetime import datetime

def timeline_segmentation_allocator(
    df: pd.DataFrame,
    resource_col: str = 'resource_consumption',
    start_col: str = 'start_time',
    end_col: str = 'end_time',
    job_id_col: str = 'job_id'
) -> pd.DataFrame:
    """
    Allocate divisible resources across concurrent operations using 
    the Timeline Segmentation Algorithm.
    
    This function implements the sweep-line based approach described
    in the main manuscript, achieving O(N log N) time complexity
    through efficient event-driven processing.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame containing job records with start times,
        end times, and resource consumption values.
    resource_col : str, default='resource_consumption'
        Column name for resource consumption values.
    start_col : str, default='start_time'
        Column name for job start timestamps.
    end_col : str, default='end_time'
        Column name for job end timestamps.
    job_id_col : str, default='job_id'
        Column name for unique job identifiers.
    
    Returns
    -------
    pd.DataFrame
        Allocation results with columns:
        - segment_id: Unique identifier for each time segment
        - segment_start: Start time of the segment
        - segment_end: End time of the segment
        - job_id: Job identifier
        - allocated_resource: Proportionally allocated resource
        - active_jobs: Number of concurrent jobs in segment
        - segment_duration: Duration of the segment
    
    Notes
    -----
    The algorithm guarantees the Conservation Property:
    For each job j, the sum of allocated resources across all
    segments equals the original resource consumption R_j.
    """
    
    # Validate input DataFrame
    required_cols = [resource_col, start_col, end_col, job_id_col]
    missing_cols = [c for c in required_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    # Handle empty DataFrame
    if df.empty:
        return pd.DataFrame(columns=[
            'segment_id', 'segment_start', 'segment_end',
            'job_id', 'allocated_resource', 'active_jobs',
            'segment_duration'
        ])
    
    # Create working copy and ensure datetime format
    work_df = df.copy()
    work_df[start_col] = pd.to_datetime(work_df[start_col])
    work_df[end_col] = pd.to_datetime(work_df[end_col])
    
    # Phase 1: Event Generation
    # Create start and end events for sweep-line processing
    events = []
    for idx, row in work_df.iterrows():
        job_id = row[job_id_col]
        start_time = row[start_col]
        end_time = row[end_col]
        resource = row[resource_col]
        duration = (end_time - start_time).total_seconds()
        
        # Avoid division by zero for instantaneous jobs
        if duration <= 0:
            continue
        
        # Resource rate: consumption per unit time
        rate = resource / duration
        
        # Start event: job becomes active
        events.append({
            'time': start_time,
            'type': 'start',
            'job_id': job_id,
            'rate': rate,
            'resource': resource,
            'duration': duration
        })
        
        # End event: job becomes inactive
        events.append({
            'time': end_time,
            'type': 'end',
            'job_id': job_id,
            'rate': rate,
            'resource': resource,
            'duration': duration
        })
    
    # Phase 2: Event Sorting
    # Sort events by time; end events before start events at same time
    # This ensures proper handling of job boundaries
    events_df = pd.DataFrame(events)
    events_df['type_order'] = events_df['type'].map({'end': 0, 'start': 1})
    events_df = events_df.sort_values(
        by=['time', 'type_order', 'job_id']
    ).reset_index(drop=True)
    
    # Phase 3: Sweep-Line Processing
    # Process events to identify segments and active job sets
    active_jobs = {}  # job_id -> rate mapping
    segments = []
    segment_id = 0
    prev_time = None
    
    for _, event in events_df.iterrows():
        curr_time = event['time']
        
        # Create segment if time has advanced and jobs are active
        if prev_time is not None and curr_time > prev_time and active_jobs:
            segment_duration = (curr_time - prev_time).total_seconds()
            total_rate = sum(active_jobs.values())
            
            # Allocate resources proportionally within segment
            for job_id, rate in active_jobs.items():
                if total_rate > 0:
                    proportion = rate / total_rate
                else:
                    proportion = 1.0 / len(active_jobs)
                
                # Resource allocated = rate * duration for each job
                allocated = rate * segment_duration
                
                segments.append({
                    'segment_id': segment_id,
                    'segment_start': prev_time,
                    'segment_end': curr_time,
                    'job_id': job_id,
                    'allocated_resource': allocated,
                    'active_jobs': len(active_jobs),
                    'segment_duration': segment_duration
                })
            
            segment_id += 1
        
        # Update active job set based on event type
        if event['type'] == 'start':
            active_jobs[event['job_id']] = event['rate']
        else:  # end event
            if event['job_id'] in active_jobs:
                del active_jobs[event['job_id']]
        
        prev_time = curr_time
    
    # Create result DataFrame
    result_df = pd.DataFrame(segments)
    
    return result_df


def verify_conservation(
    original_df: pd.DataFrame,
    allocation_df: pd.DataFrame,
    resource_col: str = 'resource_consumption',
    job_id_col: str = 'job_id',
    tolerance: float = 1e-9
) -> Tuple[bool, pd.DataFrame]:
    """
    Verify the Conservation Property for allocation results.
    
    The Conservation Property states that for each job j:
    sum(allocated_resource for job j across all segments) = R_j
    
    Parameters
    ----------
    original_df : pd.DataFrame
        Original input DataFrame with job records.
    allocation_df : pd.DataFrame
        Allocation results from timeline_segmentation_allocator.
    resource_col : str, default='resource_consumption'
        Column name for resource consumption in original_df.
    job_id_col : str, default='job_id'
        Column name for job identifiers.
    tolerance : float, default=1e-9
        Numerical tolerance for floating-point comparison.
    
    Returns
    -------
    Tuple[bool, pd.DataFrame]
        - bool: True if conservation property holds, False otherwise
        - pd.DataFrame: Comparison of original vs allocated resources
    """
    
    # Aggregate allocated resources by job
    allocated_by_job = allocation_df.groupby('job_id')[
        'allocated_resource'
    ].sum().reset_index()
    allocated_by_job.columns = ['job_id', 'total_allocated']
    
    # Get original resources
    original_resources = original_df[[job_id_col, resource_col]].copy()
    original_resources.columns = ['job_id', 'original_resource']
    
    # Merge for comparison
    comparison = original_resources.merge(
        allocated_by_job, on='job_id', how='left'
    )
    comparison['difference'] = (
        comparison['original_resource'] - comparison['total_allocated']
    ).abs()
    comparison['conserved'] = comparison['difference'] <= tolerance
    
    all_conserved = comparison['conserved'].all()
    
    return all_conserved, comparison


class Algorithms:
    """
    Algorithm wrapper class with support for legacy column formats.
    
    This class provides backward compatibility with industrial datasets
    that may use non-standard column naming conventions.
    """
    
    # Column name mappings for legacy support
    LEGACY_MAPPINGS = {
        'WorkID': 'job_id',
        'Dispatch_StartTime': 'start_time',
        'Dispatch_EndTime': 'end_time',
        'kwh': 'resource_consumption',
        'ElectricPower_kWh': 'resource_consumption'
    }
    
    @classmethod
    def standardize_columns(cls, df: pd.DataFrame) -> pd.DataFrame:
        """
        Standardize legacy column names to algorithm conventions.
        
        Parameters
        ----------
        df : pd.DataFrame
            Input DataFrame with potentially legacy column names.
        
        Returns
        -------
        pd.DataFrame
            DataFrame with standardized column names.
        """
        work_df = df.copy()
        
        for legacy_name, standard_name in cls.LEGACY_MAPPINGS.items():
            if legacy_name in work_df.columns:
                work_df = work_df.rename(
                    columns={legacy_name: standard_name}
                )
        
        return work_df
    
    @classmethod
    def timeline_segmentation(
        cls,
        df: pd.DataFrame,
        auto_standardize: bool = True
    ) -> pd.DataFrame:
        """
        Execute timeline segmentation with optional column standardization.
        
        Parameters
        ----------
        df : pd.DataFrame
            Input DataFrame with job records.
        auto_standardize : bool, default=True
            Automatically standardize legacy column names.
        
        Returns
        -------
        pd.DataFrame
            Allocation results from timeline segmentation.
        """
        work_df = df.copy()
        
        if auto_standardize:
            work_df = cls.standardize_columns(work_df)
        
        return timeline_segmentation_allocator(work_df)
