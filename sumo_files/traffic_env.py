import os
import sys
import numpy as np
import gymnasium as gym
from gymnasium import spaces
import traci
import random

if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("Please set the SUMO_HOME environment variable")


class TrafficEnv(gym.Env):
    def __init__(self, gui=False):
        super().__init__()

        self.sumo_cmd = ["sumo-gui" if gui else "sumo", "-c", "junction.sumocfg",
                          "--random", "--no-step-log", "true", "--no-warnings", "true"]
        self.ego_id = "ego_car"
        self.ego_spawned = False
        self.max_steps = 1200
        self.current_step = 0
        self.num_lanes = 4  # matches your simple.edg.xml numLanes

        self.action_space = spaces.MultiDiscrete([3, 4])
        # steering -> 0=left, 1=maintain, 2=right
        # speed    -> 0=decelerate, 1=maintain, 2=accelerate, 3=halt

        self.observation_space = spaces.Box(
            low=np.array([0, 0] + [0, -30]*6, dtype=np.float32),
            high=np.array([30, 3] + [1000, 30]*6, dtype=np.float32),
            dtype=np.float32
        )
        self.observation_space = spaces.Box(
        low=np.array([0, 0] + [0, -30]*6 + [0, 0], dtype=np.float32),
        high=np.array([30, 3] + [1000, 30]*6 + [3, 1000], dtype=np.float32),
        dtype=np.float32
        )
        self.possible_routes = [
            "route_n_straight", "route_n_right", "route_n_left", "route_n_uturn",
            "route_s_straight", "route_s_right", "route_s_left"
            ]
        

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        try:
            traci.close()
        except Exception:
            pass

        traci.start(self.sumo_cmd)
        self.current_step = 0
        self.ego_spawned = False

        for _ in range(30):
            traci.simulationStep()

        chosen_route = random.choice(self.possible_routes)
        traci.vehicle.add(
            vehID=self.ego_id, routeID=chosen_route, typeID="chaotic",
            depart="now", departLane="best", departPos="base", departSpeed="max"
        )
        traci.vehicle.setColor(self.ego_id, (255, 0, 0, 255))

        for _ in range(20):
            traci.simulationStep()
            if self.ego_id in traci.vehicle.getIDList():
                self.ego_spawned = True
                break

        obs = self._get_obs()
        return obs, {}

    def step(self, action):
        self.current_step += 1
        steer_action, speed_action = action

        if self.ego_id in traci.vehicle.getIDList():
            current_speed = traci.vehicle.getSpeed(self.ego_id)
            current_lane = traci.vehicle.getLaneIndex(self.ego_id)

            if speed_action == 0:
                new_speed = max(0, current_speed - 2.0)
            elif speed_action == 2:
                new_speed = min(20, current_speed + 2.0)
            elif speed_action == 3:
                new_speed = max(0, current_speed - 6.0)
            else:
                new_speed = current_speed
            traci.vehicle.setSpeed(self.ego_id, new_speed)

            if steer_action == 0 and current_lane > 0:
                traci.vehicle.changeLaneRelative(self.ego_id, -1, 5.0)
            elif steer_action == 2 and current_lane < self.num_lanes - 1:
                traci.vehicle.changeLaneRelative(self.ego_id, 1, 5.0)

        traci.simulationStep()

        obs = self._get_obs()
        reward, terminated = self._compute_reward(steer_action)
        truncated = self.current_step >= self.max_steps
        return obs, reward, terminated, truncated, {}
    def _get_maneuver_info(self):
        if self.ego_id not in traci.vehicle.getIDList():
            return 0.0, 1000.0

        links = traci.vehicle.getNextLinks(self.ego_id)
        if not links:
            return 0.0, 1000.0

        direction_code = links[0][6]
        

        maneuver_map = {'s': 0, 'r': 1, 'R': 1, 'l': 2, 'L': 2, 't': 3}
        next_maneuver = maneuver_map.get(direction_code, 0)

        lane_id = traci.vehicle.getLaneID(self.ego_id)
        lane_length = traci.lane.getLength(lane_id)
        pos_on_lane = traci.vehicle.getLanePosition(self.ego_id)
        dist_to_junction = lane_length - pos_on_lane

        return float(next_maneuver), float(dist_to_junction)
    def _get_obs(self):
        if self.ego_id is None or self.ego_id not in traci.vehicle.getIDList():
            return np.array([0, 0] + [1000, 0]*6 + [0, 1000], dtype=np.float32)

        self_speed = traci.vehicle.getSpeed(self.ego_id)
        self_lane = traci.vehicle.getLaneIndex(self.ego_id)

        def get_pair(result_list, is_front):
            if not result_list or result_list[0][0] == '':
                return 1000.0, 0.0
            other_id, dist = result_list[0]
            other_speed = traci.vehicle.getSpeed(other_id)
            relspeed = (self_speed - other_speed) if is_front else (other_speed - self_speed)
            return dist, relspeed

        leader = traci.vehicle.getLeader(self.ego_id, 100)
        if leader is None:
            same_front = (1000.0, 0.0)
        else:
            other_id, dist = leader
            same_front = (dist, self_speed - traci.vehicle.getSpeed(other_id))

        follower = traci.vehicle.getFollower(self.ego_id, 100)
        if follower is None or follower[0] == '':
            same_back = (1000.0, 0.0)
        else:
            other_id, dist = follower
            same_back = (dist, traci.vehicle.getSpeed(other_id) - self_speed)

        left_front = get_pair(traci.vehicle.getLeftLeaders(self.ego_id), True)
        left_back  = get_pair(traci.vehicle.getLeftFollowers(self.ego_id), False)
        right_front = get_pair(traci.vehicle.getRightLeaders(self.ego_id), True)
        right_back  = get_pair(traci.vehicle.getRightFollowers(self.ego_id), False)

        next_maneuver, dist_to_junction = self._get_maneuver_info()

        return np.array([
            self_speed, self_lane,
            *same_front, *same_back,
            *left_front, *left_back,
            *right_front, *right_back,
            next_maneuver, dist_to_junction
        ], dtype=np.float32)

    def _compute_reward(self, steer_action):
        if self.ego_id not in traci.vehicle.getIDList():
            return (100.0, True) if self.ego_spawned else (0.0, True)

        if self.ego_id in traci.simulation.getCollidingVehiclesIDList():
            return -100.0, True

        speed = traci.vehicle.getSpeed(self.ego_id)
        reward = 0.1 * speed
        if steer_action != 1:
            reward -= 0.5
        return reward, False

    def close(self):
        try:
            traci.close()
        except Exception:
            pass