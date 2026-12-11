
# from src.algorithms.memetic_algorithm import (
#     MemeticAlgorithmSolver,
#     MemeticConfig,
# )

# # Create configuration
# config = MemeticConfig(
#     population_size=100,
#     generations=200,
#     local_search_rate=0.2,
#     local_search_iterations=50,
#     elitism=2,
# )

# # Create solver
# solver = MemeticAlgorithmSolver(
#     genetic_solver=None,
#     local_search=None,
#     config=config,
# )

# print("Memetic Algorithm setup created successfully!")
# print("Population Size:", config.population_size)
# print("Generations:", config.generations)
# print("Local Search Rate:", config.local_search_rate)
# print("Local Search Iterations:", config.local_search_iterations)
# print("Elitism:", config.elitism)


from src.algorithms.memetic_algorithm import (
    MemeticAlgorithmSolver,
    MemeticConfig,
)


# Mock components for testing
class MockGeneticSolver:
    pass


class MockLocalSearch:
    pass


# def test_component_integration():

#     config = MemeticConfig()

#     solver = MemeticAlgorithmSolver(config=config)

#     genetic_solver = MockGeneticSolver()
#     local_search = MockLocalSearch()

#     # Attach components
#     solver.set_genetic_solver(genetic_solver)
#     solver.set_local_search(local_search)

#     # Verify components
#     assert solver.genetic_solver is genetic_solver
#     assert solver.local_search is local_search

#     print("Genetic Solver integration: PASSED")
#     print("Local Search integration: PASSED")


# if __name__ == "__main__":
#     test_component_integration()



def test_local_search_selection():

    config = MemeticConfig(
        population_size=100,
        local_search_rate=0.2,
        random_seed=42
    )

    solver = MemeticAlgorithmSolver(config=config)

    # Mock population with 100 individuals
    population = list(range(100))

    selected = solver._select_individuals_for_local_search(
        population
    )

    assert len(selected) == 20
    assert len(set(selected)) == 20
    assert all(0 <= i < 100 for i in selected)

    print("Local Search Selection: PASSED")
    print("Selected Individuals:", len(selected))


class MockLocalSearch:
    def improve(self, solution, puzzle, max_iterations):
        return solution + 100


def test_apply_local_search():

    config = MemeticConfig(
        local_search_rate=0.2,
        local_search_iterations=50
    )

    local_search = MockLocalSearch()

    solver = MemeticAlgorithmSolver(
        local_search=local_search,
        config=config
    )

    population = [10, 20, 30, 40, 50]
    selected_indices = [1, 3]

    improved_population = solver._apply_local_search(
        population,
        selected_indices,
        puzzle=None
    )

    assert improved_population == [10, 120, 30, 140, 50]

    # Original population must remain unchanged
    assert population == [10, 20, 30, 40, 50]

    print("Apply Local Search: PASSED")
    print("Improved Population:", improved_population)



def test_best_solution_preservation():

    config = MemeticConfig()
    solver = MemeticAlgorithmSolver(config=config)

    # Higher fitness is better in this test.
    population = [10, 30, 20, 40, 50]

    fitness_function = lambda solution: solution

    # First generation: best solution is 50.
    result = solver._preserve_best_solution(
        population,
        fitness_function,
        maximize=True
    )

    assert solver.best_solution == 50
    assert solver.best_fitness == 50

    # Next generation does not contain the previous best.
    next_population = [10, 20, 30, 35, 40]

    result = solver._preserve_best_solution(
        next_population,
        fitness_function,
        maximize=True
    )

    assert solver.best_solution == 50
    assert 50 in result

    print("Best Solution Preservation: PASSED")
    print("Preserved Best:", solver.best_solution)




if __name__ == "__main__":
    # test_local_search_selection()
    # test_apply_local_search()
    test_best_solution_preservation()
