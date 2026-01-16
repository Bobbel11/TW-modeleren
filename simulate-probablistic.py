import numpy as np
import matplotlib.pyplot as plt

num = 10
steps = 2000

t = 0
h = 0.01
standard_mu = 0.2
standard_lambda = 0.041

mu_distribution = np.zeros(num)
lambda_distribution = np.zeros(num)

a0 = 60
U0 = 20

drunk_car = 1
rng = np.random.default_rng()
theta = 0.02
sigma_mu = 0.01
sigma_lambda = 0.003

def simulate():
    for i in range(steps - 1):
        dt = h

        mu_distribution[drunk_car] += (
            theta * (standard_mu - mu_distribution[drunk_car]) * dt
            + sigma_mu * np.sqrt(dt) * rng.normal()
        )

        lambda_distribution[drunk_car] += (
            theta * (standard_lambda - lambda_distribution[drunk_car]) * dt
            + sigma_lambda * np.sqrt(dt) * rng.normal()
        )

        for j in range(num):
            mu = mu_distribution[j]
            _lambda = lambda_distribution[j]
            if j == 0:
                change[j, i] = 0
            else:
                change[j, i] = mu*(speed[j-1, i] - speed[j, i]) + _lambda * (position[j-1, i] - position[j, i] - a0 * (speed[j-1, i]/U0))
            position[j, i+1] = position[j, i] + h*(speed[j, i])
            speed[j, i+1] = speed[j, i] + h * (change[j, i])

def check_collisions(min_distance=0):
    collisions = []
    
    for i in range(steps):
        for j in range(1, num):
            gap = position[j-1, i] - position[j, i]
            if gap <= min_distance:
                collisions.append((i, j, j-1, gap))
                return collisions
    
    return collisions

def run_single_simulation():
    global position, speed, change, mu_distribution, lambda_distribution
    
    position = np.zeros((num, steps))
    speed = np.zeros((num, steps))
    change = np.zeros((num, steps))
    
    distance = 30

    k = num * distance
    for j in range(num):
        speed[j, 0] = 20
        position[j, 0] = k - j * distance
    speed[0, 0] = 10
    
    mu_distribution[:] = standard_mu
    lambda_distribution[:] = standard_lambda
    
    simulate()
    
    collisions = check_collisions(min_distance=0)
    
    return collisions, mu_distribution[drunk_car], lambda_distribution[drunk_car]


def main():
    num_runs = 100
    collision_stats = {
        'total_runs': num_runs,
        'runs_with_collision': 0,
        'collision_details': [],
        'car_pair_collisions': {}
    }
    
    print(f"Running {num_runs} simulations...\n")
    
    for run in range(num_runs):
        collisions, mu_drunk, lam_drunk = run_single_simulation()
        
        if collisions:
            collision_stats['runs_with_collision'] += 1
            collision_stats['collision_details'].append((run, collisions, mu_drunk, lam_drunk))
            
            for _, car_j, car_ahead, _ in collisions:
                pair = (car_ahead, car_j)
                if pair not in collision_stats['car_pair_collisions']:
                    collision_stats['car_pair_collisions'][pair] = 0
                collision_stats['car_pair_collisions'][pair] += 1
    
    print(f"Total runs: {collision_stats['total_runs']}")
    print(f"Runs with collisions: {collision_stats['runs_with_collision']}")
    print(f"Collision probability: {100 * collision_stats['runs_with_collision'] / collision_stats['total_runs']:.1f}%")
    
    print("\nCollisions by car pair (leader -> follower):")
    for (leader, follower), count in sorted(collision_stats['car_pair_collisions'].items()):
        pct = 100 * count / collision_stats['runs_with_collision']
        print(f"  Car {leader+1} -> Car {follower+1}: {count} events ({pct:.1f}%)") #want null index
    
    if collision_stats['collision_details']:
        print("\nFirst 3 collision runs:")
        for run, collisions, mu_drunk, lam_drunk in collision_stats['collision_details'][:3]:
            print(f"  Run {run}: {len(collisions)} collisions (μ={mu_drunk:.3f}, λ={lam_drunk:.4f})")
    
    # plot 1 run
    #for i in range(1000):
        #collision, _, _ = run_single_simulation()
        #if collision:
            #plot_run(position, speed, change, collision)
            #return

def plot_run(position, speed, change, collision=None, h=0.01, title="Car-Following model - Stochastisch"):
    num_cars, steps = position.shape
    time = np.arange(steps) * h

    fig, axs = plt.subplots(3, 1, figsize=(14, 10))
    fig.suptitle(title, fontsize=16)

    # Positie
    for j in range(num_cars):
        axs[0].plot(time, position[j], label=f"Auto {j+1}")
    axs[0].set_ylabel("Positie [m]")
    axs[0].set_title("Positie van voertuigen over tijd")
    axs[0].grid(True)
    if collision:
        for coll in collision:
            t_idx, car_j, _, gap = coll
            axs[0].scatter(time[t_idx], position[car_j, t_idx], color='red', s=50, zorder=5)
            axs[0].text(time[t_idx], position[car_j, t_idx]+1, f"Gap={gap:.1f}", color='red')
    axs[0].legend(loc="upper right", ncol=2)

    # Snelheid
    for j in range(num_cars):
        axs[1].plot(time, speed[j], label=f"Auto {j+1}")
    axs[1].set_ylabel("Snelheid [m/s]")
    axs[1].set_xlabel("Tijd [s]")
    axs[1].set_title("Snelheid van voertuigen over tijd")
    axs[1].grid(True)
    axs[1].legend(loc="upper right", ncol=2)

    # Versnelling
    for j in range(num_cars):
        axs[2].plot(time, change[j], label=f"Auto {j+1}")
    axs[2].set_ylabel("Versnelling [m/s²]")
    axs[2].set_xlabel("Tijd [s]")
    axs[2].set_title("Versnelling van voertuigen over tijd")
    axs[2].grid(True)
    axs[2].legend(loc="upper right", ncol=2)

    plt.tight_layout(rect=[0, 0, 1, 0.96]) #Anders is het niet zichtbaar
    plt.show()

if __name__ == "__main__":
    main()
