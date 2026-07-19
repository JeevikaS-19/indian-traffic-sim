from stable_baselines3 import PPO
from traffic_env import TrafficEnv

env = TrafficEnv(gui=False)  # headless is much faster for training
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=20000)

model.save("ppo_traffic_v1")
env.close()
print("Training complete, model saved.")