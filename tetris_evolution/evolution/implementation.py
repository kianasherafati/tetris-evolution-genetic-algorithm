"""
Implement the algorithm.py file here.
"""
from evolution.algorithm import (
    TournamentSelection,
    RouletteWheelSelection,
    SinglePointCrossover,
    UniformCrossover,
    RandomMutation,
    GeneticAlgorithm
)
from tetris.constants import SHAPES, COLS, SHAPE_SEQUENCE
from tetris.agent import Agent
import random
import sys
import os
from typing import List, Tuple

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..')))


class CompletedTournamentSelection(TournamentSelection):
    def select(self, population: List[Agent], fitnesses: List[int]) -> List[Agent]:
        """
        Implement tournament selection.

        1. Randomly select tournament_size individuals from the population
        2. Choose the one with the highest fitness
        3. Repeat until you have selected the same number as the original population
        """
        selected = []

        """ TODO: Student implementation """

        population_size = len(population)
        t_size = self.tournament_size

        while len(selected) < population_size:
            tournament_indices = random.sample(range(population_size), t_size)
            winner_index = max(tournament_indices, key=lambda idx: fitnesses[idx])
            selected.append(population[winner_index])


        return selected


class CompletedRouletteWheelSelection(RouletteWheelSelection):
    def select(self, population: List[Agent], fitnesses: List[int]) -> List[Agent]:
        """
        Implement roulette wheel selection.

        1. Calculate the sum of all fitness values
        2. Select individuals with probability proportional to their fitness
        3. Repeat until you have selected the same number as the original population
        """

        """ TODO: Student implementation """
        population_size = len(population)
        
        min_fitness = min(fitnesses)
        if min_fitness < 0:
            shifted_fitnesses = [f - min_fitness for f in fitnesses]
        else:
            shifted_fitnesses = fitnesses.copy()
        
        total_fitness = sum(shifted_fitnesses)

        if total_fitness == 0:
            return random.choices(population, k=population_size)

        cumulative_fitness = []
        cumsum = 0
        for f in shifted_fitnesses:
            cumsum += f
            cumulative_fitness.append(cumsum)

        selected = []
        for _ in range(population_size):
            pick = random.uniform(0, total_fitness)
            for idx, cum_fit in enumerate(cumulative_fitness):
                if pick <= cum_fit:
                    selected.append(population[idx])
                    break

        return selected

class CompletedSinglePointCrossover(SinglePointCrossover):
    def crossover(self, parent1: Agent, parent2: Agent) -> Tuple[Agent, Agent]:
        """
        Implement single point crossover.

        1. Choose a random crossover point
        2. Create two children by swapping parts of the parents' placements
        3. Return the two new agents
        """

        child1 = Agent()
        child2 = Agent()

        """ TODO: Student implementation """
        genome_length = len(parent1.placements)
        if genome_length != len(parent2.placements):
            raise ValueError(f"Parents must have the same genome length, got {genome_length} and {len(parent2.placements)}")

        if genome_length < 2:
            print("Warning: Genome length too short for crossover, returning copies.")
            return parent1, parent2

        crossover_point = random.randint(1, genome_length - 1)
        #print(f"Crossover point chosen at index {crossover_point}")

        child1 = Agent(seq=parent1.seq)
        child2 = Agent(seq=parent2.seq)

        child1.placements = parent1.placements[:crossover_point] + parent2.placements[crossover_point:]
        child2.placements = parent2.placements[:crossover_point] + parent1.placements[crossover_point:]

        return child1, child2



class CompletedUniformCrossover(UniformCrossover):
    def crossover(self, parent1: Agent, parent2: Agent) -> Tuple[Agent, Agent]:
        """
        Implement uniform crossover.

        1. For each position in the genome, swap the genes with probability swap_probability
        2. Create two children with the resulting genomes
        3. Return the two new agents
        """
        if len(parent1.placements) != len(parent2.placements):
            raise ValueError("Parents must have the same genome length")

        

        """ TODO: Student implementation """
        child1 = Agent(seq=parent1.seq)
        child2 = Agent(seq=parent2.seq)

        genome_length = len(parent1.placements)
        swap_prob = self.swap_probability  

        child1_placements = []
        child2_placements = []

        for i in range(genome_length):
            gene1 = parent1.placements[i]
            gene2 = parent2.placements[i]
            if random.random() < swap_prob:
                child1_placements.append(gene2)
                child2_placements.append(gene1)
            else:
                child1_placements.append(gene1)
                child2_placements.append(gene2)

        child1.placements = child1_placements
        child2.placements = child2_placements

        return child1, child2



class CompletedRandomMutation(RandomMutation):
    def mutate(self, agent: Agent) -> Agent:
        mutated = Agent(seq=agent.seq)
        mutated.placements = []

        for i, (rot, x) in enumerate(agent.placements):
            if random.random() < self.mutation_rate:
                shape = agent.seq[i]
                shape_rotations = len(SHAPES[shape])

                new_rot = rot
                if random.random() < 0.5:
                    new_rot = (rot + 1) % shape_rotations
                else:
                    new_rot = (rot - 1) % shape_rotations

                max_dx = max(dx for dx, _ in SHAPES[shape][new_rot])
                new_x_candidates = [x]
                if x > 0:
                    new_x_candidates.append(x - 1)
                if x < COLS - max_dx - 1:
                    new_x_candidates.append(x + 1)
                new_x = random.choice(new_x_candidates)

                mutated.placements.append((new_rot, new_x))
            else:
                mutated.placements.append((rot, x))

        return mutated



class CompletedGeneticAlgorithm(GeneticAlgorithm):
    def run_generation(self) -> Tuple[Agent, int]:
        """
        Run one generation of the genetic algorithm.

        1. Evaluate the fitness of the population
        2. Select parents using the selection operator
        3. Create offspring using crossover and mutation
        4. Apply elitism (keep the best individuals)
        5. Replace the old population with the new one
        6. Return the best agent and its fitness
        """
        best_agent = Agent()
        best_fitness = 0

        """ TODO: Student implementation """
        fitnesses = [agent.fitness() for agent in self.population]

        parents = self.selection.select(self.population, fitnesses)
        new_population = []

        for i in range(0, len(parents) - 1, 2):
            parent1 = parents[i]
            parent2 = parents[i + 1]

            child1, child2 = self.crossover.crossover(parent1, parent2)
            child1 = self.mutation.mutate(child1)
            child2 = self.mutation.mutate(child2)

            new_population.extend([child1, child2])

        if len(parents) % 2 == 1:
            new_population.append(parents[-1])

        elitism_num = min(self.elitism_count, self.population_size)
        sorted_population = [agent for _, agent in sorted(zip(fitnesses, self.population), key=lambda x: x[0], reverse=True)]
        elites = sorted_population[:elitism_num]

        new_population[:elitism_num] = elites

        self.population = new_population[:self.population_size]

        fitnesses = [agent.fitness() for agent in self.population]
        best_idx = fitnesses.index(max(fitnesses))
        best_agent = self.population[best_idx]
        best_fitness = fitnesses[best_idx]
        self.best_agent = best_agent
        self.best_fitness = best_fitness

        return best_agent, best_fitness
