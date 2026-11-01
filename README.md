# Tetris with a Genetic Algorithm

A Python coursework project exploring evolutionary search for Tetris piece placements.

The implementation includes tournament and roulette-wheel selection, single-point and uniform crossover, mutation, and elitism. A Pygame visualizer shows an agent's placements, and a saved fitness plot and course report document the submitted experiment.

## Explore

- [Completed evolutionary operators](tetris_evolution/evolution/implementation.py)
- [Algorithm scaffolding](tetris_evolution/evolution/algorithm.py)
- [Agent representation](tetris_evolution/tetris/agent.py)
- [Course report](report.pdf)

The `Completed*` classes implement the course scaffold. Instructional TODO comments are retained alongside the implementations.

## Run

From the **repository root**:

```sh
python -m pip install -r requirements.txt
python tetris_evolution/visualize_agent.py
```

To run a short evolutionary experiment:

```sh
python tetris_evolution/run_evolution.py --generations 10 --population 30 --plot --output best_agent-run.txt
```

Keep the working directory at the repository root: the scripts load `best_agent.txt` using a relative path. The example saves the new agent separately; `--plot` regenerates the fitness plot. The original agent, shape sequence, and source code are retained.

## Submitted experiment

![Saved fitness evolution plot](fitness_evolution.png)

[Saved agent](best_agent.txt) · [Report](report.pdf)

## Related coursework

[AI Fundamentals](https://github.com/kianasherafati/ai-fundamentals) covers state-space search, game search, reinforcement learning, and Bayesian inference. Original scaffold comments are preserved in this educational project.
