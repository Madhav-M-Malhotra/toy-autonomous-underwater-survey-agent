import customtkinter as ctk
from PIL import Image

class SeaBed:
    def __init__(self, frame, map, battery, reflex_agent, planner_agent):
        self.frame = frame
        self.map = map
        self.battery = battery
        self.reflex_agent = reflex_agent
        self.planner_agent = planner_agent
        self.agent_location = None
        self.agent = ctk.CTkLabel(frame, text="")
        self.survey_tasks = None

        self.build_environment()

    def build_environment(self):
        block_width = self.frame.cget("width") / len(self.map[0])
        block_height = self.frame.cget("height") / len(self.map)
        font_size = int(min(block_width, block_height) * 0.3)
        
        for i in range(len(self.map)):
            for j in range(len(self.map[0])):
                self.map[i][j].set_frame(i, j, block_height, block_width, font_size)
                if(self.map[i][j].loc.isdigit() and ((not self.survey_tasks) or (self.survey_tasks < int(self.map[i][j].loc)))):
                    self.survey_tasks = int(self.map[i][j].loc)
                elif(self.map[i][j].loc == 'H'):
                    self.agent_location = [i,j]

        ausa_image = ctk.CTkImage(Image.open("./asset/submarine.png"), size=(font_size*2, font_size*2))
        self.agent.configure(image = ausa_image, fg_color = self.map[self.agent_location[0]][self.agent_location[1]].frame.cget("fg_color"))
        self.agent.grid(row = self.agent_location[0], column = self.agent_location[1])
        
        return

    def percept(self):
        return

    def run(self):
        return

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
