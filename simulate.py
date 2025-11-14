import numpy as np
import matplotlib.pyplot as plt

num = 2
steps = 10
position = np.zeros((num, steps))
speed = np.zeros((num, steps))
change = np.zeros((num, steps))

t = 0
h = 1
mu = 10
_lambda = 20
a0 = 100
U0 = 20

def simulate():
    t = 0
    for i in range(steps - 1):
        for j in range(num):
            if j == 0:
                change[j, i] = 0
            else:
                change[j, i] = mu*(speed[j-1, i] - speed[j, i]) + _lambda * (position[j-1, i] - position[j, i] - a0 * (speed[j-1, i]/U0))
            position[j, i+1] = position[j, i] + h*(speed[j, i])
            speed[j, i+1] = speed[j, i] + h * (change[j, i])
        t = t + h


def plot():
    for j in range(num):
        plt.plot(position[j], label=f"car {j} position")
        plt.plot(speed[j], label=f"car {j} speed")
        plt.plot(change[j], label=f"car {j} change")
    plt.legend()
    plt.show()

def main():
    speed[0, 0] = 10
    speed[1, 0] = 20
    position[0, 0] = 1000
    simulate()
    plot()

if __name__ == "__main__":
    main()
