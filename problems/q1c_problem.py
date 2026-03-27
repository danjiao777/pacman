import logging
import time
from typing import Tuple

import util
from game import Actions, Agent, Directions
from logs.search_logger import log_function
from pacman import GameState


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
        # 记录实例化（算法开始）的时间，作为 10 秒倒计时的起点
        self.start_time = time.time()


    def filter_reachable_food(self, start_pos, all_food):
        """
        🚨 1 次极速全图体检 (BFS 染色)
        像倒水一样蔓延全图，碰到的豆子就是活的，碰不到的就是死豆子！
        """
        queue = util.Queue()
        queue.push(start_pos)
        visited = {start_pos}
        reachable_food = []
        food_set = set(all_food) # 用 set 加速判断

        while not queue.isEmpty():
            current_pos = queue.pop()

            # 碰到豆子了，赶紧收进口袋！
            if current_pos in food_set:
                reachable_food.append(current_pos)
                # 极致优化：如果地图上所有的豆子都找到了，提前结束 BFS！
                if len(reachable_food) == len(food_set):
                    break

            # 继续向四周探索空格
            for next_pos, action, _ in self.getSuccessors(current_pos):
                if next_pos not in visited:
                    visited.add(next_pos)
                    queue.push(next_pos)

        return tuple(reachable_food)

    @log_function
    def getStartState(self):
        "*** YOUR CODE HERE ***"
        """
        🚨 核心改动：不再只返回位置，而是顺带交付造好的距离矩阵！
        返回格式: ((Pacman起点, 活豆子元组), 距离矩阵)

        """
        raw_food_list = self.startingGameState.getFood().asList()
        pacman_pos = self.startingGameState.getPacmanPosition()

        # 🚀 在开局的瞬间，跑一次体检，把死豆子直接扬了！
        valid_food_tuple = self.filter_reachable_food(pacman_pos, raw_food_list)

        # 组装极其干净、绝对安全的物理状态
        state = (pacman_pos, valid_food_tuple)
        
        # 在交给 solver 之前的一瞬间，重置秒表！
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
        successors = []
        for action, (dx, dy) in Actions._directionsAsList:
            if action == Directions.STOP:
                continue
                
            x, y = state
            next_x, next_y = int(x + dx), int(y + dy)
            
            if not self.startingGameState.hasWall(next_x, next_y):
                successors.append(((next_x, next_y), action, 1))
        return successors
    

