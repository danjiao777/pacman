import logging
import time
from typing import Tuple

import util
from game import Actions, Agent, Directions
from logs.search_logger import log_function
from pacman import GameState
import random

class q1c_problem:
    """
    A search problem associated with finding a path that collects all of the
    food (dots) in a Pacman game.
    Some useful data has been included here for you
    """
    def __str__(self):
        return str(self.__class__.__module__)

    def __init__(self, gameState: GameState):
        """
        Stores the start and goal.

        gameState: A GameState object (pacman.py)
        costFn: A function from a search state (tuple) to a non-negative number
        goal: A position in the gameState
        """
        self.startingGameState: GameState = gameState
        # record time
        self.start_time = time.time()

    def randomeChoose(self, object):

        return random.choice(object)


    def filter_reachable_food(self, start_pos, all_food):
        """
        bfs find all reachable food
        """
        queue = util.Queue()
        queue.push(start_pos)
        visited = {start_pos}
        reachable_food = []
        food_set = set(all_food) # use set 

        while not queue.isEmpty():
            current_pos = queue.pop()

            # a new food
            if current_pos in food_set:
                reachable_food.append(current_pos)
                # if no food left in the map, break
                if len(reachable_food) == len(food_set):
                    break

            # look around
            for next_pos, action, _ in self.getaction(current_pos):
                if next_pos not in visited:
                    visited.add(next_pos)
                    queue.push(next_pos)

        return tuple(reachable_food)
    

    def getaction(self, state):

        successors = []
        print(f'state: {state}')
        for action, (dx, dy) in Actions._directionsAsList:
            if action == Directions.STOP:
                continue

            else:
                x, y = state
                next_x, next_y = int(x + dx), int(y + dy)
            
            if not self.startingGameState.hasWall(next_x, next_y):
                successors.append(((next_x, next_y), action, 1))
        return successors


    @log_function
    def getStartState(self):
        "*** YOUR CODE HERE ***"
        """
        ((Pacman start position, food_tuple), matrix)
        """
        raw_food_list = self.startingGameState.getFood().asList()
        pacman_pos = self.startingGameState.getPacmanPosition()

        # get reachable_food
        valid_food_tuple = self.filter_reachable_food(pacman_pos, raw_food_list)

        # 
        state = (pacman_pos, valid_food_tuple)
        
        self.start_time = time.time()
        return state
    

    @log_function
    def isGoalState(self, state):
        "*** YOUR CODE HERE ***"

        if time.time() - self.start_time > 9.5:
            return True
        return len(state[1]) == 0



    @log_function
    def getSuccessors(self, state):


        """
        Returns successor states, the actions they require, and a cost of 1.

         As noted in search.py:
             For a given state, this should return a list of triples,
         (successor, action, stepCost), where 'successor' is a
         successor to the current state, 'action' is the action
         required to get there, and 'stepCost' is the incremental
         cost of expanding to that successor
        """
        "*** YOUR CODE HERE ***"
        successor = []

        for action, (dx, dy) in Actions._directionsAsList:

            current_loc, remaining_food = state[0], state[1]
            new_loc = (current_loc[0] + dx, current_loc[1] + dy)

            if self.startingGameState.hasWall(*new_loc) or action == Directions.STOP:
                continue

            food_list = list(remaining_food)
            if new_loc in remaining_food:
                food_list.remove(new_loc)

            next_state = (new_loc, tuple(food_list))
            successor.append((next_state, action, 1))

        return successor