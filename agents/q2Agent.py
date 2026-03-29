import logging
import random

import util
from game import Actions, Agent, Directions
from logs.search_logger import log_function
from pacman import GameState
from util import manhattanDistance


def scoreEvaluationFunction(currentGameState):
    """
      This default evaluation function just returns the score of the state.
      The score is the same one displayed in the Pacman GUI.

      This evaluation function is meant for use with adversarial search agents
      (not reflex agents).
    """
    # 1. 终局状态直接返回极值，一击必杀或提前剪枝
    if currentGameState.isWin():
        return float('inf')
    if currentGameState.isLose():
        return float('-inf')

    # 拿到系统给的保底分
    base_score = currentGameState.getScore()
    bonus_score = 0.0

    # 获取当前状态的所有情报
    pacman_pos = currentGameState.getPacmanPosition()
    food_grid = currentGameState.getFood()
    ghost_states = currentGameState.getGhostStates()
    walls = currentGameState.getWalls()

    # ==========================================
    # 雷达开启：设定 BFS 的最大探测半径（深度）
    # ==========================================
    SEARCH_RADIUS = 3

    # 初始化 BFS 队列
    queue = util.Queue()
    queue.push((pacman_pos, 0))
    visited = {pacman_pos}

    # 提前把幽灵所在的格子提取出来，存成字典，方便后面用 O(1) 速度查找
    # 格式: { (x, y): 幽灵对象 }
    ghost_dict = {}
    for ghost in ghost_states:
        g_pos = ghost.getPosition()
        # 幽灵坐标有时在动画中是浮点数，强转为整数格子以精准匹配
        ghost_dict[(int(g_pos[0]), int(g_pos[1]))] = ghost

    # 开始雷达波扩散
    while not queue.isEmpty():
        current_pos, dist = queue.pop()

        # 起点(dist=0)不计分，只计算周围环境
        if dist > 0:
            # ------------------------------------------
            # [加分项]：如果雷达扫到的这个格子里有豆子
            # ------------------------------------------
            if food_grid[current_pos[0]][current_pos[1]]:
                # 距离越近，加分越多 (分子 10 可以微调)
                bonus_score += 10.0 / dist

            # ------------------------------------------
            # [扣分项]：如果雷达扫到的这个格子里有幽灵
            # ------------------------------------------
            if current_pos in ghost_dict:
                ghost = ghost_dict[current_pos]
                if ghost.scaredTimer > 0:
                    # 如果幽灵处于被吃豆人吃到大药丸后的“惊吓状态”
                    # 它是行走的 200 分超级大餐！强烈吸引！
                    bonus_score += 200.0 / dist
                else:
                    # 正常幽灵，极其危险！离得越近，扣分越惨烈！(分子 500 制造绝对排斥)
                    bonus_score -= 500.0 / dist

        # 只要还没到达雷达探测上限，就继续向四周的空地扩散
        if dist < SEARCH_RADIUS:
            x, y = current_pos
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                next_x, next_y = x + dx, y + dy
                
                # 保证不撞墙且没重复扫描
                if not walls[next_x][next_y] and (next_x, next_y) not in visited:
                    visited.add((next_x, next_y))
                    queue.push(((next_x, next_y), dist + 1))
        # ==========================================
        # 万一这是一个巨型地图，吃豆人雷达 5 步范围内既没有豆子也没有幽灵
        # 它的 bonus_score 会是 0，导致它不知道往哪走而在原地左右抽搐。
        # 此时我们用全局曼哈顿距离拉它一把，给它指出大方向：

        if bonus_score == 0.0 and currentGameState.getNumFood() > 0:
            food_list = food_grid.asList()
            closest_food_dist = min([util.manhattanDistance(pacman_pos, food) for food in food_list])
            bonus_score += 5.0 / closest_food_dist # 给个微弱的引力即可

    score = currentGameState.getScore()

    return score + bonus_score





class Q2_Agent(Agent):

    def __init__(self, evalFn = 'scoreEvaluationFunction', depth = '3'):
        self.index = 0 # Pacman is always agent index 0
        self.evaluationFunction = util.lookup(evalFn, globals())
        self.depth = int(depth)

    @log_function
    def getAction(self, gameState: GameState):
        """
            Returns the minimax action from the current gameState using self.depth
            and self.evaluationFunction.

            Here are some method calls that might be useful when implementing minimax.

            gameState.getLegalActions(agentIndex):
            Returns a list of legal actions for an agent
            agentIndex=0 means Pacman, ghosts are >= 1

            gameState.generateSuccessor(agentIndex, action):
            Returns the successor game state after an agent takes an action

            gameState.getNumAgents():
            Returns the total number of agents in the game
        """
        logger = logging.getLogger('root')
        logger.info('MinimaxAgent')
        "*** YOUR CODE HERE ***"
        # 定义递归的 alpha-beta 搜索函数
        def alpha_beta(state, depth, agentIndex, alpha, beta):
            # 1. 递归终止条件 (Base Case)：游戏胜利、失败，或者搜索达到了指定深度
            if state.isWin() or state.isLose() or depth == 0:
                return self.evaluationFunction(state)

            # 2. Maximiser: 轮到吃豆人 (Pac-Man, agentIndex = 0)
            if agentIndex == 0:
                v = float('-inf')
                # 遍历吃豆人所有合法的动作
                for action in state.getLegalActions(agentIndex):
                    # 获取下一步的状态
                    successor = state.generateSuccessor(agentIndex, action)
                    
                    # 递归调用：轮到第 1 个幽灵 (agentIndex = 1) 行动，层数 (depth) 保持不变
                    score = alpha_beta(successor, depth, 1, alpha, beta)
                    v = max(v, score)
                    
                    # Alpha-Beta 剪枝：如果当前发现的最高分已经大于了幽灵能容忍的上限(beta)
                    # 说明幽灵绝对不会让你走这条路，后面的动作不用看了，直接剪枝！
                    if v > beta:
                        return v
                    
                    # 更新吃豆人的已知最高分 alpha
                    alpha = max(alpha, v)
                return v

            # 3. Minimiser: 轮到幽灵们 (Ghosts, agentIndex > 0)
            else:
                v = float('inf')
                                                                        # 确定下一个行动的 Agent 和下一层的深度
                next_agent = (agentIndex + 1) % state.getNumAgents()    # 如果当前已经是最后一个幽灵，下一轮就该重回吃豆人行动了
                next_depth = depth - int(next_agent == 0)               # 此时一个完整的回合结束，深度 (depth) 减 1

                # 🌟 核心优化：距离判断提前剪枝！
                pacman_pos = state.getPacmanPosition()
                ghost_pos = state.getGhostPosition(agentIndex)

                THREAT_LIMIT = 4

                if util.manhattanDistance(pacman_pos, ghost_pos) > THREAT_LIMIT:
                    return alpha_beta(state, next_depth, next_agent, alpha, beta)
                
                if limited_maze_distance(state, ghost_pos, pacman_pos, THREAT_LIMIT) > THREAT_LIMIT:
                    return alpha_beta(state, next_depth, next_agent, alpha, beta)
                
                # 如果这个幽灵离得太远（比如大于 5 步）
                # 我们认为它的行动无关紧要，直接跳过它的分支展开！
                
                # 遍历当前幽灵所有合法的动作
                for action in state.getLegalActions(agentIndex):
                    successor = state.generateSuccessor(agentIndex, action)
                    
                    # 递归调用：交棒给下一个 Agent
                    score = alpha_beta(successor, next_depth, next_agent, alpha, beta)
                    v = min(v, score)
                    
                    # Alpha-Beta 剪枝：如果当前幽灵发现了一条让吃豆人得分极低的路
                    # 并且这个分数比吃豆人之前找到的保底分数(alpha)还要低
                    # 说明吃豆人绝对不会走到这棵树下来，直接剪枝！
                    if v < alpha:
                        return v
                        
                    # 更新幽灵的已知最低分 beta
                    beta = min(beta, v)
                return v

        # ==========================================================
        # 顶层调用逻辑：站在树的根节点，为吃豆人挑选动作
        # ==========================================================
        best_action = Directions.STOP
        max_score = float('-inf')
        alpha = float('-inf')
        beta = float('inf')

        # 遍历吃豆人当前能走的第一步
        for action in gameState.getLegalActions(0):
            successor = gameState.generateSuccessor(0, action)
            
            # 从根节点往下搜，交给第 1 个幽灵评估这步棋的后果
            score = alpha_beta(successor, self.depth, 1, alpha, beta)
            
            # 记录能带来最高分的那个动作
            if score > max_score:
                max_score = score
                best_action = action
                
            # 别忘了在根节点也要更新 alpha，以利于后续分支的剪枝
            alpha = max(alpha, max_score)

        # 最终向游戏引擎返回算出来的最佳动作
        return best_action


# HELPER FUNCTION
def limited_maze_distance(gameState, start_pos, goal_pos, limit):
    """
    极速受限 BFS: 只在 limit 步数内寻找目标。
    绕过庞大的 generateSuccessor: 直接做物理网格碰撞检测！
    """
    queue = util.Queue()
    # 队列里存的是 (当前坐标, 已经走的步数)
    queue.push((start_pos, 0))
    visited = {start_pos}
    
    # 获取原始坐标的整数形式，防止浮点数坐标坑人
    goal_x, goal_y = int(goal_pos[0]), int(goal_pos[1])

    while not queue.isEmpty():
        current_pos, dist = queue.pop()
        
        # 找到目标了！返回真实距离
        if current_pos[0] == goal_x and current_pos[1] == goal_y:
            return dist
            
        # 如果当前分支已经摸到了步数上限还没找到，就停止这个分支的探索
        if dist >= limit:
            continue
            
        # 物理四个方向探测
        x, y = current_pos
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            next_x, next_y = int(x + dx), int(y + dy)
            
            # 只要不是墙，且没访问过，就加入队列
            if not gameState.hasWall(next_x, next_y) and (next_x, next_y) not in visited:
                visited.add((next_x, next_y))
                queue.push(((next_x, next_y), dist + 1))
                
    # 整个 limit 范围内都搜干净了还没找到，说明隔着墙或者非常远！
    return float('inf')

        
        


