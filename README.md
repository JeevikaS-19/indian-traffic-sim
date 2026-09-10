# SUMO Traffic Sim — Multi-Agent RL (Baseline)

A solo project learning multi-agent reinforcement learning fundamentals using SUMO, 
as a starting point toward eventually simulating chaotic, unstructured Indian traffic
conditions and negotiation-heavy scenarios (bidirectional lanes, unstructured junctions,
mixed-discipline driving), inspired by Swaayatt Robots' approach to Level 5 autonomy in
unstructured environments.

This build is a working RL learning baseline, not yet a simulation of actual Indian
traffic. That's the direction the project is headed once the core RL pipeline is solid.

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
```bash
python -m venv venv
venv\Scripts\activate
pip install gymnasium sumolib traci stable-baselines3 torch
```

Requires SUMO installed separately with `SUMO_HOME` set.

## Structure

```
sumo-traffic-sim/
├── sumo_files/
│   ├── simple.nod.xml
│   ├── simple.edg.xml
│   ├── simple.rou.xml
│   ├── simple.net.xml
│   ├── simple.sumocfg
│   └── traci_test.py
├── venv/          (not tracked)
└── README.md
```
