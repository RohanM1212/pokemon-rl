from collections import Counter, defaultdict

import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.env_checker import check_env

from environment import PokemonBattleEnv


SEED = 42
TRAIN_TIMESTEPS = 100_000
EVAL_BATTLES = 500

MOVE_NAMES = [
    "Normal Recoil",
    "Water",
    "Electric",
    "Grass Drain",
]


def evaluate_model(model, version):
    env = PokemonBattleEnv(
        use_live_memory=False,
        reward_version=version
    )

    wins = 0
    total_turns = 0
    total_hp = 0
    total_hp_percent = 0

    move_counts = defaultdict(Counter)

    for battle in range(EVAL_BATTLES):
        obs, _ = env.reset(seed=10_000 + battle)
        enemy_type = env.enemy_type

        terminated = False
        truncated = False

        while not (terminated or truncated):
            action, _ = model.predict(
                obs,
                deterministic=True
            )
            action = int(action)

            move_counts[enemy_type][action] += 1

            obs, reward, terminated, truncated, _ = env.step(action)

        if env.enemy_hp <= 0 and env.player_hp > 0:
            wins += 1

        total_turns += env.turn_count
        total_hp += env.player_hp
        total_hp_percent += (
            env.player_hp / max(env.player_max_hp, 1)
        )

    print(f"\n===== VERSION {version}: EVALUATION =====")
    print(f"Battles:       {EVAL_BATTLES}")
    print(f"Win rate:      {wins / EVAL_BATTLES:.2%}")
    print(f"Average turns: {total_turns / EVAL_BATTLES:.2f}")
    print(f"Average HP:    {total_hp / EVAL_BATTLES:.2f}")
    print(f"Average HP %: {total_hp_percent / EVAL_BATTLES:.2%}")

    print("\nMove selection by enemy type:")

    for enemy_type in sorted(move_counts):
        counts = move_counts[enemy_type]
        total = sum(counts.values())

        print(f"\n  Against {enemy_type} ({total} turns):")

        for action, name in enumerate(MOVE_NAMES):
            count = counts[action]
            print(f"    {name:15s} {count / total:6.2%} ({count})")

    env.close()


def main():
    check_env_instance = PokemonBattleEnv(
        use_live_memory=False,
        reward_version=1
    )

    check_env(check_env_instance)
    check_env_instance.close()
    print("Environment check passed.")

    for version in range(1, 5):
        print(f"\n===== TRAINING VERSION {version} =====")

        env = PokemonBattleEnv(
            use_live_memory=False,
            reward_version=version
        )

        model = PPO(
            "MlpPolicy",
            env,
            seed=SEED,
            verbose=0,
            tensorboard_log="./logs/"
        )

        model.learn(
            total_timesteps=TRAIN_TIMESTEPS,
            tb_log_name=f"reward_v{version}"
        )

        model.save(f"models/pokemon_battle_agent_v{version}")
        print(f"Saved model v{version}.")

        evaluate_model(model, version)
        env.close()


if __name__ == "__main__":
    main()
