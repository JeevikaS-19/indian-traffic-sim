import os
import sys
import traci

# Make sure SUMO_HOME's tools folder is on the path (needed for some traci internals)
if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("Please set the SUMO_HOME environment variable")

# Command to launch SUMO with your existing config
# Use "sumo-gui" to watch it, or "sumo" for no GUI (faster, headless)
sumo_cmd = ["sumo-gui", "-c", "simple.sumocfg"]

# Start the connection
traci.start(sumo_cmd)

step = 0
while step < 200:
    traci.simulationStep()  # advance the simulation by one step

    vehicle_ids = traci.vehicle.getIDList()  # all vehicles currently in the sim

    if vehicle_ids:
        # just look at the first vehicle in the list as a test
        vid = vehicle_ids[0]
        speed = traci.vehicle.getSpeed(vid)
        pos = traci.vehicle.getPosition(vid)
        lane = traci.vehicle.getLaneID(vid)
        print(f"Step {step} | Vehicle {vid} | Speed: {speed:.2f} m/s | Pos: {pos} | Lane: {lane}")

    step += 1

traci.close()
print("Simulation ended, TraCI connection closed.")