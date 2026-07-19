from stable_baselines3 import PPO
from traffic_env import TrafficEnv

env = TrafficEnv(gui=True)
model = PPO.load("ppo_traffic_v1")

n_episodes = 10
results = []

for ep in range(n_episodes):
    obs, info = env.reset()
    total_reward = 0
    episode_ended = False

    for i in range(1200):  # match max_steps in traffic_env.py
        action, _states = model.predict(obs, deterministic=True)
        obs, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        if terminated or truncated:
            outcome = "SUCCESS" if reward >= 1.0 else ("CRASH" if reward <= -5 else "TIMEOUT")
            print(f"Episode {ep+1}: ended at step {i}, total_reward={total_reward:.2f}, outcome={outcome}")
            results.append(outcome)
            episode_ended = True
            break

    if not episode_ended:
        print(f"Episode {ep+1}: did NOT terminate within 1200 steps (loop exhausted)")
        results.append("STUCK")

env.close()

print("\nSummary:")
print(f"Success: {results.count('SUCCESS')}/{n_episodes}")
print(f"Crash:   {results.count('CRASH')}/{n_episodes}")
print(f"Timeout: {results.count('TIMEOUT')}/{n_episodes}")
print(f"Stuck:   {results.count('STUCK')}/{n_episodes}")