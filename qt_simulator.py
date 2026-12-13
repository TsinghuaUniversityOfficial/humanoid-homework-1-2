#!/usr/bin/env python3
"""使用 PyQt5 可视化机器人移动和障碍物停车。"""

import sys

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QBrush, QColor, QFont, QFontDatabase, QPen
from PyQt5.QtWidgets import (
    QApplication, QGraphicsScene, QGraphicsView, QGridLayout, QHBoxLayout,
    QLabel, QPlainTextEdit, QProgressBar, QPushButton, QVBoxLayout, QWidget,
)

from simulator import DEFAULT_OBSTACLE_POS, INITIAL_BATTERY, Robot, STEP_SECONDS, parse_args


TRACK_START_X = 54
TRACK_END_X = 606
TRACK_Y = 45
MIN_TRACK_DISTANCE = 50.0  # m


class SimulatorWindow(QWidget):
    def __init__(self, seed, obstacle_pos=DEFAULT_OBSTACLE_POS):
        super().__init__()
        self.seed = seed
        self.obstacle_pos = obstacle_pos
        self.track_distance = max(MIN_TRACK_DISTANCE, obstacle_pos or 0.0)
        self.setWindowTitle("课程机器人仿真器 · PyQt5")
        self.resize(760, 440)

        self.timer = QTimer(self)
        self.timer.setInterval(round(STEP_SECONDS * 1000))
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.tick)

        self.state = QLabel()
        self.position = QLabel()
        self.steps = QLabel()
        self.battery_value = QLabel()
        for value in (self.state, self.position, self.steps, self.battery_value):
            font = value.font()
            font.setBold(True)
            value.setFont(font)
        self.battery = QProgressBar()
        self.battery.setRange(0, int(INITIAL_BATTERY))
        self.battery.setTextVisible(False)

        metrics = QGridLayout()
        metrics.addWidget(QLabel("状态"), 0, 0)
        metrics.addWidget(self.state, 1, 0)
        metrics.addWidget(QLabel("位置"), 0, 1)
        metrics.addWidget(self.position, 1, 1)
        metrics.addWidget(QLabel("移动步数"), 0, 2)
        metrics.addWidget(self.steps, 1, 2)
        metrics.addWidget(QLabel("课例电量"), 0, 3)
        metrics.addWidget(self.battery_value, 0, 4, Qt.AlignRight)
        metrics.addWidget(self.battery, 1, 3, 1, 2)
        metrics.setColumnMinimumWidth(0, 100)
        metrics.setColumnMinimumWidth(1, 90)
        metrics.setColumnMinimumWidth(2, 76)
        metrics.setColumnStretch(3, 1)
        metrics.setHorizontalSpacing(22)

        self.track = QGraphicsScene(0, 0, 660, 90, self)
        self.track.setBackgroundBrush(QBrush(QColor("#f2f7fa")))
        tick_pen = QPen(QColor("#526b7a"))
        self.track.addLine(TRACK_START_X, TRACK_Y, TRACK_END_X, TRACK_Y, tick_pen)
        for division in range(6):
            distance = self.track_distance * (division / 5)
            x = self.track_x(distance)
            self.track.addLine(x, TRACK_Y - 5, x, TRACK_Y + 6, tick_pen)
            label = self.track.addSimpleText(f"{distance:g} m")
            label.setPos(x - label.boundingRect().width() / 2, TRACK_Y + 11)

        if obstacle_pos is not None:
            obstacle_color = QColor("#a52a20")
            x = self.track_x(obstacle_pos)
            self.track.addLine(x, TRACK_Y - 16, x, TRACK_Y + 9, QPen(obstacle_color, 3))
            label = self.track.addSimpleText(f"障碍物 {obstacle_pos:g} m")
            label.setBrush(QBrush(obstacle_color))
            label_width = label.boundingRect().width()
            label_x = min(max(4, x - label_width / 2), self.track.width() - label_width - 4)
            label.setPos(label_x, 6)
        self.marker = self.track.addEllipse(
            -7, -7, 14, 14, QPen(QColor("#15444e")), QBrush(QColor("#19a593"))
        )
        track_view = QGraphicsView(self.track)
        track_view.setFixedHeight(96)
        track_view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        track_view.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        track_view.setMinimumWidth(662)

        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMinimumHeight(94)
        self.log.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))

        self.start_button = QPushButton("开始")
        self.start_button.clicked.connect(self.start)
        reset_button = QPushButton("重置")
        reset_button.clicked.connect(self.reset)
        buttons = QHBoxLayout()
        buttons.addWidget(self.start_button)
        buttons.addWidget(reset_button)
        buttons.addStretch()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)
        title = QLabel("机器人一维避障仿真")
        title_font = title.font()
        title_font.setPointSize(16)
        title_font.setWeight(QFont.DemiBold)
        title.setFont(title_font)
        layout.addWidget(title)
        layout.addLayout(metrics)
        layout.addWidget(track_view)
        layout.addWidget(QLabel("运行日志"))
        layout.addWidget(self.log)
        layout.addLayout(buttons)
        self.reset()

    def reset(self):
        self.timer.stop()
        self.robot = Robot(self.seed, self.obstacle_pos)
        self.log.clear()
        self.update_display("待启动")
        self.start_button.setEnabled(True)

    def start(self):
        self.reset()
        self.start_button.setEnabled(False)
        self.write_messages(self.robot.boot_messages())
        self.timer.start()
        self.tick()

    def tick(self):
        self.write_messages(self.robot.step())
        if self.robot.running:
            self.update_display("移动中")
        else:
            self.timer.stop()
            state = "障碍物停车" if self.robot.stop_reason == "obstacle" else "低电量停机"
            self.update_display(state)
            self.start_button.setEnabled(True)

    def write_messages(self, messages):
        for message in messages:
            self.log.appendPlainText(message)
            print(message, flush=True)

    def update_display(self, state):
        self.state.setText(state)
        self.position.setText(f"{self.robot.position:.2f} m")
        self.steps.setText(str(self.robot.steps))
        self.battery_value.setText(f"{self.robot.battery:.1f}%")
        self.battery.setValue(int(self.robot.battery))
        self.marker.setPos(self.track_x(self.robot.position), TRACK_Y)

    def track_x(self, position):
        return TRACK_START_X + (position / self.track_distance) * (TRACK_END_X - TRACK_START_X)


def main():
    args = parse_args(__doc__)
    app = QApplication(sys.argv[:1])
    window = SimulatorWindow(args.seed, args.obstacle_pos)
    window.show()
    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
