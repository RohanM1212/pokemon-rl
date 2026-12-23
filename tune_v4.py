from stable_baselines3 import PPO

from environment import PokemonBattleEnv
from train import SEED, TRAIN_TIMESTEPS, evaluate_model


SPEED_WEIGHTS = [0.02, 0.03, 0.04, 0.05]


def main():
    for weight in SPEED_WEIGHTS:
        print(f"\n########## SPEED WEIGHT {weight} ##########")

        env = PokemonBattleEnv(
            use_live_memory=False,
            reward_version=4,
            speed_weight=weight
        )

        model = PPO("MlpPolicy", env, seed=SEED, verbose=0)
        model.learn(total_timesteps=TRAIN_TIMESTEPS)
        model.save(f"models/v4_speed_{round(weight * 100):02d}")

        evaluate_model(model, 4)
        env.close()


if __name__ == "__main__":
    main()
