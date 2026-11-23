import customtkinter as ctk
from PIL import Image
import time

class SeaBed:
    def __init__(self, frame, map, battery, reflex_agent, planner_agent):
        self.frame = frame
        self.map = map
        self.battery = battery
        self.reflex_agent = reflex_agent
        self.planner_agent = planner_agent
        self.agent = ctk.CTkLabel(frame, text="")
        self.agent_location = None
        self.home_base_location = None
        self.survey_tasks = []
        self.charging_stations = []

        self.build_environment()

    def build_environment(self):
        block_width = self.frame.cget("width") / len(self.map[0])
        block_height = self.frame.cget("height") / len(self.map)
        font_size = int(min(block_width, block_height) * 0.3)
        
        for i in range(len(self.map)):
            for j in range(len(self.map[0])):
                self.map[i][j].set_frame(i, j, block_height, block_width, font_size)
                loc = self.map[i][j].loc
                if(loc != ""):
                    if(loc.isdigit()):
                        self.survey_tasks.append((i,j))
                    elif(loc == 'H'):
                        self.agent_location = [i,j]
                        self.home_base_location = (i,j)
                    elif(loc == 'C'):
                        self.charging_stations.append((i,j))

        self.ausa_image = ctk.CTkImage(Image.open("./asset/submarine.png"), size=(font_size*2, font_size*2))
        self.agent.configure(image = self.ausa_image, fg_color = self.map[self.agent_location[0]][self.agent_location[1]].frame.cget("fg_color"))
        self.agent.grid(row = self.agent_location[0], column = self.agent_location[1])
        
        return

    def run(self, heuristic):
        battery_status = self.battery
        survey_task_status = set(self.survey_tasks)

        while True:
            plan = self.planner_agent(self.map, self.agent_location, list(survey_task_status), self.home_base_location, heuristic)

            for i in range(len(plan)):
                self.frame.update()
                time.sleep(0.5)
                
                next_move = plan[i]
                if(path_to_charger := self.reflex_agent(self.map, self.battery, battery_status, self.agent_location, self.home_base_location, self.charging_stations, next_move, heuristic)):
                    for j in range(len(path_to_charger)):
                        self.frame.update()
                        time.sleep(0.5)

                        next_move = path_to_charger[j]
                        next_block = self.map[next_move[0]][next_move[1]]
                        if((next_block.loc == "C") or (next_block.loc == "H")):
                            battery_status = self.battery
                        else:
                            battery_status -= self.next_move_cost(next_block, next_move)
                            if(next_block.loc.isdigit()):
                                survey_task_status -= {next_move}
        
                        self.agent_location = next_move
                        self.agent.destroy()
                        self.agent = ctk.CTkLabel(self.frame, text="", image=self.ausa_image, fg_color = self.map[self.agent_location[0]][self.agent_location[1]].frame.cget("fg_color"))
                        self.agent.grid(row = self.agent_location[0], column = self.agent_location[1])

                    break

                next_block = self.map[next_move[0]][next_move[1]]
                if((next_block.loc == "C") or (next_block.loc == "H")):
                    battery_status = self.battery
                else:
                    battery_status -= self.next_move_cost(next_block, next_move)
                    if(next_block.loc.isdigit()):
                        survey_task_status -= {next_move}

                self.agent_location = next_move
                self.agent.destroy()
                self.agent = ctk.CTkLabel(self.frame, text="", image=self.ausa_image, fg_color = self.map[self.agent_location[0]][self.agent_location[1]].frame.cget("fg_color"))
                self.agent.grid(row = self.agent_location[0], column = self.agent_location[1])

                if(i+1 == len(plan)):
                    return

    def next_move_cost(self, next_block, next_move):
        cost = 6 if next_block.terrain == '~' else 2

        current = next_block.current
        if current != '.':
            i_diff = self.agent_location[0] - next_move[0]
            j_diff = self.agent_location[1] - next_move[1]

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

class Block:
    def __init__(self, map_frame, terrain, current):
        self.terrain = terrain
        self.current = current
        self.loc = ""
        self.frame = ctk.CTkFrame(master=map_frame)

    def set_frame(self, row, col, height, width, font_size):
        block_label_str = ""
        match self.terrain:
            case '~':
                color = "#8fc98a"
            case '#':
                color = "#5b5f66"
            case 'C':
                color = "#f2a541"
                block_label_str = "C"
                self.loc = 'C'
            case 'H':
                color = "#e4572e"
                block_label_str = "H"
                self.loc = 'H'
            case _:
                color = "#d6ecf7"

        self.frame.configure(fg_color = color, height = height, width = width)
        self.frame.grid(row = row, column = col)

        if(block_label_str == ""):
            match self.current:
                case '^':
                    block_label_str += "^ "
                case '>':
                    block_label_str += "> "
                case 'v':
                    block_label_str += "v "
                case '<':
                    block_label_str +="< "
                    
            if(self.terrain.isdigit()):
                block_label_str += self.terrain
                self.loc = self.terrain

        if(block_label_str != ""):
            block_label = ctk.CTkLabel(self.frame, text=block_label_str, font=ctk.CTkFont(size=font_size, weight="bold"), fg_color="transparent")
            block_label.place(relx=0.5, rely=0.5, anchor="center")

        return
