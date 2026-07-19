from traffic_env import TrafficEnv

env = TrafficEnv(gui=True)
obs, info = env.reset()
print("Initial observation:", obs)

for i in range(50):
    action = env.action_space.sample()  # random action for now
    obs, reward, terminated, truncated, info = env.step(action)
    print(f"Step {i} | action={action} | obs={obs} | reward={reward:.2f}")

    if terminated or truncated:
        print("Episode ended")
        break

env.close()