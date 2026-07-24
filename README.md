# MKMCXX Automated Simulation and Data Processing Pipeline

This repository contains a set of automated scripts written in **Bash** (`generate_MKM_diff_T_P.sh`) and **Python** (`TOF_data_arranger.py`) designed to run microkinetic modeling simulations using **MKMCXX**, organize the resulting directories by temperature and pressure, and extract/process performance data (Turnover Frequency - TOF) for all gas-phase species.

---

## Repository Structure & Prerequisites

Before running the workflow, ensure you have:
* The `mkmcxx` executable compiled and placed in `bin/` (e.g., `bin/mkmcxx`).
* Input template files named in the format `input_T.0.mkm` (e.g., `input_800.0.mkm`, `input_850.0.mkm`, etc.) in the root directory.

---

## Script 1: Automated Simulation Runner (`generate_MKM_diff_T_P.sh`)

### How it Works
1. Iterates over a predefined list of temperatures (from 800 K to 1200 K) and pressures (1 bar to 100 bar).
2. Dynamically loads the corresponding temperature template (`input_T.0.mkm`).
3. Replaces placeholder variables (such as `PRESSURE_VAR`) with the specific pressure value using `sed`.
4. Executes the simulation temporarily via absolute paths to ensure the binary is correctly located regardless of execution depth.
5. Once all pressure calculations for a given temperature are completed, it creates a clean directory named after the temperature value and safely moves all corresponding pressure subdirectories inside it.

### Required Inputs
* **Templates**: `input_T.0.mkm` files located in the root directory containing the proper configuration and a `PRESSURE_VAR` placeholder.
* **Executable**: `bin/mkmcxx`.

### Outputs
* A structured directory tree organized by temperature and pressure:
  ```text
  temperature/
  └── pressure/
      ├── input.dat
      ├── log.txt
      └── SEQUENCERUN.../
          └── derivatives.dat


## Script 2: Data Extraction & Processing (`TOF_data_arranger.py`)

### How it Works
1. Automatically reads an available template file to parse the species definitions, identifying all gas-phase species where `inSite = 0`.
2. Traverses the directory hierarchy (`temperature/pressure/SEQUENCERUN.../derivatives.dat`).
3. Parses the header row of each `derivatives.dat` file to dynamically locate the correct column index for each gas-phase species.
4. Extracts the final simulation value (TOF) from the last line of the data file.
5. Formats and organizes the results into tab-separated records.

### Required Inputs
* The generated folder structure from Script 1 (`temperature/pressure/.../derivatives.dat`).
* At least one `input_T.0.mkm` template file to automatically detect gas-phase species.

### Outputs
* Individual `.dat` files for each detected gas-phase species (e.g., `H2.dat`, `CH4.dat`, `C2H4.dat`).
* Each output file contains tab-separated columns structured as:
  ```text
  Pressure    Temperature    TOF
