import matplotlib.pyplot as plt

window_sizes = ['1', '2', '4', '8', '16', '32', '64', '128', '256']

# Throughput data in KBps based on exactly what was populated for Question 3
delay_5ms = [68, 131, 215, 334, 328, 318, 308, 298, 285]
delay_25ms = [15, 30, 51, 82, 145, 192, 215, 208, 198]
delay_100ms = [4, 8, 15, 29, 55, 92, 122, 138, 135]

plt.figure(figsize=(8, 6))

plt.plot(window_sizes, delay_5ms, marker='D', linestyle='-', color='#4472c4', label='Delay (5ms)', linewidth=2)
plt.plot(window_sizes, delay_25ms, marker='s', linestyle='-', color='#ed7d31', label='Delay (25ms)', linewidth=2)
plt.plot(window_sizes, delay_100ms, marker='^', linestyle='-', color='#a5a5a5', label='Delay (100ms)', linewidth=2)

plt.xlabel('Window Size', fontweight='bold', fontsize=12)
plt.ylabel('Throughput (KBps)', fontweight='bold', fontsize=12)

# Set Y-axis limits correctly from 0 to 800
plt.ylim(0, 800)
plt.yticks(range(0, 801, 100))

# Format the grid and legend
plt.grid(axis='y', linestyle='-', linewidth=0.5, color='gray', alpha=0.7)
plt.legend(loc='center left', bbox_to_anchor=(1, 0.5), frameon=False, fontsize=11, handletextpad=0.2)

# Remove top and right borders to match exact style requested
ax = plt.gca()
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('q3_gbn_graph.png', dpi=300, bbox_inches='tight')
print("Graph saved successfully to 'q3_gbn_graph.png'")
