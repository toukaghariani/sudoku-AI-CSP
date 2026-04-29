# Sudoku Solver: CSP and Backtracking Implementation

A technical implementation of a Sudoku solver using Artificial Intelligence techniques, specifically designed to demonstrate the application of Constraint Satisfaction Problems (CSP) and optimized search algorithms.

## Project Overview

This repository contains a complete Sudoku application that models the puzzle as a Constraint Satisfaction Problem. The system utilizes a combination of backtracking search and advanced heuristics to achieve efficient resolution of grids, ranging from simple to expert levels.

### Core Features
* **Inference Engine**: Employs backtracking search enhanced with domain-specific heuristics.
* **Graphical User Interface**: A functional interface built with Tkinter for grid management and real-time visualization of the solving process.
* **Analytical Tools**: Includes a performance comparison module to evaluate the efficiency of different algorithmic approaches.
* **Constraint Validation**: Real-time detection of conflicts and grid integrity verification.
* **Multithreaded Execution**: Ensures a responsive user interface by executing the solver in a dedicated background thread.

## Technical Implementation

### Constraint Satisfaction Problem (CSP) Model
The Sudoku puzzle is formally modeled as a triplet (X, D, C):
* **Variables (X)**: Represented by the 81 cells of the 9x9 grid.
* **Domains (D)**: The set of possible integers {1, ..., 9} for each variable, dynamically pruned during search.
* **Constraints (C)**: 27 "all-different" constraints ensuring uniqueness across every row, column, and 3x3 sub-grid.

### Algorithmic Optimization
The solver integrates several optimization techniques to minimize the search space:
* **Backtracking Search**: The fundamental depth-first search algorithm used for exploring potential solutions.
* **Minimum Remaining Values (MRV)**: An ordering heuristic that selects the variable with the most restricted domain first.
* **Least Constraining Value (LCV)**: A value-ordering heuristic that prioritizes values which leave the maximum flexibility for neighboring variables.
* **Forward Checking (FC)**: A look-ahead technique that propagates constraints to neighboring variables, enabling early detection of dead-ends.

## System Architecture

The application is structured into four primary modules:

| Module | Component | Responsibility |
| :--- | :--- | :--- |
| **Logic Layer** | `SudokuGrid` | Manages state representation and grid persistence. |
| **Solver Layer** | `CSPSolver` | Executes the inference logic and heuristic calculations. |
| **Helper Layer** | `conflits` | Performs real-time conflict analysis and visual feedback logic. |
| **Application Layer** | `SudokuApp` | Orchestrates the GUI, user interactions, and thread management. |

## Installation and Usage

### Requirements
* Python 3.x
* Tkinter (standard Python library)

### Execution
1. Clone the repository:
   ```bash
   git clone https://github.com/toukaghariani/sudoku-AI-CSP.git
   cd sudoku-AI-CSP
   ```
2. Launch the application:
   ```bash
   python Sudoko/interface.py
   ```

## Performance Evaluation

| Metric | Basic Backtracking | Optimized CSP Solver |
| :--- | :--- | :--- |
| **Search Strategy** | Naive depth-first search | Heuristic-driven informed search |
| **Efficiency** | Susceptible to exponential growth | Significant reduction in search space |
| **Conflict Resolution** | Reactive backtracking | Proactive pruning via Forward Checking |

---
*Faculty of Sciences of Tunis - Department of Computer Science*
*Artificial Intelligence Fundamentals - Academic Year 2025-2026*
