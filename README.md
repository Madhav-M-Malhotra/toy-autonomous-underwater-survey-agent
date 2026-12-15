# Autonomous Underwater Survey Vehicle

A toy Autonomous Underwater Vehicle (AUV) that surveys the sea floor. The vehicle senses the terrain and ocean current of next cell and its current battery level, then chooses whether to keep surveying or to recharge. A Held-Karp planner builds a survey tour using A* to calculate shortest path between survey sites. The tour starts from the home base, visits every survey site in any order, and returns home.

The vehicle moves on a 2-D grid, one tile at a time, north, east, south, or west. Tile terrain are open water, kelp, or reef. Entering open water costs 2 battery, kelp costs 6, and reef cannot be entered. A current halves that cost when the vehicle moves with it, doubles it when the vehicle moves against it, and leaves it unchanged when the vehicle crosses it, so the cost at each tile depends on the direction agent enters it from. Some open-water tiles are the home base (`H`), a charging dock (`C`), or a survey site (`1`–`9`). Recharging at `H` or `C` fills the battery.

The map is read from a text file, so the same program runs on many maps.

## ✨ Key Highlights

* 🧮 **Held-Karp planning**: the order of survey sites is chosen with the Held-Karp algorithm.
* 🔍 **A\* pathfinding**: A* is used to determine the lowest travel cost between sites and the corresponding path.
* 🧪 **Four A\* heuristics**, designed, implemented, and compared four heuristics: Manhattan, Euclidean, Current Optimist, and Reef Aware.
* 🔋 **Reactive charging**: the vehicle leaves the tour to recharge when the battery rules require it, then the remaining sites are planned again.
* 🗺️ **Custom map support**: maps are loaded from text files, allowing users to create and run their own maps. Invalid file contents are detected, with the GUI displaying specific error messages along with the expected structure of the file contents.
* 🖥️ **Interactive GUI**: a graphical interface for selecting default or custom maps, choosing an A* heuristic, and visualizing the agent's tour execution.

## 🧰 Technologies Used

* Python 3.x
* CustomTkinter and Tkinter
* Pillow (PIL)
* Jupyter Notebook for the heuristic comparison

## 🚀 Getting Started

1. **Clone the repository** and open the project folder:

```bash
git clone <repository-url>
cd "Toy Autonomous Underwater Survey Agent"
```

2. **Install dependencies**:

```bash
pip install customtkinter pillow
```

3. **Run the simulation**:

```bash
python main.py
```

4. Choose **Default Map** (`map_main.txt`) or **Browse Custom Map**, pick a heuristic, and press **Run**.
5. **Compare the heuristics** with the notebook kept in this folder, so its imports resolve:

```bash
jupyter notebook experiments.ipynb
```

Expected structure of map file contents:

```
ROWS <no. of rows as int>
COLS <no. of columns as int>
BATTERY <battery capacity as int>
TERRAIN
<no. of lines = no. of rows>
<no. of characters in each line = no. of columns>
<each character represents terrain of the respective tile>
<'H','C','#','~' for home base, charging dock, reef and kelp respectively>
<digits 1-9 represent survey sites and '.' represents open water>
CURRENTS
<no. of lines = no. of rows>
<no. of characters in each line = no. of columns>
<each character represents current in the respective tile>
<'^','>','v','<' for N, E, S, W respectively and '.' for none>
```

## 🧠 Architecture Overview

### 📦 Core Components

* **Map loading** (`extract_map` in `main.py`): reads the file and returns the grid size, a 2-D terrain array, a 2-D current array, and the battery capacity. A file that is out of order, uses an illegal character, or has the wrong dimensions is rejected in the window, with the expected layout shown beside the error.
* `Block`: one object per cell. It stores the terrain, the current, and whether the cell is the home base, a charging station, a survey site, or none of these. On screen the cell is a frame whose color represents the terrain, with a label for the current, `H`, `C`, or the site number.
* `SeaBed`: built from the grid of blocks, the battery capacity, and the reflex and planner agents. `build_environment` lays out the frames, places the submarine image on the home base, and records the charging stations, survey sites, and home base. The **Run** button calls `exe_run` which identifies the heuristic selected through dropdown and calls `SeaBed.run` passing respective heuristic funciton as argument.

### 🔋 Reflex Module

`ausa_reflex` decides when the vehicle should leave the planned tour to charge. It follows three rules:

* Below 25% battery, go to the charger (`H` or `C`) that is cheapest to reach, recharge, and re-plan the remaining tour.
* Between 25% and 40%, if a charger can be reached at a cost of at most 4, leave the survey and drive there.
* Before every move, if the next tile would not leave enough battery to reach a charger, do not take that move. Recharge and re-plan instead.

If the next planned step isn't the home base or a charging station, only then the reflex module checks the rules. When the tour is to continue it returns `None`, otherwise it returns the path to a charger that costs the least battery. That path comes from `cheapest_to_reach_charger`, which searches using A*.

### 🧭 Path Planning Module

`ausa_plan` orders the survey sites with an implementation of the Held-Karp algorithm. The sites, the vehicle’s current cell, and the home base are the nodes. A* supplies the travel cost from one node to another, and Held-Karp uses those costs to choose the order of the tour.

`SeaBed.run` tracks the battery level and the sites still pending. The planner produces a tour. If the reflex module diverts the vehicle, the tour loop stops once a charger is reached, and the planner builds a new tour for the sites that remain. This repeats until the survey is finished. The dropdown and **Run** button stay disabled during the run. When it ends, a completion notice appears and both controls are enabled again.

### 📐 Heuristics

1. **Manhattan**: distance between source and destination in number of blocks.
2. **Euclidean**: straight-line distance, using each block’s row and column as coordinates.
3. **Current Optimist**: if the current on the source block points toward the destination, every block in that direction is assumed to carry the same current. The assumption is not applied in the opposite direction, so the estimate stays admissible.
4. **Reef Aware**: Manhattan distance that accounts for reefs. It is the true minimum number of steps from source to destination, precomputed using a flood-fill-style BFS implementation.

`experiments.ipynb` compares them on the default map in two ways:

* **Time**: Current Optimist turns out to be the quickest, followed by Reef Aware, followed by Manhattan. Euclidean turns out to be the slowest.
* **How informed they are**: when two heuristics are admissible, the one that is at least as large on every pair of tiles is the better estimate. Neither Current Optimist nor Reef Aware turned out to be strictly better than the other. Both turned out to be better than Manhattan and Euclidean, and Manhattan turned out to be better than Euclidean.

## 📸 Screenshots (UI Preview)

| Choose a Map | Browse Custom Map | Error in Map File |
|---|---|---|
| ![Choose a Map](screenshots/MapChoice.png) | ![Browse Custom Map](screenshots/BrowseCustomMap.png) | ![Error in Map File](screenshots/MapError.png) |

| Rendered Map | Tour Visualization | Survey Completion |
|---|---|---|
| ![Rendered Map](screenshots/MapRendered.png) | ![Tour Visualization](screenshots/VisualizingTour.png) | ![Survey Completion](screenshots/SurveyCompleted.png) |

## 📌 Features Snapshot

* 🗺️ Default map or any other map file in the same format
* ⚠️ Invalid maps reported in the window, with the expected file layout
* 🎛️ Choice of Manhattan, Euclidean, Current Optimist, or Reef Aware
* 🚤 Animated survey, with the submarine moving tile by tile
* 🔋 Battery rules applied on the way: early charge, low-battery charge, and a check before each move
* 📊 Timing and admissibility comparison in `experiments.ipynb`

## 🗂️ Folder Structure

```
📁 Toy Autonomous Underwater Survey Agent/
├── main.py                  # Window, map loading, heuristic choice, Run
├── environment.py           # Block, SeaBed, and the animated survey
├── agent_program.py         # Reflex module, path planning, and A*
├── heuristic.py             # Manhattan, Euclidean, Current Optimist, Reef Aware
├── experiments.ipynb        # Comparison of the four heuristics
├── map_main.txt             # Default map
├── asset/
│   └── submarine.png        # Image used to represent the agent
├── screenshots/             # GUI screenshots for the README
├── LICENSE                  # MIT License
└── README.md                # Project documentation (this file)
```
### 📃 License
This project is licensed under the **MIT License** — see [`LICENSE`](./LICENSE) for details.

### 🙌 Acknowledgement
Image used to represent the agent was sourced from flaticon.  
**URL :** https://www.flaticon.com/free-icon/submarine_335014?term=submarine&page=1&position=8&origin=tag&related_id=335014

---

> 📚 _Developed as part of CSE518 Artificial Intelligence course project._
>
> 👨‍💻 **Developer**: Madhav Malhotra
