import math
from collections import deque

def euclidean(from_loc, to_loc):
    return math.sqrt(((from_loc[0]-to_loc[0])**2)+((from_loc[1]-to_loc[1])**2))

def manhattan(from_loc, to_loc):
    return (abs(from_loc[0]-to_loc[0]) + abs(from_loc[1]-to_loc[1]))

currents = None
def set_currents(map_currents):
    global currents
    currents = map_currents

def current_optimist(from_loc, to_loc):
    global currents
    x_diff = (from_loc[0] - to_loc[0])*2
    y_diff = (from_loc[1] - to_loc[1])*2

    current = currents[from_loc[0]][from_loc[1]]

    match current:
        case '<':
            if(y_diff == 1):
                y_diff /= 2
        case '>':
            if(y_diff == -1):
                y_diff /= 2
        case '^':
            if(x_diff == 1):
                x_diff /= 2
        case 'v':
            if(x_diff == -1):
                x_diff /= 2

    return (abs(x_diff) + abs(y_diff))

reef_aware_cost = None
def build_reef_awareness(map_terrain):
    global reef_aware_cost
    
    if reef_aware_cost:
        return
    
    reef_aware_cost = [[[[float('inf') for _ in range(len(map_terrain[0]))] for _ in range(len(map_terrain))] for _ in range(len(map_terrain[0]))] for _ in range(len(map_terrain))]

    for i in range(len(map_terrain)):
        for j in range(len(map_terrain[0])):
            
            if map_terrain[i][j] == '#':
                continue

            visited = set()
            q = deque([(i, j)])
            visited.add((i,j))
            reef_aware_cost[i][j][i][j] = 0

            while q:
                x, y = q.popleft()

                cost_for_nbr = reef_aware_cost[i][j][x][y] + 1

                if((x != len(map_terrain)-1) and (map_terrain[x+1][y] != '#') and ((x+1,y) not in visited)):
                    q.append((x+1,y))
                    visited.add((x+1,y))
                    reef_aware_cost[i][j][x+1][y] = cost_for_nbr
        
                if((x != 0) and (map_terrain[x-1][y] != '#') and ((x-1,y) not in visited)):
                    q.append((x-1,y))
                    visited.add((x-1,y))
                    reef_aware_cost[i][j][x-1][y] = cost_for_nbr
        
                if((y != len(map_terrain[0])-1) and (map_terrain[x][y+1] != '#') and ((x,y+1) not in visited)):
                    q.append((x,y+1))
                    visited.add((x,y+1))
                    reef_aware_cost[i][j][x][y+1] = cost_for_nbr
        
                if((y != 0) and (map_terrain[x][y-1] != '#') and ((x,y-1) not in visited)):
                    q.append((x,y-1))
                    visited.add((x,y-1))
                    reef_aware_cost[i][j][x][y-1] = cost_for_nbr
    
    return

def reef_aware(from_loc, to_loc):
    global reef_aware_cost
    return reef_aware_cost[from_loc[0]][from_loc[1]][to_loc[0]][to_loc[1]]