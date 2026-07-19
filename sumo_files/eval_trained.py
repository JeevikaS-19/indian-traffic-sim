from stable_baselines3 import PPO
from traffic_env import TrafficEnv

env = TrafficEnv(gui=True)
model = PPO.load("ppo_traffic_v1")

obs, info = env.reset()

for i in range(1200):
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = env.step(action)

    if terminated or truncated:
        print(f"Episode ended at step {i}, reward={reward:.2f}")
        break

env.close()