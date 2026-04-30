import tkinter as tk
import random
from tkinter import messagebox

class FillerGame:
    def __init__(self, root, rows=8, cols=8):
        self.root = root
        self.root.title("Filler")
        self.rows = rows
        self.cols = cols
        #these are the 6 filler colours
        self.colours = ["#FF0000", "#9FFE1A", "#3ACEFF", "#FFFB2D", "#FFA5DD", "#992BFF"]
        box_size = 50 #each grid box will be 50 px

        #setting up the grid
        self.board = [[-1 for i in range(cols)] for j in range(rows)]

        #making sure no 2 colours are next to eachother starting from top left [0][0]
        for r in range(rows):
            for c in range(cols):
                available_colours = list(range(6)) #list of all the avaialble colours to start

                #remove the colour of the tile to the left from the available list
                if c > 0:
                    left = self.board[r][c-1]
                    if left in available_colours:
                        available_colours.remove(left)

                #remove the colour of the tile above from the available list as well
                if r > 0 :
                    above = self.board[r-1][c]
                    if above in available_colours:
                        available_colours.remove(above)

                #generate a random colour with colours left avaialable after checking left and above  
                self.board[r][c] = random.choice(available_colours)
                        

        #blocks owned by each player (starts with just one block)
        self.user_blocks = {(rows-1, 0)} #starts at index (last row, column 0) - bottom left
        self.ai_blocks = {(0, cols-1)} #starts at index (0, last colum) - top right

        #getting starting colours
        self.user_colour = self.board[rows-1][0]
        self.ai_colour = self.board[0][cols-1]

        #make sure that starting colours are different from eachother
        if self.user_colour == self.ai_colour:
            #switch AI colour (but can't be colour it is next to)
            #[0][cols-1]
            available_colours = list(range(6))
            left = self.board[0][self.cols-2]
            if left in available_colours:
                available_colours.remove(left)

            below = self.board[1][self.cols-1]
            if below in available_colours:
                available_colours.remove(below)

            if self.user_colour in available_colours:
                available_colours.remove(self.user_colour)
            
            new_ai_colour = random.choice(available_colours)
            self.board[0][self.cols-1] = new_ai_colour
            self.ai_colour = new_ai_colour

        #GUI
        #main container for the whole game
        self.main_frame = tk.Frame(root)
        self.main_frame.grid(row=0, column=0)

        #text across the top of window
        self.label = tk.Label(self.main_frame, text="Your Turn! Select a colour")
        self.label.grid(row=0, column=0, columnspan=6)

        self.score_label = tk.Label(self.main_frame, text="You: 1           AI: 1")
        self.score_label.grid(row=1, column=0, columnspan=6)

        #game board
        self.canvas = tk.Canvas(self.main_frame, width=cols*box_size, height=rows*box_size)
        self.canvas.grid(row=2, column=0, columnspan=6)

        #create buttons
        self.btn0 = tk.Button(self.main_frame, highlightbackground=self.colours[0], width=6, height=2, command=self.click_btn0)
        self.btn0.grid(row=3, column=0)

        self.btn1 = tk.Button(self.main_frame, highlightbackground=self.colours[1], width=6, height=2, command=self.click_btn1)
        self.btn1.grid(row=3, column=1)

        self.btn2 = tk.Button(self.main_frame, highlightbackground=self.colours[2], width=6, height=2, command=self.click_btn2)
        self.btn2.grid(row=3, column=2)

        self.btn3 = tk.Button(self.main_frame, highlightbackground=self.colours[3], width=6, height=2, command=self.click_btn3)
        self.btn3.grid(row=3, column=3)

        self.btn4 = tk.Button(self.main_frame, highlightbackground=self.colours[4], width=6, height=2, command=self.click_btn4)
        self.btn4.grid(row=3, column=4)

        self.btn5 = tk.Button(self.main_frame, highlightbackground=self.colours[5], width=6, height=2, command=self.click_btn5)
        self.btn5.grid(row=3, column=5)

        self.update_btn_states()

    def draw_board(self):
        self.canvas.delete("all")
        for r in range(self.rows):
            for c in range(self.cols):
            # Get the color hex code from your list using the number in the board
                color_hex = self.colours[self.board[r][c]]
            # Draw the square
                self.canvas.create_rectangle(
                    c * 50, r * 50, 
                    (c + 1) * 50, (r + 1) * 50, 
                    fill=color_hex
                )

    #this function updates the territory by checking if the blocks already owned are next to the new colour switch
    def update_board(self, current_blocks, new_colour):
        #queue for breadth-first-search
        queue = list(current_blocks) #list of all tiles already owned so that we can look at each tiles neighbors

        #loops keeps running while there are blocks to check
        while queue:
            current_block = queue.pop(0)
            r = current_block[0]
            c = current_block[1]

            #creates a list of all 4 neighboors (r, c) (right, left, down, up)
            neighbours = [(r, c+1), (r, c-1), (r+1, c), (r-1, c)]

            for (nr, nc) in neighbours:
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if self.board[nr][nc] == new_colour and (nr, nc) not in current_blocks:
                        current_blocks.add((nr, nc))
                        queue.append((nr, nc))

        for (r, c) in current_blocks:
            self.board[r][c] = new_colour

    def move(self, picked_colour):
        #buttons should be disabled so they cant make this move anyways
        #if picked_colour == self.user_colour or picked_colour == self.ai_colour:
            #invalid move
        
        self.user_colour = picked_colour
        self.update_board(self.user_blocks, picked_colour)
        self.draw_board()

        if self.check_win():
            return

        self.update_btn_states()

        self.label.config(text="AI is making thier move...")
        #simple ai turn, delete this later
        self.root.after(500, self.ai_turn)
    
    #This is where AI makes decsions, using minimax
    def ai_turn(self):
        #initialize variables for now
        best_score = -1000 #-inf
        best_colour = -1

        for i in range(6):
            if i == self.user_colour or i==self.ai_colour:
                continue #skips the rest of loop and iterates

            #looks ahead a possible score (self gain)
            ai_possible_score = self.get_possible_score(self.ai_blocks, i)
            ai_gain = ai_possible_score - len(self.ai_blocks)

            #looks at how much User would gain if they took this colour
            user_possible_score = self.get_possible_score(self.user_blocks, i)
            user_gain = user_possible_score - len(self.user_blocks)

            #points are given for choosing a colour that gives AI the most points and also steals a colour that the user needs to gain
            #higher priority given to AI maximizing its own teritory (*2 pts) with bonus points for blocking
            total_possible_score = (ai_gain*2) + user_gain

            if total_possible_score > best_score:
                best_score = total_possible_score
                best_colour = i

        self.ai_colour = best_colour
        self.update_board(self.ai_blocks, best_colour)

        self.draw_board()
        if self.check_win():
            return
        
        self.update_btn_states()

    def get_possible_score(self, current_blocks, colour):
        #create test blocks
        test_blocks = set(current_blocks)
        queue = list(test_blocks)

        while queue:
            current_block = queue.pop(0)
            r = current_block[0]
            c = current_block[1]

            #creates a list of all 4 neighboors (r, c) (right, left, down, up)
            neighbours = [(r, c+1), (r, c-1), (r+1, c), (r-1, c)]

            for (nr, nc) in neighbours:
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if self.board[nr][nc] == colour and (nr, nc) not in test_blocks:
                        test_blocks.add((nr, nc))
                        queue.append((nr, nc))

        return len(test_blocks)
            

    def click_btn0(self):
        #print("0")
        self.move(0)

    def click_btn1(self):
        #print("1")
        self.move(1)
    
    def click_btn2(self):
        #print("2")
        self.move(2)

    def click_btn3(self):
        #print("3")
        self.move(3)

    def click_btn4(self):
        #print("4")
        self.move(4)

    def click_btn5(self):
        #print("5")
        self.move(5)

    def update_btn_states(self):
        #list of all the buttons
        buttons = [self.btn0, self.btn1, self.btn2, self.btn3, self.btn4, self.btn5]
        
        for i in range(6):
            if i == self.user_colour or i == self.ai_colour:
                buttons[i].config(state=tk.DISABLED)
            else:
                buttons[i].config(state=tk.NORMAL)

    def check_win(self):
        user_score = len(self.user_blocks)
        ai_score = len(self.ai_blocks)
        total_tiles = self.rows * self.cols

        self.score_label.config(text=f"You: {user_score}           AI: {ai_score}")
        if user_score + ai_score == total_tiles:
            if user_score > ai_score:
                result_text = f"YOU WIN! {user_score} to {ai_score}"
            elif ai_score > user_score:
                result_text = f"AI WINS! {ai_score} to {user_score}"
            else:
                result_text = "IT'S A TIE!"
            answer = messagebox.askyesno("Game Over", f"{result_text}\n\nDo you want to play again?")
            if answer:
                self.reset_game()
            else:
                self.root.destroy()
            return True
        return False
    
    def reset_game(self):
        self.board = [[-1 for i in range(self.cols)] for j in range(self.rows)]

        #making sure no 2 colours are next to eachother starting from top left [0][0]
        for r in range(self.rows):
            for c in range(self.cols):
                available_colours = list(range(6)) #list of all the avaialble colours to start

                #remove the colour of the tile to the left from the available list
                if c > 0:
                    left = self.board[r][c-1]
                    if left in available_colours:
                        available_colours.remove(left)

                #remove the colour of the tile above from the available list as well
                if r > 0 :
                    above = self.board[r-1][c]
                    if above in available_colours:
                        available_colours.remove(above)

                #generate a random colour with colours left avaialable after checking left and above  
                self.board[r][c] = random.choice(available_colours)

                #reset data
                self.user_blocks = {(self.rows-1, 0)}
                self.ai_blocks = {(0, self.cols-1)}
                self.user_colour = self.board[self.rows-1][0]
                self.ai_colour = self.board[0][self.cols-1]

                #reset UI
                self.label.config(text="Your Turn! Select a colour")
                self.score_label.config(text="You: 1         AI: 1")
                self.draw_board()
                self.update_btn_states()



if __name__ == "__main__":
    root = tk.Tk()
    game = FillerGame(root)
    game.draw_board()
    root.mainloop()