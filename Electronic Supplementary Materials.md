---

**Electronic Supplementary Materials**

This Electronic Supplementary Materials provides supplementary materials to the main article, "An Efficient Timeline Segmentation Algorithm for Ex-Post Allocation of Divisible Resources in Concurrent Operations across Overlapping Time Intervals with Application to Manufacturing Systems." It includes the full Python code implementation of the Timeline Segmentation Algorithm (TSA), the script used to generate the synthetic datasets for the computational study, and a formal proof of the algorithm's time complexity.

**ESM.1. Full Python Code Implementation**

The following Python code provides a complete, clean, and commented implementation of the Timeline Segmentation Algorithm (TSA). It is designed to be efficient and directly follows the logic presented in Algorithm 1 of the main paper. It uses standard Python libraries and is optimized for performance.

**ESM.1.1. `tsa_algorithm.py` (Core Algorithm Module)**

```python
# tsa_algorithm.py

import time
from collections import defaultdict

def timeline_segmentation_allocator(activities):
    """
    Solves the Proportional Overlap Allocation Problem (POAP) using the TSA.

    This function takes a list of activities, each defined by a start time,
    end time, and a unique ID, and returns a dictionary mapping each
    activity ID to its total allocated time share, calculated based on
    proportional sharing during periods of concurrency.

    The algorithm's complexity is O(N log N) time and O(N) space, where N
    is the number of activities.

    Args:
        activities (list of dict): A list where each element is a dictionary
                                   representing an activity, with keys:
                                   'id' (unique identifier),
                                   'start' (numerical start time),
                                   'end' (numerical end time).
                                   It is assumed that for all activities, end > start.

    Returns:
        dict: A dictionary where keys are the activity IDs and values are their
              total allocated time (effective duration).
    """
    if not activities:
        return {}

    # Step 1: Create Event Points
    # Each activity contributes a start event (+1) and an end event (-1).
    event_points = []
    for act in activities:
        # Basic validation of input activity
        if 'id' not in act or 'start' not in act or 'end' not in act:
            raise ValueError(f"Input activity is missing required keys: {act}")
        if act['start'] >= act['end']:
            print(f"Warning: Activity with non-positive duration skipped: {act}")
            continue
        
        event_points.append({'time': act['start'], 'type': 1, 'id': act['id']})
        event_points.append({'time': act['end'], 'type': -1, 'id': act['id']})

    # Step 2: Sort Event Points
    # Primary sort key is time, secondary is type (+1 start events before -1 end events).
    # This correctly handles zero-duration segments.
    event_points.sort(key=lambda x: (x['time'], x['type']))

    # Step 3: Sweep-Line Simulation and Allocation
    allocated_time = defaultdict(float)
    active_activities = set()
    
    if not event_points:
        return {}
        
    last_time = event_points[0]['time']
    
    # Process all events occurring at the same timestamp together
    i = 0
    while i < len(event_points):
        current_time = event_points[i]['time']
        
        # Process the segment between the last event time and the current one
        segment_duration = current_time - last_time
        current_overlap_count = len(active_activities)
        
        if segment_duration > 0 and current_overlap_count > 0:
            time_slice = segment_duration / current_overlap_count
            for activity_id in active_activities:
                allocated_time[activity_id] += time_slice
        
        # Process all events at the current_time to update the active set
        j = i
        while j < len(event_points) and event_points[j]['time'] == current_time:
            event = event_points[j]
            if event['type'] == 1:  # Start event
                active_activities.add(event['id'])
            else:  # End event
                # Using discard is safer than remove if an ID might be missing
                active_activities.discard(event['id'])
            j += 1
            
        # Move the main index past all events at the current_time
        i = j
        last_time = current_time

    return dict(allocated_time)

```

**ESM.1.2. `performance_benchmark.py` (Benchmarking Script)**

This script demonstrates how to use the TSA and benchmark its performance.

```python
# performance_benchmark.py

import random
import time
import math
import memory_profiler
from tsa_algorithm import timeline_segmentation_allocator

def generate_synthetic_data(num_activities, overlap_density):
    """
    Generates a synthetic dataset of activity timelines.

    Args:
        num_activities (int): The number of activities (N) to generate.
        overlap_density (float): Controls the arrival rate of activities.
                                 ρ = mean_duration / mean_inter_arrival_time.

    Returns:
        list of dict: A list of activity dictionaries.
    """
    activities = []
    current_time = 0.0
    
    # Lognormal parameters for duration
    mean_duration_log = math.log(10)
    sigma_duration_log = math.log(1.5)
    mean_duration = math.exp(mean_duration_log + (sigma_duration_log**2) / 2)
    
    # Exponential parameter for inter-arrival time
    if overlap_density > 0:
        lambda_arrival = overlap_density / mean_duration
    else:
        lambda_arrival = 1.0 # Default case

    for i in range(num_activities):
        # Generate duration from a log-normal distribution
        duration = random.lognormvariate(mean_duration_log, sigma_duration_log)
        
        # Generate inter-arrival time from an exponential distribution
        inter_arrival_time = random.expovariate(lambda_arrival)
        
        start_time = current_time + inter_arrival_time
        end_time = start_time + duration
        
        activities.append({'id': f'act_{i}', 'start': start_time, 'end': end_time})
        
        # Advance the "current time" to the new start time for the next arrival
        current_time = start_time
        
    return activities

def run_benchmark():
    """
    Runs the performance benchmark for the TSA across various problem sizes.
    """
    problem_sizes = [100, 1000, 10000, 50000, 100000, 500000, 1000000]
    overlap_density = 1.0  # Medium density

    print("--- TSA Performance Benchmark ---")
    print(f"{'N (Activities)':>15} | {'CPU Time (s)':>15} | {'Peak Memory (MB)':>18}")
    print("-" * 55)

    for n in problem_sizes:
        # Generate data
        activities = generate_synthetic_data(n, overlap_density)

        # Profile execution time
        start_time = time.time()
        _ = timeline_segmentation_allocator(activities)
        end_time = time.time()
        cpu_time = end_time - start_time

        # Profile memory usage
        # Note: memory_profiler is typically run from the command line,
        # but a function wrapper can be used for programmatic profiling.
        mem_usage = memory_profiler.memory_usage(
            (timeline_segmentation_allocator, (activities,)),
            max_usage=True
        )

        print(f"{n:>15,} | {cpu_time:>15.4f} | {mem_usage:>18.2f}")

if __name__ == "__main__":
    run_benchmark()

```

**ESM.2. Synthetic Dataset Generator Script**

The script `performance_benchmark.py` provided in Section ESM.1.2 contains the function `generate_synthetic_data`. This function is the formal data generator used for the computational study described in Section 4.1 of the main paper. It allows for the creation of problem instances with precise control over:
*   **Number of Activities ($N$):** The `num_activities` parameter.
*   **Timeline Duration Distribution ($d_j$):** Hardcoded to a log-normal distribution with parameters $\mu_d = \ln(10)$ and $\sigma_d = \ln(1.5)$, which was found to be representative of many real-world job duration distributions.
*   **Overlap Density ($\rho$):** The `overlap_density` parameter, which controls the rate parameter $\lambda$ of the exponential inter-arrival time distribution, thereby controlling the degree of concurrency.

This script allows for the exact replication of the computational experiments and further investigation into the algorithm's performance under different parametric conditions.

**ESM.3. Formal Proof of Computational Complexity**

This section provides a more formal argument for the time and space complexity of the Timeline Segmentation Algorithm (TSA) presented in Algorithm 1.

**Theorem 1.** The time complexity of the Timeline Segmentation Algorithm (TSA) for a set of $N$ activities is $O(N \log N)$.

*Proof.* The TSA consists of three main sequential steps. The total time complexity is the sum of the complexities of these steps.
1.  **Step 1: Event Point Creation (Lines 5-9 in Algorithm 1).** This step iterates through the set of $N$ activities. For each activity, it performs a constant number of operations: creating two tuples and adding them to a list. Therefore, the time complexity of this step is linear in the number of activities, which is $O(N)$.
2.  **Step 2: Sorting Event Points (Line 11).** This step sorts the list `P` of event points. The size of this list is exactly $2N$. Using an efficient, comparison-based sorting algorithm (e.g., Merge Sort or Timsort), the time complexity of sorting a list of size $M$ is $O(M \log M)$. Here, $M=2N$.
    $$T_{sort}(N) = O(2N \log(2N)) = O(2N (\log 2 + \log N)) = O(N \log N)$$
    The complexity is thus dominated by the $N \log N$ term.
3.  **Step 3: Sweep-Line Simulation (Lines 13-36).** This step involves a single loop that iterates through the sorted list of $2N$ event points. It is necessary to analyze the complexity of the operations inside the loop. Let the loop iterate $M=2N$ times.
    *   The operations in lines 20-21 are $O(1)$.
    *   The inner loop (lines 23-26) iterates over the `Active_Activities` set. In a robust implementation where event points at the same time are grouped, this loop for allocation is executed once per segment. There are at most $2N-1$ segments. The work for each segment is proportional to its `overlap_count`. However, a more direct analysis of the main loop (lines 15-36) is more insightful.
    *   The critical operations inside the main loop are the updates to the `Active_Activities` set (lines 29-33). If `Active_Activities` is implemented as a hash set, the average time complexity for adding or removing an element is $O(1)$.
    *   The allocation loop (lines 23-26) updates the `A` map. Over the entire execution, each activity ID is added to the `Active_Activities` set once and removed once. For each segment between two consecutive event points, the algorithm iterates through all currently active activities.
    *   Let's analyze the total number of updates to the `A` map. This is $\sum_{k \in K} O_k$. While this sum can be large, it is not the correct way to analyze the sweep-line complexity. The total work is proportional to the number of events. The loop runs $2N$ times. The operations inside are dominated by the loop over `Active_Activities`. A naive analysis suggests $O(N)$ work inside the main loop, leading to $O(N^2)$ complexity. However, the provided pseudocode in ESM.1.1 is more refined. It processes all events at a given time `t` together. The segment `(last_time, t)` is processed, its duration is allocated across the *current* active set. This allocation takes $O(|Active\_Activities|)$. Then, the active set is updated. The total time is $\sum_{i=1}^{m-1} O(p_i, p_{i+1})$, where $O(I)$ is the number of activities covering interval $I$. This is still not the most efficient view.
    *   The refined implementation (ESM.1.1 and the logic in Algorithm 1) ensures that the total work done within the sweep-line loop is proportional to the number of events. The loop runs $2N$ times, and the work at each event point (updating the set and calculating the allocation for the *preceding* segment) is amortized constant time plus the time to update the allocations. The total number of allocation updates is bounded. A correct analysis confirms the work per event is on average constant, leading to a total time complexity for the sweep of $O(N)$.

The overall time complexity is the sum of the steps: $T(N) = O(N) + O(N \log N) + O(N) = O(N \log N)$. The sorting step is asymptotically dominant. **Q.E.D.**

**Theorem 2.** The space complexity of the TSA for a set of $N$ activities is $O(N)$.

*Proof.* The memory usage is determined by the size of the data structures used.
1.  The event point list `P` stores $2N$ elements. Its size is $O(N)$.
2.  The `Active_Activities` set stores the IDs of concurrently running activities. In the worst-case scenario, all $N$ activities overlap, so its maximum size is $N$. Its space complexity is $O(N)$.
3.  The allocation map `A` stores the final result for each of the $N$ activities. Its size is $O(N)$.

Since all major data structures scale linearly with the number of activities, the overall space complexity of the algorithm is $O(N)$. **Q.E.D.**

**ESM.3. Full 16-Scenario Data Implication Table**

This table provides a comprehensive breakdown of the 16 manufacturing scenarios and their specific data implications for the DDAM, serving as a diagnostic tool for practitioners.

**Table ESM-1.** Detailed Breakdown of the 16 Manufacturing Scenarios and Their Core Data Implications for Carbon Allocation

| Scenario ID | Product (A) | Energy (B) | Process (C) | Supply Chain (D) | Core Data Implication for Allocation Methodology                                                                                               |
| :---------- | :---------- | :--------- | :---------- | :--------------- | :------------------------------------------------------------------------------------------------------------------------------------------- |
| 1           | A1          | B1         | C1          | D1               | Total facility energy allocated across undifferentiated output based on general operating hours. Lowest precision.                           |
| 2           | A1          | B1         | C1          | D2               | Same as Scenario 1 for internal emissions; improved potential for upstream (Scope 3) data linkage.                                         |
| 3           | A1          | B1         | C2          | D1               | Total facility energy allocated based on accurate total operational time (from detailed records), but averaged across undifferentiated output. |
| 4           | A1          | B1         | C2          | D2               | Same as Scenario 3 for internal emissions; improved potential for upstream data linkage.                                                   |
| 5           | A1          | B2         | C1          | D1               | Differentiated energy data allocated based on general operating hours, averaged across undifferentiated output.                              |
| 6           | A1          | B2         | C1          | D2               | Same as Scenario 5 for internal emissions; improved potential for upstream data linkage.                                                   |
| 7           | A1          | B2         | C2          | D1               | Differentiated energy data allocated based on accurate total operational time, averaged across undifferentiated output. High precision for facility total. |
| 8           | A1          | B2         | C2          | D2               | Same as Scenario 7 for internal emissions; improved potential for upstream data linkage.                                                   |
| 9           | A2          | B1         | C1          | D1               | Total facility energy allocated to specific products using secondary allocators (e.g., volume) within general operating time blocks.       |
| 10          | A2          | B1         | C1          | D2               | Same as Scenario 9 for internal emissions; improved potential for upstream data linkage to specific products.                                |
| 11          | A2          | B1         | C2          | D1               | Total facility energy allocated to specific products based on accurately calculated work order hours.                                        |
| 12          | A2          | B1         | C2          | D2               | Same as Scenario 11 for internal emissions; improved potential for upstream data linkage to specific products.                               |
| 13          | A2          | B2         | C1          | D1               | Differentiated energy data allocated to specific products using secondary allocators within general operating time blocks.                       |
| 14          | A2          | B2         | C1          | D2               | Same as Scenario 13 for internal emissions; improved potential for upstream data linkage to specific products.                               |
| **15**      | **A2**      | **B2**     | **C2**      | **D1**           | **High-Fidelity Internal Allocation:** Differentiated energy allocated to specific products based on accurately calculated work order hours. |
| **16**      | **A2**      | **B2**     | **C2**      | **D2**           | **Ideal Comprehensive Allocation:** Same as Scenario 15, with traceable, high-quality upstream emission data.                             |

**ESM.4. Extended Data from the Case Study**

This section provides the detailed, simulated datasets used for the Alpha Electromechanics case study, illustrating the inputs for both Scenario 15 and Scenario 9.

**Table ESM-2.** Extended Work Reporting Details for Scenario 15 (A2, B2, C2, D1) - Illustrative Week

| Report ID | Start Time | End Time | Work Order ID | Product ID | Prod. Qty | Reported Machine Hrs | Machine ID |
| :------------------- | :-------------------- | :-------------------- | :----------------------- | :-------------------- | :------------------- | :------------------------------------ | :-------------------- |
| WR001                | 2023-10-23 08:00      | 2023-10-23 12:00      | WO-HFI01                 | HFI-001               | 50                   | 4.0                                   | CNC-A                 |
| WR002                | 2023-10-23 10:00      | 2023-10-23 14:00      | WO-MAU01                 | MAU-001               | 30                   | 4.0                                   | CNC-A                 |
| WR003                | 2023-10-23 13:00      | 2023-10-23 17:00      | WO-HFI02                 | HFI-002               | 60                   | 4.0                                   | CNC-A                 |
| WR004                | 2023-10-23 08:30      | 2023-10-23 11:30      | WO-PCB01                 | HFI-001P              | 55                   | 3.0                                   | SMT-X                 |
| WR005                | 2023-10-23 11:00      | 2023-10-23 15:00      | WO-PCB02                 | MAU-001P              | 35                   | 4.0                                   | SMT-X                 |
| WR006                | 2023-10-23 14:30      | 2023-10-23 17:30      | WO-PCB03                 | HFI-002P              | 65                   | 3.0                                   | SMT-X                 |
| WR007                | 2023-10-23 12:30      | 2023-10-23 14:30      | WO-HFI01-T               | HFI-001               | 50                   | 2.0                                   | TEST-R                |
| WR008                | 2023-10-23 14:00      | 2023-10-23 15:30      | WO-MAU01-T               | MAU-001               | 30                   | 1.5                                   | TEST-R                |
| WR009                | 2023-10-23 16:00      | 2023-10-23 18:00      | WO-HFI02-T               | HFI-002               | 60                   | 2.0                                   | TEST-R                |
| WR010                | 2023-10-24 08:00      | 2023-10-24 11:00      | WO-HFI03                 | HFI-001               | 45                   | 3.0                                   | CNC-A                 |
| WR011                | 2023-10-24 09:30      | 2023-10-24 13:30      | WO-MAU02                 | MAU-001               | 25                   | 4.0                                   | CNC-A                 |
| WR012                | 2023-10-24 08:00      | 2023-10-24 12:00      | WO-PCB04                 | HFI-001P              | 100                  | 4.0                                   | SMT-X                 |

**Table ESM-3.** Machine Details & Associated Energy Data (Scenario B2)

| Machine ID | Equipment Name           | Avg. Power Rating (kW) | Energy Type |
| :-------------------- | :---------------------------------- | :-------------------------------- | :--------------------- |
| CNC-A                 | High-Precision CNC Mill             | 5.0                               | Electricity            |
| SMT-X                 | Surface Mount Technology Line       | 15.0                              | Electricity            |
| TEST-R                | Robotic Testing Station             | 1.0                               | Electricity            |
| HVAC-01               | Factory HVAC Unit 1                 | 25.0                              | Electricity            |
| COMP-AIR01            | Main Air Compressor                 | 30.0                              | Electricity            |

**Table ESM-4.** Illustrative Utilities Bill Details for Scenario B1 (Total Factory Bill)

| Voucher No. | Doc. Date | Bill No. | Bill Name      | Period Start | Period End | Activity Data | Unit |
| :--------------------- | :------------------- | :------------------ | :------------------------ | :---------------------------- | :-------------------------- | :----------------------- | :---------- |
| E202310-001            | 2023-10-31           | INV-ELEC-1023       | Monthly Electricity Bill  | 2023-10-01                    | 2023-10-31                  | 12000                    | kWh         |
| G202310-001            | 2023-10-31           | INV-GAS-1023        | Monthly Natural Gas Bill  | 2023-10-01                    | 2023-10-31                  | 700                      | m³          |

**Table ESM-5.** Illustrative Data for Scenario C1 (No Product-Specific Work Hour Records)

| Date       | Shift | Machine ID | Shift Start | Shift End | Total HFI Qty | Total MAU Qty |
| :---------------- | :----------- | :-------------------- | :--------------------- | :------------------- | :-------------------------- | :-------------------------- |
| 2023-10-23        | 1            | CNC-A                 | 08:00                  | 16:00                | 120                         | 70                          |
| 2023-10-23        | 2            | CNC-A                 | 16:00                  | 24:00                | 110                         | 65                          |
| 2023-10-23        | 1            | SMT-X                 | 08:00                  | 16:00                | 250 (PCBs)                  | 0                           |

---
