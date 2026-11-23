import customtkinter as ctk
from tkinter import filedialog
from environment import SeaBed, Block
from agent_program import ausa_reflex, ausa_plan
from heuristic import euclidean, manhattan, set_currents, current_optimist, build_reef_awareness, reef_aware

main_win = ctk.CTk()
main_win.geometry("1200x700")
main_win.title("Autonomous Underwater Survey Agent")

map_frame = ctk.CTkFrame(master=main_win, width=1100, height=600)
map_frame.pack(side="top", anchor="n", pady=10)

def display_map_choice_menu():
    for widget in map_frame.winfo_children():
            widget.destroy()

    map_choice_label = ctk.CTkLabel(map_frame, text="Choose a map to get started", fg_color="transparent", font=ctk.CTkFont(family="Segoe UI", size=36, weight="bold"))
    map_choice_label.place(relx=0.5, rely=0.15, anchor="center")
    
    default_map = ctk.CTkButton(map_frame, text="Default Map", width=280, height=55, corner_radius=10, font=ctk.CTkFont(family="Segoe UI", size=25), command=lambda:set_map('./map_main.txt'))
    default_map.place(relx=0.5, rely=0.30, anchor="center")
    
    or_label = ctk.CTkLabel(map_frame, text="or", font=ctk.CTkFont(family="Segoe UI", size=23), text_color=("gray50", "gray65"))
    or_label.place(relx=0.5, rely=0.40, anchor="center")
    
    browse_map = ctk.CTkButton(map_frame, text="Browse Custom Map", width=280, height=55, corner_radius=10, font=ctk.CTkFont(family="Segoe UI", size=25), command=lambda:set_map(filedialog.askopenfilename(title='Select a File',initialdir='/',filetypes=[('Text files', '*.txt')])))
    browse_map.place(relx=0.5, rely=0.52, anchor="center")
    
    return
display_map_choice_menu()

def set_map(filename):
    if not filename:
        return
    
    map_file = open(filename, "r")

    map_data = extract_map(map_file)
    for widget in map_frame.winfo_children():
        widget.destroy()

    if(isinstance(map_data, str)):
        error_label = ctk.CTkLabel(map_frame, text=map_data, fg_color="transparent", font=ctk.CTkFont(family="Segoe UI", size=36, weight="bold"), text_color="red")
        error_label.place(relx=0.5, rely=0.12, anchor="center")

        format_label = ctk.CTkLabel(map_frame, text="Required Map File Format:", font=ctk.CTkFont(size=20, weight="bold"))
        format_label.place(relx=0.5, rely=0.32, anchor="center")

        format_textbox = ctk.CTkTextbox(map_frame, width=700, height=300, font=ctk.CTkFont(family="Consolas", size=16), wrap="none")
        format_textbox.place(relx=0.5, rely=0.62, anchor="center")

        format_textbox.insert(
            "1.0",
            """ROWS <no. of rows as int>
COLS <no. of columns as int>
BATTERY <battery capacity as int>
TERRAIN
<no. of lines = no. of rows>
<no. of characters in each line = no. of columns>
<each character represents terrain of the respective tile>
<'H','C','#','~' for home base, charging dock, reef and kelp respectively>
<digits 1-9 represent survey sites and '.' represents open water>
CURRENTS
<no. of lines = no. of rows>
<no. of characters in each line = no. of columns>
<each character represents current in the respective tile>
<'^','>','v','<' for N, E, S, W respectively and '.' for none>""")

        format_textbox.configure(state="disabled")

        rechoose_map = ctk.CTkButton(map_frame, text="Choose Another Map", width=280, height=40, corner_radius=10, font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"), command=display_map_choice_menu)
        rechoose_map.place(relx=0.5, rely=0.935, anchor="center")
    else:
        map = []
        for i in range(map_data[0]):
            map.append([])
            for j in range(map_data[1]):
                map[i].append(Block(map_frame, map_data[2][i][j], map_data[3][i][j]))
        
        sea_bed = SeaBed(map_frame, map, map_data[4], ausa_reflex, ausa_plan)

        completion_notification = ctk.CTkLabel(main_win, text="Survey Completed!", font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"), text_color="green")

        heuristic_choice = ctk.CTkOptionMenu(main_win, values=["Manhattan", "Euclidean", "Current Optimist", "Reef Aware"], width=200, height=40, fg_color="white", text_color="black", button_color="white", font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"))
        heuristic_choice.place(relx=0.2, rely=0.935, anchor="center")

        def exe_run():
            run_btn.configure(state="disabled")
            heuristic_choice.configure(state="disabled")
            completion_notification.place_forget()

            selected_heuristic = heuristic_choice.get()
            match selected_heuristic:
                case "Manhattan":
                    sea_bed.run(manhattan)
                case "Euclidean":
                    sea_bed.run(euclidean)
                case "Current Optimist": 
                    set_currents(map_data[3])
                    sea_bed.run(current_optimist)
                case "Reef Aware":
                    build_reef_awareness(map_data[2])
                    sea_bed.run(reef_aware)

            completion_notification.place(relx=0.8, rely=0.935, anchor="center")
            heuristic_choice.configure(state="normal")
            run_btn.configure(state="normal")
            return

        run_btn = ctk.CTkButton(main_win, text="Run", width=280, height=40, corner_radius=10, font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"), command=exe_run)
        run_btn.place(relx=0.5, rely=0.935, anchor="center")

    map_file.close()

def extract_map(map_file):
    try:
        curr_line = map_file.readline().split()
        if((len(curr_line) == 2) and (curr_line[0] == "ROWS")):
            rows = int(curr_line[1])

            curr_line = map_file.readline().split()
            if((len(curr_line) == 2) and (curr_line[0] == "COLS")):
                cols = int(curr_line[1])

                curr_line = map_file.readline().split()
                if((len(curr_line) == 2) and (curr_line[0] == "BATTERY")):
                    battery = int(curr_line[1])

                    if(map_file.readline() == "TERRAIN\n"):
                        terrain = []
                        terrain_chars = {'H','C','#','~','.','1','2','3','4','5','6','7','8','9'}
                        for i in range(rows):
                            terrain.append(tuple(map_file.readline()[0:-1]))
                            if(len(terrain[-1]) != cols):
                                return "Incomplete Terrain Data"
                            if(not terrain_chars.issuperset(terrain[-1])):
                               return "Invalid Character Usage in Terrain Data" 

                        if(map_file.readline() == "CURRENTS\n"):
                            currents = []
                            current_chars = {'^','>','v','<','.'}
                            for i in range(rows):
                                currents.append(tuple(map_file.readline()[0:-1]))
                                if(len(currents[-1]) != cols):
                                    return "Incomplete Current Data"
                                if(not current_chars.issuperset(currents[-1])):
                                   return "Invalid Character Usage in Currents Data"
                            
                            return (rows, cols, terrain, currents, battery)
        return "File Contents Not in Expected Order/Format"
    except(ValueError, TypeError):
        return "Please Enter Integer Values for Grid Size and Battery Capacity"


main_win.mainloop()