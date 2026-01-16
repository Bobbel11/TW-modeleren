import numpy as np
import matplotlib.pyplot as plt

num = 10
steps = 2000
position = np.zeros((num, steps))
speed = np.zeros((num, steps))
change = np.zeros((num, steps))
h = 0.01
mu = 0.2
a0 = 60
U0 = 20

def simulate(_lambda):
    pos = np.zeros((num, steps))
    spd = np.zeros((num, steps))
    acc = np.zeros((num, steps))
    
    # Start positie en snelheid
    distance = 50

    k = num * distance
    for j in range(num):
        spd[j, 0] = 20
        pos[j, 0] = k - j * distance
    spd[0, 0] = 10
    
    # Simulatie model
    for i in range(steps - 1):
        for j in range(num):
            if j == 0:
                acc[j, i] = 0
            else:
                acc[j, i] = (mu * (spd[j-1, i] - spd[j, i]) + 
                            _lambda * (pos[j-1, i] - pos[j, i] - 
                                      a0 * (spd[j-1, i] / U0)))
            
            pos[j, i+1] = pos[j, i] + h * spd[j, i]
            spd[j, i+1] = spd[j, i] + h * acc[j, i]
    
    return pos, spd, acc

def evaluate_lambda(_lambda):
    pos, spd, acc = simulate(_lambda)
    
    # check of er botsingen zijn
    min_spacing = float('inf')
    collision = False
    
    for i in range(steps):
        for j in range(1, num):
            spacing = pos[j-1, i] - pos[j, i]
            min_spacing = min(min_spacing, spacing)
            if spacing < 0:
                collision = True
    
    #punten gebasseert op afwijking 
    if collision or min_spacing < 2.5: #marge van error omdat de voertuigen niet alleen een punt in de ruimte zijn
        penalty = 1e6
    else:
        penalty = 0
    
    return penalty, collision, min_spacing

def find_optimal_lambda():
    print("Searching for optimal lambda...\n")
    
    # Test verschillende lambda waardes
    lambda_values = np.linspace(0, 1, 50)
    results = []
    
    for lam in lambda_values:
        penalty, collision, min_spacing = evaluate_lambda(lam)
        results.append({
            'lambda': lam,
            'penalty': penalty,
            'collision': collision,
            'min_spacing': min_spacing,
        })
    
    # Filter lamda zonder botsingen
    valid_results = [r for r in results if not r['collision'] and r['min_spacing'] > 5]
    
    if not valid_results:
        print("Warning: No collision-free lambda found in range!")
        best = min(results, key=lambda x: x['penalty'])
    else:
        best = min(valid_results, key=lambda x: x['penalty'])
    
    # print top nth beste lambdas
    n = 10
    print(f"Top {n} lambda candidates:")
    print(f"{'Lambda':<10} {'Penalty':<12} {'Min Spacing':<15}")
    print("-" * 50)
    
    sorted_results = sorted([r for r in results if not r['collision']], 
                          key=lambda x: x['penalty'])[:n]
    
    for r in sorted_results:
        print(f"{r['lambda']:<10.3f} {r['penalty']:<12.2f} "
              f"{r['min_spacing']:<15.2f}")
    
    print(f"\nOptimal lambda: {best['lambda']:.3f}")
    print(f"Minimum spacing: {best['min_spacing']:.2f}")
    
    return best['lambda'], results

def plot_results(optimal_lambda, results):
    pos, spd, acc = simulate(optimal_lambda)
    
    fig = plt.figure(figsize=(14, 10))
    
    #lambda
    ax1 = plt.subplot(2, 2, 1)
    lambda_vals = [r['lambda'] for r in results]
    penalties = [r['penalty'] if r['penalty'] < 1e6 else np.nan for r in results]
    ax1.plot(lambda_vals, penalties, 'b-', linewidth=2)
    ax1.axvline(optimal_lambda, color='r', linestyle='--', label=f'Optimal λ={optimal_lambda:.3f}')
    ax1.set_xlabel('Lambda (λ)')
    ax1.set_ylabel('Penalty (lower is better)')
    ax1.set_title('Lambda Optimization')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # positie plot
    ax2 = plt.subplot(2, 2, 2)
    time = np.arange(steps) * h
    for j in range(num):
        ax2.plot(time, pos[j], label=f'Car {j}', linewidth=2)
    ax2.set_xlabel('Time (s)')
    ax2.set_ylabel('Position')
    ax2.set_title(f'Position vs Time (λ={optimal_lambda:.3f})')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # Snelheid plot
    ax3 = plt.subplot(2, 2, 3)
    for j in range(num):
        ax3.plot(time, spd[j], label=f'Car {j}', linewidth=2)
    ax3.set_xlabel('Time (s)')
    ax3.set_ylabel('Speed')
    ax3.set_title('Speed vs Time')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # versnelling plot
    ax4 = plt.subplot(2, 2, 4)
    for j in range(1, num):
        spacing = pos[j-1] - pos[j]
        optimal_spacing = a0 * (spd[j-1] / U0)
        ax4.plot(time, spacing, label=f'Car {j-1} to {j}', linewidth=2)
        ax4.plot(time, optimal_spacing, '--', alpha=0.5, label=f'Optimal {j-1}-{j}')
    ax4.axhline(0, color='r', linestyle=':', label='Collision line')
    ax4.set_xlabel('Time (s)')
    ax4.set_ylabel('Spacing')
    ax4.set_title('Inter-vehicle Spacing')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()

def main():
    optimal_lambda, results = find_optimal_lambda()
    plot_results(optimal_lambda, results)

if __name__ == "__main__":
    main()