from queue import PriorityQueue
from collections import deque

def ausa_reflex(map, total_battery, battery_status, agent_location, home_base_location, charging_stations, next_move, heuristic):
    if((next_move != home_base_location) and (next_move not in charging_stations)):
        if(battery_status < (0.25*total_battery)):
            return cheapest_to_reach_charger(map, agent_location, home_base_location, charging_stations, heuristic)[1]

        elif(battery_status < (0.4*total_battery)):
            cost, path = cheapest_to_reach_charger(map, agent_location, home_base_location, charging_stations, heuristic)
            if(cost<=4):
                return path

        if(cheapest_to_reach_charger(map, next_move, home_base_location, charging_stations, heuristic)[0] > (battery_status - next_move_cost(map[next_move[0]][next_move[1]],agent_location,next_move))):
            try:
                return path
            except NameError:
                return cheapest_to_reach_charger(map, agent_location, home_base_location, charging_stations, heuristic)[1]

    return None

def cheapest_to_reach_charger(map, agent_location, home_base_location, charging_stations, heuristic):
    cost, path = cost_to_travel(agent_location, home_base_location, map, heuristic)

    for loc in charging_stations:
        cost_for_loc, path_to_loc = cost_to_travel(agent_location, loc, map, heuristic)
        if(cost_for_loc < cost):
            cost = cost_for_loc
            path = path_to_loc

    return cost, path[1:]

def ausa_plan(map, agent_location, survey_tasks, home_base_location, heuristic):
    #Held-Karp Algo. implementation
    
    if not survey_tasks:
        return cost_to_travel(agent_location, home_base_location, map, heuristic)[1]

    cost_path_matrix = [[] for _ in range(len(survey_tasks)+1)]
    build_cost_matrix(cost_path_matrix, agent_location, survey_tasks, map, heuristic)

    dp = {}
    queue = deque()
    queue.append(frozenset())

    while queue:
        visited = queue.popleft()
        for i in range(len(survey_tasks)):
            if i+1 not in visited:
                min_cost = None
                min_parent = None
                for j in visited:
                    cost = dp[(j, (visited - {j}))][0] + cost_path_matrix[j][i+1][0]
                    if ((not min_cost) or (min_cost > cost)):
                        min_cost = cost
                        min_parent = j
                
                if not min_cost:
                    min_cost = cost_path_matrix[0][i+1][0]
                    min_parent = 0

                dp[(i+1, visited)] = (min_cost, min_parent)

                if(i+1>max(visited, default=0)):
                    queue.append(visited | {i+1})

    cost_path_matrix.append([0])
    for j in range(len(survey_tasks)):
        travel_cost_path = cost_to_travel(home_base_location, survey_tasks[j], map, heuristic)
        cost_path_matrix[-1].append(travel_cost_path)
        cost_path_matrix[j+1].append((travel_cost_path[0], travel_cost_path[1][::-1]))

    visited = frozenset([i+1 for i in range(len(survey_tasks))])
    min_cost = None
    min_parent = None
    for j in visited:
        cost = dp[(j, (visited - {j}))][0] + cost_path_matrix[j][-1][0]
        if ((not min_cost) or (min_cost > cost)):
            min_cost = cost
            min_parent = j

    survey_order = give_survey_order(dp, [len(cost_path_matrix)-1], visited, min_parent) + [0]
    plan = []
    while (len(survey_order) > 1):
        plan += cost_path_matrix[survey_order.pop()][survey_order[-1]][1]

    return plan+[home_base_location]

def give_survey_order(dp, reverse, visited, parent):
    while visited:
        reverse.append(parent)
        visited -= {parent}
        parent = dp[(parent, (visited))][1]

    return reverse

def build_cost_matrix(cost_path_matrix, agent_location, survey_tasks, map, heuristic):
    cost_path_matrix[0].append(0)
    for j in range(len(survey_tasks)):
        travel_cost_path = cost_to_travel(agent_location, survey_tasks[j], map, heuristic)
        cost_path_matrix[0].append(travel_cost_path)
        cost_path_matrix[j+1].append((travel_cost_path[0], travel_cost_path[1][::-1]))

    for i in range(len(survey_tasks)):
        cost_path_matrix[i+1].append(0)
        for j in range(i+1,len(survey_tasks)):
            travel_cost_path = cost_to_travel(survey_tasks[i], survey_tasks[j], map, heuristic)
            cost_path_matrix[i+1].append(travel_cost_path)
            cost_path_matrix[j+1].append((travel_cost_path[0], travel_cost_path[1][::-1]))

    return

def cost_to_travel(from_loc, to_loc, map, heuristic):
    #A* implementation
    g_score = {tuple(from_loc) : 0}
    pq = PriorityQueue()
    pq.put((heuristic(from_loc, to_loc), (0, [from_loc])))

    while not pq.empty():
        path_cost, path = pq.get()[1]

        (i,j) = path[-1]
        if((i == to_loc[0]) and (j == to_loc[1])):
            return (path_cost, path)

        if((i != len(map)-1) and (map[i+1][j].terrain != '#')):
            cost_to_reach = (path_cost+next_move_cost(map[i+1][j],(i,j),(i+1,j)))
            if(((i+1, j) not in g_score) or ((cost_to_reach) < g_score[(i+1,j)])):
                g_score[(i+1,j)] = cost_to_reach
                pq.put((cost_to_reach+heuristic((i+1,j),to_loc), (cost_to_reach, path+[(i+1,j)])))

        if((i != 0) and (map[i-1][j].terrain != '#')):
            cost_to_reach = (path_cost+next_move_cost(map[i-1][j],(i,j),(i-1,j)))
            if(((i-1, j) not in g_score) or ((cost_to_reach) < g_score[(i-1,j)])):
                g_score[(i-1,j)] = cost_to_reach
                pq.put((cost_to_reach+heuristic((i-1,j),to_loc), (cost_to_reach, path+[(i-1,j)])))

        if((j != len(map[0])-1) and (map[i][j+1].terrain != '#')):
            cost_to_reach = (path_cost+next_move_cost(map[i][j+1],(i,j),(i,j+1)))
            if(((i, j+1) not in g_score) or ((cost_to_reach) < g_score[(i,j+1)])):
                g_score[(i,j+1)] = cost_to_reach
                pq.put((cost_to_reach+heuristic((i,j+1),to_loc), (cost_to_reach, path+[(i,j+1)])))

        if((j != 0) and (map[i][j-1].terrain != '#')):
            cost_to_reach = (path_cost+next_move_cost(map[i][j-1],(i,j),(i,j-1)))
            if(((i, j-1) not in g_score) or ((cost_to_reach) < g_score[(i,j-1)])):
                g_score[(i,j-1)] = cost_to_reach
                pq.put((cost_to_reach+heuristic((i,j-1),to_loc), (cost_to_reach, path+[(i,j-1)])))

    return None

def next_move_cost(next_block, agent_location, next_move):
    cost = 6 if next_block.terrain == '~' else 2

    current = next_block.current
    if current != '.':
        i_diff = agent_location[0] - next_move[0]
        j_diff = agent_location[1] - next_move[1]

        if(i_diff == 0):
            if(j_diff == 1):
                if(current == '<'):
                    cost /= 2
                elif(current == '>'):
                    cost *= 2
            elif(j_diff == -1):
                if(current == '>'):
                    cost /= 2
                elif(current == '<'):
                    cost *= 2
        elif(i_diff == 1):
            if(current == '^'):
                cost /= 2
            elif(current == 'v'):
                cost *= 2
        elif(i_diff == -1):
            if(current == 'v'):
                cost /= 2
            elif(current == '^'):
                cost *= 2

    return cost