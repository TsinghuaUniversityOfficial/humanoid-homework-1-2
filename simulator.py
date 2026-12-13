#!/usr/bin/env python3
"""课程机器人一维移动、障碍物停车和低电量停机。"""

import argparse
import math
import random
import time


STEP_SECONDS = 1.0
SPEED = 1.5  # m/s
NOISE_METERS = 0.1
INITIAL_BATTERY = 160.0  # 保留课例数值，作为教学模拟量
BATTERY_COST = 5.0       # 每步下降的百分点
LOW_BATTERY = 20.0
DEFAULT_OBSTACLE_POS = 10.0  # m


def obstacle_position(value):
    try:
        position = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError("障碍物位置必须为非负有限数值") from error
    if not math.isfinite(position) or position < 0:
        raise ValueError("障碍物位置必须为非负有限数值")
    return position


def parse_args(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--seed", type=int, help="设置随机种子以复现同一组位移")
    obstacle = parser.add_mutually_exclusive_group()
    obstacle.add_argument(
        "--obstacle-pos", type=obstacle_position, metavar="METERS",
        help=f"设置障碍物位置，单位为米（默认 {DEFAULT_OBSTACLE_POS:g}）",
    )
    obstacle.add_argument(
        "--no-obstacle", dest="obstacle_pos", action="store_const", const=None,
        help="关闭障碍物，复现低电量停机",
    )
    parser.set_defaults(obstacle_pos=DEFAULT_OBSTACLE_POS)
    return parser.parse_args()


class Robot:
    def __init__(self, seed=None, obstacle_pos=DEFAULT_OBSTACLE_POS):
        self.name = "robot_1"
        self.random = random.Random(seed)
        self.position = 0.0
        self.battery = INITIAL_BATTERY
        self.steps = 0
        self.obstacle_pos = None if obstacle_pos is None else obstacle_position(obstacle_pos)
        self.stop_reason = None

    @property
    def running(self):
        return self.stop_reason is None

    def boot_messages(self):
        messages = self.name, f"[{self.name}] System booting"
        if self.obstacle_pos is not None:
            messages += (f"Obstacle configured at {self.obstacle_pos:.2f} m",)
        return messages

    def step(self):
        if not self.running:
            return ()
        if self.battery < LOW_BATTERY:
            self.stop_reason = "low_battery"
            return "Low battery! System shutdown", "System shutdown"

        noise = self.random.uniform(-NOISE_METERS, NOISE_METERS)
        displacement = SPEED * STEP_SECONDS + noise
        next_position = self.position + displacement
        # 先检测本步的整段路径，再更新位置、电量和步数。
        if self.obstacle_pos is not None and self.position <= self.obstacle_pos <= next_position:
            self.stop_reason = "obstacle"
            return (
                f"WARNING: Obstacle at {self.obstacle_pos:.2f} m | "
                f"Pos: {self.position:.2f} m | Next: {next_position:.2f} m",
                "Obstacle detected. Robot stopped.",
                "System shutdown",
            )

        self.position = next_position
        self.battery -= BATTERY_COST
        self.steps += 1
        return (f"Status: Moving | Pos: {self.position:.2f} m | Battery: {self.battery:.1f}%",)


def main():
    args = parse_args(__doc__)
    robot = Robot(args.seed, args.obstacle_pos)

    for message in robot.boot_messages():
        print(message, flush=True)
    while robot.running:
        for message in robot.step():
            print(message, flush=True)
        if robot.running:
            time.sleep(STEP_SECONDS)


if __name__ == "__main__":
    main()
