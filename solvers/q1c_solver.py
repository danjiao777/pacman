#---------------------#
# DO NOT MODIFY BEGIN #
#---------------------#

import logging

import util
from problems.q1c_problem import q1c_problem

#-------------------#
# DO NOT MODIFY END #
#-------------------#

def q1c_solver(problem: q1c_problem):

    astarData = astar_initialise(problem)
    num_expansions = 0
    terminate = False

    while not terminate:    
        num_expansions += 1
        terminate, result = astar_loop_body(problem, astarData)
    print(f'Number of node expansions: {num_expansions}')
    return result


class AStarData:

    def __init__(self):
        self.opened_list = util.PriorityQueue()
        self.closed_list = {}  #{state: (parent_state, action, cost)}

        self.best_score = -float('inf')
        self.best_path = []

        self.weight = 2.0
        self.initial_food = 0

def astar_initialise(problem: q1c_problem):

    start_state= problem.getStartState()
    astarData = AStarData()

    astarData.initial_food = len(start_state[1])

    # Retrieve all available food dots as targets
    # astarData.goals_state = problem.startingGameState.getFood().asList()    #change

    # Calculate initial heuristic (h) and actual cost (g)
    hn, gn = astar_heuristic(start_state[0], start_state[1]), 0
    fn = hn + gn

    # Push the start state into the priority queue
    astarData.opened_list.push(start_state, fn)

    # Initialize the start state in the tracking dictionary
    # (No parent, no action, cost is 0)
    astarData.closed_list[start_state] = (None, None, 0)

    return astarData

def astar_loop_body(problem: q1c_problem, astarData: AStarData):


    # Frontier is empty, no path exists
    if astarData.opened_list.isEmpty():
        return True, astarData.best_path

    # Pop the state with the lowest f(n) value
    current_state = astarData.opened_list.pop()

    # Retrieve the exact g(n) cost from the dictionary
    current_cost = astarData.closed_list[current_state][2]  #closed_list: {state: (parent_state, action, cost)}

    current_score = (astarData.initial_food - len(current_state[1])) * 10 - current_cost  # (dots eaten) * 10 - cost

    # check better score
    if current_score > astarData.best_score:
            astarData.best_score = current_score
            # rebuild path
            temp_path = []
            temp_state = current_state
            while astarData.closed_list[temp_state][0] is not None:
                parent, action, _ = astarData.closed_list[temp_state]
                temp_path.append(action)
                temp_state = parent
            temp_path.reverse()
            astarData.best_path = temp_path 

    # --- 提前终止策略 ---
    # 如果吃掉了一定比例的豆子（例如 90%），且剩余豆子太远，可视为达成目标
    # 或者直接使用原有的 goalState 逻辑


    # === Goal Check & Path Reconstruction ===
    if problem.isGoalState(current_state):  #
        return True, astarData.best_path

    # === Expand Node ===
    successors = problem.getSuccessors(current_state)
    for next_state, action, step_cost in successors:
        # Check historical records for eager duplicate detection
        historical_record = astarData.closed_list.get(next_state) # historical_record stores data of the next state
        new_cost = step_cost + current_cost

        # If it's a completely new node, a strictly cheaper path to a visited node
        if historical_record is None or new_cost < historical_record[2]:
            # 1. Register or update the optimal path details in the dictionary
            astarData.closed_list[next_state] = (current_state, action, new_cost)

            # 2. Calculate the heuristic and the new f(n) score
            hn = astar_heuristic(next_state[0], next_state[1])
            fn = new_cost + hn

            # It updates the priority if the state exists, or inserts it if it doesn't
            astarData.opened_list.update(next_state, fn)

    return False, None


def astar_heuristic(current, goals):
    # YOUR CODE HER

    if not goals:
        return 0
    return max([util.manhattanDistance(current, goal) for goal in goals]) *1.001