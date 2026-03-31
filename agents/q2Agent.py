import logging
import random

import util
from game import Actions, Agent, Directions
from logs.search_logger import log_function
from pacman import GameState
from util import manhattanDistance


def scoreEvaluationFunction(currentGameState):
    # 🌟 终极大奖：只要推演到这步能吃下最后一颗豆子引发胜利，直接返回无限大！
    # Alpha-Beta 树看到 inf 会瞬间锁定这条绝杀路线！
    if currentGameState.isWin():
        return float('inf')
    if currentGameState.isLose():
        return float('-inf')

    pacman_pos = currentGameState.getPacmanPosition()
    food_list = currentGameState.getFood().asList()
    ghost_states = currentGameState.getGhostStates()
    capsules = currentGameState.getCapsules()

    # 拿到系统基础分（原生系统里：吃 1 颗豆+10分，走 1 步-1分）
    score = currentGameState.getScore()

    # ==========================================
    # 1. 清盘强迫症：剩下的豆子越少，分数越高！
    # 这会逼迫吃豆人不要只在局部转悠，要有清空全图的大局观
    # ==========================================
    score -= len(food_list) * 20.0

    # ==========================================
    # 2. 极速找豆引力：向最近的豆子靠拢 (防止在空旷地带发呆)
    # ==========================================

    if food_list:
        # 原有的最近豆子引力
        closest_food_dist = min([util.manhattanDistance(pacman_pos, food) for food in food_list])
        score += 10.0 / (closest_food_dist + 0.1)
        
        # 🌟 新增：所有豆子的全局重心引力，彻底打破局部对称
        avg_x = sum(f[0] for f in food_list) / len(food_list)
        avg_y = sum(f[1] for f in food_list) / len(food_list)
        dist_to_center = abs(pacman_pos[0] - avg_x) + abs(pacman_pos[1] - avg_y)
        score += 2.0 / (dist_to_center + 0.1)

    # ==========================================
    # 3. 战略目标：强烈鼓励吃大药丸
    # 剩下的大药丸越少，得分越高
    # ==========================================
    score -= len(capsules) * 50.0

    # ==========================================
    # 4. 极速幽灵威胁评估 (纯数学极速计算)
    # ==========================================
    for ghost in ghost_states:
        ghost_pos = ghost.getPosition()
        dist = util.manhattanDistance(pacman_pos, ghost_pos)
        
        if dist > 0:
            if ghost.scaredTimer > 0:
                # 幽灵惊吓中：化身猎手，强烈吸引 (药效时间内疯狂追杀)
                score += 200.0 / dist
            else:
                # 幽灵正常状态：极度危险！
                # 只有当幽灵逼近到 2 步以内时才触发恐慌扣分，防止吃豆人过度胆小
                if dist <= 2:
                    score -= 500.0 / dist

    return score




class Q2_Agent(Agent):

    def __init__(self, evalFn = 'scoreEvaluationFunction', depth = '3'):
        self.index = 0 # Pacman is always agent index 0
        self.evaluationFunction = util.lookup(evalFn, globals())
        self.depth = int(depth)

        # 🌟 新增：吃豆人的短期记忆中枢（用于记录最近走过的真实物理坐标）
        self.position_history = []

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


        curr_pos = gameState.getPacmanPosition()
        self.position_history.append(curr_pos)
        
        # 保持短期记忆：不要记太长，比如只记最近的 5 步（可根据抽搐情况调大）
        # 如果记太多，吃豆人走远了再想回来吃漏掉的豆子时会被无辜惩罚
        if len(self.position_history) > 5:
            self.position_history.pop(0)

        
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

            # ==========================================================
            # 🌟 核心记忆惩罚机制：秋后算账！
            # ==========================================================
            next_pos = successor.getPacmanPosition()
            # 看看这步即将走去的坐标，在短期记忆里出现了几次
            visit_count = self.position_history.count(next_pos)
            
            if visit_count > 0:
                # 出现次数越多，扣分呈“指数/倍数级”恐怖增长！
                # 比如：去过 1 次扣 300，去过 2 次扣 1200，去过 3 次扣 2700！
                score -= (visit_count ** 2) * 300.0
            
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

        
        


