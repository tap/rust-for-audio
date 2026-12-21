"""Original offline three-sample gain vector. No native backend is available."""

samples = (0.5, -0.25, 0.0)
print("offline only, JIT unavailable", *(x * 0.5 for x in samples))
