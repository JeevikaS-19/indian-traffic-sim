# Indian Traffic Simulator — Multi-Agent RL

A solo project simulating chaotic, unstructured Indian traffic conditions using SUMO,
with the eventual goal of training multi-agent reinforcement learning models to
navigate negotiation-heavy scenarios (bidirectional lanes, unstructured junctions,
mixed-discipline driving) inspired by Swaayatt Robots' approach to Level 5 autonomy
in unstructured environments.

## Status
- [x] SUMO installed and verified (v1.27.1)
- [x] Basic 2-lane network built and compiled
- [x] Chaotic vs polite driver behavior parameters tuned
- [x] TraCI-Python connection established (read live vehicle state)
- [ ] TraCI vehicle control (write actions)
- [ ] Custom Gym environment wrapper
- [ ] Single-agent RL baseline (PPO)
- [ ] Multi-agent RL

## Setup
python -m venv venv
venv\Scripts\activate
pip install gymnasium sumolib traci stable-baselines3 torch

Requires SUMO installed separately with `SUMO_HOME` set.

## Structure

indian-traffic-sim/
├── sumo_files/
│   ├── simple.nod.xml
│   ├── simple.edg.xml
│   ├── simple.rou.xml
│   ├── simple.net.xml
│   ├── simple.sumocfg
│   └── traci_test.py
├── venv/          (not tracked)
└── README.md