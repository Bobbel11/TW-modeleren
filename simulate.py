import numpy as np
import matplotlib.pyplot as plt

num = 10
steps = 100
position = np.zeros((num, steps))
speed = np.zeros((num, steps))
change = np.zeros((num, steps))

t = 0
h = 0.1
mu = 0.2
_lambda = 0.041
a0 = 60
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


def main():
    distance = 50
    k = num * distance
    for j in range(num):
        speed[j, 0] = 20
        position[j, 0] = k - j * distance
    speed[0, 0] = 10
    simulate()
    plot()

def plot():
    fig, axs = plt.subplots(3, 1, figsize=(8, 12))
    cars = ['Car 0', 'Car 1']
    cars = [f'Car {j+1}' for j in range(num)]
    for j in range(num):
        axs[0].plot(position[j], label=f"{cars[j]} position")
        axs[1].plot(speed[j], label=f'{cars[j]} speed')
        axs[2].plot(change[j], label=f'{cars[j]} acceleration')
    axs[0].set_ylabel('Position')
    axs[1].set_ylabel('Speed')
    axs[2].set_ylabel('Acceleration')
    for ax in axs:
        ax.legend()
        ax.set_xlabel('Time step')
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
