# Wi-Fi channel selection after a power cut

Code and data for the paper "Wi-Fi Channel Selection after a Power Cut: Throughput Loss in Apartment Buildings and Simple Remedies"
(Rafi U Zaman et al.). After a power cut, all routers of a building start together and select a channel before they can hear each other.
The study measures the loss of speed for 40 homes on the 5 GHz band and compares eight router behaviors.

## Contents
| Folder | What it holds |
|---|---|
| `model/` | `buildings.py`: random buildings, start of the routers, scans, radar checks and channel selection. `indset.cpp`: the air-time model (Section 4 of the paper and `results/Air_time_model_settings.pdf`). |
| `src/` | `apt.cc`: the ns-3.48 program of all runs. `apt-stay.cc`: the same, but clients never leave their router (used to repeat the 34 runs with a home at zero). ns-3 itself is unmodified. |
| `runs/` | One archive per part, one text file per run. `F`: the planned study (2,502 runs). `G`: periodic selection at a random moment (360, added). `extra`: 100 and 50 Mb/s per home, and 25, 50 or 75% of the homes selecting again (1,800, added). `pilot`: the test on 20 other buildings (480). `repaired`: runs with `apt-stay.cc`. |
| `results/` | `paper_tables.txt` and `positions.txt`: the numbers of the paper. `airtime_model.csv`: air-time model, one row per building, behavior and setting. Two result plots of the paper and `Air_time_model_settings.pdf`: the air-time model with further settings. |
| `tools/` | Unpack the runs, make the input file of any run, repeat a run and compare it. |
| `analysis/` | `paper_tables.py`, `paper_figures.py`, and `positions.py` (distribution of the speeds, routers per block and position of the slow homes; made after the results were known). |

A run covers one 80 MHz block of one building. `RESULT` lists the speed of its homes in Mb/s, in the order of the line `homes` (for `extra`: the order given by `make_layout.py`), and `DELAY95` the 95th percentile of the delay in ms.
File names: `building_rule_traffic_block.out`; in `extra` `r<demand>-<rule>-<building>-<block>.out`.
Rules: 0 one by one, 1 least busy block, 2 no radar blocks, 3 random block, 4 start on channels 36-48, 5 periodic in step, 5c periodic random, 6 random wait, 7 second look, p25/p50/p75 share of homes that select again. Blocks are numbered 0 to 5 here and 1 to 6 in the paper.

## Repeat the tables
Needs Python 3 with numpy, scipy and matplotlib. About one minute.
```
tools/unpack.sh
cd analysis
python3 paper_tables.py
python3 paper_figures.py
python3 positions.py
```
The first line of the output confirms that the model selects the same channels as in all the stored runs under heavy use.

## Repeat a run
Get ns-3.48 and configure it: `./ns3 configure --build-profile=optimized --enable-modules=wifi,applications,internet,mobility,propagation`. Then
```
tools/repeat.sh /path/to/ns-3.48 9009 1 evening 1
```
builds the program, repeats the run (building 9009, least busy block, evening case, block 1) and must print `identical to the stored run`. If the program is already built, set `APT` to its path to skip the build. Traffic is `heavy` (200 Mb/s), `100`, `50` or `evening`. This run contains the starved home shown in the paper.
